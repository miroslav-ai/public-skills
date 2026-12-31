#!/usr/bin/env python3
"""Build one self-contained HTML deck from talk.json and slides.html.

    python3 scripts/build_deck.py deck/                       writes deck/index.html
    python3 scripts/build_deck.py deck/ --no-inline-images    keeps img/ files as links
    python3 scripts/build_deck.py --preview placard,figure,counsel,ledger --out preview.html [deck/]
    python3 scripts/build_deck.py deck/ --handout handout.html      gives the handout the deck's look

The deck inlines reveal.js, its notes plugin, the QR library, talk.js, the direction CSS with
its own embedded fonts, the talk's palette, the brand CSS and fonts (.woff2/.woff as @font-face
data URIs) and, by default, images as data URIs, so it works opened from disk and as a
single-file artifact. Python 3.9+, standard library only.
"""
import argparse
import base64
import html
import json
import math
import re
import sys
import urllib.parse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
DECK_ASSETS = SKILL / "assets" / "deck"
THEMES = DECK_ASSETS / "themes"
VENDOR = DECK_ASSETS / "vendor"
SAMPLE_SLIDES = SKILL / "assets" / "preview" / "sample-slides.html"

DEFAULTS = {
    "title": "Untitled talk", "lang": "en", "talk_type": "conference", "mode": "present",
    "slot_min": 20, "qa_min": 0, "direction": None, "theme": None, "brand_css": None, "fonts": [],
    "field": None, "ink": None, "room": "light", "slide_numbers": False,
    "canvas": [1920, 1080], "view_ratio": 6, "autoslide_s": None, "transition": "fade",
    "qr_url": None, "footer": None, "motion": None, "interactive": None,
}
MOTION_LEVELS = ("calm", "visual", "lively")
# The level talk.json gets when "motion" is unset (intake asks it per talk). A read-alone deck is calm.
# talk-types.md is the source: lively for keynotes, lectures, workshops; calm for updates and read-alone decks.
MOTION_FOR_TYPE = {"keynote": "lively", "lecture": "lively", "workshop": "lively", "conference": "visual",
                   "technical": "visual", "client-pitch": "visual", "investor-pitch": "visual", "webinar": "visual",
                   "seminar": "visual", "lightning": "visual"}  # internal and board updates: calm
FORMULAS = ("linear", "sum", "product", "ratio", "percent")  # mini calculator: talk.js's whole formula set
DIRECTIONS = ("placard", "figure", "counsel", "ledger")
# style-directions.md: the default direction per talk type
DIRECTION_FOR_TYPE = {
    "keynote": "placard", "lightning": "placard", "conference": "placard", "lecture": "figure",
    "technical": "figure", "workshop": "figure", "webinar": "figure", "seminar": "counsel",
    "client-pitch": "counsel", "investor-pitch": "ledger", "internal-update": "ledger", "board-update": "ledger",
}
# The v1 themes, kept as names so older talk.json files still build.
OLD_THEMES = {
    "bold-type": "placard", "bold-editorial": "placard", "classroom-clear": "figure", "technical": "figure",
    "workshop-warm": "figure", "calm-professional": "counsel", "data-clear": "ledger",
}
# Brand CSS written for the v1 tokens: old name -> new role
LEGACY_TOKENS = {"--bg": "--ground", "--bg-alt": "--ground-2", "--text": "--ink", "--text-muted": "--ink-2",
                 "--accent": "--field", "--accent-text": "--field-ink"}
HEX = re.compile(r"#[0-9a-fA-F]{6}")
MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
    ".webp": "image/webp", ".avif": "image/avif", ".svg": "image/svg+xml",
    ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf",
    ".mp4": "video/mp4", ".webm": "video/webm",
}
ATTR_URL = re.compile(r"""(\b(?:src|poster|data-background-image)\s*=\s*)(["'])(.*?)\2""", re.I | re.S)
CSS_URL = re.compile(r"""url\(\s*(["']?)([^"')]+)\1\s*\)""")


class BuildError(Exception):
    pass


def warn(msg):
    print(f"build_deck: warning: {msg}", file=sys.stderr)


