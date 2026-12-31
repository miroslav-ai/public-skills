#!/usr/bin/env python3
"""Static checks for a presentation-studio deck (references/deck-format.md) or a .pptx.

  check_deck.py deck/ [--inpage check-inpage.json] [--json check.json] [--md check.md]
  check_deck.py deck/index.html [...]          (talk.json is read from the same folder when present)
  check_deck.py <root>/ [--talk talk.json] [...]   a Claude Slides project: <root>/project/deck.json + slides/
  check_deck.py --pptx deck.pptx [--talk-type conference] [--mode present]

Each finding names a rubric criterion (references/rubric.md), the gate it can fail and the principle behind it
(references/principles.md). Derived thresholds give warnings; published ones (WCAG contrast, the 18 pt floor,
flashing) give errors. Without --json or --md the report goes to stdout.
Exit code 0, or 2 when the input can't be read.
"""
import argparse
import colorsys
import json
import math
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

from build_deck import DECK_ASSETS, DIRECTION_FOR_TYPE, OLD_THEMES, THEMES, talk_palette
from pace import count_syllables, norm_lang

# ---- Thresholds. Derived = our own number (research.md, "Script-checkable thresholds") → warnings only. ----
WORD_BANDS = {  # Derived: body words per slide in present mode (talk-types.md)
    "keynote": 10, "lightning": 10, "investor-pitch": 15, "client-pitch": 15,
    "conference": 20, "technical": 20, "internal-update": 20, "board-update": 20,
    "lecture": 40, "seminar": 40, "workshop": 40, "webinar": 40,
}
READ_MODE_WARN_WORDS = 75     # Derived: above this a read-alone page is a document page
SLIDEUMENT_AVG_WORDS = 50     # Derived: offer a separate read-alone version above this average
LONG_WORD_LANGS = {"cs", "sk", "de", "fi", "hu", "et", "nl", "pl"}  # word bands are approximate here
HEADLINE_MIN_WORDS = 4        # Derived: topic titles are shorter than this
NOTES_REPEAT_RUN = 8          # Derived: consecutive body words read out from the notes
TIMING_WARN_SHARE = 0.90      # Derived: planned time ≤ 90% of the speaking budget (slot − Q&A)
NOTES_OVER_TIMING = 1.25      # Derived: notes estimate against a slide's data-timing
SKIP_EVERY_MIN = 10           # Derived: one skippable slide per 10 minutes
SIGNPOST_OVER_MIN = 15        # Derived: talks longer than this need section seams
AGENDA_MAX_SLOT_MIN = 30      # Derived: no agenda in persuasive talks this short
READ_WPM, READ_ALONE_MAX_MIN = 225, 4  # Derived: reading time of a sent pitch deck (R4)
PIE_MAX_SLICES = 5            # Derived: convention, not a tested number
LABEL_SERIES_OVER = 4         # Derived: more series than this need direct labels or small multiples
MAX_HUES = 2                  # Derived: non-grey hues for one message
GREY_CHROMA = 10              # Derived: CIELAB chroma below this counts as grey
HUE_SAME_DEG = 30             # Derived: hues closer than this count as one
CVD_MIN_DELTA_E = 10.0        # Derived: no published CIEDE2000 cut-off exists; calibrate (--min-delta-e)
PROJECTED_TEXT_TARGET = 7.0   # Derived: projectors wash out contrast
FLASH_SUSPECT_MAX_S = 1.0     # Derived: an infinite animation this short may flash
SIZE_FLOORS_PX = {"--t-display": 64, "--t-head": 64, "--t-lead": 48, "--t-body": 48,  # Derived,
                  "--t-label": 36, "--t-source": 24}                               # except the published 36
SOURCE_TOKENS = {"--t-source"}
# Published: WCAG 2.2 SC 1.4.3 / 1.4.11 and the 18 pt (36 px at 1080 high) floor → errors and gates
TEXT_CONTRAST, LARGE_TEXT_CONTRAST, MARK_CONTRAST = 4.5, 3.0, 3.0
ROOM_FLOOR_PX = 36

# ---- Design detectors D1–D24 (references/design-craft.md). Every threshold is Derived → warning or info. ----
# id: (rule, rubric criterion, principle, design-craft.md section with the fix)
DETECTORS = {
    "D1": ("kicker", "L6", None, 3), "D2": ("furniture", "L5", None, 3), "D3": ("logo-repeat", "L5", None, 3),
    "D4": ("stripes", "L6", None, 3), "D5": ("cards", "L6", None, 6), "D6": ("underfilled", "L5", None, 2),
    "D7": ("top-left-cluster", "L5", None, 2), "D8": ("timid-scale", "L5", "P16", 2), "D9": ("flat-hierarchy", "L5", None, 2),
    "D10": ("text-only-share", "L3", "P13", 7), "D11": ("list-share", "L6", "P12", 6), "D12": ("layout-run", "L5", None, 6),
    "D13": ("no-loud-slide", "L5", None, 6), "D14": ("seams", "L5", "P7", 6), "D15": ("accent-hues", "L5", "P14", 5),
    "D16": ("coloured-tail", "L5", "P14", 5), "D17": ("number-context", "L5", None, 6), "D18": ("system-font", "L5", None, 4),
    "D19": ("glyph-fallback", "A6", "P18", 4), "D20": ("default-palette", "L6", "P17", 5),
    "D21": ("no-real-evidence", "L3", "P13", 7), "D22": ("contrast-frame", "L6", None, 8), "D23": ("dash-clause", "L6", None, 8),
    "D24": ("rhythm-tells", "L6", None, 8),
}
KICKER_CLASSES = {"kicker", "eyebrow", "overline", "label"}
KICKER_MAX_WORDS = 8          # Derived (D1): a line this short above the headline is a label
SEQUENCE_MARKER = re.compile(r"\s*\d+\s*/\s*\d+\s*")  # "2 / 4" on a seam is allowed where the audience uses it
STRIPE_MIN_PX = 4             # Derived (D4): a one-sided border this thick is decoration
BAR_THIN_PX, BAR_LONG_PX = 16, 96  # Derived (D4): an empty ::before/::after this thin and at least a column long
LOGO_MAX_SLIDES = 2           # Derived (D3): title and close
SHARE_MIN_SLIDES = 5          # Derived (D10-D12): shares aren't judged on fewer slides
TEXT_ONLY_MAX_SHARE = 0.40    # Derived (D10)
LIST_MAX_SHARE, LIST_MAX_ITEMS = 0.25, 4  # Derived (D11)
LAYOUT_RUN_MAX, LAYOUT_VARIETY_MIN = 3, 0.3  # Derived (D12): no more than 3 in a row; distinct layouts ÷ slides
LOUD_EVERY = 5                # Derived (D13): a loud slide at least every 5
COLOURED_TAILS_MAX = 1        # Derived (D16)
CREAM_HUE, CREAM_MIN_L, CREAM_CHROMA = (60, 100), 0.90, (0.006, 0.06)  # Derived (D20), OKLCH, after Impeccable;
# the chroma floor is the ground rule's 0.006 ("white or chroma ≤ 0.006"), so no tinted ground falls between the two
RED_HUE, RED_MIN_CHROMA = (15, 45), 0.12  # Derived (D20): signal red or terracotta
DARK_GROUND_MAX_L = 0.5       # Derived (D20): a darker ground needs "room": "dark" (P17)
REAL_EVIDENCE_MIN_SLIDES = 12  # Derived (D21)
RATE_MIN_HITS = 2             # Derived (D22-D24): a share or rate needs this many hits before it is a habit
CONTRAST_HEADLINES_MAX, CONTRAST_NOTES_PER_1000 = 1, 2  # Derived (D22)
DASH_NOTES_PER_200, DASH_HEADLINES_MAX = 1, 2  # Derived (D23)
DASH_TAIL_FROM = 0.5          # Derived (D23): a dash in the second half of a non-English headline (the spec's "last
                              # third" missed its own examples, which sit at 52-67% of the headline)
STACCATO_SENTENCES, STACCATO_WORDS = 3, 4  # Derived (D24)
TRIAD_MAX_SHARE, THREE_ITEM_MAX_SHARE, COLON_MAX_SHARE = 0.20, 0.50, 0.25  # Derived (D24)
# The in-page detectors (D1, D2, D4-D9, D12, D15, D17, D19) and their thresholds live in talk.js; these are the
# keys of its design.slides[] rows, merged under the same names.
INPAGE_DESIGN_KEYS = ("id", "index", "kind", "layout", "bbox", "height_share", "visual_share", "max_font_px",
                      "second_font_px", "kickers", "stripes", "cards", "hues", "accents", "big_coloured", "signature",
                      "text_only", "list", "motion", "motion_ms", "builds", "interactive", "repeating")
INPAGE_DECK_KEYS = ("hues", "glyph_fallback", "furniture", "motion")  # design.deck, besides ratios and findings
LOUD_KINDS = {"title", "statement", "number", "image", "full-bleed", "section", "close"}
STRUCTURAL_KINDS = {"title", "section", "qr", "poll", "close", "backup", "qa"}
NUMBER_CLASSES = {"number"}
VISUAL_CLASSES = NUMBER_CLASSES | {"units", "timer", "exhibit", "placeholder", "qr",  # talk.js VISUAL, statically
                                   "chart", "diagram"}  # Claude Slides: drawn bars or a diagram in a container
TEXT_ROLES = {"source", "caption", "muted", "accent", "say", "fragment"}  # not part of a layout signature
SYSTEM_FONTS = {"system-ui", "-apple-system", "blinkmacsystemfont", "ui-sans-serif", "ui-serif", "ui-monospace",
                "sans-serif", "serif", "monospace", "segoe ui", "helvetica", "helvetica neue", "arial", "georgia", "times",
                "times new roman", "verdana", "tahoma", "calibri", "cambria", "iowan old style", "avenir", "avenir next",
                "charter", "palatino", "seravek", "optima", "menlo", "consolas", "courier new"}
OVERUSED_FONTS = {"inter", "roboto", "arial", "helvetica", "system-ui", "montserrat", "poppins", "open sans", "lato",
                  "playfair display", "space grotesk", "fraunces", "lora", "dm sans", "outfit", "plus jakarta sans",
                  "instrument sans", "instrument serif", "ibm plex sans", "ibm plex serif", "ibm plex mono"}

WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")
PLACEHOLDER_KINDS = ("DATA", "PHOTO", "STORY", "NAME", "QUOTE", "CHECK", "TBC")
# [KIND: what's needed]; the kinds above are also caught bare ([DATA]), and flagged for having no description.
PLACEHOLDER = re.compile(r"\[(" + "|".join(PLACEHOLDER_KINDS) + r"|[A-Z]{2,}(?=\s*:))(?:\s*:\s*([^\]]*))?\]")
SENTENCES = re.compile(r"(?<=[.!?])\s+|\n+")
NO_BAND_KINDS = {"title", "section", "qr", "poll", "backup", "exercise", "qa"}
NO_CLAIM_KINDS = {"title", "section", "qr", "poll", "qa"}
NOT_DATA_CHARTS = {"timeline"}  # drawn to grow like a chart, but a story's time line: no source needed
UNPLANNED_KINDS = {"backup", "qa"}  # no data-timing, outside the speaking budget, no notes needed
PERSUASIVE = {"conference", "keynote", "lightning", "client-pitch", "investor-pitch", "internal-update", "board-update"}
ALLOWED_TRANSITIONS = {"fade", "none", "slide"}
SLIDES_TRANSITIONS = {"fade", "push", "magic", "none"}  # what Claude Slides offers; push and magic carry continuity
# Claude Slides format limits (the type's format notes); over them a slide is held read-only or cut
SLIDES_NOTES_MAX, SLIDES_ELEMENTS_MAX, SLIDES_EMBED_KB, SLIDES_EMBEDS_MAX, SLIDES_SVG_KB = 4000, 200, 16, 8, 52
SLIDES_IMG_SRC = re.compile(r"/?_blob/|project/ds/")
SLIDES_SKIPPED = ("reveal-engine furniture (footer, progress bar, audience slide numbers)", "the direction's theme "
                  "file (tokens come from project/deck.css)", "the html lang attribute", "in-page render checks "
                  "(look at the type's own preview instead)")