def load_talk(deck):
    path = deck / "talk.json"
    if not path.is_file():
        raise BuildError(f"{path}: not found")
    try:
        talk = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise BuildError(f"{path}: bad JSON at line {e.lineno}, column {e.colno}: {e.msg}")
    if not isinstance(talk, dict):
        raise BuildError(f"{path}: must be a JSON object")
    talk = {**DEFAULTS, **{k: v for k, v in talk.items() if v is not None}}  # null means "use the default"
    canvas = talk["canvas"]
    if not (isinstance(canvas, list) and len(canvas) == 2 and all(isinstance(x, int) and x > 0 for x in canvas)):
        raise BuildError(f"{path}: canvas must be [width, height] in px, e.g. [1920, 1080]")
    if talk["transition"] not in ("fade", "none"):
        raise BuildError(f'{path}: transition must be "fade" or "none"')
    for key in ("field", "ink"):
        if talk[key] and not HEX.fullmatch(str(talk[key])):
            raise BuildError(f'{path}: {key} must be a hex colour like "#1f5fa8"')
    if talk["room"] not in ("light", "dark"):
        raise BuildError(f'{path}: room must be "light" or "dark"')
    if not talk["motion"]:
        talk["motion"] = "calm" if talk["mode"] == "read" else MOTION_FOR_TYPE.get(talk["talk_type"], "calm")
    if talk["motion"] not in MOTION_LEVELS:
        raise BuildError(f'{path}: motion must be "calm", "visual" or "lively"')
    if talk["interactive"] is None:
        talk["interactive"] = talk["motion"] == "lively"
    return talk


class SlideScan(HTMLParser):
    """Collects top-level <section> attributes and validates data-chart / data-poll JSON and the motion and
    interactive attributes."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections, self.errors, self.depth, self.gotos = [], [], 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "section":
            if self.depth == 0:
                self.sections.append(a)
            self.depth += 1
        where = (self.sections[-1].get("id") if self.sections else None) or f"line {self.getpos()[0]}"
        bad = lambda msg: self.errors.append(f"<{tag}> in {where}: {msg}")
        for key in ("data-chart", "data-poll"):
            if key in a:
                try:
                    spec = json.loads(a[key] or "")
                except json.JSONDecodeError as e:
                    self.errors.append(f"{key} on <{tag}> in {where}: bad JSON ({e.msg}, column {e.colno})")
                    continue
                answer = spec.get("answer") if key == "data-poll" and isinstance(spec, dict) else None
                if answer is not None and not (isinstance(answer, int) and 1 <= answer <= len(spec.get("options") or [])):
                    bad(f"data-poll answer must be the number of one of the options (1–{len(spec.get('options') or [])})")
        if "data-motion" in a and a["data-motion"] not in MOTION_LEVELS:
            bad('data-motion must be "calm", "visual" or "lively"')
        if tag == "form" and "calc" in (a.get("class") or "").split() and a.get("data-formula") not in FORMULAS:
            bad(f"data-formula must be one of {', '.join(FORMULAS)}")
        if "hotspot" in (a.get("class") or "").split():
            if tag != "button":
                bad('a hotspot must be a <button class="hotspot"> (keyboard and screen readers need it)')
            if not re.fullmatch(r"\s*\d+(\.\d+)?[\s,]+\d+(\.\d+)?\s*", a.get("data-at") or ""):
                bad('hotspot needs data-at="x y" in % of its figure, e.g. data-at="62 30"')
            if a.get("data-goto"):
                self.gotos.append((where, a["data-goto"]))
        if "data-states" in a and len([n for n in a["data-states"].split("|") if n.strip()]) != 2:
            bad('data-states names two views: data-states="Before|After"')

    def handle_endtag(self, tag):
        if tag == "section":
            self.depth = max(0, self.depth - 1)


def scan_slides(text, name="slides.html"):
    scan = SlideScan()
    scan.feed(text)
    scan.close()
    if not scan.sections:
        raise BuildError(f"{name}: no <section> elements")
    if scan.errors:
        raise BuildError(f"{name}: " + "; ".join(scan.errors))
    ids = [s.get("id") for s in scan.sections]
    dupes = sorted(i for i, n in Counter(x for x in ids if x).items() if n > 1)
    if dupes:
        raise BuildError(f"{name}: duplicate slide ids: {', '.join(dupes)}")
    lost = [f"{where} → {to}" for where, to in scan.gotos if to not in ids]
    if lost:
        raise BuildError(f"{name}: data-goto names no slide: {', '.join(lost)}")
    missing = [str(n + 1) for n, i in enumerate(ids) if not i]
    if missing:
        warn(f"{name}: slides without an id (position {', '.join(missing)}); give each a stable id like s01")
    return ids


def data_uri(path):
    mime = MIME.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def local_file(ref, base):
    """The file a relative reference points to, or None for URLs, data: and anchors."""
    ref = html.unescape(ref.strip())
    if not ref or re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", ref, re.I):
        return None
    return base / urllib.parse.unquote(ref.split("#")[0].split("?")[0])


def inline_refs(text, base, pattern, group, label):
    def swap(m):
        path = local_file(m.group(group), base)
        if path is None:
            return m.group(0)
        if not path.is_file():
            warn(f"{label}: file not found: {m.group(group)}")
            return m.group(0)
        start, end = m.span(group)
        return m.group(0)[: start - m.start()] + data_uri(path) + m.group(0)[end - m.start():]
    return pattern.sub(swap, text)


def font_faces(fonts, base):
    """talk.json fonts: "path.woff2" (family = file name stem) or
    {"family", "path", "weight", "style", "stretch", "unicode_range"} (one entry per subset file)."""
    rules = []
    for entry in fonts or []:
        spec = {"path": entry} if isinstance(entry, str) else dict(entry)
        if not spec.get("path"):
            raise BuildError(f"fonts: entry without a path: {entry!r}")
        path = base / spec["path"]
        if not path.is_file():
            raise BuildError(f"fonts: file not found: {path}")
        family = json.dumps(spec.get("family") or path.stem, ensure_ascii=False)
        fmt = {".woff2": "woff2", ".woff": "woff", ".ttf": "truetype", ".otf": "opentype"}.get(path.suffix.lower(), "woff2")
        extra = "".join(f" {prop}: {spec[key]};" for key, prop in (("stretch", "font-stretch"), ("unicode_range", "unicode-range"))
                        if spec.get(key))
        rules.append(f"@font-face {{ font-family: {family}; src: url({data_uri(path)}) format('{fmt}'); "
                     f"font-weight: {spec.get('weight', 'normal')}; font-style: {spec.get('style', 'normal')};{extra} font-display: block; }}")
    return "\n".join(rules)


def direction_name(talk):
    """direction, else the v1 theme field, else the default for the talk type."""
    name = talk.get("direction") or talk.get("theme") or DIRECTION_FOR_TYPE.get(talk.get("talk_type"), "placard")
    if name in OLD_THEMES:
        warn(f'theme "{name}" is a v1 theme: using the "{OLD_THEMES[name]}" direction. Set "direction" in talk.json.')
        name = OLD_THEMES[name]
    return name


def theme_file(theme, base):
    if theme.endswith(".css") or "/" in theme or "\\" in theme:
        path = base / theme
        if not path.is_file():
            raise BuildError(f"direction file not found: {path}")
        return path
    path = THEMES / f"{OLD_THEMES.get(theme, theme)}.css"
    if not path.is_file():
        names = ", ".join(sorted(p.stem for p in THEMES.glob("*.css")))
        raise BuildError(f'unknown direction "{theme}". Available: {names}; or give a path to a .css file')
    return path


# ---- Palette (style-directions.md): roles derived in OKLCH from one field colour ----

def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    return sum(w * _lin(int(h[i:i + 2], 16) / 255) for w, i in zip((0.2126, 0.7152, 0.0722), (0, 2, 4)))


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def oklch(hex_colour):
    h = hex_colour.lstrip("#")
    r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
    l, m, s = (math.copysign(abs(x) ** (1 / 3), x) for x in (
        0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
        0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
        0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b))
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def _rgb(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l, m, s = ((L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
               (L - 0.0894841775 * a - 1.2914855480 * b) ** 3)
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def from_oklch(L, C, H):
    """Hex for an OKLCH colour; chroma is reduced until it fits sRGB."""
    inside = lambda rgb: all(-1e-7 <= x <= 1 + 1e-7 for x in rgb)
    lo, hi = 0.0, C
    if not inside(_rgb(L, C, H)):
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if inside(_rgb(L, mid, H)) else (lo, mid)
        C = lo
    gam = lambda c: 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return "#" + "".join(f"{round(gam(min(1, max(0, x))) * 255):02x}" for x in _rgb(L, C, H))


def _step(L, C, H, against, want, up):
    """Move lightness until the colour reaches `want`:1 against `against`."""
    while 0.05 < L < 0.98:
        c = from_oklch(L, C, H)
        if contrast(c, against) >= want:
            return c
        L += 0.01 if up else -0.01
    return from_oklch(L, C, H)


def derive_palette(field, ink=None, ground=None, dark=False):
    """The role tokens for one field colour (style-directions.md, palette derivation)."""
    fl, fc, fh = oklch(field)
    ink = ink or from_oklch(0.20, min(fc, 0.03), fh)
    il, ic, ih = oklch(ink)
    t = {"--field": field.lower(), "--ink": ink.lower(), "--ground": (ground or "#ffffff").lower(),
         "--ink-2": from_oklch(0.44, min(ic, 0.03), ih), "--grey": from_oklch(0.63, min(ic, 0.012), ih),
         "--ground-2": from_oklch(0.95, min(ic, 0.006), ih)}
    if dark:  # designed per direction, never inverted: light type on the ink, one weight lighter
        t.update({"--ground": t["--ink"], "--ink": from_oklch(0.95, min(ic, 0.01), ih),
                  "--ink-2": from_oklch(0.78, min(ic, 0.02), ih), "--grey": from_oklch(0.62, min(ic, 0.012), ih),
                  "--ground-2": from_oklch(0.27, min(ic, 0.02), ih), "--w-adj": "-100", "--lh-adj": "0.05"})
    g = t["--ground"]
    t["--field-ink"] = max(("#ffffff", ink.lower()), key=lambda c: contrast(c, field))
    # Highlight: the field itself when it reads as a mark and as text on the ground and stays apart
    # from the ink; otherwise the field's hue at a lightness that does.
    if contrast(field, g) >= 4.5 and abs(fl - oklch(t["--ink"])[0]) >= 0.2:
        t["--hi"] = field.lower()
    else:  # dark yellows read as olive: turn the darker step toward amber
        hue = fh - 18 if 80 <= fh <= 115 and not dark else fh
        t["--hi"] = _step(0.62 if not dark else 0.66, max(fc, 0.1), hue, g, 4.5, up=dark)
    hl, hc, hh = oklch(t["--hi"])
    t["--hi-mid"] = _step(0.68 if not dark else 0.5, min(hc, 0.09), hh, g, 3, up=dark)
    t["--hi-tint"] = from_oklch(0.93 if not dark else 0.32, min(hc, 0.035), hh)
    return t


def palette_warnings(t, brand):
    out = []
    if contrast(t["--field-ink"], t["--field"]) < 7:
        out.append(f'type on the field {t["--field"]} reaches {contrast(t["--field-ink"], t["--field"]):.1f}:1; '
                   "field slides aim for 7:1 (Derived): darken or lighten the field")
    if not brand:
        gl, gc, gh = oklch(t["--ground"])
        if gl > 0.9 and 0.012 <= gc <= 0.06 and 60 <= gh <= 100:
            out.append(f'ground {t["--ground"]} is cream: use white unless the brand asks for it')
        fl, fc, fh = oklch(t["--field"])
        if fc > 0.12 and 15 <= fh <= 45:
            out.append(f'field {t["--field"]} is signal red or terracotta, the default AI look: pick a colour from the subject')
    return out


def root_tokens(css):
    """--name: value pairs declared in :root blocks, last one wins."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return {k: v.strip() for body in re.findall(r":root[^{]*\{([^}]*)\}", css)
            for k, v in re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", body)}