_I = re.I
FOLKLORE = [(label, re.compile(rx, _I)) for label, rx in [  # P25, research.md §4: any hit fails gate G1
    ("“22 times more memorable”", r"\b22\s*(?:x|×|times|-?krát)\b[^.!?]{0,50}(?:memor|remember|stor|zapamat|pamat|příbě)"),
    ("“60,000 times faster”", r"\b60[\s,.\u00a0\u202f]?000\s*(?:x|×|times|-?krát)|\b60[\s,.\u00a0\u202f]?000\b[^.!?]{0,40}(?:faster|rychlej)"),
    ("“90% visual”", r"\b90\s*%[^.!?]{0,60}(?:visual|vizu|obraz)|(?:visual|vizu)\w*[^.!?]{0,60}\b90\s*%"),
    ("learning pyramid percentages", r"learning pyramid|cone of (?:learning|experience)|dale'?s cone|pyramid\w* učení"
                                     r"|\b10\s*%[^.!?]{0,80}\b20\s*%[^.!?]{0,120}\b90\s*%|\b90\s*%\s*of what (?:we|you|they)"),
    ("goldfish attention span", r"goldfish|zlat\w* rybk|goldfisch"),
    ("8-second attention span", r"\b(?:8|eight|osm)[\s-]*(?:second|sekund|vteřin)\w*[^.!?]{0,40}(?:attention|pozornost)"
                                r"|(?:attention|pozornost)\w*[^.!?]{0,40}\b(?:8|eight|osm)[\s-]*(?:second|sekund|vteřin)"),
    ("10-minute attention rule", r"\b(?:10|ten|deset)[\s-]*(?:minute|minut)\w*[^.!?]{0,40}(?:attention|pozornost)"
                                 r"|(?:attention|pozornost)\w*[^.!?]{0,40}\b(?:10|ten|deset)[\s-]*(?:minute|minut)"),
    ("learning styles (VAK)", r"learning[\s-]styles?|(?-i:\bVAK\b)|visual,? auditory,? (?:and |or )?kin(?:a)?esthetic|styl\w* učení"),
    ("7-38-55 rule", r"\b7\s*%?\s*[-–/,]\s*38\s*%?\s*[-–/,]\s*55\b"),
    ("“93% nonverbal”", r"\b93\s*%[^.!?]{0,60}(?:non-?verbal|neverbál|body language|řeč\w* těla)|(?:non-?verbal|neverbál)\w*[^.!?]{0,40}\b93\s*%"),
    ("“feared more than death”", r"(?:more than|worse than|víc(?:e)? než|horší než)\s+(?:death|dying|smrt\w*|umírání)"),
    ("power posing", r"power[\s-]?pos(?:e|es|ing)|pozice síly"),
    ("6×6 rule", r"\b6\s*[x×]\s*6\b|six[\s-]by[\s-]six|\b6[\s-]by[\s-]6\b"),
]]
NUM_CLAIM = re.compile(r"\d+(?:[.,]\d+)?\s*(?:%|percent|per cent|procent|×|x\b|times\b|-?krát)", _I)
MEMORY = re.compile(r"\b(?:memor|remember|recall|retain|retention|forget|attention|pamě|pamat|zapamat|vybav|pozornost"
                    r"|zapom|gedächtnis|aufmerksam|erinner)", _I)
CITATION = re.compile(r"\([^()]*\b(?:1[89]|20)\d\d[a-z]?\s*\)|et al\.|\bsource:|\bzdroj:|doi\.org|https?://|\[DATA\b", _I)
ABOUT_ME = re.compile(r"\b(?:about (?:me|us)|who (?:am i|we are)|my background|o mně|o nás|kdo jsem|über (?:mich|uns)"
                      r"|o mnie|à propos de (?:moi|nous)|qui suis-je)\b", _I)
APOLOGY = re.compile(r"\b(?:sorry|apologi[sz]e|bear with me|omlouv[aá]m|promiňte|pardon|entschuldig)", _I)
AGENDA_TITLE = re.compile(r"(?:agenda|outline|contents|table of contents|overview|program|obsah|osnova)\W*", _I)
STOCK = re.compile(r"unsplash|pexels|pixabay|shutterstock|istock|gettyimages|adobestock|stock\.adobe|freepik"
                   r"|depositphotos|dreamstime|123rf", _I)
SOURCE_LIKE = re.compile(r"source|footer|credit|footnote", _I)
CLOSING = sorted("""thank you for your attention|thank you for listening|thank you very much|thank you|thanks|any questions
|questions|q a|q and a|the end|agenda|děkuji za pozornost|děkujeme za pozornost|děkuji|děkujeme|díky|máte dotazy|otázky
|dotazy|konec|ďakujem za pozornosť|ďakujem|ďakujeme|vielen dank für ihre aufmerksamkeit|vielen dank|danke|fragen|ende
|dziękuję za uwagę|dziękuję|pytania|koniec|merci de votre attention|merci|fin""".replace("\n", "").split("|"),
                 key=len, reverse=True)
# Copy tells (D22-D24), run on headlines, data-claim and notes; apostrophes are normalised to ' first.
CONTRAST_FRAMES = {lang: [re.compile(p, _I) for p in pats] for lang, pats in {
    "en": [r",\s*(?:and\s+)?not\s+\w", r"\bnot\s+(?:just\s+|only\s+)?[^.;!?]{1,50}?[,;–—]\s*(?:but|it'?s)\b",
           r"\b(?:isn't|is not|aren't)\s+[^.!?]{1,40}[.!?]\s+(?:it'?s|they'?re)\b"],
    "cs": [r",\s*(?:a\s+)?ne\s+\w", r"\bne\s+[^.,]{1,40},\s*ale\b", r"\bnení\s+[^.]{1,40}[,.]\s*(?:je|ale)\b"],
    "sk": [r",\s*nie\s+\w"],
    "de": [r",\s*nicht\s+\w", r"\bnicht\s+[^.,]{1,40},\s*sondern\b"],
    "pl": [r",\s*nie\s+\w", r"\bnie\s+[^.,]{1,40},\s*(?:lecz|ale)\b"],
    "fr": [r"\bnon pas\b", r"\bne\s+\w+\s+pas\s+[^.,]{1,40},\s*mais\b"],
}.items()}
DASHES = re.compile(r"—|\s–\s")
TRIAD = {lang: re.compile(rf"\b\w+(?:[\s-]+\w+){{0,2}},\s+\w+(?:[\s-]+\w+){{0,2}},?\s+(?:{conj})\s+\w", _I)
         for lang, conj in {"en": "and|or", "cs": "a|i|nebo", "sk": "a|i|alebo", "de": "und|oder", "pl": "i|oraz|lub|albo",
                            "fr": "et|ou"}.items()}
COLON_FORMULA = re.compile(r"^[^:]{2,40}:\s")
QA_TELL = re.compile(r"\?\s+\S{1,12}[.!]$")
AGENDA_OPENER = re.compile(r"\b(?:we'?ll cover|today i'?ll|i'?m going to talk about|co dnes stihneme|dnes si projdeme"
                           r"|probereme)\b", _I)
STOCK_PHRASES = re.compile(r"\b(?:here's the thing|let's dive in|it's worth noting|in today's|game.changer|unlock\w*"
                           r"|leverag\w*|delv\w*|seamless\w*|robust|landscape|journey|let that sink in|the truth is"
                           r"|imagine a world)\b", _I)

_EN_BASE = """be do can will shall may must need make take get give show cut let keep put run set win lose grow fall rise
start begin drive lead cost pay save help work mean matter come go beat find see know think say want turn stop use ask add
build choose move plan check try avoid fix change cause reduce increase double halve miss finish deliver hold slip spend
earn outperform beat block break bring buy call close create cross depend drop end fail feel follow happen hit improve
last leave lift look lower open own pass prove push raise reach remain replace return serve shift shrink sell solve stay
take tell track triple trust pick name assign decide write read learn share send sign agree review test measure count
compare protect prevent cover require apply allow enable link map mark meet note offer order prepare rank record remember
remove report respond schedule speak split spot state study support switch teach treat understand update verify wait walk
warn watch weigh act answer bet care catch claim describe explain expect fit form gain hire hurt join judge lack land learn
like limit manage mind need notice pull reach recover rely remind repeat require rest rule shape share signal sit stand
suggest talk teach test think touch train vote"""
EN_VERBS = {f for b in _EN_BASE.split() for f in (b, b + "s", b + "es", b + "ed", b + "d", b + "ing", b[:-1] + "ing",
                                                  b[:-1] + "ies", b[:-1] + "ied")} | set(
    """is are was were been being am has have had does did could would should might made took got gave shown kept ran won
    lost grew fell rose began drove led paid meant came went found saw knew thought said held spent built chose left
    brought bought sold told""".split())
EN_VERB_SUFFIX = re.compile(r"(?:ed|n't)$")

# Machado, Oliveira & Fernandes 2009, severity 1.0, applied to linear RGB.
CVD = {
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritan": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}


# ---- Colour maths ----

def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _unlin(c):
    c = min(max(c, 0.0), 1.0)
    return 255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)


def luminance(rgb):
    r, g, b = (_lin(c) for c in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _blend(fg, bg):
    a = fg[3] if len(fg) > 3 else 1.0
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3))


def contrast(fg, bg):
    """WCAG 2.2 contrast ratio; a translucent foreground is blended onto the background first."""
    l1, l2 = luminance(_blend(fg, bg)), luminance(bg)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def simulate(rgb, kind):
    lin = [_lin(c) for c in rgb[:3]]
    return tuple(_unlin(sum(m * v for m, v in zip(row, lin))) for row in CVD[kind])