def talk_palette(talk, direction_css, brand_css, quiet=False):
    """CSS for the talk's palette, or "" when the direction's own tokens apply unchanged. quiet: no warnings
    (check_deck.py reads the palette and reports on it itself)."""
    brand = root_tokens(brand_css) if brand_css else {}
    for old, new in LEGACY_TOKENS.items():  # brand CSS written for the v1 themes
        if old in brand and new not in brand:
            brand[new] = brand[old]
    pick = lambda k: next((v for v in (brand.get(k), talk.get(k[2:])) if v and HEX.fullmatch(v)), None)
    field, ink, ground = pick("--field"), pick("--ink"), pick("--ground")
    dark = talk.get("room") == "dark"
    if not (field or ink or ground or dark):
        return ""
    base = {"--field": "#15191e", "--ink": "#15191e", **root_tokens(direction_css)}  # template defaults for a bare .css
    t = derive_palette(field or base["--field"], ink or (None if field else base["--ink"]), ground, dark)
    for w in [] if quiet else palette_warnings(t, bool(brand)):
        warn(w)
    t.update({k: brand[k] for k in t if k in brand})  # the brand's own values stay
    return ":root { " + " ".join(f"{k}: {v};" for k, v in t.items()) + " }"


def used_fonts(css, keep):
    """Drop @font-face rules for families no --font-* token in `keep` names (a brand font replaced them)."""
    def swap(m):
        fam = re.search(r"font-family\s*:\s*['\"]?([^;'\"]+)", m.group(0))
        return m.group(0) if not fam or fam.group(1).strip() in keep else ""
    return re.sub(r"@font-face\s*\{[^}]*\}", swap, css)


def script_safe(js):
    # Inline scripts must not contain "</script" or "<!--" (the HTML parser would end or
    # mis-nest the script). Both escapes mean the same characters in JS strings and regexes.
    return re.sub(r"</(script)", r"<\\/\1", js, flags=re.I).replace("<!--", "<\\!--")


def reveal_config(talk):
    w, h = talk["canvas"]
    moving = (talk.get("motion") or "calm") != "calm"
    return {
        "width": w, "height": h, "margin": 0, "minScale": 0.05, "maxScale": 4,
        "center": False, "display": "grid", "hash": True,
        "controls": "speaker-only",  # no arrows on the projected slide; keys, swipe and the speaker view navigate
        "progress": False,  # no furniture in present mode; the number lives in the speaker view
        "slideNumber": "c/t", "showSlideNumber": "speaker",
        "transition": talk["transition"], "backgroundTransition": "none",
        # visual and lively: a quicker fade under the staged arrivals, and the growing figure animated in place
        "transitionSpeed": "fast" if moving else "default", "autoAnimate": moving,
        "autoAnimateDuration": 0.6, "autoAnimateEasing": "cubic-bezier(.2, .7, .2, 1)",
        "autoSlide": int(talk["autoslide_s"] * 1000) if talk.get("autoslide_s") else 0,
        "pdfSeparateFragments": False, "pdfMaxPagesPerSlide": 1,
        "defaultTiming": 0,  # makes the speaker view show pacing from data-timing
        "talkMinutes": max(0, (talk.get("slot_min") or 0) - (talk.get("qa_min") or 0)),
    }


def deck_css(talk, base, theme_base=None):
    """(direction, the deck's CSS blocks in cascade order): the direction with its embedded faces, the talk's
    palette, the brand CSS, the talk's fonts."""
    direction = direction_name(talk)
    theme = theme_file(direction, theme_base or base)
    theme_css, brand_css = theme.read_text(encoding="utf-8"), ""
    if talk.get("brand_css"):
        brand = base / talk["brand_css"]
        if not brand.is_file():
            raise BuildError(f"brand_css not found: {brand}")
        brand_css = inline_refs(brand.read_text(encoding="utf-8"), brand.parent, CSS_URL, 2, brand.name)
    final = {**root_tokens(theme_css), **root_tokens(brand_css)}
    keep = ",".join(v for k, v in final.items() if k.startswith("--font-"))
    keep = {f.strip().strip("'\"") for f in keep.split(",")}
    return direction, [inline_refs(used_fonts(theme_css, keep), theme.parent, CSS_URL, 2, theme.name),
                       talk_palette(talk, theme_css, brand_css), brand_css, font_faces(talk.get("fonts"), base)]