def to_lab(rgb):
    r, g, b = (_lin(c) for c in rgb[:3])
    xyz = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b, 0.2126729 * r + 0.7151522 * g + 0.0721750 * b,
           0.0193339 * r + 0.1191920 * g + 0.9503041 * b)
    f = [t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29
         for t in (xyz[0] / 0.95047, xyz[1], xyz[2] / 1.08883)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def ciede2000(lab1, lab2):
    """CIEDE2000 colour difference (Sharma, Wu & Dalal 2005)."""
    (L1, a1, b1), (L2, a2, b2) = lab1, lab2
    cb7 = ((math.hypot(a1, b1) + math.hypot(a2, b2)) / 2) ** 7
    g = 0.5 * (1 - math.sqrt(cb7 / (cb7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1, c2 = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1 = math.degrees(math.atan2(b1, a1p)) % 360 if c1 else 0.0
    h2 = math.degrees(math.atan2(b2, a2p)) % 360 if c2 else 0.0
    dh = 0.0 if c1 * c2 == 0 else h2 - h1
    dh = dh - 360 if dh > 180 else dh + 360 if dh < -180 else dh
    dH = 2 * math.sqrt(c1 * c2) * math.sin(math.radians(dh / 2))
    lb, cb = (L1 + L2) / 2, (c1 + c2) / 2
    if c1 * c2 == 0:
        hb = h1 + h2
    elif abs(h1 - h2) <= 180:
        hb = (h1 + h2) / 2
    else:
        hb = (h1 + h2 + 360) / 2 if h1 + h2 < 360 else (h1 + h2 - 360) / 2
    t = (1 - 0.17 * math.cos(math.radians(hb - 30)) + 0.24 * math.cos(math.radians(2 * hb))
         + 0.32 * math.cos(math.radians(3 * hb + 6)) - 0.20 * math.cos(math.radians(4 * hb - 63)))
    sl = 1 + 0.015 * (lb - 50) ** 2 / math.sqrt(20 + (lb - 50) ** 2)
    sc, sh = 1 + 0.045 * cb, 1 + 0.015 * cb * t
    rt = -math.sin(math.radians(60 * math.exp(-(((hb - 275) / 25) ** 2)))) * 2 * math.sqrt(cb ** 7 / (cb ** 7 + 25 ** 7))
    dl, dc, dhs = (L2 - L1) / sl, (c2 - c1) / sc, dH / sh
    return math.sqrt(dl ** 2 + dc ** 2 + dhs ** 2 + rt * dc * dhs)


def oklch(rgb):
    """(L 0-1, chroma, hue in degrees) in OKLCH (Ottosson 2020)."""
    r, g, b = (_lin(c) for c in rgb[:3])
    lms = [math.copysign(abs(v) ** (1 / 3), v) for v in (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
                                                          0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
                                                          0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)]
    L = 0.2104542553 * lms[0] + 0.7936177850 * lms[1] - 0.0040720468 * lms[2]
    a = 1.9779984951 * lms[0] - 2.4285922050 * lms[1] + 0.4505937099 * lms[2]
    bb = 0.0259040371 * lms[0] + 0.7827717662 * lms[1] - 0.8086757660 * lms[2]
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def parse_color(value, tokens=None, depth=0):
    """(r, g, b, a) from hex, rgb(a), hsl(a), white/black or var(--token); None if not understood."""
    v = (value or "").strip().lower().replace("!important", "").strip()
    m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,\s*(.+))?\)", v)
    if m:
        ref = (tokens or {}).get(m.group(1)) or m.group(2)
        return parse_color(ref, tokens, depth + 1) if ref and depth < 8 else None
    v = {"white": "#ffffff", "black": "#000000"}.get(v, v)
    if re.fullmatch(r"#[0-9a-f]{3,8}", v) and len(v) in (4, 5, 7, 9):
        h = v[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + ((int(h[6:8], 16) / 255) if len(h) == 8 else 1.0,)
    m = re.fullmatch(r"(rgb|hsl)a?\(([^)]*)\)", v)
    if not m:
        return None
    parts = [p for p in re.split(r"[\s,/]+", m.group(2)) if p]
    try:
        nums = [float(p.rstrip("%deg")) / (100 if p.endswith("%") and i == 3 else 1) for i, p in enumerate(parts)]
        alpha = nums[3] if len(nums) > 3 else 1.0
        if m.group(1) == "rgb":
            return tuple(n * 2.55 if p.endswith("%") else n for n, p in zip(nums[:3], parts)) + (alpha,)
        r, g, b = colorsys.hls_to_rgb(nums[0] / 360 % 1, nums[2] / 100, nums[1] / 100)
        return (r * 255, g * 255, b * 255, alpha)
    except (ValueError, IndexError):
        return None


def hex_of(rgb):
    return "#" + "".join(f"{int(round(c)):02x}" for c in rgb[:3])


# ---- HTML ----

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr", "param"}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def cls(self):
        return (self.attrs.get("class") or "").split()

    def iter(self, skip=None):
        if skip and skip(self):
            return
        yield self
        for c in self.children:
            if isinstance(c, Node):
                yield from c.iter(skip)

    def text(self, skip=None):
        if skip and skip(self):
            return ""
        parts = [c if isinstance(c, str) else c.text(skip) for c in self.children]
        return re.sub(r"\s+", " ", " ".join(parts)).strip()

    def raw(self):
        return "".join(c for c in self.children if isinstance(c, str))


class _Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("#root", {})

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def _is_notes(n):
    return n.tag == "aside" and "notes" in n.cls()


def _hidden(n):
    return _is_notes(n) or n.tag in ("script", "style", "template", "x-embed")


def _slide(sec, i, section=None):
    """One slide's record from its <section>. The archetype is data-kind, or an a-<archetype> class (Claude Slides
    styles by class and drops attribute selectors)."""
    a = sec.attrs
    head = next((n for n in sec.iter(_hidden) if n.tag in ("h1", "h2")), None)
    notes = next((n for n in sec.iter() if _is_notes(n)), None)
    try:
        timing = float(a["data-timing"]) if a.get("data-timing") else None
    except ValueError:
        timing = None
    kind = a.get("data-kind") or next((c[2:] for c in sec.cls() if c.startswith("a-") and len(c) > 2), None)
    return {
        "id": a.get("id") or f"#{i + 1}", "index": i, "kind": kind or "content", "timing": timing,
        "section": a.get("data-section") or section, "skip": a.get("data-skip") == "true", "claim": a.get("data-claim"),
        "transition": a.get("data-transition"), "node": sec, "head": head,
        "headline": head.text() if head else "",
        # chart and diagram containers hold labels drawn over a drawing (Claude Slides), and a placeholder says what
        # is still to come: not body words
        "body": sec.text(lambda n: _hidden(n) or n is head or n.tag == "svg" or "data-need" in n.attrs
                         or bool({"source", "chart", "diagram", "placeholder"} & set(n.cls()))),
        "visible": sec.text(_hidden),
        "sources": [t for t in (n.text() for n in sec.iter(_hidden) if "source" in n.cls()) if t],
        "notes": ([p.text() for p in notes.iter() if p.tag == "p"] or [notes.text()]) if notes else [],
    }


def slides_project(p):
    """The project/ folder of a Claude Slides deck given as its root, its project/ folder or its deck.json."""
    for d in ((p / "project", p) if p.is_dir() else (p.parent,) if p.name == "deck.json" else ()):
        if (d / "deck.json").is_file():
            return d
    return None


def load_slides(proj, talk_path=None):
    """(talk, slides, meta) from a Claude Slides project folder: deck.json's order (files it leaves out come last),
    one <section> per slides/<id>.html, notes from the section's last <aside>, sections from deck.json, shared
    styles and tokens from deck.css. talk.json (--talk, or beside project/) adds what deck.json can't say."""
    deck = json.loads((proj / "deck.json").read_text(encoding="utf-8"))
    tp = Path(talk_path) if talk_path else next((d / "talk.json" for d in (proj.parent, proj)
                                                 if (d / "talk.json").is_file()), None)
    talk = json.loads(tp.read_text(encoding="utf-8")) if tp and tp.is_file() else {}
    talk.setdefault("title", deck.get("title"))
    if deck.get("size") == "4:3":
        talk.setdefault("canvas", [1440, 1080])
    systems = [d.get("title") or d.get("namespace") for d in deck.get("designSystems") or [] if isinstance(d, dict)]
    if systems and not talk.get("design_system"):
        talk["design_system"] = systems[0]
    faces = [f for f in (deck.get("faces") or {}).values() if isinstance(f, dict) and f.get("family")]
    talk["fonts"] = list(talk.get("fonts") or []) + [{"family": f["family"]} for f in faces]
    starts = {v.get("start"): v.get("description") for v in (deck.get("sections") or {}).values() if isinstance(v, dict)}
    folder = proj / "slides"
    files = {f.stem: f for f in sorted(folder.glob("*.html"))} if folder.is_dir() else {}
    order = [i for i in deck.get("order") or [] if isinstance(i, str)]
    slides, raw, missing, mismatch, section = [], {}, [], [], None
    for i in order + [i for i in files if i not in order]:
        text = files[i].read_text(encoding="utf-8") if i in files else ""
        tree = _Tree()
        tree.feed(text)
        tree.close()
        sec = next((n for n in tree.root.children if isinstance(n, Node) and n.tag == "section"), None)
        if sec is None:
            missing.append(i)
            continue
        if sec.attrs.get("id") != i:
            mismatch.append(i)
        sec.attrs["id"] = sec.attrs.get("id") or i
        kids = [c for c in sec.children if isinstance(c, Node)]
        if kids and kids[-1].tag == "aside":  # Slides' notes: one plain <aside>, the section's last child
            kids[-1].attrs["class"] = " ".join(kids[-1].cls() + ["notes"])
        section = starts.get(i, section)
        slides.append(_slide(sec, len(slides), section))
        raw[slides[-1]["id"]] = text
    css = proj / "deck.css"
    meta = {"deck_dir": proj, "source": str(proj / "deck.json"), "talk_found": bool(tp and tp.is_file()),
            "html_node": False, "html_lang": None, "styles": [css.read_text(encoding="utf-8")] if css.is_file() else [],
            "scripts": [], "format": "slides", "raw": raw, "missing": missing, "mismatch": mismatch,
            "deck_css": css.is_file(), "inline": "format" not in deck}  # an older deck styled inline
    return talk, slides, meta


def load_deck(path, talk_path=None):
    """(talk, slides, meta) from a deck folder, its slides.html, a built index.html, or a Claude Slides project."""
    p = Path(path)
    proj = slides_project(p)
    if proj:
        return load_slides(proj, talk_path)
    deck_dir = p if p.is_dir() else p.parent
    html_file = p if p.is_file() else next((deck_dir / n for n in ("slides.html", "index.html")
                                            if (deck_dir / n).is_file()), None)
    if html_file is None:
        raise FileNotFoundError(f"no slides.html or index.html in {deck_dir}")
    talk_file = Path(talk_path) if talk_path else deck_dir / "talk.json"
    talk = json.loads(talk_file.read_text(encoding="utf-8")) if talk_file.is_file() else {}
    tree = _Tree()
    tree.feed(html_file.read_text(encoding="utf-8"))
    tree.close()
    html_node = next((n for n in tree.root.iter() if n.tag == "html"), None)
    meta = {"deck_dir": deck_dir, "source": str(html_file), "talk_found": talk_file.is_file(),
            "html_node": html_node is not None, "html_lang": html_node.attrs.get("lang") if html_node else None,
            "styles": [n.raw() for n in tree.root.iter() if n.tag == "style"],
            "scripts": [n.raw() for n in tree.root.iter() if n.tag == "script"]}
    secs = [n for n in tree.root.iter() if n.tag == "section"]
    # shortcut: a reveal vertical stack (section inside section) is read as its inner slides only
    secs = [s for s in secs if not any(d.tag == "section" for d in s.iter() if d is not s)]
    return talk, [_slide(sec, i) for i, sec in enumerate(secs)], meta


# ---- Checks ----

class Report:
    def __init__(self):
        self.findings, self.placeholders = [], []
        # design block of check.json: per-slide data by id, deck ratios, and the engine's other deck keys
        self.design, self.ratios, self.deck = {}, {}, {}

    def add(self, slide, criterion, severity, rule, message, gate=None, principle=None, detector=None):
        self.findings.append({"slide_id": slide["id"] if slide else None, "index": slide["index"] if slide else None,
                              "criterion": criterion, "gate": gate, "severity": severity, "rule": rule,
                              "message": message, "principle": principle, "detector": detector})

    def flag(self, slide, det, severity, message):
        """A design finding (D1-D24): Derived, so never an error and never a gate."""
        rule, criterion, principle, _ = DETECTORS[det]
        self.add(slide, criterion, severity, rule, message, principle=principle, detector=det)

    def flagged(self, det, slide_id):
        return any(f["detector"] == det and f["slide_id"] == slide_id for f in self.findings)


def words_of(text):
    return WORD.findall(PLACEHOLDER.sub(" ", text or ""))


def headline_issue(text, lang):
    words = WORD.findall(text)
    if len(words) < HEADLINE_MIN_WORDS:
        return f"{len(words)} word{'s' * (len(words) != 1)}"
    # English only: word lists and endings misread other languages' verbs (Czech "sestavíte", "drží", "hlídejte").
    if lang == "en" and not any(w.lower() in EN_VERBS or EN_VERB_SUFFIX.search(w.lower()) for w in words):
        return "no verb found"
    return None


def shared_run(a, b, n=NOTES_REPEAT_RUN):
    grams = {tuple(b[i:i + n]) for i in range(len(b) - n + 1)}
    return next((" ".join(a[i:i + n]) for i in range(len(a) - n + 1) if tuple(a[i:i + n]) in grams), None)


def only_closing(text):
    t = " " + re.sub(r"[^\w]+", " ", text.lower()) + " "
    if not t.strip():
        return False
    for phrase in CLOSING:
        t = t.replace(f" {phrase} ", " ")
    return not t.strip() or t.strip() in ("and", "a", "und", "et")


def hue_count(rgbs):
    hues = []
    for rgb in rgbs:
        _, a, b = to_lab(rgb)
        if math.hypot(a, b) < GREY_CHROMA:
            continue
        h = math.degrees(math.atan2(b, a)) % 360
        if not any(min(abs(h - k), 360 - abs(h - k)) < HUE_SAME_DEG for k in hues):
            hues.append(h)
    return len(hues)


def size_px(value, canvas_h):
    m = re.fullmatch(r"\s*([\d.]+)\s*(px|pt)\s*", value or "")
    if not m:
        return None  # shortcut: rem/em/clamp() aren't resolved; the in-page check measures rendered sizes
    return float(m.group(1)) * (canvas_h / 540 if m.group(2) == "pt" else 1)


SLIDES_TOKEN_RULE = re.compile(r"(?:^|\})\s*(?::root|html|body|section)(?:\s*,\s*(?::root|html|body|section))*\s*"
                               r"\{([^}]*)\}")


def load_tokens(talk, meta):
    """(tokens, missing, css): :root tokens in the build's order: template, direction, the talk's palette (field, ink,
    room), brand_css, then any <style>. A built index.html already carries all of them. A Claude Slides deck's
    tokens are the custom properties deck.css sets on :root, html, body or a plain section."""
    d, missing, css = meta["deck_dir"], [], []
    if meta.get("format") == "slides":
        tokens = {}
        for block in meta["styles"]:
            for body in SLIDES_TOKEN_RULE.findall(re.sub(r"/\*.*?\*/", "", block, flags=re.S)):
                tokens.update((n, v.strip()) for n, v in re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", body))
        return tokens, missing, meta["styles"]
    if not meta["html_node"]:
        css = re.findall(r"<style>(.*?)</style>", (DECK_ASSETS / "template.html").read_text(encoding="utf-8"), re.S)
        # build_deck.direction_name and theme_file: direction, else the v1 theme, else the talk type's default
        name = talk.get("direction") or talk.get("theme") or DIRECTION_FOR_TYPE.get(talk.get("talk_type"), "placard")
        path = d / name if name.endswith(".css") or "/" in name else THEMES / f"{OLD_THEMES.get(name, name)}.css"
        direction = path.read_text(encoding="utf-8") if path.is_file() else ""
        brand = ""
        if talk.get("brand_css"):
            p = d / talk["brand_css"]
            if p.is_file():
                brand = p.read_text(encoding="utf-8")
            else:
                missing.append(f"brand_css {talk['brand_css']}")
        if direction:
            css += [direction, talk_palette(talk, direction, brand, quiet=True)]
        else:
            missing.append(f"direction {name}")
        css.append(brand)
    tokens = {}
    for block in css + meta["styles"]:
        for body in re.findall(r":root[^{]*\{([^}]*)\}", block):
            for name, val in re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", body):
                tokens[name] = val.strip()
    return tokens, missing, css + meta["styles"]


def parse_style(style):
    return {k.strip().lower(): v.strip() for k, _, v in (d.partition(":") for d in (style or "").split(";")) if v}


def flashing(css):
    for rule in re.split(r"[}]", css):
        if "infinite" in rule and "animation" in rule:
            secs = [float(n) / (1000 if u == "ms" else 1) for n, u in re.findall(r"(\d*\.?\d+)(ms|s)\b", rule)]
            if any(0 < s <= FLASH_SUSPECT_MAX_S for s in secs):
                return True
    return False


ENDLESS_MSG = ("An endless animation: loop only a mechanism that really cycles, never beside text, and give "
               "anything that moves on its own for more than 5 s a way to pause (design-craft.md §11.3).")


def endless(node):
    """An infinite CSS animation or an indefinitely repeating SMIL animation on the slide (C22)."""
    for n in node.iter(_is_notes):
        css = n.attrs.get("style") or (n.raw() if n.tag == "style" else "")
        if re.search(r"animation[^;{}]*\binfinite\b", css) or (n.attrs.get("repeatcount") or "") == "indefinite":
            return True
    return False


def check_slides_format(slides, meta, r, canvas_h):
    """Claude Slides limits (slides-artifact.md): slide files, notes, elements, embeds, SVG size, image sources,
    scripts, and text sizes set in deck.css or inline (the in-page check doesn't run on a Slides deck)."""
    scale = canvas_h / 1080
    for i in meta["missing"]:
        r.add(None, "A6", "warning", "slides-file", f"deck.json order names {i}, but project/slides/{i}.html has no "
              "<section>.")
    for i in meta["mismatch"]:
        r.add(None, "A6", "warning", "slides-file", f"project/slides/{i}.html: the <section> id must equal the file name.")
    if not meta["deck_css"]:
        r.add(None, "A6", "info" if meta["inline"] else "warning", "slides-file", "No project/deck.css: tokens, sizes "
              "and contrast weren't checked" + (" (this deck styles its slides inline)." if meta["inline"] else "."))

    def size(px, where, s=None):
        if px is not None and (px < 24 * scale or (px < ROOM_FLOOR_PX * scale and not SOURCE_LIKE.search(where))):
            r.add(s, "A1", "error", "small-text", f"{where} sets {px:g} px: below the 18 pt floor ({ROOM_FLOOR_PX * scale:g} px; "
                  f"sources may go to 24).", gate="G4", principle="P16")
    rules = [(" ".join(sel.split()), parse_style(body)) for c in meta["styles"]
             for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", c, flags=re.S))]
    for sel, d in rules:
        size(size_px(d.get("font-size"), canvas_h), f"deck.css {sel}")
    if meta["deck_css"] and not any("font-size" in d and {"body", "p"} & {x.strip() for x in sel.split(",")}
                                    for sel, d in rules):
        r.add(None, "A1", "warning", "text-size", "deck.css sets no font-size on body or p: Slides' default <p> is 32 px, "
              "under the 36 px floor.", principle="P16")
    public = False
    embed_rx = re.compile(r"<x-embed\b.*?</x-embed\s*>", re.S | re.I)
    for s in slides:
        raw = meta["raw"].get(s["id"], "")
        notes = " ".join(s["notes"])
        public = public or bool(notes)
        if len(notes) > SLIDES_NOTES_MAX:
            r.add(s, "D1", "warning", "notes-length", f"Notes are {len(notes)} characters; a Slides deck holds "
                  f"{SLIDES_NOTES_MAX}. Move the rest into the script.", principle="P19")
        inside = lambda n: _is_notes(n) or (n.parent is not None and n.parent.tag in ("svg", "x-embed"))
        count = sum(1 for _ in s["node"].iter(inside))
        if count > SLIDES_ELEMENTS_MAX:
            r.add(s, "A6", "warning", "slides-format", f"{count} elements: Slides holds a slide of more than "
                  f"{SLIDES_ELEMENTS_MAX} read-only. Split the slide or draw the parts as one <svg>.")
        embeds = embed_rx.findall(raw)
        big = [len(e.encode()) // 1000 for e in embeds if len(e.encode()) > SLIDES_EMBED_KB * 1000]
        if len(embeds) > SLIDES_EMBEDS_MAX or big:
            r.add(s, "A6", "warning", "slides-format", f"{len(embeds)} <x-embed> ({', '.join(f'{k} KB' for k in big) or 'sizes ok'}): "
                  f"at most {SLIDES_EMBEDS_MAX} a slide, {SLIDES_EMBED_KB} KB each.")
        for svg in re.findall(r"<svg\b.*?</svg\s*>", embed_rx.sub("", raw), re.S | re.I):
            if len(svg.encode()) > SLIDES_SVG_KB * 1000:
                r.add(s, "A6", "warning", "slides-format", f"An <svg> of {len(svg.encode()) // 1000} KB: Slides takes "
                      f"{SLIDES_SVG_KB} KB. Simplify the paths or split the drawing.")
        if re.search(r"<script\b", embed_rx.sub("", raw), re.I):
            r.add(s, "A6", "warning", "slides-format", "A <script> outside <x-embed>: Slides runs none; put live parts "
                  "in an embed.")
        for n in s["node"].iter(_hidden):
            if n.tag == "img" and n.attrs.get("src") and not SLIDES_IMG_SRC.match(n.attrs["src"]):
                r.add(s, "A6", "warning", "slides-format", f"Image {n.attrs['src'][:60]}: Slides shows only uploaded "
                      "images (/_blob/<id>) and a design system's files (project/ds/…). Upload it as an asset.")
            size(size_px(parse_style(n.attrs.get("style")).get("font-size"), canvas_h),
                 f"<{n.tag}{''.join('.' + c for c in n.cls())}> style", s)
    if public:
        r.add(None, "D1", "info", "notes-public", "Anyone who opens a Slides deck can read its notes: keep confidential "
              "cues out of them, or keep the deck unshared.", principle="P19")


def check_html(talk, slides, meta, r, min_de=CVD_MIN_DELTA_E):
    talk_type = talk.get("talk_type") or "conference"
    mode = talk.get("mode") or "present"
    lang = norm_lang(talk.get("lang") or meta["html_lang"])
    slot, qa = talk.get("slot_min"), talk.get("qa_min") or 0
    canvas_h = (talk.get("canvas") or [1920, 1080])[1]
    scale = canvas_h / 1080
    counted = [s for s in slides if s["kind"] not in UNPLANNED_KINDS]
    slides_fmt = meta.get("format") == "slides"
    if talk_type not in WORD_BANDS:
        r.add(None, "L2", "info", "talk-type", f"talk_type “{talk_type}” is unknown; using the conference band.")
    if not meta["talk_found"]:
        r.add(None, "S7", "info", "talk-json", "No talk.json beside project/ (or --talk): talk type, slot and language "
              "use defaults." if slides_fmt else "No talk.json next to the slides: talk type, slot and direction use defaults.")

    # L2 density
    band = READ_MODE_WARN_WORDS if mode == "read" else WORD_BANDS.get(talk_type, 20)
    counts = []
    for s in slides:
        if s["kind"] in NO_BAND_KINDS:
            continue
        body = PLACEHOLDER.sub("", s["body"])  # [DATA: …] says what is missing, not what the room reads
        n = len(words_of(body))
        counts.append(n)
        if n > band:
            chars = len(body.strip())
            note = (f" Word counts are approximate for '{lang}' (long words): judge by characters and ideas."
                    if lang in LONG_WORD_LANGS else "")
            r.add(s, "L2", "warning", "words-per-slide", f"{n} body words ({chars} characters), over the {talk_type} "
                  f"{mode}-mode band of {band}.{note}", principle="P12")
    if mode == "present" and counts and sum(counts) / len(counts) > SLIDEUMENT_AVG_WORDS:
        r.add(None, "L2", "info", "slideument", f"Average {sum(counts) / len(counts):.0f} body words a slide: "
              "offer a separate read-alone version.", principle="P12")
    if mode == "read" and talk_type in ("investor-pitch", "client-pitch"):
        minutes = sum(len(words_of(s["visible"])) for s in slides) / READ_WPM
        if minutes > READ_ALONE_MAX_MIN:
            r.add(None, "R4", "warning", "reading-time", f"About {minutes:.1f} min to read at {READ_WPM} wpm; "
                  f"sent pitch decks aim for {READ_ALONE_MAX_MIN} or less.")

    # L1 headlines, A4 titles
    seen, claims_checked = {}, False
    for s in slides:
        if not s["headline"] and s["kind"] != "poll":
            r.add(s, "A4", "warning", "title-missing", "No <h1>/<h2>: every slide needs a title (it may be hidden).",
                  principle="P18")
        if s["headline"] and s["kind"] != "qa":  # the qa slide may repeat the big idea (storyline.md §5)
            seen.setdefault(s["headline"].lower(), []).append(s)
        text = s["claim"] or s["headline"]
        if s["kind"] in NO_CLAIM_KINDS or not text:
            continue
        claims_checked = True
        issue = headline_issue(text, lang)
        if issue:
            hint = (" Keynote and lightning slides can keep a short phrase: put the full claim in data-claim."
                    if talk_type in ("keynote", "lightning") and not s["claim"] else "")
            r.add(s, "L1", "warning", "headline", f"Headline “{text}”: {issue}; state the claim as a sentence.{hint}",
                  principle="P10")
    for dupes in seen.values():
        for s in dupes[1:]:
            r.add(s, "A4", "warning", "title-duplicate", f"Same title as slide {dupes[0]['index'] + 1}: titles must be unique.",
                  principle="P18")
    if claims_checked and lang != "en":
        r.add(None, "L1", "info", "headline-claims", "Headlines were checked for length only (the verb check is English "
              "only): confirm that each one states a claim.", principle="P10")

    # Notes: missing, read aloud, time estimate
    wpm, syl = talk.get("speaker_wpm") or 150, talk.get("speaker_syl_per_s")
    est_total = 0.0
    for s in counted:
        notes = " ".join(s["notes"]).strip()
        if not notes:
            r.add(s, "D1", "warning", "notes-missing", "No speaker notes (fails gate G7 when notes were asked for).",
                  gate="G7", principle="P19")
            continue
        run = shared_run([w.lower() for w in words_of(s["body"])], [w.lower() for w in words_of(notes)])
        if run:
            r.add(s, "L2", "warning", "notes-repeat-slide", f"Notes repeat {NOTES_REPEAT_RUN}+ body words: “{run}…”. "
                  "Keep key terms on screen and the sentences in the notes.", principle="P11")
        est = count_syllables(notes, lang) / syl if syl else len(words_of(notes)) / wpm * 60
        est_total += est
        if s["timing"] and est > s["timing"] * NOTES_OVER_TIMING:
            rate = f"{syl} syl/s" if syl else f"{wpm} wpm"
            r.add(s, "D2", "warning", "notes-pace", f"Notes take about {est:.0f} s at {rate}; planned {s['timing']:.0f} s.",
                  principle="P9")
    if lang and lang != "en" and not syl:
        r.add(None, "D2", "info", "rate-language", f"Time estimates use {wpm} wpm in a '{lang}' deck: set "
              "speaker_syl_per_s after one timed run-through (pace.py measures it).", principle="P21")

    # S7 timing
    for s in counted:
        if s["timing"] is None:
            r.add(s, "S7", "warning", "timing-missing", "No data-timing: the slide isn't in the time plan.", principle="P9")
    planned = sum(s["timing"] or 0 for s in counted)
    if slot:
        budget = (slot - qa) * 60
        share = planned / budget if budget > 0 else float("inf")
        msg = f"Planned {planned / 60:.1f} min is {share:.0%} of the {budget / 60:.0f}-min speaking budget (slot {slot} − Q&A {qa})."
        if share > 1:
            r.add(None, "S7", "error", "timing-total", msg, gate="G6", principle="P9")
        elif share > TIMING_WARN_SHARE:
            r.add(None, "S7", "warning", "timing-total", msg + " Aim for 90% or less.", principle="P9")
        else:
            r.add(None, "S7", "info", "timing-total", msg, principle="P9")
        if budget > 0 and est_total > budget * TIMING_WARN_SHARE:
            r.add(None, "D2", "warning", "notes-total", f"The notes take about {est_total / 60:.1f} min to say, "
                  f"{est_total / budget:.0%} of the speaking budget.", principle="P9")
        needed = int(budget / 60 // SKIP_EVERY_MIN)
        if sum(s["skip"] for s in counted) < needed:
            r.add(None, "S7", "warning", "skip-markers", f"Mark at least {needed} slide(s) data-skip=\"true\" "
                  f"(one per {SKIP_EVERY_MIN} min) to recover when running late.", principle="P9")
    else:
        r.add(None, "S7", "info", "slot-missing", "slot_min isn't set: the time plan wasn't checked.")

    # S3-S5 structure
    if counted and only_closing(counted[-1]["visible"]):
        r.add(counted[-1], "S5", "warning", "last-slide", f"The last slide says only “{counted[-1]['visible'][:40]}”: "
              "end on the big idea or the ask; take Q&A before the close.", principle="P8")
    for s in slides[:2]:
        if s["kind"] == "bio" or ABOUT_ME.search(s["headline"]):
            r.add(s, "S4", "warning", "bio-first", "An “about me” slide at the start: open with the gap; credentials go "
                  "into one spoken line or the end.", principle="P3")
        if APOLOGY.search(" ".join(s["notes"])):
            r.add(s, "S4", "warning", "apology-first", "The opening notes apologise: open with the gap instead.",
                  principle="P3")
    short_persuasive = talk_type in PERSUASIVE and mode != "read" and slot and slot <= AGENDA_MAX_SLOT_MIN
    for s in slides:
        if not (s["kind"] == "agenda" or AGENDA_TITLE.fullmatch(s["headline"])):
            continue
        if talk_type == "investor-pitch":
            r.add(s, "R6", "warning", "agenda-investor", "Investor decks have no table of contents.", principle="P7")
        elif short_persuasive:
            r.add(s, "S3", "warning", "agenda-short-talk", f"An agenda in a {slot}-min {talk_type} talk: drop it and "
                  "signpost the seams instead.", principle="P7")
    if slot and slot > SIGNPOST_OVER_MIN and not any(s["kind"] == "section" for s in slides) \
            and len({s["section"] for s in counted if s["section"]}) < 2:
        r.add(None, "S3", "warning", "no-signposts", f"A {slot}-min talk with no section slides or data-section "
              "changes: mark every seam.", principle="P7")

    # S6 folklore, unsourced memory claims, placeholders
    for s in slides:
        hits = set()
        for where, text in (("slide", s["visible"]), ("notes", "\n".join(s["notes"]))):
            for label, rx in FOLKLORE:
                if label not in hits and rx.search(text):
                    hits.add(label)
                    r.add(s, "S6", "error", "folklore", f"Folklore in the {where}: {label}. Use the sourced replacement "
                          "in research.md §4.", gate="G1", principle="P25")
            for sent in SENTENCES.split(text):
                if NUM_CLAIM.search(sent) and MEMORY.search(sent) and not s["sources"] and not CITATION.search(sent) \
                        and not any(rx.search(sent) for _, rx in FOLKLORE):
                    r.add(s, "S6", "warning", "unsourced-claim", f"A number about memory or attention with no source "
                          f"nearby ({where}): “{sent[:90]}”.", gate="G1", principle="P25")
            for m in PLACEHOLDER.finditer(text):
                r.placeholders.append({"slide_id": s["id"], "index": s["index"], "where": where,
                                       "kind": m.group(1), "need": (m.group(2) or "").strip()})
        for f in s["node"].iter(_is_notes):
            if f.tag in ("figure", "div") and "placeholder" in f.cls():
                kind, colon, need = (f.attrs.get("data-need") or "").strip().partition(":")
                if not colon and kind not in PLACEHOLDER_KINDS:
                    kind, need = "FIGURE", kind
                r.placeholders.append({"slide_id": s["id"], "index": s["index"], "where": "slide",
                                       "kind": kind.strip(), "need": need.strip()})
        mine = [p for p in r.placeholders if p["slide_id"] == s["id"]]
        if mine:
            r.add(s, "S6", "info", "placeholders", f"{len(mine)} placeholder(s) only the speaker can fill.", principle="P4")
        # Bare [DATA] labels inside a chart are fine: the chart's own title and source say what is missing.
        svg_bare = sum(1 for n in s["node"].iter(_is_notes) if n.tag == "svg"
                       for m in PLACEHOLDER.finditer(n.text()) if not (m.group(2) or "").strip())
        for p in mine:
            if not p["need"] and p["where"] == "slide" and svg_bare:
                svg_bare -= 1
                continue
            if not p["need"]:
                r.add(s, "S6", "warning", "placeholder-undescribed", f"A {p['kind']} placeholder in the {p['where']} has "
                      f"no description: say what's needed ([{p['kind']}: …]).", principle="P4")

    # L3 / A4 images
    for s in slides:
        nodes = list(s["node"].iter(_is_notes))
        has_chart = any("data-chart" in n.attrs or (n.tag == "svg" and "chart" in n.cls()) for n in nodes)
        for im in (n for n in nodes if n.tag == "img"):
            src = im.attrs.get("src") or ""
            name = src.rsplit("/", 1)[-1][:60] or "(no src)"
            alt = im.attrs.get("alt")
            if alt is None or (not alt.strip() and "data-decorative" not in im.attrs):
                r.add(s, "A4", "error", "alt-missing", f"Image {name}: " + ("no alt text." if alt is None else
                      "alt=\"\" without data-decorative; describe it, or mark it decorative."), principle="P18")
            if "data-generated" in im.attrs:
                r.add(s, "L3", "info", "ai-image", f"Image {name} is AI-generated ({im.attrs['data-generated'] or 'tool?'}); "
                      "talk.js labels it.")
            stock = STOCK.search(src) or src.startswith(("http://", "https://"))
            if stock and "data-credit" not in im.attrs:
                r.add(s, "L3", "warning", "credit-missing", f"Image {name} looks downloaded but has no data-credit.")
            if has_chart and (stock or "data-credit" in im.attrs):
                r.add(s, "L3", "warning", "stock-beside-chart", f"Stock image {name} beside a chart: remove it or show "
                      "the content.", principle="P13")

    # L4 / A2 / A3 charts
    tokens, missing, sheets = load_tokens(talk, meta)
    bg = parse_color(tokens.get("--ground"), tokens)
    for m in missing:
        r.add(None, "A2", "info", "theme-missing", f"Can't find the {m}: its colours and sizes aren't checked.")
    for s in slides:
        charts = [n for n in s["node"].iter(_is_notes) if "data-chart" in n.attrs]
        pies = data_charts = 0
        for n in charts:
            try:
                c = json.loads(n.attrs["data-chart"] or "{}")
            except ValueError:
                r.add(s, "L4", "warning", "chart-spec", "data-chart isn't valid JSON.", principle="P15")
                continue
            kind, series = c.get("type"), c.get("series") or []
            labelled = bool(c.get("values_labelled"))
            # Charts drawn with the direction's .s1–.s6 classes leave "colors" out: series n uses --chart-n.
            declared = c.get("colors") or [f"var(--chart-{i + 1})" for i in range(min(len(series), 6))]
            colors = [(col, parse_color(col, tokens), series[i] if i < len(series) else None)
                      for i, col in enumerate(declared)]
            colors = [(col, rgb, name) for col, rgb, name in colors if rgb]
            outlined = c.get("outlined") or []  # series (or colours) drawn hollow, outlined or dashed: told apart by shape
            outlined = {outlined} if isinstance(outlined, str) else set(outlined)
            if kind not in NOT_DATA_CHARTS:
                data_charts += 1
            if kind in ("bar", "column", "area"):
                if c.get("y_min") is None:
                    r.add(s, "L4", "warning", "bar-baseline", f"A {kind} chart without y_min: declare it, and start at 0.",
                          principle="P15")
                elif float(c["y_min"]) != 0:
                    r.add(s, "L4", "error", "bar-baseline", f"A {kind} chart starts at {c['y_min']}: bars, columns and "
                          "areas start at zero.", principle="P15")
            if c.get("three_d"):
                r.add(s, "L4", "error", "chart-3d", "3D effects distort the values: use flat marks.", principle="P15")
            if c.get("dual_axis"):
                r.add(s, "L4", "warning", "dual-axis", "Two y-axes: use two aligned panels or index both series to 100.",
                      principle="P15")
            if kind == "pie":
                pies += 1
                if max(len(series), len(colors)) > PIE_MAX_SLICES:
                    r.add(s, "L4", "warning", "pie-slices", f"A pie with {max(len(series), len(colors))} slices: use bars "
                          f"above {PIE_MAX_SLICES}.", principle="P15")
            if len(series) > LABEL_SERIES_OVER and not labelled:
                r.add(s, "L4", "warning", "direct-labels", f"{len(series)} series and no value labels: label the series "
                      "directly or use small multiples.", principle="P15")
            hues = hue_count([rgb for _, rgb, _ in colors])
            if hues > MAX_HUES:
                r.add(s, "L4", "warning", "hues", f"{hues} non-grey hues: keep to {MAX_HUES} for one message, the rest grey.",
                      principle="P15")
            for i, (n1, c1, s1) in enumerate(colors):
                for n2, c2, s2 in colors[i + 1:]:
                    if {s1, s2, n1, n2} & outlined:
                        continue
                    worst = min(((k, ciede2000(to_lab(simulate(c1, k)), to_lab(simulate(c2, k)))) for k in CVD),
                                key=lambda x: x[1])
                    plain = ciede2000(to_lab(c1), to_lab(c2))
                    view, de = ("normal vision", plain) if plain < worst[1] else worst
                    if de < min_de:
                        r.add(s, "A3", "warning", "cvd", f"Series colours {n1} and {n2} differ by only ΔE00 {de:.1f} "
                              f"under {view} (Derived threshold {min_de:g}): change one, label directly, or draw one series "
                              "hollow and declare it (\"outlined\": [series]).", principle="P17")
            if bg:
                for col, rgb, _ in colors:
                    ratio = contrast(rgb, bg)
                    if ratio < MARK_CONTRAST and not labelled:
                        r.add(s, "A2", "error", "chart-contrast", f"Chart colour {col} has {ratio:.2f}:1 against the "
                              f"background: marks need 3:1, a border or value labels.", gate="G3", principle="P17")
        if pies > 1:
            r.add(s, "L4", "warning", "pies-compared", f"{pies} pies side by side: compare with bars instead.", principle="P15")
        if data_charts and s["kind"] != "diagram" and not s["sources"]:  # a story timeline or diagram needs none
            r.add(s, "L4", "warning", "chart-source", "No <p class=\"source\"> for the chart.", principle="P15")

    # A2 palette contrast, A1 type-scale sizes
    for fg, bgt in (("--ink", "--ground"), ("--ink", "--ground-2"), ("--ink-2", "--ground"), ("--ink-2", "--ground-2"),
                    ("--field-ink", "--field")):
        c1, c2 = parse_color(tokens.get(fg), tokens), parse_color(tokens.get(bgt), tokens)
        if not (c1 and c2):
            continue
        ratio = contrast(c1, c2)
        if ratio < TEXT_CONTRAST:
            r.add(None, "A2", "error", "theme-contrast", f"{fg} on {bgt}: {ratio:.2f}:1, below 4.5:1.", gate="G3",
                  principle="P17")
        elif fg == "--ink" and mode == "present" and ratio < PROJECTED_TEXT_TARGET:
            r.add(None, "A2", "warning", "projected-contrast", f"{fg} on {bgt}: {ratio:.2f}:1; projected body text aims "
                  f"for {PROJECTED_TEXT_TARGET:g}:1.", principle="P17")
    room_min = canvas_h * (talk.get("view_ratio") or 6) * 0.005
    for tok, floor in SIZE_FLOORS_PX.items():
        px = size_px(tokens.get(tok), canvas_h)
        if px is None:
            continue
        want = floor * scale if tok in SOURCE_TOKENS else max(floor * scale, room_min)
        if tok not in SOURCE_TOKENS and px < ROOM_FLOOR_PX * scale:
            r.add(None, "A1", "error", "text-size", f"{tok} is {px:g} px: below the 18 pt floor ({ROOM_FLOOR_PX * scale:g} px).",
                  gate="G4", principle="P16")
        elif px < want:
            r.add(None, "A1", "warning", "text-size", f"{tok} is {px:g} px, under the {want:g} px floor for this canvas "
                  "and room.", principle="P16")

    # A2 inline colours, A5 flashing and endless loops, L5 transitions, A6 lang
    allowed = SLIDES_TRANSITIONS if slides_fmt else ALLOWED_TRANSITIONS
    use = "fade, or magic for the same thing changed" if slides_fmt else "fade or none"
    for s in slides:
        flash = False
        for n in s["node"].iter(_is_notes):
            d = parse_style(n.attrs.get("style"))
            fg, back = d.get("color"), d.get("background-color") or d.get("background")
            c1, c2 = parse_color(fg, tokens), parse_color(back, tokens)
            if c1 and c2:
                px = size_px(d.get("font-size"), canvas_h) or 0
                bold = d.get("font-weight") in ("bold", "700", "800", "900")
                large = px >= ROOM_FLOOR_PX * scale or (bold and px >= 28 * scale)
                ratio = contrast(c1, c2)
                if ratio < (LARGE_TEXT_CONTRAST if large else TEXT_CONTRAST):
                    r.add(s, "A2", "error", "inline-contrast", f"<{n.tag}> {fg} on {back}: {ratio:.2f}:1.", gate="G3",
                          principle="P17")
            css = n.attrs.get("style") or (n.raw() if n.tag == "style" else "")
            flash = flash or flashing(css)
        if flash:
            r.add(s, "A5", "warning", "flashing", f"An infinite animation of {FLASH_SUSPECT_MAX_S:g} s or less: check that "
                  "nothing flashes more than 3 times a second.", gate="G5", principle="P18")
        if endless(s["node"]):
            r.add(s, "A5", "warning", "endless-loop", ENDLESS_MSG, principle="P14")
        bad = [t for t in (s["transition"] or "").split() if re.sub(r"-(in|out)$", "", t) not in allowed]
        if bad:
            r.add(s, "L5", "warning", "transition", f"Decorative transition “{' '.join(bad)}”: use {use}.",
                  principle="P14")
    if talk.get("transition") and talk["transition"] not in allowed:
        r.add(None, "L5", "warning", "transition", f"talk.json transition “{talk['transition']}”: use {use}.",
              principle="P14")
    if slides_fmt:
        check_slides_format(slides, meta, r, canvas_h)
        if any(flashing(c) for c in meta["styles"]):
            r.add(None, "A5", "warning", "flashing", f"deck.css has an infinite animation of {FLASH_SUSPECT_MAX_S:g} s or "
                  "less: check that nothing flashes more than 3 times a second.", gate="G5", principle="P18")
        if any(re.search(r"animation[^;{}]*\binfinite\b", c) for c in meta["styles"]):
            r.add(None, "A5", "warning", "endless-loop", "deck.css: " + ENDLESS_MSG, principle="P14")
        level = talk.get("motion")
        moving = any(re.search(r"(?:^|[;{\s])animation(?:-name)?\s*:", c) for c in meta["styles"]) \
            or any(re.search(r"<animate", t, re.I) for t in meta["raw"].values())
        if level == "calm" and moving:
            r.add(None, "L7", "warning", "motion-level", "Arrival motion in a calm deck: keep fades between slides and "
                  "click steps that appear (design-craft.md §11.6).")
        elif level in ("visual", "lively") and not moving:
            r.add(None, "L7", "info", "motion-level", f"No arrival motion found at the {level} level: stage arrivals, "
                  "grow the charts, count up (slides-artifact.md §6).")
        if not talk.get("lang"):
            r.add(None, "A6", "info", "lang-missing", "No lang in talk.json: the language checks assume English (a Slides "
                  "deck carries no lang of its own).", principle="P18")
    elif meta["html_node"] and not meta["html_lang"]:
        r.add(None, "A6", "error", "lang-missing", "<html> has no lang attribute.", principle="P18")
    elif not meta["html_node"] and not talk.get("lang"):
        r.add(None, "A6", "error", "lang-missing", "talk.json has no lang, so the built deck won't either.", principle="P18")
    check_design(talk, slides, meta, r, tokens, sheets)


# ---- Design detectors (D1-D24) ----

STRIPE_TARGET = re.compile(r"section|h[1-6]|blockquote|\bpre\b|\.quote|\.scrim|\.grid|\.card|\.exhibit|\.evidence|\.pair", _I)


def _px(value):
    m = re.search(r"(\d*\.?\d+)px", value or "")
    return float(m.group(1)) if m else None


def _pct(value):
    m = re.fullmatch(r"\s*(\d*\.?\d+)%\s*", value or "")
    return float(m.group(1)) if m else None


def _visual(s):
    """The slide shows something besides text (D10), as talk.js VISUAL: an SVG, image (not the logo), video, canvas,
    table, number, unit grid, timer, exhibit (the document itself), placeholder or QR."""
    return s["kind"] == "number" or any(
        n.tag in ("svg", "video", "canvas", "table", "x-embed") or (n.tag == "img" and "logo" not in n.cls())
        or VISUAL_CLASSES & set(n.cls()) for n in s["node"].iter(_is_notes))


def _blocks(s):
    """(is a list, item count) for each list and grid on a slide, outside notes and SVG (D11, D24)."""
    return [(n.tag in ("ul", "ol") or "steps" in n.cls(), sum(isinstance(c, Node) for c in n.children))
            for n in s["node"].iter(lambda n: _hidden(n) or n.tag == "svg")
            if n.tag in ("ul", "ol") or any(c.startswith("grid") or c == "steps" for c in n.cls())]


def _signature(s):
    """Layout signature: archetype, section classes and the kinds of the top-level blocks (D12)."""
    blocks = {c.tag + "".join(f".{k}" for k in sorted(c.cls()) if k not in TEXT_ROLES) for c in s["node"].children
              if isinstance(c, Node) and not _hidden(c) and not {"source", "caption"} & set(c.cls())}
    return " ".join([s["kind"], *sorted(set(s["node"].cls()) - TEXT_ROLES), "|", *sorted(blocks)])


def _runs(keys):
    """(start, length) of each run of equal neighbouring keys."""
    out, i = [], 0
    while i < len(keys):
        j = i
        while j + 1 < len(keys) and keys[j + 1] == keys[i]:
            j += 1
        out.append((i, j - i + 1))
        i = j + 1
    return out


def _stripes(css):
    """CSS rules that draw edge stripes, rules under headlines, or thin bars and short rules (D4)."""
    found = []
    for block in css:
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", block, flags=re.S)):
            sel, d = " ".join(sel.split()), parse_style(body)
            if re.search(r"::?(?:before|after)\b", sel):
                w, h = d.get("width"), d.get("height")
                thin = [(_px(v) is not None and _px(v) <= BAR_THIN_PX) for v in (w, h)]
                long_ = [(_px(v) or 0) >= BAR_LONG_PX or (_pct(v) or 0) > 50 for v in (w, h)]
                if re.fullmatch(r"""\s*(?:""|'')\s*""", d.get("content", "x")) and (thin[0] and long_[1] or thin[1] and long_[0]):
                    found.append(f"{sel} draws a {w} × {h} bar")
                continue
            if not STRIPE_TARGET.search(sel):
                continue
            for side in ("left", "right", "top", "bottom"):
                v = d.get(f"border-{side}") or d.get(f"border-{side}-width")
                head_rule = side == "bottom" and re.search(r"h[1-6]", sel) and v and not re.match(r"\s*(?:none|0)\b", v)
                if (_px(v) or 0) >= STRIPE_MIN_PX or head_rule:
                    found.append(f"{sel} has border-{side}: {v}")
    return found


def _embedded(family, talk, css, bundled_ok=True):
    """Declared by @font-face, talk.json fonts (a Slides deck's deck.json faces land there), or a bundled face."""
    faces = {f.strip().strip("'\"").lower() for block in css
             for f in re.findall(r"@font-face\s*\{[^}]*?font-family\s*:\s*([^;}]+)", block)}
    faces |= {(f.get("family") or Path(f.get("path") or "").stem if isinstance(f, dict) else Path(f).stem).lower()
              for f in talk.get("fonts") or []}
    bundled = Path(__file__).resolve().parent.parent / "assets/deck/fonts" / family.replace(" ", "-")
    return family in faces or (bundled_ok and bundled.is_dir())


def check_design(talk, slides, meta, r, tokens, css):
    """Static detectors D1-D4, D10-D14, D16-D18, D20-D24 (design-craft.md)."""
    mode, slot = talk.get("mode") or "present", talk.get("slot_min")
    lang = norm_lang(talk.get("lang") or meta["html_lang"]) or "en"
    brand = bool(talk.get("brand_css"))
    system = talk.get("design_system")  # its fonts and palette rank above the craft defaults: D18, D20 info only
    slides_fmt = meta.get("format") == "slides"
    plan = [s for s in slides if s["kind"] not in UNPLANNED_KINDS]
    for s in slides:
        text_only = not _visual(s)
        r.design[s["id"]] = {"id": s["id"], "signature": _signature(s), "text_only": text_only,
                             "list": s["kind"] == "list" or (text_only and any(is_list for is_list, _ in _blocks(s)))}

    # D1 kicker: a label class, or a short <p>, before the headline
    for s in slides:
        if not s["head"]:
            continue
        for n in s["node"].iter(lambda n: _hidden(n) or n.tag == "svg"):
            if n is s["head"]:
                break
            short_p = (n.tag == "p" and len(WORD.findall(n.text())) <= KICKER_MAX_WORDS
                       and not (NUMBER_CLASSES | {"caption", "source"}) & set(n.cls()) and not SEQUENCE_MARKER.fullmatch(n.text()))
            if KICKER_CLASSES & set(n.cls()) or short_p:
                r.flag(s, "D1", "warning", f"“{n.text()[:50]}” is a label above the headline: delete it; the headline "
                       "carries the slide.")
                break

    # D2 furniture: footer in present mode; progress bar or audience slide numbers in a built deck
    if talk.get("footer") and mode == "present" and not slides_fmt:
        r.flag(None, "D2", "info", "talk.json sets a footer in present mode, where the deck never shows it: keep it for "
               "the read-alone copy (\"mode\": \"read\") and drop it here.")
    cfg = next((m.group(1) for js in meta["scripts"] for m in [re.search(r"window\.TALK\s*=\s*(\{.*\})\s*;", js, re.S)] if m), None)
    try:
        rev = (json.loads(cfg) if cfg else {}).get("reveal") or {}
    except ValueError:
        rev = {}
    if cfg and rev.get("progress", True) is not False:
        r.flag(None, "D2", "warning", "The built deck shows reveal's progress bar: set progress to false.")
    if cfg and rev.get("slideNumber") and rev.get("showSlideNumber", "all") not in ("speaker", "print") \
            and not talk.get("slide_numbers"):
        r.flag(None, "D2", "warning", "Slide numbers show to the audience: keep them in the speaker view, or set "
               "slide_numbers: true for a lecture or workshop.")

    # D3 logo on many slides
    logos = [s["id"] for s in slides if any(n.tag == "img" and "logo" in n.cls() for n in s["node"].iter(_is_notes))]
    if len(logos) > LOGO_MAX_SLIDES:
        r.flag(None, "D3", "warning", f"Logo on {len(logos)} slides ({', '.join(logos[:6])}): keep it on the title and "
               "the close, unless the brand kit records a rule that needs it on every slide.")

    # D4 stripes and rules in the direction, brand or inline CSS
    for what in _stripes(css):
        r.flag(None, "D4", "warning", f"{what}: remove edge bands, side bars and rules under headlines.")

    # D10 text-only share, D11 list share and long lists
    content = [s for s in plan if s["kind"] not in STRUCTURAL_KINDS]
    if len(content) >= SHARE_MIN_SLIDES:
        text_only = [s for s in content if r.design[s["id"]]["text_only"]]
        lists = [s for s in content if r.design[s["id"]]["list"]]
        r.ratios.update(text_only=round(len(text_only) / len(content), 2), list=round(len(lists) / len(content), 2))
        if len(text_only) / len(content) > TEXT_ONLY_MAX_SHARE:
            r.flag(None, "D10", "warning", f"{len(text_only)} of {len(content)} content slides are text only (over "
                   f"{TEXT_ONLY_MAX_SHARE:.0%}): show the thing itself, the data, the mechanism or the scale.")
        if len(lists) / len(content) > LIST_MAX_SHARE:
            r.flag(None, "D11", "warning", f"{len(lists)} of {len(content)} content slides are lists (over "
                   f"{LIST_MAX_SHARE:.0%}): turn lists into a diagram, a table or one statement each.")
    if mode == "present":
        for s in slides:
            longest = max([n for is_list, n in _blocks(s) if is_list] or [0])
            if longest > LIST_MAX_ITEMS:
                r.flag(s, "D11", "warning", f"A list of {longest} items: at most {LIST_MAX_ITEMS} on a projected slide.")

    # D12 layout runs and variety; a declared data-series is exempt
    keys = [("series", s["node"].attrs["data-series"], i) if s["node"].attrs.get("data-series")
            else r.design[s["id"]]["signature"] for i, s in enumerate(plan)]
    for start, n in _runs(keys):
        if n > LAYOUT_RUN_MAX:
            r.flag(plan[start], "D12", "warning", f"{n} slides in a row share one layout ({plan[start]['id']}–"
                   f"{plan[start + n - 1]['id']}): change the archetype at least every {LAYOUT_RUN_MAX}.")
    plain = [k for k in keys if not isinstance(k, tuple)]
    if len(plain) >= SHARE_MIN_SLIDES:
        r.ratios["variety"] = round(len(set(plain)) / len(plain), 2)
        if r.ratios["variety"] < LAYOUT_VARIETY_MIN:
            r.flag(None, "D12", "warning", f"{len(set(plain))} layouts across {len(plain)} slides: the deck reads as "
                   "one template. Use the archetype that fits each slide.")

    # D13 a loud slide at least every LOUD_EVERY
    for start, n in _runs([s["kind"] in LOUD_KINDS for s in plan]):
        if n >= LOUD_EVERY and plan[start]["kind"] not in LOUD_KINDS:
            r.flag(plan[start], "D13", "warning", f"{n} slides without a loud one ({plan[start]['id']}–"
                   f"{plan[start + n - 1]['id']}): put a statement, number, photo or seam in the run.")

    # D14 seams on the field colour in talks whose slot is over SIGNPOST_OVER_MIN minutes
    if slot and slot > SIGNPOST_OVER_MIN:
        for s in slides:  # seams take the field ground unless the CSS has no field colour or the slide opts out
            cls = s["node"].cls()
            if s["kind"] == "section" and "field" not in cls and ("ground" in cls or "--field" not in tokens):
                r.flag(s, "D14", "warning", "This section opener shares the content slides' ground: give it the field "
                       "colour (class=\"field\") so the change shows from the back, or, if field slides would pass a "
                       "quarter of the deck, drop the slide and signpost the section in words.")

    # D16 coloured last words
    tails = []
    for s in slides:
        for h in (n for n in s["node"].iter(_is_notes) if n.tag in ("h1", "h2")):
            kids = [c for c in h.children if isinstance(c, Node) or re.search(r"\w", c)]  # trailing punctuation ignored
            last = kids[-1] if kids else None
            if isinstance(last, Node) and ("accent" in last.cls() or "color" in parse_style(last.attrs.get("style"))):
                tails.append(s)
                break
    if len(tails) > COLOURED_TAILS_MAX:
        for s in tails:
            r.flag(s, "D16", "warning", "The headline ends in coloured words: set it in one colour; emphasis comes "
                   "from weight, and colour belongs to whole slides or the one chart highlight.")

    # D17 numbers without context
    for s in slides:
        nums = [n for n in s["node"].iter(_is_notes) if NUMBER_CLASSES & set(n.cls())]
        if s["kind"] != "number" and not nums:
            continue
        compare = len(nums) > 1 or any(n.tag in ("svg", "img", "table") or "compare" in n.cls()
                                       for n in s["node"].iter(_is_notes))
        if not compare:
            r.flag(s, "D17", "warning", "A big number with nothing to compare it with: add the denominator, a "
                   "before-and-after or a reference value.")
        for n in nums:
            if "accent" in n.cls() or "color" in parse_style(n.attrs.get("style")):
                r.flag(s, "D17", "info", "The number is coloured: set it in ink and put the highlight on the comparison.")
            digits = re.findall(r"\d+(?:[.,]\d+)?", n.text())
            if digits and any(re.search(rf"(?<![\d.,]){re.escape(d)}(?!\d)", s["headline"]) for d in digits):
                r.flag(s, "D17", "info", f"The headline repeats {digits[0]}: say the number once on screen.")

    # D18 the deck's voice: embedded, and not on the overused list
    for tok in ("--font-head", "--font-body"):
        fam = (tokens.get(tok) or "").split(",")[0].strip().strip("'\"").lower()
        if not fam or fam.startswith("var("):
            continue
        embedded = _embedded(fam, talk, css, bundled_ok=not slides_fmt)
        if system and (not embedded or fam in OVERUSED_FONTS):
            r.flag(None, "D18", "info", f"{tok} is “{fam}”, set by the design system “{system}”: kept." + (
                "" if embedded else " It isn't embedded: install the system's font files with the deck."))
        elif not embedded:
            r.flag(None, "D18", "warning", f"{tok} starts with “{fam}”, which isn't embedded: the venue PC shows its "
                   "own font. Use the direction's embedded face or embed the brand font.")
        elif fam in OVERUSED_FONTS and not brand:
            r.flag(None, "D18", "warning", f"{tok} is “{fam}”, one of the faces every generated page uses: take the "
                   "direction's face.")

    # D20 default palette without a brand reason
    ground = parse_color(tokens.get("--ground"), tokens)  # tokens already carry the talk's field, ink and room
    field = parse_color(tokens.get("--field"), tokens)
    kept = f" The design system “{system}” sets it: kept." if system else ""
    if ground:
        L, C, H = oklch(ground)
        if L > CREAM_MIN_L and CREAM_HUE[0] <= H <= CREAM_HUE[1] and CREAM_CHROMA[0] <= C <= CREAM_CHROMA[1] \
                and (system or not brand):
            r.flag(None, "D20", "info" if system else "warning", f"Cream ground {hex_of(ground)}" + (
                kept if system else " without a brand reason: use white, and take the field colour from the subject."))
        if L < DARK_GROUND_MAX_L and talk.get("room") != "dark":
            r.flag(None, "D20", "info" if system else "warning", f"Dark ground {hex_of(ground)} without \"room\": "
                   "\"dark\": keep the ground light in a lit room (P17)." + kept)
    if field and (system or not brand):
        L, C, H = oklch(field)
        if RED_HUE[0] <= H <= RED_HUE[1] and C > RED_MIN_CHROMA:
            r.flag(None, "D20", "info", f"Field or accent {hex_of(field)} is signal red or terracotta, the default "
                   "generated accent" + (f".{kept}" if system else ": take a colour from the subject's world unless "
                                         "the brand uses it."))

    # D21 no real evidence in a longer deck
    if len(slides) >= REAL_EVIDENCE_MIN_SLIDES and not any(n.tag == "img" for s in slides for n in s["node"].iter(_is_notes)) \
            and not any(p["kind"] in ("PHOTO", "SCREENSHOT") for p in r.placeholders):
        r.flag(None, "D21", "info", f"{len(slides)} slides and no photo or screenshot, not even a placeholder: ask the "
               "speaker for the real place, object, document or product.")

    # D22-D24 copy tells in headlines, data-claim and notes
    heads = [(s, t.replace("’", "'")) for s in slides for t in {s["headline"], s["claim"] or ""} if t]
    notes = [(s, " ".join(s["notes"]).replace("’", "'")) for s in slides if s["notes"]]
    note_words = sum(len(words_of(t)) for _, t in notes)
    frames = CONTRAST_FRAMES.get(lang, [])
    hits = [s for s, t in heads if any(rx.search(t) for rx in frames)]
    if len(hits) > CONTRAST_HEADLINES_MAX:
        for s in hits:
            r.flag(s, "D22", "warning", "A contrast frame (“X, not Y”) in the headline: state the claim directly.")
    nh = [(s, sum(len(rx.findall(t)) for rx in frames)) for s, t in notes]
    total = sum(n for _, n in nh)
    if total >= RATE_MIN_HITS and total > CONTRAST_NOTES_PER_1000 * note_words / 1000:
        for s, n in nh:
            if n:
                r.flag(s, "D22", "warning", f"{n} contrast frame(s) in the notes ({total} in "
                       f"{note_words} words): say what is true, once.")
    if lang == "en":
        for s, t in heads:
            if DASHES.search(t):
                r.flag(s, "D23", "warning", "A dash in an English headline: make it one sentence, or two.")
        dn = [(s, len(DASHES.findall(t))) for s, t in notes]
        total = sum(n for _, n in dn)
        if total >= RATE_MIN_HITS and total > DASH_NOTES_PER_200 * note_words / 200:
            for s, n in dn:
                if n:
                    r.flag(s, "D23", "warning", f"Dashes in the notes ({total} in {note_words} words): end the "
                           "sentence instead of adding a tail.")
    else:
        tail = [s for s, t in heads if any(m.start() >= len(t) * DASH_TAIL_FROM for m in DASHES.finditer(t))]
        if len(tail) > DASH_HEADLINES_MAX:
            for s in tail:
                r.flag(s, "D23", "info", "A dash tail late in the headline: state the claim without the afterthought.")
    counted_heads = [(s, t) for s, t in heads if "data-summary" not in s["node"].attrs]
    for s, t in heads:
        parts = [p for p in re.split(r"[.!?]+", t) if p.strip()]
        if len(parts) >= STACCATO_SENTENCES and all(len(WORD.findall(p)) <= STACCATO_WORDS for p in parts):
            r.flag(s, "D24", "warning", f"Staccato fragments (“{t[:40]}”): write one sentence with a verb.")
        if QA_TELL.search(t):
            r.flag(s, "D24", "warning", f"Question and instant answer (“{t[:40]}”): ask the room on a poll, or state it.")
    for label, rx, share, fix in (
            ("“A, B and C” triads", TRIAD.get(lang), TRIAD_MAX_SHARE, "list three only when there are exactly three"),
            ("“Label: claim” colon formulas", COLON_FORMULA, COLON_MAX_SHARE, "state the claim without the label")):
        found = [s for s, t in counted_heads if rx and rx.search(t)]
        if counted_heads and len(found) >= RATE_MIN_HITS and len(found) / len(counted_heads) > share:
            for s in found:
                r.flag(s, "D24", "warning", f"{label} in {len(found)} of {len(counted_heads)} headlines: {fix}.")
    grids = [(s, _blocks(s)) for s in slides if _blocks(s) and "data-summary" not in s["node"].attrs]
    threes = [s for s, blocks in grids if any(n == 3 for _, n in blocks)]
    if len(grids) >= 3 and len(threes) / len(grids) > THREE_ITEM_MAX_SHARE:
        for s in threes:
            r.flag(s, "D24", "warning", f"Three items on {len(threes)} of {len(grids)} list and grid slides: reflex "
                   "threes. Use the real number of items.")
    if talk.get("talk_type") in PERSUASIVE and mode != "read" and slot and slot <= AGENDA_MAX_SLOT_MIN:
        for s in slides[:4]:
            if AGENDA_OPENER.search(" ".join([s["visible"], *s["notes"]]).replace("’", "'")):
                r.flag(s, "D24", "warning", "An agenda line (“we'll cover…”) at the start of a short persuasive talk: "
                       "promise what they'll be able to do, or open with the gap (P7).")
    if lang == "en":
        for s, t in heads + notes:
            m = STOCK_PHRASES.search(t)
            if m:
                r.flag(s, "D24", "warning", f"Stock phrase “{m.group(0)}”: say the specific thing.")


def _slide_id(e):
    """A slide's id as load_deck names it: its id, else "#n" (talk.js uses the same form)."""
    return e.get("id") or (f"#{e['index'] + 1}" if isinstance(e.get("index"), int) else None)


def merge_design(data, slides, r):
    """The design block of talk.js ?check: design.slides[] rows (INPAGE_DESIGN_KEYS) and design.deck {ratios, hues,
    glyph_fallback, furniture, findings[{id, level, slide, message}]}. The engine computes the in-page detectors; this
    keeps its rows and findings under their own names. A finding the static pass already made for the same detector
    and slide isn't repeated; unknown detector ids are ignored."""
    design = data.get("design") or {}
    by_id = {s["id"]: s for s in slides}
    for row in design.get("slides") or []:
        sid = _slide_id(row)
        r.design.setdefault(sid, {}).update({k: row[k] for k in INPAGE_DESIGN_KEYS if k in row}, id=sid)
    deck = design.get("deck") or {}
    r.ratios.update(deck.get("ratios") or {})  # measured on the rendered slides, so they replace the static estimates
    r.deck.update({k: deck[k] for k in INPAGE_DECK_KEYS if k in deck})
    static = {(f["detector"], f["slide_id"]) for f in r.findings if f["detector"]}
    for f in deck.get("findings") or []:
        det, sid = f.get("id"), f.get("slide")
        if det not in DETECTORS or (det, sid) in static:
            continue
        s = by_id.get(sid) or ({"id": sid, "index": None} if sid else None)
        r.flag(s, det, "info" if f.get("level") == "info" else "warning", f.get("message") or f"{DETECTORS[det][0]} (in-page).")


def merge_inpage(data, slides, r, canvas_h=1080):
    """Fold the in-page results (#talk-check-results) into the report."""
    scale = (data.get("canvas") or [1920, canvas_h])[1] / 1080
    by_id = {s["id"]: s for s in slides}
    for e in data.get("slides", []):
        s = by_id.get(_slide_id(e)) or {"id": _slide_id(e), "index": e.get("index")}
        for o in e.get("overflow", []):
            r.add(s, "L2", "error", "overflow", f"{o.get('selector')} overflows the slide by {o.get('by_px')} px.",
                  principle="P12")
        for t in e.get("small_text", []):
            sel, px = t.get("selector") or "", t.get("px") or 0
            if not SOURCE_LIKE.search(sel) and px < ROOM_FLOOR_PX * scale:
                r.add(s, "A1", "error", "small-text", f"{sel} is {px} px: below the 18 pt floor the room must read.",
                      gate="G4", principle="P16")
            else:
                r.add(s, "A1", "warning", "small-text", f"{sel} is {px} px, under its {t.get('floor_px')} px floor.",
                      principle="P16")
        for c in e.get("low_contrast", []):
            need = LARGE_TEXT_CONTRAST if c.get("large") else TEXT_CONTRAST
            desc = f"{c.get('selector')} {c.get('fg')} on {c.get('bg')}: {c.get('ratio')}:1"
            if (c.get("ratio") or 0) < need:
                r.add(s, "A2", "error", "low-contrast", f"{desc}, below {need:g}:1.", gate="G3", principle="P17")
            else:
                r.add(s, "A2", "warning", "low-contrast", f"{desc}; projected text aims for {PROJECTED_TEXT_TARGET:g}:1.",
                      principle="P17")
        if e.get("missing_alt"):
            r.add(s, "A4", "error", "alt-missing", f"{e['missing_alt']} image(s) without alt text (in-page check).",
                  principle="P18")
        for note in e.get("notes", []):  # e.g. "SVG text not contrast-checked": chart colours are checked above
            r.add(s, "A2", "info", "inpage-note", f"In-page check: {note}. Look at text drawn on shapes in the render.",
                  principle="P17")
    merge_design(data, slides, r)


FILE_NAME_ALT = re.compile(r"^\S+\.(png|jpe?g|gif|svg|bmp|tiff?|webp|emf|wmf|heic)$", re.I)


def check_pptx(path, talk, r):
    """Titles, alt text, notes, words, explicit sizes and colours. Returns slide stubs, or None without python-pptx."""
    try:
        from pptx import Presentation
        from pptx.enum.dml import MSO_COLOR_TYPE, MSO_FILL
        from pptx.enum.shapes import MSO_SHAPE_TYPE
    except ImportError:
        print("check_deck: python-pptx isn't installed (pip install python-pptx), so the .pptx check was skipped.")
        return None
    talk_type, mode = talk.get("talk_type") or "conference", talk.get("mode") or "present"
    band = READ_MODE_WARN_WORDS if mode == "read" else WORD_BANDS.get(talk_type, 20)

    def stype(sh):
        try:
            return sh.shape_type
        except NotImplementedError:  # python-pptx raises for some graphic frames
            return None

    def walk(shapes):
        for sh in shapes:
            yield sh
            if stype(sh) == MSO_SHAPE_TYPE.GROUP:
                yield from walk(sh.shapes)

    def rgb(color):
        try:
            return parse_color("#" + str(color.rgb)) if color.type == MSO_COLOR_TYPE.RGB else None
        except (AttributeError, TypeError):
            return None

    try:
        prs = Presentation(path)
    except Exception as e:  # noqa: BLE001 - python-pptx raises zip, XML and package errors of many types
        raise ValueError(f"not a readable .pptx: {e}") from e
    stubs, titles = [], {}
    for i, slide in enumerate(prs.slides):
        title_shape = slide.shapes.title
        title = title_shape.text_frame.text.strip() if title_shape is not None and title_shape.has_text_frame else ""
        s = {"id": f"slide{i + 1}", "index": i, "headline": title}
        stubs.append(s)
        if title:
            titles.setdefault(title.lower(), []).append(s)
        else:
            r.add(s, "A4", "warning", "title-missing", "No title placeholder text: every slide needs a unique title "
                  "(it may be hidden).", principle="P18")
        body_words = 0
        for sh in walk(slide.shapes):
            if stype(sh) == MSO_SHAPE_TYPE.PICTURE:
                cnv = sh._element.xpath(".//p:cNvPr")
                descr = (cnv[0].get("descr") or "").strip() if cnv else ""
                decorative = cnv and any("decorative" in str(e.tag) and e.get("val") in ("1", "true") for e in cnv[0].iter())
                # python-pptx and some tools fill alt text with the image's file name
                if FILE_NAME_ALT.match(descr) and not decorative:
                    r.add(s, "A4", "error", "alt-missing", f"Picture “{sh.name}” has a file name for alt text "
                          f"(“{descr}”).", principle="P18")
                elif not descr and not decorative:
                    r.add(s, "A4", "error", "alt-missing", f"Picture “{sh.name}” has no alt text and isn't marked "
                          "decorative.", principle="P18")
            if not sh.has_text_frame:
                continue
            if title_shape is None or sh.shape_id != title_shape.shape_id:  # proxies are new objects: compare ids
                body_words += len(words_of(sh.text_frame.text))
            try:
                fill = rgb(sh.fill.fore_color) if sh.fill.type == MSO_FILL.SOLID else None
            except (AttributeError, TypeError, NotImplementedError):
                fill = None
            for p in sh.text_frame.paragraphs:
                for run in p.runs:
                    if not run.text.strip():
                        continue
                    pt = run.font.size.pt if run.font.size is not None else None
                    if pt is not None and pt < 18:
                        r.add(s, "A1", "error", "text-size", f"“{run.text[:30]}” is {pt:g} pt: below the 18 pt floor.",
                              gate="G4", principle="P16")
                    fg = rgb(run.font.color)
                    if fg and fill:
                        large = (pt or 0) >= 18 or (bool(run.font.bold) and (pt or 0) >= 14)
                        ratio = contrast(fg, fill)
                        if ratio < (LARGE_TEXT_CONTRAST if large else TEXT_CONTRAST):
                            r.add(s, "A2", "error", "inline-contrast", f"“{run.text[:30]}” {hex_of(fg)} on {hex_of(fill)}: "
                                  f"{ratio:.2f}:1.", gate="G3", principle="P17")
        if body_words > band:
            r.add(s, "L2", "warning", "words-per-slide", f"{body_words} body words, over the {talk_type} {mode}-mode "
                  f"band of {band}.", principle="P12")
        notes = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        if notes is None or not notes.text.strip():
            r.add(s, "D1", "warning", "notes-missing", "No speaker notes (fails gate G7 when notes were asked for).",
                  gate="G7", principle="P19")
    for dupes in titles.values():
        for s in dupes[1:]:
            r.add(s, "A4", "warning", "title-duplicate", f"Same title as slide {dupes[0]['index'] + 1}.", principle="P18")
    return stubs


# ---- Output ----

CRITERIA = ("S1 S2 S3 S4 S5 S6 S7 L1 L2 L3 L4 L5 L6 L7 D1 D2 D3 D4 D5 D6 R1 R2 R3 R4 R5 R6 "
            "C1 C2 C3 C4 C5 C6 A1 A2 A3 A4 A5 A6").split()


def gates(findings):
    failed = sorted({f["gate"] for f in findings if f["gate"] and f["severity"] == "error"})
    confirm = sorted({f["gate"] for f in findings if f["gate"] and f["severity"] != "error"} - set(failed))
    return failed, confirm


def to_md(r, slides, info):
    failed, confirm = gates(r.findings)
    sev = {k: sum(f["severity"] == k for f in r.findings) for k in ("error", "warning", "info")}
    L = [f"# Deck check: {info.get('title') or Path(info['source']).name}", "",
         f"{info['source']} · {info['talk_type']} · {info['mode']} mode · lang {info['lang'] or '—'}", "",
         f"**Gates failed:** {', '.join(failed) or 'none'} · **to confirm:** {', '.join(confirm) or 'none'}  ",
         f"{sev['error']} errors · {sev['warning']} warnings · {sev['info']} info"]
    if info.get("format") == "slides":
        L += ["", "Claude Slides project: the static checks and the Slides format limits ran. Skipped as not applying: "
              + "; ".join(info["skipped"]) + "."]
    if info.get("design_system"):
        L += ["", f"Design system: {info['design_system']}. Its fonts and palette rank above the craft defaults, so D18 "
              "and D20 are info only; the accessibility gates still apply."]
    groups = {}
    for f in r.findings:
        if not f["detector"]:
            groups.setdefault(f["index"], []).append(f)
    heads = {s["index"]: s for s in slides}
    for idx in sorted(groups, key=lambda k: -1 if k is None else k):
        s = heads.get(idx)
        L += ["", "## Deck" if idx is None else f"## Slide {idx + 1} · {groups[idx][0]['slide_id']}" +
              (f" · {s['headline'][:70]}" if s and s.get("headline") else "")]
        for f in sorted(groups[idx], key=lambda f: ("error", "warning", "info").index(f["severity"])):
            L.append(f"- **{f['severity']}** {f['criterion']} `{f['rule']}`" + (f" ({f['gate']})" if f["gate"] else "") +
                     f": {f['message']}")
    design = sorted((f for f in r.findings if f["detector"]), key=lambda f: (-1 if f["index"] is None else f["index"],
                                                                         int(f["detector"][1:])))
    if design:
        L += ["", "## Design", "Warnings from Derived thresholds; each fix is explained in design-craft.md."]
        L += [f"- **{f['severity']}** {f['detector']} `{f['rule']}` ({f['criterion']}) "
              f"{f['slide_id'] or 'deck'}: {f['message']} (§{DETECTORS[f['detector']][3]})" for f in design]
    L += ["", "## By criterion", "| Criterion | Errors | Warnings | Info |", "|---|---|---|---|"]
    for c in CRITERIA:
        fs = [f for f in r.findings if f["criterion"] == c]
        if fs:
            L.append(f"| {c} | " + " | ".join(str(sum(f["severity"] == k for f in fs)) for k in ("error", "warning", "info")) + " |")
    L += ["", "## Only you can add"] + ([f"- slide {p['index'] + 1} ({p['slide_id']}, {p['where']}): {p['kind']}: "
                                         f"{p['need'] or '(not described yet)'}"
                                         for p in r.placeholders] or ["Nothing: no placeholders left."])
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Static checks for an HTML deck or a .pptx.")
    ap.add_argument("deck", nargs="?", help="deck folder, slides.html, a built index.html, or a Claude Slides "
                    "project (its root, project/ or deck.json)")
    ap.add_argument("--talk", help="talk.json to use (a Claude Slides deck keeps it beside project/ or elsewhere)")
    ap.add_argument("--inpage", help="in-page check results JSON from render.py --check")
    ap.add_argument("--pptx", help="check a .pptx instead (needs python-pptx)")
    ap.add_argument("--talk-type", help="for --pptx when there's no talk.json beside it")
    ap.add_argument("--mode", choices=("present", "read"), help="for --pptx when there's no talk.json beside it")
    ap.add_argument("--min-delta-e", type=float, default=CVD_MIN_DELTA_E, help="CIEDE2000 threshold for series colours")
    ap.add_argument("--json")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    if not a.deck and not a.pptx:
        ap.error("give a deck folder or --pptx FILE")
    r = Report()
    try:
        if a.pptx:
            beside = Path(a.pptx).parent / "talk.json"
            talk = json.loads(beside.read_text(encoding="utf-8")) if beside.is_file() else {}
            talk.update({k: v for k, v in (("talk_type", a.talk_type), ("mode", a.mode)) if v})
            slides = check_pptx(a.pptx, talk, r)
            if slides is None:
                return 0
            source, fmt = a.pptx, "pptx"
        else:
            talk, slides, meta = load_deck(a.deck, a.talk)
            check_html(talk, slides, meta, r, a.min_delta_e)
            if a.inpage:
                merge_inpage(json.loads(Path(a.inpage).read_text(encoding="utf-8")), slides, r,
                             (talk.get("canvas") or [1920, 1080])[1])
            source, fmt = meta["source"], meta.get("format", "html")
    except (OSError, ValueError) as e:
        print(f"check_deck: can't read input: {e}", file=sys.stderr)
        return 2
    info = {"source": source, "title": talk.get("title"), "talk_type": talk.get("talk_type") or "conference",
            "mode": talk.get("mode") or "present", "lang": talk.get("lang"), "format": fmt,
            "design_system": talk.get("design_system"), "skipped": list(SLIDES_SKIPPED) if fmt == "slides" else []}
    failed, confirm = gates(r.findings)
    if a.json:
        design = {"slides": list(r.design.values()), "deck": {"ratios": r.ratios, **r.deck, "findings": [
            {"id": f["detector"], "level": f["severity"], "slide": f["slide_id"], "message": f["message"],
             "criterion": f["criterion"]} for f in r.findings if f["detector"]]}}
        Path(a.json).write_text(json.dumps(dict(info, gates_failed=failed, gates_to_confirm=confirm,
                                                findings=r.findings, placeholders=r.placeholders, design=design),
                                           ensure_ascii=False, indent=2), encoding="utf-8")
    if a.md:
        Path(a.md).write_text(to_md(r, slides, info), encoding="utf-8")
    if not a.json and not a.md:
        sys.stdout.write(to_md(r, slides, info))
    return 0


if __name__ == "__main__":
    sys.exit(main())