def render_deck(talk, slides_html, base, inline_images=True, theme_base=None, reveal_extra=None):
    """Returns (html, slide ids). base: folder that slide and brand paths are relative to."""
    ids = scan_slides(slides_html)
    direction, css = deck_css(talk, base, theme_base)
    if inline_images:
        slides_html = inline_refs(slides_html, base, ATTR_URL, 3, "slides.html")
        slides_html = inline_refs(slides_html, base, CSS_URL, 2, "slides.html")
    config = {
        "title": talk["title"], "lang": talk["lang"], "mode": talk.get("mode") or "present",
        "direction": Path(direction).stem, "room": talk.get("room") or "light",
        "slide_numbers": bool(talk.get("slide_numbers")), "footer": talk.get("footer"), "qr_url": talk.get("qr_url"),
        "preview": bool(talk.get("preview")), "motion": talk.get("motion") or "calm",
        "interactive": bool(talk.get("interactive")),
        "canvas": talk["canvas"], "view_ratio": talk.get("view_ratio") or 6, "slides": ids,
        "reveal": {**reveal_config(talk), **(reveal_extra or {})},
    }
    read = lambda p: p.read_text(encoding="utf-8")
    parts = {
        "LANG": html.escape(str(talk["lang"])),
        "TITLE": html.escape(str(talk["title"])),
        "VENDOR_CSS": read(VENDOR / "reset.css") + "\n" + read(VENDOR / "reveal.css"),
        "THEME_CSS": "\n".join(c for c in css if c),
        "SLIDES": slides_html.strip(),
        "CONFIG": json.dumps(config, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\u0021--"),
        "VENDOR_JS": script_safe(";\n".join(read(VENDOR / f) for f in ("reveal.js", "notes.js", "qrcode.js"))),
        "TALK_JS": script_safe(read(DECK_ASSETS / "talk.js")),
    }
    page = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: parts[m.group(1)], read(DECK_ASSETS / "template.html"))
    return page, ids


def build_deck(deck, out=None, inline_images=True):
    deck = Path(deck)
    talk = load_talk(deck)
    talk["direction"] = direction_name(talk)  # resolve (and warn about) an old theme name once
    slides = deck / "slides.html"
    if not slides.is_file():
        raise BuildError(f"{slides}: not found")
    page, ids = render_deck(talk, slides.read_text(encoding="utf-8"), deck, inline_images)
    out = Path(out) if out else deck / "index.html"
    out.write_text(page, encoding="utf-8")
    print(f"Built {out}: {len(ids)} slides, direction {talk['direction']}, motion {talk['motion']}, {out.stat().st_size / 1e6:.1f} MB")
    return out


HANDOUT_BLOCK = re.compile(r"/\* deck:start\b.*?/\* deck:end \*/", re.S)


def fill_handout(handout, deck):
    """Writes the deck's colour and face tokens and its embedded @font-face rules between handout.html's
    deck:start and deck:end marks, and sets its lang (and the template's sample title). Safe to run again."""
    deck, handout = Path(deck), Path(handout)
    talk = load_talk(deck)
    _, css = deck_css({**talk, "room": "light"}, deck)  # printed on white: never the dark-room palette
    tokens = {}
    for block in css:
        tokens.update(root_tokens(block))
    faces = [f for block in css for f in re.findall(r"@font-face\s*\{[^}]*\}", block)]
    text = handout.read_text(encoding="utf-8")
    if not HANDOUT_BLOCK.search(text):
        raise BuildError(f"{handout}: no /* deck:start */ … /* deck:end */ block in its <style>; start from assets/handout/handout.html")
    block = ("/* deck:start: written by build_deck.py --handout from talk.json and the brand; don't edit by hand */\n"
             ":root { " + " ".join(f"{k}: {v};" for k, v in tokens.items()) + " }\n" + "\n".join(faces) + "\n/* deck:end */")
    text = HANDOUT_BLOCK.sub(lambda m: block, text, count=1)
    text = re.sub(r'<html lang="[^"]*"', f'<html lang="{html.escape(str(talk["lang"]))}"', text, count=1)
    text = text.replace("<title>Talk title: handout</title>", f"<title>{html.escape(str(talk['title']))}: handout</title>", 1)
    handout.write_text(text, encoding="utf-8")
    print(f"Filled {handout}: the {direction_name(talk)} direction's look, {len(faces)} embedded face file(s), "
          f"{handout.stat().st_size / 1e3:.0f} KB")
    return handout


# What each direction leads with in the preview: its own archetypes, so the directions differ in
# composition and not only in colour (style-directions.md).
PREVIEW_PICKS = {
    "placard": ("statement", "number", "image", "close"),
    "figure": ("diagram", "exercise", "chart", "section"),
    "counsel": ("split", "quote", "section", "statement"),
    "ledger": ("chart", "number", "table", "split"),
}
SECTION = re.compile(r"<section\b.*?</section>", re.S)
KIND = re.compile(r"""^<section\b[^>]*?\bdata-(?:layout|kind)=["']([\w-]+)""")


def preview_slides(sections, name, n=3):
    """The title, then the slides of the kinds this direction leads with (the talk's own when given)."""
    kinds = [(KIND.match(s) or [None, None])[1] for s in sections]
    chosen = [i for i, k in enumerate(kinds) if k == "title"][:1]
    for want in PREVIEW_PICKS.get(name, ()):
        chosen += [i for i, k in enumerate(kinds) if k == want and i not in chosen][:1]
    chosen += [i for i in range(len(sections)) if i not in chosen]
    return [sections[i] for i in sorted(chosen[:n], key=chosen.index)]


def build_preview(names, out, deck=None):
    """Directions side by side, each composed by its own archetypes: the talk's slides when a
    deck folder is given, else the sample slides."""
    if deck:
        deck = Path(deck)
        talk, src = load_talk(deck), deck / "slides.html"
        if not src.is_file():
            raise BuildError(f"{src}: not found")
        base, sample = deck, src.read_text(encoding="utf-8")
    else:
        talk, base, sample = {**DEFAULTS, "title": "Style preview"}, SAMPLE_SLIDES.parent, SAMPLE_SLIDES.read_text(encoding="utf-8")
    sections = SECTION.findall(sample)
    if not sections:
        raise BuildError("no <section> elements to preview")
    figures, n = [], 3
    for name in names:
        name = OLD_THEMES.get(name, name)
        picked = preview_slides(sections, Path(name).stem, n)
        doc, _ = render_deck({**talk, "direction": name, "theme": None, "mode": "present", "preview": True}, "\n".join(picked), base,
                             theme_base=Path.cwd(),
                             reveal_extra={"view": "print", "hash": False, "controls": False, "progress": False})
        label = html.escape(Path(name).stem)
        figures.append(f'<figure><figcaption>{label}</figcaption><div class="frame" style="--n: {len(picked)}">'
                       f'<iframe title="{label} style preview" srcdoc="{html.escape(doc, quote=True)}"></iframe></div></figure>')
    page = PREVIEW_PAGE.replace("{{FIGURES}}", "\n".join(figures))
    Path(out).write_text(page, encoding="utf-8")
    print(f"Built {out}: {len(names)} directions, {n} slides each")
    return Path(out)


# Each frame shows the deck in reveal's print layout (slides stacked) scaled down to 20 %.
PREVIEW_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Style directions</title>
<style>
  :root { --s: .2; }
  body { margin: 0; padding: 24px 16px; background: #e9e9ec; color: #18181b; font: 16px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; }
  h1 { font-size: 20px; margin: 0 0 16px; }
  main { display: flex; flex-wrap: wrap; gap: 24px; }
  figure { margin: 0; }
  figcaption { font-weight: 700; margin-bottom: 8px; }
  .frame { width: calc(1920px * var(--s)); height: calc(1080px * var(--n) * var(--s)); overflow: hidden; background: #fff; box-shadow: 0 1px 4px rgba(0, 0, 0, .2); }
  iframe { width: 1920px; height: calc(1080px * var(--n)); border: 0; transform: scale(var(--s)); transform-origin: 0 0; }
</style>
</head>
<body>
<h1>Style directions: each one composed by its own archetypes</h1>
<main>
{{FIGURES}}
</main>
</body>
</html>
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build a single-file HTML deck from talk.json and slides.html.")
    ap.add_argument("deck", nargs="?", help="deck folder holding talk.json and slides.html")
    ap.add_argument("--out", help="output file (default: <deck>/index.html; required with --preview)")
    ap.add_argument("--no-inline-images", action="store_true", help="keep images as links to img/")
    ap.add_argument("--preview", metavar="A,B,C", help="build a style preview of these directions (names or .css paths); "
                    "with a deck folder it uses that talk's slides")
    ap.add_argument("--handout", metavar="HTML", help="with a deck folder: write the deck's tokens and embedded faces into "
                    "this handout (a copy of assets/handout/handout.html) instead of building the deck")
    a = ap.parse_args(argv)
    try:
        if a.preview:
            names = [x.strip() for x in a.preview.split(",") if x.strip()]
            if not names:
                ap.error("--preview needs direction names, e.g. --preview placard,figure,ledger")
            build_preview(names, a.out or "preview.html", a.deck)
        elif a.deck and a.handout:
            fill_handout(a.handout, a.deck)
        elif a.deck:
            build_deck(a.deck, a.out, not a.no_inline_images)
        else:
            ap.error("give a deck folder, or --preview A,B,C")
    except BuildError as e:
        print(f"build_deck: error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
