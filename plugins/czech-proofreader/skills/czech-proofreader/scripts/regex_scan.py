#!/usr/bin/env python3
"""
regex_scan.py — Deterministic Czech typography pre-scanner.

Detects ~30 categories of typography, spelling-shortcut and grammar issues
in Czech text per ČSN 01 6910 + ÚJČ guidance. Outputs findings as JSON or
human-readable text.

Skips code blocks, URLs, emails, and correctly-formatted legal references
so they aren't false-flagged.

Usage:
    python3 regex_scan.py --file INPUT [--json] [--min-severity SEV]
    python3 regex_scan.py --text "string..." [--json]
    python3 regex_scan.py --file INPUT --min-severity warning --edits-out edits.json

Severity levels: info < warning < error.
"""

from __future__ import annotations

import argparse
import bisect
import json
import os
import re
import sys
from dataclasses import dataclass, asdict, field
from itertools import accumulate
from typing import Callable, Iterable, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import spell  # type: ignore

# ──────────────────────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────────────────────

NBSP = "\u00a0"          # non-breaking space
NDASH = "\u2013"         # en dash
MDASH = "\u2014"         # em dash
ELLIPSIS = "\u2026"      # …
LSQ = "\u201a"           # ‚  Czech opening single quote
RSQ = "\u2018"           # ‘  Czech closing single quote
LDQ = "\u201e"           # „  Czech opening double quote
RDQ = "\u201c"           # “  Czech closing double quote
DEG = "\u00b0"           # °
MINUS = "\u2212"         # − (proper minus)
TIMES = "\u00d7"         # ×

SEVERITY_ORDER = {"info": 0, "warning": 1, "error": 2}

# Tokens that, immediately before a dotted number, signal a software/standard
# version rather than a Czech decimal value (3.14 = error, Python 3.14 = version).
VERSION_KEYWORDS = {
    "ver", "build", "rev", "čsn", "iso", "rfc", "html", "css", "http",
    # numbering of articles, points, chapters, tables (čl. 3.2, kap. 4.1)
    "čl", "kap", "tab", "obr", "část", "části", "odst",
}
# Same, matched as word starts so declined forms count too (Pythonu 3.12, článku 2.1).
VERSION_STEMS = (
    "verz", "version", "python", "java", "node", "php", "ruby", "ios", "android",
    "windows", "článe", "článk", "článc", "bod", "kapitol", "oddíl", "příloh", "příloz", "tabulk", "tabulc",
    "obráz", "graf", "krok", "sekc", "ustanoven", "odstav",
)

# Letter classes spelled out: the ranges Á-Ž / á-ž also cover the other case.
UP = "A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ"
LO = "a-záčďéěíňóřšťúůýž"

# Single-letter Czech prepositions / conjunctions that should be
# followed by a non-breaking space.
PREPOSITIONS = set(list("aikosuvzAIKOSUVZ"))

# Cleaner regex helpers
RE_URL = re.compile(r"(?:https?://|www\.)[^\s<>\"')]+", re.IGNORECASE)
RE_EMAIL = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
RE_FENCE = re.compile(r"```.*?```", re.DOTALL)
RE_INLINE_CODE = re.compile(r"`[^`\n]+`")
RE_HTML_TAG = re.compile(r"</?[A-Za-z][\w:-]*(?:\s[^<>]{0,1000})?/?>")   # attributes may span lines
RE_ENTITY = re.compile(r"&#?\w{1,10};")                # v&nbsp;Praze, &shy;
RE_HTML_CODE = re.compile(r"<(code|pre|script|style)\b[^>]*>.*?</\1\s*>", re.DOTALL | re.IGNORECASE)
# front-matter keys whose values readers see; everything else there is data
_RE_FM_TEXT_KEY = re.compile(r"[ \t]*(?:title|description|summary|excerpt|subtitle|perex|popis|alt|caption)[ \t]*:[ \t]*")
RE_MD_TARGET = re.compile(r"\]\([^()\n]*\)")   # [text](path "title")
RE_FRONT_MATTER = re.compile(r"\A\ufeff?---\r?\n.*?\r?\n---(?:\r?\n|\Z)", re.DOTALL)
RE_CORRECT_PAR = re.compile(rf"§ ?\d+")  # used to seed skip mask for already-correct §

# ──────────────────────────────────────────────────────────────────────────
# Finding dataclass
# ──────────────────────────────────────────────────────────────────────────

@dataclass
class Finding:
    line: int
    col: int
    offset: int
    length: int
    severity: str
    category: str
    found: str
    suggested: str
    rule: str
    auto_safe: bool = True   # whether apply_fixes may apply automatically
    priority: int = 2        # span-claim priority; higher wins overlap conflicts

    def to_dict(self):
        return asdict(self)


# ──────────────────────────────────────────────────────────────────────────
# Skip-mask construction
# ──────────────────────────────────────────────────────────────────────────

def build_skip_mask(text: str) -> List[Tuple[int, int]]:
    """Return list of (start, end) byte ranges to skip (code, URLs, emails)."""
    ranges: List[Tuple[int, int]] = []
    for rx in (RE_FENCE, RE_INLINE_CODE, RE_URL, RE_EMAIL, RE_HTML_CODE, RE_HTML_TAG, RE_MD_TARGET, RE_ENTITY):
        for m in rx.finditer(text):
            ranges.append((m.start(), m.end()))
    fm = RE_FRONT_MATTER.match(text)
    if fm:
        pos = 0
        for line in text[:fm.end()].splitlines(keepends=True):
            km = _RE_FM_TEXT_KEY.match(line)
            if km:      # proofread the value, not the key or its quotes
                ranges.append((pos, pos + km.end()))
                ranges += [(pos + i, pos + i + 1) for i, ch in enumerate(line) if ch in "\"'"]
            else:       # cena: 1.500, date: 1.1.2025 – data, leave alone
                ranges.append((pos, pos + len(line)))
            pos += len(line)
    return merge_ranges(ranges)


def merge_ranges(ranges: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """Sort and merge overlapping ranges (in_skip bisects, so they must not overlap)."""
    merged: List[Tuple[int, int]] = []
    for s, e in sorted(ranges):
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return merged


def in_skip(offset: int, mask: List[Tuple[int, int]]) -> bool:
    i = bisect.bisect_right(mask, (offset, float("inf"))) - 1
    return i >= 0 and mask[i][0] <= offset < mask[i][1]


# ──────────────────────────────────────────────────────────────────────────
# Detector registry
# ──────────────────────────────────────────────────────────────────────────

@dataclass
class Detector:
    category: str
    severity: str
    rule: str
    pattern: re.Pattern
    replace: Callable[[re.Match], str]
    auto_safe: bool = True
    priority: int = 2

    def scan(self, text: str, mask: List[Tuple[int, int]]) -> Iterable[Finding]:
        for m in self.pattern.finditer(text):
            if in_skip(m.start(), mask):
                continue
            found = m.group(0)
            suggested = self.replace(m)
            if len(found) > 1 and found.isupper() and self.category != "ai_styl":
                suggested = suggested.upper()        # KDYBY JSTE → KDYBYSTE
            if suggested == found:
                continue
            yield Finding(
                line=0, col=0,                       # filled in by scan()
                offset=m.start(), length=len(found),
                severity=self.severity, category=self.category,
                found=found, suggested=suggested,
                rule=self.rule, auto_safe=self.auto_safe,
                priority=self.priority,
            )


# ──────────────────────────────────────────────────────────────────────────
# Detectors — typography
# ──────────────────────────────────────────────────────────────────────────

def _det(cat, sev, rule, pattern, replace, flags=0, auto_safe=True, priority=2):
    return Detector(cat, sev, rule, re.compile(pattern, flags), replace, auto_safe, priority)


_RE_PREV_WORD = re.compile(r"([A-Za-zÁ-Žá-ž.]+)\s*$")
_RE_TIME_TAIL = re.compile(r"\s*(hodin|hod\b|h\b)")


_RE_SERIES = re.compile(r"(\d+)\.(\d+),? (?:a|až|nebo|či|i|–) $")


_RE_SENT_START = re.compile(r"(?:[.!?:][\s\u00a0]+|\n[ \t]*(?:(?:[-*•>#]+|\d+\.)[ \t]+)?|[„(\"'][ \t]*)$")


def _name_before(text: str, start: int) -> bool:
    """True when the word before text[start] is a name or product: an inner capital
    (macOS, iPhone, USB) or a capital that does not start a sentence (na Ubuntu, Redmi)."""
    prev = _RE_PREV_WORD.search(text[max(0, start - 25):start])
    if not prev:
        return False
    raw = prev.group(1)
    if any(c.isupper() for c in raw[1:]):
        return True
    if not raw[:1].isupper():
        return False
    ws = start - len(prev.group(0))                             # where the word starts
    return not ((ws <= 12 and not text[:ws].strip()) or _RE_SENT_START.search(text[max(0, ws - 12):ws]))


def _numbering(text: str, start: int, end: int, series: bool = True) -> bool:
    """True when the dotted number at text[start:end] is a clause, section or
    version number rather than a value: after "čl.", "Python", "macOS", a
    capitalised name mid-sentence, at the start of a (Markdown) line, before
    "/" (a DOI), or as the second of "2.1 a 2.2"."""
    prev = _RE_PREV_WORD.search(text[max(0, start - 14):start])
    raw = prev.group(1) if prev else ""
    word = raw.lower().strip(".")
    if word in VERSION_KEYWORDS or word.startswith(VERSION_STEMS):
        return True
    if _name_before(text, start):                               # macOS 14.2, na Ubuntu 22.04
        return True
    line_start = text.rfind("\n", 0, start) + 1
    if not text[line_start:start].strip(" \t#*->") and text[end:end + 1] in (" ", "\t", "*", "\n", ""):
        return True                                             # "2.1 Zhotovitel", "## 2.1 Úvod"
    if text[end:end + 1] == "/":
        return True                                             # DOI 10.5817/…
    ser = _RE_SERIES.search(text[max(0, start - 30):start]) if series else None
    return bool(ser) and _numbering(text, start - len(ser.group(0)),
                                    start - len(ser.group(0)) + len(ser.group(1)) + 1 + len(ser.group(2)), False)


def _decimal_replace(m: re.Match) -> str:
    """Suggest a decimal comma, UNLESS the number is in a version or time
    context. Returning the original unchanged makes the scanner skip it."""
    text, start = m.string, m.start()
    if _numbering(text, start, m.end()):
        return m.group(0)
    prev = _RE_PREV_WORD.search(text[max(0, start - 14):start])
    word = prev.group(1).lower().strip(".") if prev else ""
    if text[m.end():m.end() + 1] == "." and len(m.group(1)) <= 2 and len(m.group(2)) <= 2 \
            and 1 <= int(m.group(1)) <= 31 and 1 <= int(m.group(2)) <= 12 and (
                word in ("do", "od", "ode", "dne", "k", "ke", "po", "před", "mezi", "z", "ze", "až", "na", "termín")
                or re.match(r"\.[ \u00a0]*[a-záčďéěíňóřšťúůýž\d(–-]", text[m.end():m.end() + 3])):
        return m.group(0)            # "do 15.3.", "15.3. prosím" – a date; "byla 2.5." stays a decimal
    if len(m.group(1)) <= 3 and len(m.group(2)) == 3 and m.group(1)[0] != "0":
        return m.group(0)            # 1.500 / 3.141 – thousands or decimal: the tisice review item asks
    # H.MM followed by "hodin/hod/h", in a range or after "v/od/do" is a time.
    if len(m.group(1)) <= 2 and len(m.group(2)) == 2 and int(m.group(1)) < 24 and int(m.group(2)) < 60 and (
            _RE_TIME_TAIL.match(text[m.end():m.end() + 8])
            or text[m.end():m.end() + 1] in ("-", NDASH) or text[start - 1:start] in ("-", NDASH)
            or word in ("v", "ve", "od", "do", "po", "před", "kolem", "okolo", "mezi", "cca")):
        return m.group(0)            # e.g. "9.30 hodin", "17.00–21.00", "od 8.00"
    return f"{m.group(1)},{m.group(2)}"


def _keep_case(found: str, repl: str) -> str:
    """Give the replacement the capitalisation of the text it replaces."""
    if len(found) > 1 and found.isupper():
        return repl.upper()
    if found[:1].isupper():
        return repl[:1].upper() + repl[1:]
    return repl


def _space_before_punct(m: re.Match) -> str:
    # "1 : 50 000", "a : b" are ratios, written with spaces on purpose.
    s, e = m.start(), m.end()
    if m.group(1) == ":":
        b = re.search(r"(\S+)$", m.string[max(0, s - 20):s])
        a = re.match(r" ?(\S+)", m.string[e:e + 20])
        if b and a and ((b.group(1)[-1].isdigit() and a.group(1)[0].isdigit())
                        or (len(b.group(1)) == 1 and len(a.group(1).rstrip(".,;")) == 1)):
            return m.group(0)
    return m.group(1)


_SOFT = set("řšžčcjďťň")
_TITLES = {"Mgr", "Ing", "Bc", "Dr", "Doc", "Prof", "MUDr", "JUDr", "PhDr", "RNDr", "MVDr", "PaedDr", "ThDr", "Arch"}
_MOBILE_EL = {"pavel", "karel", "havel", "kozel", "orel", "posel", "osel", "kotel"}
_VOWELS = set("aáeéěiíoóuúůyý")


def _vocative(name: str) -> str:
    """Vocative of a Czech surname or first name, or the name itself when the
    ending is unclear or the nominative is already right (Novotný, Krejčí, Nováku).
    shortcut: a dozen ending rules, not a declension dictionary; foreign names
    still get a Czech guess, which is why the finding is review-only."""
    low = name.lower()
    if len(low) < 3 or low[-1] in "ýíéáóoiyueůě" or low.endswith("ec"):
        return name
    if low[-1] == "a":
        return name[:-1] + "o"                       # Svoboda → Svobodo
    if low[-3:] in ("něk", "děk", "těk"):
        return name[:-3] + {"n": "ň", "d": "ď", "t": "ť"}[low[-3]] + "ku"   # Zdeněk → Zdeňku
    if low.endswith("ek") and len(low) > 3:
        return name[:-2] + "ku"                      # Hájek → Hájku
    if low.endswith("el"):
        return name[:-2] + "le" if low in _MOBILE_EL else name + "i"   # Havle; Marceli, Řediteli
    if low[-1] in _SOFT:
        return name + "i"                            # Kovář → Kováři
    if low[-1] in "kg" or low.endswith("ch") or (low[-1] == "h" and low[-2] in _VOWELS):
        return name + "u"                            # Novák → Nováku
    if low[-1] == "r":
        return name[:-1] + "ře" if low[-2] not in _VOWELS else name + "e"   # Petr → Petře
    if low[-1] in "ndtmpbvfl":
        return name + "e"                            # Martin → Martine, Michal → Michale
    return name                                      # -l, -s, -z, -th…: leave to the reader


# Titles and offices after "pane": "pane doktor" is never right, so the list is safe to fix.
_TITLE_VOC = {
    "doktor": "doktore", "inženýr": "inženýre", "magistr": "magistře", "profesor": "profesore",
    "docent": "docente", "ředitel": "řediteli", "předseda": "předsedo", "starosta": "starosto",
    "advokát": "advokáte", "ministr": "ministře", "prezident": "prezidente", "senátor": "senátore",
    "poslanec": "poslanče", "primátor": "primátore", "hejtman": "hejtmane", "kolega": "kolego",
    "jednatel": "jednateli", "notář": "notáři", "primář": "primáři", "místopředseda": "místopředsedo",
}
# Women's first names ending in a consonant have no vocative ending.
_FEM_CONS = {"dagmar", "ester", "karin", "miriam", "ingrid", "carmen", "nikol", "nicol", "rút", "ruth", "elen"}


# Words that may stand right before a subordinating conjunction without a comma:
# coordinating conjunctions, focusing particles and compound conjunctions
# ("i když", "jen pokud", "místo aby", "ne že", "co když").
_NO_COMMA_BEFORE = {
    "a", "i", "ani", "ale", "nebo", "anebo", "či", "než", "jako", "jak", "co", "tak",
    "jen", "jenom", "pouze", "právě", "zrovna", "hlavně", "zejména", "především",
    "zvlášť", "zvláště", "obzvlášť", "obzvláště", "až", "teprve", "už", "již", "ještě",
    "leda", "ne", "nejen", "div", "prý", "snad", "asi", "možná", "zřejmě", "nejspíš",
    "třeba", "prostě", "místo", "spíš", "spíše", "kromě", "například", "totiž", "sice",
    "pak", "no", "ať", "aniž", "takže", "přičemž",
    # "samozřejmě že", "jasně že": the comma may be left out (IJP)
    "samozřejmě", "jasně", "určitě", "rozhodně", "pochopitelně",
    "navíc", "hned", "jedině", "dokonce", "také", "taky", "rovněž", "zase", "vlastně",
    "ovšem", "však", "tedy", "speciálně",
    # IJP: "Pokaždé když přišel…", "Přirozeně že…", "natož aby…"
    "pokaždé", "vždy", "vždycky", "přirozeně", "jistě", "natož",
    # coordinating conjunctions: "neboť když…", "avšak pokud…"
    "neboť", "vždyť", "avšak", "jenže", "nicméně", "tudíž", "čili", "nýbrž",
    # "kdo kterou práci dělá", "kde který projekt je": který as a determiner;
    # "Kolik že to stojí?": že as a question particle
    "kdo", "kde", "kdy", "kam", "odkud", "proč", "jaký", "jaká", "jaké", "kolik", "kudy", "čí",
}
# "který" starts a clause when a verb form of "být" or a clitic follows
# ("výsledky které jsme slíbili"); before a noun it is a determiner
# ("vidí které kontakty"), so only these are flagged.
_CLAUSE_START = {
    "jsem", "jsi", "je", "jsme", "jste", "jsou", "byl", "byla", "bylo", "byli", "byly",
    "bude", "budou", "budeme", "budete", "se", "si", "mi", "ti", "mu", "jí", "nám", "vám",
    "jim", "ho", "ji", "nás", "vás", "mě", "tě", "by", "bych", "bys", "bychom", "byste",
}
# Prepositions before "který": "na který", "o které", "s kterým".
_PREPS = {
    "na", "do", "pro", "o", "v", "ve", "s", "se", "z", "ze", "k", "ke", "u", "od", "ode",
    "po", "za", "před", "nad", "pod", "přes", "při", "bez", "mezi", "kvůli", "podle",
    "díky", "proti", "vůči", "mimo", "během", "ohledně", "včetně", "skrz", "skrze", "dle",
    "kolem", "okolo", "vedle", "uvnitř", "vně", "podél", "naproti", "napříč", "oproti",
    "namísto", "pomocí", "prostřednictvím",
    # second word of "na základě které", "v rámci kterého", "za účelem kterého"
    "základě", "rámci", "účelem", "důsledku", "průběhu", "navzdory", "podkladě", "smyslu",
    "uprostřed", "vlivem", "důvodu", "výjimkou",
}
_CONJ = (
    "který|která|které|kterou|kterého|kterém|kterému|kterým|kterých|kterými|kteří|"
    "že|aby|abych|abys|abychom|abyste|kdyby|kdybych|kdybys|kdybychom|kdybyste|"
    "protože|pokud|jestli|jestliže|když|ačkoli|ačkoliv|přestože|jelikož|zatímco|"
    "dokud|jakmile|zda|zdali"
)
_NO_COMMA_BEFORE.update(_CONJ.split("|"))


def _comma_before(m: re.Match) -> str:
    """The finding is the word before the conjunction (the conjunction is only
    looked at), so it never collides with a fix of the conjunction itself."""
    prev, conj = m.group(1).lower(), m.group(2)
    nxt = re.match(r"\s+(\w+)", m.string[m.end(2):m.end(2) + 25])
    nxt = nxt.group(1).lower() if nxt else ""
    if prev in _NO_COMMA_BEFORE or (conj == "pokud" and nxt == "možno"):
        return m.group(0)
    before = m.string[max(0, m.start(1) - 40):m.start(1)]
    if prev == "to" and re.search(r"\ba[ \u00a0]+$", before):
        return m.group(0)                        # ", a to protože…"
    if conj.startswith("kter") and re.search(r",[ \u00a0]*(?:\w+[ \u00a0]+){0,2}$", before):
        return m.group(0)                        # "Smlouva, ve smyslu které…"
    if conj.startswith("kter") and (prev in _PREPS or not (
            nxt in _CLAUSE_START or (len(nxt) > 2 and nxt.endswith(("l", "la", "lo", "li", "ly"))))):
        return m.group(0)
    return m.group(1) + ","


# Misspellings that are never a correct Czech word: (pattern, replacement).
# Replacements may use the pattern's groups; case follows the found text.
_MISSPELLINGS = [
    (r"\bskust(e|me)\b", r"zkust\1"),                     # skuste → zkuste
    (r"\bskušen(\w*)", r"zkušen\1"),                      # skušenost → zkušenost
    (r"\bsklam(\w+)", r"zklam\1"),                        # sklamalo → zklamalo
    (r"\bspátky\b", r"zpátky"),
    (r"\bsi sebou\b", r"si s sebou"),                     # vzít si sebou → vzít si s sebou
    (r"\bzvlášt\b", r"zvlášť"),
    (r"\bmněl(\w*)", r"měl\1"),                           # mněl → měl
    (r"\bjesli\b", r"jestli"),
    (r"\batd\.\.(?!\.)", r"atd."),
    (r"\bv[yý]j[ií]m(k\w*|eč\w*)", r"výjim\1"),          # vyjímka → výjimka
    (r"\bpříjd(\w*)", r"přijd\1"),                        # příjdu → přijdu
    (r"\bpříjm(out|ěte|ete|eme|ěme|ou)\b", r"přijm\1"),   # příjmout → přijmout
    (r"\bskontrol(\w*)", r"zkontrol\1"),
    (r"\bikdyž\b", "i když"),
    (r"\bmimojiné\b", "mimo jiné"),
    (r"\b(?:nashledanou|naschledanou|na schledanou)\b", "na shledanou"),
    (r"\bkůli\b", "kvůli"),
    (r"\bzda-li\b", "zdali"),
    (r"\bstandart(n[íě]\w*)?\b", r"standard\1"),          # not "standarta" (a flag)
    (r"\bzůčast(\w+)", r"zúčast\1"),                      # zůčastnit → zúčastnit
    (r"\b(samo)?zřejmně\b", r"\1zřejmě"),
    (r"\bsoukromně\b", "soukromě"),
    (r"\bpřipoměl(\w*)", r"připomněl\1"),
    (r"\b(u|po)vědomně([ln]\w*)", r"\1vědomě\2"),        # uvědomněl → uvědoměl
    (r"\b(vý|z|prů|s|po)mně([rn]\w*)", r"\1mě\2"),      # výmněna, průmněr, smněr
    (r"\bvubec\b", "vůbec"),
    (r"\bzkrz\b", "skrz"),
    (r"\bspůsob(\w*)", r"způsob\1"),
    (r"\bspožd(\w+)", r"zpožd\1"),
    (r"\bspracov(\w+)", r"zpracov\1"),
    (r"\bspětn(\w+)", r"zpětn\1"),
    (r"\bstrat(il\w*|it)\b", r"ztrat\1"),
    (r"\bzhromážd(\w+)", r"shromážd\1"),
    (r"\bzchvál(\w+)", r"schvál\1"),
    (r"\bpřesvěč(\w+)", r"přesvědč\1"),
    (r"\bpernament(\w+)", r"permanent\1"),
    (r"\bpovinost(\w*)", r"povinnost\1"),
    (r"\bsnámi\b", "s námi"),
    (r"\bsvámi\b", "s vámi"),
    (r"\bsemnou\b", "se mnou"),
    (r"\bstebou\b", "s tebou"),
    (r"\bzapoměl(\w*)", r"zapomněl\1"),
    (r"\bvzpoměl(\w*)", r"vzpomněl\1"),
    (r"\b(\w*?)rozumně([ln]\w*)", r"\1rozumě\2"),         # nedorozumnění; not "rozumně"
    (r"\bobědn(?!í)(\w+)", r"objedn\1"),                  # obědnat → objednat; not "obědní"
]


def _inside_czech_quote(s: str, st: int) -> bool:
    return bool(re.search(f"{LDQ}[^{LDQ}{RDQ}\\n]{{0,300}}\\Z", s[max(0, st - 301):st]))


def _close_czech_quote(m: re.Match) -> str:
    """A " or ” that closes an open „ becomes “ (only the closing mark is the
    finding, so errors inside the quote are still reported). Not the " that
    closes a nested straight pair: „Napsal "ano" a…“."""
    s, st = m.string, m.start()
    seg = re.search(f"{LDQ}([^{LDQ}{RDQ}\\u201d\\n<>]{{1,300}})\\Z", s[max(0, st - 301):st])
    if seg and seg.group(1).count('"') % 2 == 0:
        return RDQ
    return m.group(0)


def _no_negation_follows(m: re.Match) -> str:
    """"je žádný" → "není žádný", unless a negated word follows
    ("měla nic neříkat", "byl nikomu neznámý" are correct)."""
    if re.match(r"(?:\s+\w+){0,2}?\s+ne(?!bo\b|ž\b)\w", m.string[m.end():m.end() + 40]):
        return m.group(0)
    verb = "není" if m.group(1).lower() == "je" else "ne" + m.group(1)
    return f"{verb} {m.group(2)}"


def _date_space(m: re.Match) -> str:
    """1.1.2025 → 1. 1. 2025; unchanged when the text uses the two-digit form 01.02.2025."""
    if re.fullmatch(r"\d\d\.\d\d\.\d{4}", m.group(0)) and re.search(
            r"\b(?:0\d\.\d\d|\d\d\.0\d)\.\d{4}\b", m.string):
        return m.group(0)
    return f"{int(m.group(1))}. {int(m.group(2))}. {m.group(3)}"


_NOT_UNIT_BEFORE = {"č", "číslo", "příloha", "přílohy", "příloze", "třída", "třídy", "třídě", "bod", "verze"}


_BYT = {"je", "jsou", "byl", "byla", "bylo", "byli", "byly", "bude", "budou", "není", "nebyl", "nebyla",
        "jsem", "jsi", "jsme", "jste", "být"}


def _after_byt(m: re.Match) -> bool:
    prev = _RE_PREV_WORD.search(m.string[max(0, m.start() - 10):m.start()])
    return bool(prev) and prev.group(1).lower() in _BYT


def _unit_space(m: re.Match) -> str:
    """100km → 100 km; but "iPhone 6s", "Redmi 9A", "příloha č. 2A", "1234/5A" are labels."""
    s, st = m.string, m.start()
    prev = _RE_PREV_WORD.search(s[max(0, st - 14):st])
    if len(m.group(2)) == 1 and (_name_before(s, st) or s[st - 1:st] == "/"
                                 or (prev and prev.group(1).lower().strip(".") in _NOT_UNIT_BEFORE)):
        return m.group(0)
    return f"{m.group(1)} {m.group(2)}"


def make_detectors() -> List[Detector]:
    D: List[Detector] = []

    # 1. ASCII straight quotes around content — suggest Czech „…“
    # Pair of straight " " with content between (avoiding multiline runaway).
    # The opening quote must not be preceded by a digit, and the content must
    # not start or end with whitespace — otherwise two inch/second marks
    # (27" … 32") get mis-paired into one "quote" spanning the text between.
    D.append(_det(
        "uvozovky", "error", "ČSN 01 6910: české uvozovky „...“",
        r'(?<!\d)"([^"\n\s](?:[^"\n]{0,78}[^"\n\s])?)"',
        lambda m: f"‚{m.group(1)}‘" if _inside_czech_quote(m.string, m.start()) else f"„{m.group(1)}“",
    ))

    # 2. Double spaces (not at line start)
    D.append(_det(
        "mezery", "error", "Dvojitá mezera – odstranit",
        r"(?<=\S)  +(?=\S)",
        lambda m: m.group(0) if "|" in (m.string[m.start() - 1], m.string[m.end()]) else " ",
    ))

    # 3. Space before sentence punctuation (.,;:!?)
    D.append(_det(
        "mezery", "error", "Mezera před interpunkcí",
        r"(?<! ) +([,.;:!?])(?=\s|$)",
        _space_before_punct,
    ))

    # 4. Missing space after comma/semicolon (before letter)
    D.append(_det(
        "mezery", "error", "Chybí mezera za interpunkcí",
        r"([,;])([A-Za-zÁ-Žá-ž])",
        lambda m: f"{m.group(1)} {m.group(2)}",
    ))

    # 5. Three dots → ellipsis
    D.append(_det(
        "vypustek", "warning", "Tři tečky → výpustek …",
        r"\.{3,}",
        lambda m: ELLIPSIS,
    ))

    # 6. "viz." → "viz" (viz is a verb form, not an abbreviation)
    D.append(_det(
        "viz", "warning", "„viz“ není zkratka – bez tečky",
        r"\bviz\.(?=\s)",
        lambda m: m.group(0).rstrip("."),  # preserves case: "Viz." -> "Viz"
        flags=re.IGNORECASE,
    ))

    # 7. Company abbreviations without spaces: s.r.o., a.s., v.o.s., k.s.
    D.append(_det(
        "zkratky_firem", "warning", "Mezery v právní formě – s. r. o., a. s., v. o. s., k. s.",
        r"\b(s\.r\.o\.|a\.s\.|v\.o\.s\.|k\.s\.|s\. r\.o\.|s\.r\. o\.|o\.p\.s\.|v\.v\.i\.|z\.s\.|s\.p\.)"
        r"|(?<=\bs )r\.o\.",                                  # spol. s r.o.
        lambda m: re.sub(r"\.\s*(?=\S)", ". ", m.group(0)),
    ))

    # 8. Date without spaces: 1.1.2025 → 1. 1. 2025
    D.append(_det(
        "datum", "error", "Mezery v datu – 1. 1. 2025",
        r"\b(\d{1,2})\. ?(\d{1,2})\. ?(\d{4})\b",           # also half-spaced 1.1. 2025
        _date_space,
        priority=3,
    ))
    # 01.01.2025 is allowed in business letters (ČSN 01 6910, two-digit form), so a question
    D.append(_det(
        "datum", "warning", "V běžném textu 1. 1. 2025; tvar 01.01.2025 připouští ČSN v úřední a obchodní korespondenci",
        r"\b(\d\d)\.(\d\d)\.(\d{4})\b",
        lambda m: m.group(0) if _date_space(m) != m.group(0)
        else f"{int(m.group(1))}. {int(m.group(2))}. {m.group(3)}",
        auto_safe=False,
        priority=3,
    ))
    # "1.1.2025-31.12.2025": more than one word on each side, so a spaced dash
    D.append(_det(
        "datum", "error", "Rozsah dat: 1. 1. 2025 – 31. 12. 2025",
        r"\b(\d{1,2})\. ?(\d{1,2})\. ?(\d{4})[ \u00a0]?[-–][ \u00a0]?(\d{1,2})\. ?(\d{1,2})\. ?(\d{4})\b",
        lambda m: m.group(0) if m.group(0).count(" ") == 6
        else "{}. {}. {} – {}. {}. {}".format(*(int(g) for g in m.groups())),
        priority=4,
    ))

    # 8b. Day number glued to a (genitive) month name: 5.května → 5. května
    # Month names are a closed list, so FP risk is low (unlike a generic
    # "digit.word" rule, which would fire on "5.bod", section refs, etc.).
    D.append(_det(
        "datum", "error", "Mezera mezi dnem a měsícem (5. května)",
        r"\b(\d{1,2})\.(ledna|února|března|dubna|května|června|"
        r"července|srpna|září|října|listopadu|prosince)\b",
        lambda m: f"{m.group(1)}. {m.group(2)}",
        priority=3,
    ))

    # 9. Temperature: 25°C → 25 °C
    D.append(_det(
        "jednotky", "error", "Mezera mezi číslem a °C/°F",
        rf"(\d)(\s?){DEG}\s?([CF])\b",                       # 25°C, 25° C
        lambda m: f"{m.group(1)}{m.group(2) or ' '}{DEG}{m.group(3)}",
    ))

    # 10. Number + unit without space: 100km, 50kg, 3km/h
    D.append(_det(
        "jednotky", "error", "Mezera mezi číslem a jednotkou",
        r"\b(\d+(?:[.,]\d+)?)(km|m|cm|mm|kg|g|mg|t|l|ml|hl|kW|MW|GW|kV|mA|Hz|kHz|MHz|GHz|Wh|kWh|MWh|GB|MB|KB|kB|TB|h|min|s|ms)\b",
        _unit_space,
    ))
    # V, A, W: also labels (třída 9A, příloha 2A) – for review
    D.append(_det(
        "jednotky", "warning", "Mezera mezi číslem a jednotkou (230 V); ověř, nejde-li o označení (třída 9A)",
        r"\b(\d+(?:[.,]\d+)?)(V|A|W)\b",
        _unit_space,
        auto_safe=False,
    ))

    # 10b. Number glued to a currency: 100Kč → 100 Kč, 50€ → 50 €
    # Kč/€/$/EUR/USD/CZK are not in the unit list above, so currency amounts
    # were previously missed. Number may carry a decimal part (3,5 € ).
    D.append(_det(
        "mena", "warning", "Mezera mezi číslem a měnou (100 Kč, 50 €)",
        r"(?<![\w.])(\d+(?:[.,]\d+)?)(Kč|CZK|EUR|USD|€|\$)(?!\w)",
        lambda m: f"{m.group(1)} {m.group(2)}",
    ))

    # 11. Percent without space: 20%v or 20%
    D.append(_det(
        "procenta", "warning", "Mezera před % (v poměru, bez mezery jen u přídavného jména: 20% sleva, ale 20 % zákazníků)",
        r"(?<!\d)(\d+)%(?=\s)",
        lambda m: f"{m.group(1)} %",
        auto_safe=False,
    ))
    # "1.místo", "3.patře" → "1. místo"
    D.append(_det(
        "mezery", "error", "Mezera za tečkou řadové číslovky (1. místo)",
        r"\b(\d{1,3})\.([a-záčďéěíňóřšťúůýž]{2,})\b(?!\.\w)",
        lambda m: m.group(0) if m.group(2) in ("png", "jpg", "jpeg", "gif", "pdf", "doc", "docx", "txt", "md",
                                               "html", "cz", "sk", "com", "org", "net", "eu", "io", "js", "py")
        else f"{m.group(1)}. {m.group(2)}",
    ))
    # "15.-17. května" → "15.–17. května"; "Po-Pá" → "Po–Pá"
    D.append(_det(
        "rozsah", "error", "Rozsah s pomlčkou (15.–17. května, Po–Pá)",
        r"\b(\d{1,2}\.)[ \u00a0]?-[ \u00a0]?(\d{1,2}\.)|\b(Po|Út|St|Čt|Pá|So|Ne)-(Po|Út|St|Čt|Pá|So|Ne)\b",
        lambda m: f"{m.group(1)}{NDASH}{m.group(2)}" if m.group(1) else f"{m.group(3)}{NDASH}{m.group(4)}",
    ))
    # months and days are lower case: "1. Ledna", "v Pondělí"
    D.append(_det(
        "velka_pismena", "error", "Měsíce a dny se píší malým písmenem",
        r"(?<=\d\.[ \u00a0])(Ledna|Února|Března|Dubna|Května|Června|Července|Srpna|Září|Října|Listopadu|Prosince)\b"
        r"|(?<=\b[vV] )(Pondělí|Úterý|Středu|Čtvrtek|Pátek|Sobotu|Neděli)\b"
        r"|(?<=\b[vV]e )(Středu|Čtvrtek)\b",
        lambda m: m.group(0).lower(),
    ))
    D.append(_det(
        "mena", "error", "Koruna se zkracuje Kč",
        r"(?<=\d[ \u00a0])kč\b",
        lambda m: "Kč",
    ))
    # "490,- Kč" → "490 Kč"; a bare "490,-" → "490 Kč" for review
    D.append(_det(
        "mena", "error", "Celé částky: 490 Kč, nebo 490,– Kč (pomlčka, ne spojovník)",
        r"(?<![\d.])(\d{1,3}(?:\.\d{3})+|\d+),-(?:(?=Kč\b)|(?![\w-]))",
        lambda m: m.group(1).replace(".", NBSP) + f",{NDASH}" + (" " if m.string[m.end():m.end() + 1] == "K" else ""),
        priority=4,
    ))
    # "činí 20%." — before punctuation it is always the noun use, so always spaced.
    D.append(_det(
        "mezery", "error", "Mezera před % (20 %)",
        r"(?<![\d,])(\d+(?:,\d+)?)%(?=[.,;:!?)\n]|\Z)",
        lambda m: m.group(0) if _after_byt(m) else f"{m.group(1)} %",
    ))
    D.append(_det(
        "procenta", "warning", "Mezera před % (20 %); bez mezery jen ve významu stoprocentní (Je to 100%.)",
        r"(?<![\d,])(\d+(?:,\d+)?)%(?=[.,;:!?)\n]|\Z)",
        lambda m: f"{m.group(1)} %" if _after_byt(m) else m.group(0),
        auto_safe=False,
    ))

    # 12. Range with hyphen: 1990-2000 → 1990–2000 (en dash, no spaces)
    # Guard: must be a LONE pair. Reject if part of a longer hyphen chain
    # (phone 800-123-456, ISBN 978-80-7261-095-4) via the [\d-] look-around.
    # auto_safe=False: a bare "N-M" can also be subtraction (100-20) or a
    # sports score (21-19), which the surface form cannot disambiguate — so it
    # is surfaced for the semantic layer / human, never auto-applied.
    D.append(_det(
        "rozsah", "warning", "Rozsah s pomlčkou (–), ne se spojovníkem (-); ověř, nejde-li o odčítání nebo skóre",
        r"(?<![\w/-])(\d{1,4})-(\d{1,4})(?![\d-])",
        # not an ISSN (0037-7031) or an ISBN/ISSN tail; one-digit "5-10" only when it rises (not a score 2-1)
        lambda m: m.group(0) if (len(m.group(1)) == 4 and m.group(1)[0] == "0") or re.search(
            r"IS[BS]N:?\s*$", m.string[max(0, m.start() - 8):m.start()])
        or (min(len(m.group(1)), len(m.group(2))) == 1 and int(m.group(1)) >= int(m.group(2)))
        else f"{m.group(1)}{NDASH}{m.group(2)}",
        auto_safe=False,
        priority=3,
    ))

    # 13. Thousands grouped with dot: 1.000.000 → 1 000 000
    # (?!\.\d) stops it claiming an IP-address prefix like 192.168(.1.1).
    D.append(_det(
        "tisice", "error", "Tisíce oddělujeme nezlom. mezerou, ne tečkou",
        r"\b([1-9]\d{0,2})(?:\.(\d{3}))+\b(?!\.\d)",          # not 0.125
        # four groups of 0–255 without leading zeros is an IP address
        lambda m: m.group(0) if m.group(0).count(".") == 1 or (lambda p: len(p) == 4 and all(
            int(x) <= 255 and (x == "0" or x[0] != "0") for x in p))(m.group(0).split("."))
        else m.group(0).replace(".", NBSP),
        priority=3,
    ))
    # "1.500" / "3.141": thousands (1 500) or a decimal (3,141) – only the reader knows
    D.append(_det(
        "tisice", "warning", "Tečka ve skupině tří číslic: tisíce (1 500), nebo desetinné číslo (3,141)?",
        r"(?<![\d.])([1-9]\d{0,2})\.(\d{3})\b(?![.,]?\d)",
        lambda m: m.group(0) if _numbering(m.string, m.start(), m.end()) else f"{m.group(1)}{NBSP}{m.group(2)}",
        auto_safe=False,
        priority=3,
    ))

    # 14. Decimal dot in number context — 3.14 (warn, could be version)
    # - look-behind rejects a preceding dot, so "2.3" inside "1.2.3" is skipped
    # - _decimal_replace skips "Python 3.14"-style version contexts
    # - priority 1 → suppressed when it overlaps a date / thousands span
    D.append(_det(
        "cisla", "warning", "Desetinné číslo s tečkou – v češtině desetinná čárka (může jít o verzi softwaru, ověř)",
        r"(?<![A-Za-z\d.])(\d+)\.(\d+)(?!\d|\.\d)",   # "0.125." at sentence end too
        _decimal_replace,
        auto_safe=False,
        priority=1,
    ))

    # 15. Numeric ordinals with hyphen suffix: 21-tém, 5-tého
    D.append(_det(
        "cislovky", "error", "Číslovky s tečkou, ne s pomlčkou a koncovkou (5. místo „5-tého“)",
        r"\b(\d+)-((?:t|h|n|m|sm)(?:ý|á|é|í|ého|ém|ému|ým|ou|ých|ými)|tě|ty|tem|ta)\b",
        lambda m: f"{m.group(1)}.",
        priority=3,
    ))
    # "14-ti dnů" is a cardinal: 14 dnů; in a compound 5hvězdičkový. Review: which one.
    D.append(_det(
        "cislovky", "warning", "Základní číslovka bez koncovky (14 dnů); ve složenině bez spojovníku (5hvězdičkový)",
        r"\b(\d+)-?ti\b",
        lambda m: m.group(1),
        auto_safe=False,
        priority=3,
    ))
    # "3-letý", "2-násobný", "3-krát" → 3letý, 2násobný, 3krát (IJP)
    D.append(_det(
        "cislovky", "error", "Číslice a přípona bez spojovníku (3letý, 2násobný, 3krát)",
        r"\b(\d+)-(?:ti)?(let(?:ý|á|é|í|ou|ého|ém|ému|ým|ých|ými)|krát|(?:násob|procent|hodinov|minutov|"
        r"denn|týdenn|měsíčn|ročn|členn|patrov|pokojov|stupňov|kilometrov|metrov|litrov|tunov|místn)\w+)\b",
        lambda m: f"{m.group(1)}{m.group(2)}",
        priority=3,
    ))

    # 16. NBSP after single-letter prepositions
    def _nbsp_prep(m):
        return f"{m.group(1)}{NBSP}{m.group(2)}"
    D.append(_det(
        "nezlom_mezera", "info", "Nezlomitelná mezera za jednopísmennou předložkou",
        r"(?<![A-Za-zÁ-Žá-ž])([aiAIkKoOsSuUvVzZ])\u0020(?=[A-ZÁ-Ža-zá-ž])",
        lambda m: f"{m.group(1)}{NBSP}",
        auto_safe=False,  # only auto in .docx; plain text users may not want invisible chars
    ))

    # 17. Multiplication sign vs. letter x in numerical context
    D.append(_det(
        "matematika", "info", "Násobení používá ×, ne písmeno x",
        r"(?<!\d)(\d+)\s?x\s?(\d+)",
        lambda m: f"{m.group(1)} {TIMES} {m.group(2)}",
        auto_safe=False,
        priority=1,
    ))

    # ──────────────────────────────────────────────────────────────────
    # Legal typography
    # ──────────────────────────────────────────────────────────────────

    # 18. § without space: §123 → § 123
    D.append(_det(
        "pravni_paragraf", "error", "Mezera za § (§ 123)",
        r"§(\d+)",
        lambda m: f"§ {m.group(1)}",
        priority=3,
    ))

    # 19. odst./písm./čl. without space
    D.append(_det(
        "pravni_zkratky", "error", "Mezera za odst./písm./čl.",
        r"\b(odst|písm|čl)\.(\d|[a-z]\)|[IVXL]+\b)",
        lambda m: f"{m.group(1)}. {m.group(2)}",
        flags=re.IGNORECASE,                                   # Čl.3, Odst.2
        priority=3,
    ))

    # 20. č.j., sp.zn., zák.č. without spaces inside
    D.append(_det(
        "pravni_zkratky", "error", "Mezery uvnitř č. j., sp. zn., zák. č.",
        r"(?:^|(?<=[\s(]))(č\.j\.|sp\.zn\.|zák\.č\.|spzn\.|o\.s\.ř\.|s\.ř\.s\.|tr\.ř\.|p\.č\.|k\.ú\.|č\.p\.|č\.ev\.)(?=[\s:,;)]|$)"
        r"|\bspol\.s(?= r)",
        lambda m: "sp. zn." if m.group(0).lower() == "spzn." else re.sub(r"\.(?=\S)", ". ", m.group(0)),
        flags=re.IGNORECASE,                                   # Č.j. at sentence start
        priority=3,
    ))

    # 21. Sbírka without space: 262/2006Sb. → 262/2006 Sb.
    D.append(_det(
        "pravni_sbirka", "error", "Mezera před Sb. (262/2006 Sb.)",
        r"(\d+/\d{4}) ?Sb\.?(?=[\s,;)]|$)",                     # 262/2006Sb., 262/2006 Sb,
        lambda m: f"{m.group(1)} Sb.",
        priority=3,
    ))

    # 22. Judicature without spaces: 30Cdo123/2024 → 30 Cdo 123/2024
    D.append(_det(
        "pravni_judikatura", "error", "Mezery v citaci judikátu (30 Cdo 123/2024)",
        r"\b(\d{1,3})(Cdo|Co|Tdo|Odo|Aps|Ads|Afs|Azs|As|Ao|Ars|Cz|Cmo|Cmrs|Ico|Konf|Ksz|Nd|NS|Ntn|Pl|Plsn|Pst|Rt|Skno|St|Sst|Tcu|To|Tpjn|Tvo|Ud|Ze|Zk|Zp)[ \u00a0]?(\d+)/(\d{4})\b",
        lambda m: f"{m.group(1)} {m.group(2)} {m.group(3)}/{m.group(4)}",
        priority=3,
    ))

    # ──────────────────────────────────────────────────────────────────
    # Bibliography
    # ──────────────────────────────────────────────────────────────────

    # 23. s.10 / str.10 / roč.5 / č.3 (citation shortcuts without space)
    D.append(_det(
        "bibliografie", "warning", "Mezera za zkratkami citací (s. 10, str. 10, roč. 5, č. 3)",
        r"\b(s|str|roč|č|sv|díl)\.(\d)",
        lambda m: f"{m.group(1)}. {m.group(2)}",
    ))

    # 24. In:Sborník → In: Sborník
    D.append(_det(
        "bibliografie", "warning", "Mezera za „In:“ v citaci",
        r"\bIn:([A-ZÁ-Ž])",
        lambda m: f"In: {m.group(1)}",
    ))

    # ──────────────────────────────────────────────────────────────────
    # Email & correspondence
    # ──────────────────────────────────────────────────────────────────

    # 25. "Dobrý den pane/paní X" without comma after the greeting.
    # ONLY true greetings take a comma before the following address.
    # Adjectival openers ("Vážený pane Nováku,") do NOT — they were
    # previously mis-flagged here, so they are intentionally excluded.
    # The (?!...) guard excludes a directly-governed object pronoun: in
    # "Zdravím Vás" / "Zdravím Tě" the greeting verb takes its object with no
    # comma, so those must not be flagged (while "Zdravím Václave" still is).
    D.append(_det(
        "osloveni", "warning", "Za pozdravem („Dobrý den“) následuje čárka, pak oslovení",
        r"\b(Dobrý den|Dobrý večer|Dobré ráno) "
        rf"(?!(?:Vás|Vámi|Vám|Vy|Tě|Tebe|Ti|Tobě)\b)(?:([Pp]ane) ([{UP}][{LO}]+)\b|([Pp]an[íe]|[{UP}]))",
        # "Dobrý den pane Svoboda" gets one fix with the vocative too, so the
        # two suggestions don't overlap and get skipped by apply_fixes.
        lambda m: (f"{m.group(1)}, {m.group(2)} {_vocative(m.group(3))}" if m.group(2)
                   else f"{m.group(1)}, {m.group(4)}"),
        auto_safe=False,
        priority=3,
    ))

    # 26. Nominative instead of vocative: "pane Novák" → "pane Nováku"
    # Warning only — can't auto-fix safely (foreign names stay nominative).
    D.append(_det(
        "vokativ", "warning", "5. pád v oslovení – „pane doktore“",
        rf"\b([Pp]ane)([ \u00a0])({'|'.join(_TITLE_VOC)})\b",
        lambda m: f"{m.group(1)}{m.group(2)}{_TITLE_VOC[m.group(3)]}",
        auto_safe=False,
    ))
    D.append(_det(
        "vokativ", "warning", "5. pád v oslovení – „paní ředitelko“",
        r"\b((?:[Vv]ážená|[Mm]ilá|[Dd]obrý den,?)[ \u00a0]paní[ \u00a0]\w+k)a\b(?=[ \u00a0]*(?:[,!\n]|\Z))",
        lambda m: f"{m.group(1)}o",
        auto_safe=False,
        priority=3,
    ))
    # "Ahoj Petr," "Milý Tomáš," "Dobrý den, Honza," at the start of a line
    D.append(_det(
        "vokativ", "warning", "5. pád v oslovení – „Ahoj Petře“",
        rf"(?m)^([ \t]*(?:Ahoj|Čau|Nazdar|Zdravím|Milý|Milá|Dobrý den),?[ \u00a0])([{UP}][{LO}]+)(?=[ \t]*(?:[,!]|$))",
        lambda m: m.group(0) if m.group(2).lower() in _FEM_CONS else f"{m.group(1)}{_vocative(m.group(2))}",
        auto_safe=False,
    ))
    D.append(_det(
        "vokativ", "warning", "5. pád (vokativ) v oslovení – „pane Nováku“",
        rf"\b([Pp]ane)([ \u00a0])([{UP}][{LO}]+)\b",
        lambda m: m.group(0) if m.group(3) in _TITLES                       # pane Mgr. Nováku
        else f"{m.group(1)}{m.group(2)}{_vocative(m.group(3))}",
        auto_safe=False,
    ))
    # "Vážený pan Novák," as the salutation line → "Vážený pane Nováku,"
    D.append(_det(
        "vokativ", "warning", "Oslovení v 5. pádě – „Vážený pane Nováku“",
        rf"(?m)^([ \t]*(?:Vážený|Milý)) pan ([{UP}][{LO}]+)\b(?=[ \t]*(?:[,!]|$))",
        lambda m: f"{m.group(1)} pane {_vocative(m.group(2))}",
        auto_safe=False,
        priority=3,
    ))
    # "Dobrý den, Pane Nováku" — pane/paní in an address is lower case
    D.append(_det(
        "osloveni", "warning", "V oslovení se „pane/paní“ píše malým písmenem",
        r"\b(Dobrý den|Dobrý večer|Dobré ráno|[Vv]ážen[ýá]|[Mm]il[ýá]),?[ \u00a0]+(Pane|Paní)\b",
        lambda m: m.group(0)[:-len(m.group(2))] + m.group(2).lower(),
        auto_safe=False,
    ))
    # "S pozdravem," — no comma after the closing formula
    D.append(_det(
        "dopis", "error", "Za „S pozdravem“ se čárka nepíše",
        r"(?m)^([ \t]*(?:S (?:přátelským |srdečným )?pozdravem|Se srdečným pozdravem|S úctou|S díky)),[ \t]*$",
        lambda m: m.group(1),
    ))

    # ──────────────────────────────────────────────────────────────────
    # Web / HTML
    # ──────────────────────────────────────────────────────────────────

    # 27. &nbsp ; → &nbsp; (HTML entity broken by space)
    D.append(_det(
        "html_entita", "error", "HTML entita bez mezery (&nbsp;)",
        r"&(nbsp|amp|lt|gt|quot|hellip|mdash|ndash|laquo|raquo|bdquo|ldquo) ;",
        lambda m: f"&{m.group(1)};",
        priority=3,
    ))

    # ──────────────────────────────────────────────────────────────────
    # Grammar shortcuts
    # ──────────────────────────────────────────────────────────────────

    # 28. Wrong conditional forms (case-insensitive for sentence-start)
    D.append(_det(
        "kondicional", "error", "Spisovný kondicionál – bychom, byste, kdybychom, abyste",
        # (a|kdy)by + jsem/jsi/jsme/jste, apart or together: aby jsme, kdybysme, by jsi
        r"\b((?:a|kdy)?by)[ \u00a0]?(j?sme|j?ste|jsi|jsem)\b",
        lambda m: m.group(1) + {"sme": "chom", "jsme": "chom", "ste": "ste", "jste": "ste",
                                "jsi": "s", "jsem": "ch"}[m.group(2).lower()],
        flags=re.IGNORECASE,
    ))

    # 29. Nonstandard verb forms: já sem / ty seš / my sme
    D.append(_det(
        "nespisovne", "warning", "Nespisovný tvar – já jsem, ty jsi, my jsme",
        # not "já sem": "sem" is also "here" (já sem chodím)
        r"\b(ty seš|my sme|vy ste)\b",
        lambda m: _keep_case(m.group(1), {
            "ty seš": "ty jsi", "my sme": "my jsme", "vy ste": "vy jste",
        }[m.group(1).lower()]),
        flags=re.IGNORECASE,
        auto_safe=False,  # may be intentional in dialogue
    ))

    # 30. Double negative heuristic: "je žádný" / "mám nic"
    D.append(_det(
        "dvojity_zapor", "warning", "Dvojí zápor – „je žádný“ / „mám nic“ zní jako pozitivní; pravidlo: záporné sloveso + záporný výraz",
        r"\b(je|jsou|byl|byla|bylo|byli|byly|má|mají|měl|měla|měli)\s+(žádný|žádná|žádné|žádní|žádných|žádnému|žádném|nic|nikdo|nikomu)\b",
        _no_negation_follows,
        auto_safe=False,  # heuristic — risk of FP in fixed phrases
    ))

    # 31. Capitalised "Vy" / "Vás" in formal correspondence (info only — both correct)
    # — skipped, no auto-fix; users vary intentionally.

    # 32. Stray space before parenthesis content " (" actually correct — skip.
    # But: ")word" without space — flag.
    D.append(_det(
        "mezery", "error", "Mezera za zavírací závorkou",
        r"\)([A-Za-zÁ-Žá-ž])",
        # not letters in brackets inside a word: Pod(s)kalský, (ne)spokojenost
        lambda m: m.group(0) if re.search(r"(?:[A-Za-zÁ-Žá-ž]\([^\s()]*|\([A-Za-zÁ-Žá-ž]{1,5})$",
                                          m.string[max(0, m.start() - 30):m.start()])
        else f") {m.group(1)}",
    ))

    # 33. "X st." (street/century shortcut) — keep simple: nothing here, but
    # spacing "tzv." / "atd." with following capital should have space.
    D.append(_det(
        "zkratky", "warning", "Mezera za zkratkami tzv., atd., apod., resp., např., tj.",
        r"\b(tzv|atd|apod|resp|např|tj)\.(?=[A-ZÁ-Ža-zá-ž])",
        lambda m: f"{m.group(1)}. ",
    ))
    # "## Úvod." – no full stop after a heading (not after an abbreviation or "Kapitola 1.")
    D.append(_det(
        "nadpis", "error", "Za nadpisem se tečka nepíše",
        r"(?m)^(#{1,6}[ \t]+[^\n]*?(\S+))\.[ \t]*$",
        lambda m: m.group(0) if (len(m.group(2)) <= 3 or "." in m.group(2) or m.group(2)[-1].isdigit())
        else m.group(1),
    ))
    # " – " → " – ": the Czech sentence dash is the en dash (readers also tie — to AI)
    D.append(_det(
        "pomlcka", "warning", "Větná pomlčka: v české sazbě „ – “; dlouhá „—“ je vzácná a čtenáři ji spojují s AI",
        r"(?<=[^\s—|])[ \u00a0]—[ \u00a0](?=[^\s|])",
        # not in fiction dialogue ("— Kam jdeš? — zeptala se.")
        lambda m: m.group(0) if (lambda ls: re.match(r"[ \t]*[—–]", m.string[ls:ls + 40]))(
            (lambda r: r + 1 if r >= 0 or m.start() <= 2000 else m.end())(
                m.string.rfind("\n", max(0, m.start() - 2000), m.start())))
        else m.group(0)[0] + NDASH + m.group(0)[-1],
        auto_safe=False,
    ))
    # "česko - anglický" → "česko-anglický": a compound adjective takes a bare hyphen
    D.append(_det(
        "pomlcka", "warning", "Složené přídavné jméno se spojovníkem bez mezer (česko-anglický)",
        r"\b([a-záčďéěíňóřšťúůýž]+o)[ \u00a0]-[ \u00a0]([a-záčďéěíňóřšťúůýž]+(?:ý|á|é|í|ého|ému|ým|ých|ými|ou))\b",
        lambda m: f"{m.group(1)}-{m.group(2)}",
        auto_safe=False,
        priority=3,
    ))
    # ,,ano'' → „ano“; a doubled comma → one
    D.append(_det(
        "uvozovky", "error", "Uvozovky „…“, ne dvě čárky a apostrofy",
        r",,([^,\n]{1,200}?)(?:''|“|\")",
        lambda m: f"{LDQ}{m.group(1)}{RDQ}",
        priority=4,
    ))
    D.append(_det(
        "mezery", "error", "Zdvojená čárka",
        r"(?<!,),,(?!,)",
        lambda m: ", " if m.string[m.end():m.end() + 1].isalpha() else ",",
        priority=3,
    ))
    D.append(_det(
        "mezery", "warning", "Dvě tečky na konci věty: jedna, nebo výpustek (…)",
        rf"(?<=[{LO}])\.\.(?=\s|\Z)",
        lambda m: ".",
        auto_safe=False,
    ))
    D.append(_det(
        "velka_pismena", "error", "Vánoce, Velikonoce a Česká republika se píší s velkým písmenem",
        r"\b(?:vánoc(?:e|ích|ům|emi)?|velikonoc(?:e|ích|ům|emi)?|česk(?:á|é|ou)(?=[ \u00a0]republi[kc]))\b",
        lambda m: m.group(0)[0].upper() + m.group(0)[1:],
    ))
    D.append(_det(
        "zkratky", "warning", "Zkratky tj., aj., tzv. – s tečkou na konci, bez tečky uvnitř",
        r"\b(t\.j\.|a\.j\.|tzv(?=[ \u00a0]))",
        lambda m: {"t.j.": "tj.", "a.j.": "aj.", "tzv": "tzv."}[m.group(1).lower()],
    ))

    # 34. Missing space after a full stop, ! or ? before a capital: "končí.Další"
    D.append(_det(
        "mezery", "error", "Chybí mezera za tečkou na konci věty",
        rf"\b(\w*[{LO}])([.!?])([{UP}]\w*)",
        # not "Ph.D.", "Mall.TV", "Console.WriteLine": the next word must read as a word
        lambda m: (f"{m.group(1)}{m.group(2)} {m.group(3)}"
                   if len(m.group(3)) > 1 and m.group(3)[1:].islower()
                   and not (m.group(1)[:1].isupper() and (m.group(1) + m.group(3)).isascii())
                   else m.group(0)),
    ))

    # 35. Space inside parentheses: "( text )" – not after a smiley ":( "
    D.append(_det(
        "mezery", "error", "Mezera uvnitř závorky",
        r"(?<![:;])\( +(?=\S)",
        lambda m: "(",
    ))
    D.append(_det(
        "mezery", "error", "Mezera uvnitř závorky",
        r"(?<=[\w.!?“\"%]) +\)",   # not a placeholder like "(† )"
        lambda m: ")",
    ))

    # 36. Hyphen (or --) between words where a dash is meant.
    # Digits on both sides may be subtraction (5 - 3), so those are left alone.
    D.append(_det(
        "pomlcka", "warning", "Pomlčka (–), ne spojovník (-)",
        r"(?<=[\w.,;:!?)“\"])[ \u00a0]--?[ \u00a0](?=[\w(„\"])",
        # not subtraction (5 - 3), not "je - li" (je-li), not "Frýdku - Místku" (official names
        # vary); the spaces are kept as typed
        lambda m: m.group(0) if (m.string[m.start() - 1].isdigit() and m.string[m.end()].isdigit())
        or re.match(r"li\b", m.string[m.end():m.end() + 3])
        or (re.search(r"\b[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]\w*$", m.string[max(0, m.start() - 30):m.start()])
            and m.string[m.end():m.end() + 1].isupper())
        else m.group(0)[0] + NDASH + m.group(0)[-1],
    ))

    # 37. Czech opening quote closed with " or ” (Word in an English locale)
    D.append(_det(
        "uvozovky", "error", "ČSN 01 6910: české uvozovky „...“",
        r'(?<=\S)["\u201d](?![\w„])',
        _close_czech_quote,
        priority=3,
    ))
    # „ text“ — no space after the opening quote
    D.append(_det(
        "uvozovky", "error", "Za otevírací uvozovkou se mezera nepíše",
        rf"{LDQ}[ \u00a0]+(?=\S)",
        lambda m: LDQ,
    ))
    # English “…” in Czech text — review only, an English passage keeps them.
    D.append(_det(
        "uvozovky", "warning", "Anglické uvozovky “…” – v českém textu „…“",
        rf'{RDQ}([^{LDQ}{RDQ}\u201d"\n<>]{{1,300}})\u201d',
        lambda m: f"{LDQ}{m.group(1)}{RDQ}",
        auto_safe=False,
    ))

    # 38. Closed list of misspellings that are never a correct word.
    for pattern, repl in _MISSPELLINGS:
        D.append(_det(
            "pravopis", "error", "Častá pravopisná chyba",
            pattern,
            lambda m, r=repl: _keep_case(m.group(0), m.expand(r)),
            flags=re.IGNORECASE,
        ))

    # 39. mě/mně where the preposition decides the case:
    # dative/locative (k, kvůli, díky, proti, při) → mně; genitive/accusative → mě.
    D.append(_det(
        "me_mne", "error", "Po předložce k, kvůli, díky, proti, vůči, při je 3./6. pád – mně",
        r"\b(k|ke|kvůli|díky|proti|vůči|naproti|při|po)(\s+)(mě)\b",
        # "k mě" → "ke mně": before mně the preposition takes its vowel
        lambda m: f"{m.group(1)}{_keep_case(m.group(1)[-1], 'e') if m.group(1).lower() == 'k' else ''}"
                  f"{m.group(2)}{_keep_case(m.group(3), 'mně')}",
        flags=re.IGNORECASE,
    ))
    # "Mě se to líbí", "Mě to nevadí" → Mně (komu se líbí; not "Mě se nikdo neptal")
    D.append(_det(
        "me_mne", "error", "Komu se líbí, vadí, zdá – 3. pád mně",
        r"\b(mě)(?=[ \u00a0]+(?:se[ \u00a0]+)?(?:\w+[ \u00a0]+){0,2}?(?:ne)?(?:líbí|líbil[aoiy]?|vadí|vadil[aoiy]?|zdá|zdál[aoiy]?|chutná|chutnal[aoiy]?)\b)",
        lambda m: _keep_case(m.group(1), "mně"),
        flags=re.IGNORECASE,
    ))
    # ozvat se / sdělit komu → mně
    D.append(_det(
        "me_mne", "error", "Ozvat se, sdělit komu – 3. pád mně (nebo mi)",
        # verb forms only: "sdělení mě překvapilo", "ozvěna mě" are right
        r"\b((?:ozv(?:at|al[aoiy]?|ete|ěte|eme|ěme|i|ou|u|eš|e)|sděl(?:il[aoiy]?|it|te|íte|í|íme|uj\w*))"
        r"(?:[ \u00a0]se)?)([ \u00a0])(mě)\b",
        lambda m: f"{m.group(1)}{m.group(2)}{_keep_case(m.group(3), 'mně')}",
        flags=re.IGNORECASE,
    ))
    # "pro Vaší firmu" → "pro Vaši firmu": pro/přes take the accusative
    D.append(_det(
        "pady_zajmen", "error", "Po pro/přes je 4. pád – Vaši, naši",
        r"\b(pro|přes|přese|skrz|skrze)([ \u00a0]+)([VvNn]aší)\b",
        lambda m: f"{m.group(1)}{m.group(2)}{m.group(3)[:-1]}{_keep_case(m.group(3)[-1], 'i')}",
        flags=re.IGNORECASE,
    ))
    # "děkujeme za Vaší nabídku" → "Vaši": thanks for something is the accusative
    D.append(_det(
        "pady_zajmen", "warning", "Děkovat za co – 4. pád Vaši, naši",
        r"\b((?:děkuj|poděkov)\w*(?:[ \u00a0]+\w+){0,2}[ \u00a0]+za[ \u00a0]+)([VvNn]aší)\b",
        lambda m: f"{m.group(1)}{m.group(2)[:-1]}{_keep_case(m.group(2)[-1], 'i')}",
        flags=re.IGNORECASE,
        auto_safe=False,
    ))
    D.append(_det(
        "me_mne", "error", "Po předložce u, od, do, bez, kromě, podle, z, pro, přes, za je 2./4. pád – mě",
        r"\b(u|od|ode|do|bez|beze|kromě|podle|z|ze|vedle|kolem|okolo|pro|přes|přese|mimo|za)(\s+)(mně)\b",
        lambda m: f"{m.group(1)}{_keep_case(m.group(1)[-1], 'e') if m.group(1).lower() == 'z' else ''}"
                  f"{m.group(2)}{_keep_case(m.group(3), 'mě')}",
        flags=re.IGNORECASE,
    ))

    # "Dejte mě vědět", "chybí mě" → mi: verbs that take the dative
    D.append(_det(
        "me_mne", "warning", "Komu? – 3. pád mi (nebo mně)",
        r"\b((?:dej|dejte|dáte|dal[aiy]?|dám)(?=[ \u00a0]mě[ \u00a0](?:prosím[ \u00a0])?(?:vědět|pokoj|šanci|najevo))"
        r"|(?:ne)?(?:líbí|hodí|zdá)[ \u00a0]se|(?:ne)?(?:chybí|patří|vyhovuje|říkej(?:te)?|řekn(?:i|ěte|ete|eš|e)|řekl[aiy]?|řekněte"
        r"|napiš(?:te)?|napíš(?:ete|eš|e)|napsal[aiy]?|poraď(?:te)?|porad(?:í|íte|il[aiy]?)|vysvětl(?:i|ete|ěte|il[aiy]?)"
        r"|pomoz(?:te)?|pomůž(?:e|ete|eš|ou)|pomohl[aiy]?|zavolej(?:te)?|odpov(?:ěz|ězte|ěděl[aiy]?)))[ \u00a0](mě)\b",
        lambda m: f"{m.group(0)[:-len(m.group(2))]}{_keep_case(m.group(2), 'mi')}",
        flags=re.IGNORECASE,
        auto_safe=False,
    ))
    # "zajímá mně", "mně to baví" → mě: verbs that take the accusative
    _acc = (r"(?:ne)?(?:zajím(?:á|al[aoiy]?)|bav(?:í|il[aoiy]?)|těš(?:í|il[aoiy]?)|mrz(?:í|el[aoiy]?)"
            r"|překvap(?:í|il[aoiy]?)|potěš(?:í|il[aoiy]?)|bol(?:í|el[aoiy]?)|nud(?:í|il[aoiy]?)|štve|štval[aoiy]?)")
    D.append(_det(
        "me_mne", "warning", "Koho, co? – 4. pád mě",
        rf"\b({_acc}[ \u00a0])mně\b|\bmně((?:[ \u00a0](?:to|moc|velmi|hodně|ale|také|už))*[ \u00a0]{_acc})\b",
        lambda m: f"{m.group(1)}mě" if m.group(1) else _keep_case(m.group(0)[:3], "mě") + m.group(2),
        flags=re.IGNORECASE,
        auto_safe=False,
    ))
    # "Všichni pojištěnci by měly" → "měli"; a noun in -ly (podíly) has no form in -li
    D.append(_det(
        "shoda", "warning", "Shoda: všichni, kteří, tito… mají přísudek s -i",
        r"\b(?:všichni|kteří|tito|někteří|mnozí)\b[^.,;:!?()\n]{1,60}?\b(\w+l)y\b",
        lambda m: m.group(0)[:-1] + "i" if spell.known(m.group(1).lower() + "i") else m.group(0),
        flags=re.IGNORECASE, auto_safe=False,
    ))
    # "zdravé záda", "velké data": neuter nouns in the plural take -á
    D.append(_det(
        "shoda", "warning", "Shoda: záda, data, ústa… jsou střední rod, množné číslo – zdravá záda",
        r"\b(\w+)é(?= (?:záda|ústa|vrata|kamna|játra|prsa|data|média|léta)\b)",
        lambda m: m.group(1) + "á",
        auto_safe=False,
    ))
    # "Vaší návštěvu" → "Vaši": a feminine noun in -u is always the accusative
    D.append(_det(
        "pady_zajmen", "warning", "4. pád – Vaši, naši, svoji (Vaši návštěvu)",
        rf"\b(vaší|naší|svojí|tvojí|mojí)(?=[ \u00a0][{LO}]{{2,}}(?<!o)u\b)",
        lambda m: m.group(1)[:-1] + _keep_case(m.group(1)[-1], "i"),
        flags=re.IGNORECASE,
        auto_safe=False,
        priority=1,
    ))

    # 40. The same word twice in a row on one line: "do do", "vám vám".
    # Excludes words that are correctly doubled (je je třeba, se se sestrou, tak tak).
    _doubled_ok = {"je", "se", "to", "tak", "už", "jen", "ještě", "dál", "dále", "pomalu",
                   "honem", "rychle", "no", "ne", "ano", "jo", "pa", "bla", "ha", "haha",
                   "hm", "ťuk", "haf", "cink", "tik", "hop", "hip", "ham", "bum", "buch",
                   "mňam", "ach", "oh", "ó", "ti", "ty"}
    D.append(_det(
        "zdvojene_slovo", "warning", "Zdvojené slovo",
        # case-sensitive, and not names (Bora Bora, skupiny A a B)
        r"(?<!&)\b([A-Za-zÁ-Žá-ž]+)[ \t\u00a0]+\1\b",
        lambda m: m.group(0) if m.group(1).lower() in _doubled_ok or m.group(1)[0].isupper()
        else m.group(1),
        auto_safe=False,
    ))

    # 41. No comma before a subordinating conjunction: "výsledky které", "Myslím že".
    # Review only: the reader confirms it is a clause and not a fixed phrase.
    D.append(_det(
        "carky", "warning", "Čárka před vedlejší větou (který, že, aby, protože, pokud, když…)",
        rf"\b([A-Za-zÁ-Žá-ž]+)(?=[ \u00a0]({_CONJ})\b)",
        _comma_before,
        auto_safe=False,
        priority=1,
    ))
    # "Dům ve kterém bydlím": the comma goes before the preposition
    D.append(_det(
        "carky", "warning", "Čárka před vedlejší větou (ve kterém, o které, s nímž…)",
        rf"\b([A-Za-zÁ-Žá-ž]+)(?=[ \u00a0](?:{'|'.join(sorted(_PREPS, key=len, reverse=True))})[ \u00a0]"
        r"(?:kter(?:ého|ém|ému|ou|ých|ým|ými|é|ý)|n[ěí]mž|níž|nichž|nimiž|něhož|jehož)\b)",
        lambda m: m.group(0) if m.group(1).lower() in _NO_COMMA_BEFORE | _PREPS
        or re.search(r",[ \u00a0]*(?:\w+[ \u00a0]+){0,2}$", m.string[max(0, m.start() - 40):m.start()])
        else m.group(1) + ",",
        auto_safe=False,
        priority=1,
    ))
    # "Nevím kdy přijde": a question word after a verb of knowing or asking
    D.append(_det(
        "carky", "warning", "Čárka před vedlejší větou (nevím, kdy…)",
        r"\b((?:nevím|nevíme|nevíte|víte|víme|netuším|netušíme|nechápu|nerozumím|rozhodněte|zjistěte|zjistíme"
        r"|zeptej(?:te)?[ \u00a0]se|řekn(?:i|ěte)(?:[ \u00a0](?:mi|nám))?|napiš(?:te)?(?:[ \u00a0](?:mi|nám))?"
        r"|dej(?:te)?[ \u00a0](?:mi|nám)[ \u00a0](?:prosím[ \u00a0])?vědět)(?:[ \u00a0]prosím)?)"
        r"(?=[ \u00a0](?:kdo|koho|komu|co|čeho|kde|kdy|kam|odkud|jak|proč|kolik|čí)[ \u00a0]\w)",
        lambda m: m.group(1) + ",",
        flags=re.IGNORECASE,
        auto_safe=False,
        priority=1,
    ))
    # "nemocný a proto nepřišel"; "nejen cena ale i kvalita"; "drahé avšak kvalitní"
    D.append(_det(
        "carky", "warning", "Čárka v poměru důsledkovém a odporovacím (, a proto; , avšak; nejen…, ale i)",
        r"\b([A-Za-zÁ-Žá-ž]+)(?=[ \u00a0](?:a[ \u00a0](?:proto|přesto|tudíž)|avšak|nýbrž|neboť)[ \u00a0](?!že\b))"
        r"|(?<=\b[Nn]ejen )([^,.;:\n–]{1,60}?)(?=[ \u00a0]ale[ \u00a0](?:i|také|rovněž|dokonce)\b)",
        lambda m: m.group(0) if (m.group(1) or "").lower() in _NO_COMMA_BEFORE else m.group(0) + ",",
        auto_safe=False,
        priority=1,
    ))

    return D


DETECTORS = make_detectors()


# ──────────────────────────────────────────────────────────────────────────
# AI tells — features readers attribute to machine-written Czech.
# Not errors: reported apart, never in an edit list. See references/ai-stopy.md.
# ──────────────────────────────────────────────────────────────────────────

AI_CATEGORY = "ai_styl"
# (kind, strong, pattern, suggestion, min_count). Strong tells count on their own;
# weak ones only add to the density verdict. min_count: report only from that many.
_AI_TELLS = [
    ("zbytek z chatu", True,
     r"\b(?:[Dd]oufám, že (?:[Vv]ám|ti) (?:tento|tenhle|toto|tato) (?:článek|text|návod|přehled|průvodce|shrnutí)\w* (?:pomohl|pomůže|pomohlo|pomohla|byl)"
     r"|(?:[Zz]de|[Tt]ady) (?:je|máte|najdete) (?:\w+ ){0,2}(?:upraven|přepracovan|opraven|vylepšen|zkrácen|přeformulovan)\w* (?:verz|text|znění)\w*"
     r"|[Zz]de je (?:upraven|přepracovan|návrh|přehled|shrnutí)\w*"
     r"|(?:Jasně|Jistě|Samozřejmě|Rozumím|Skvělé)[!,.] (?:[Zz]de|[Tt]ady|[Nn]íže) (?:je|máte|najdete|posílám)"
     r"|[Ss]kvělá otázka|[Jj]ako (?:jazykový model|AI)\b)"
     r"|\[(?:Vaš\w*|Doplňte|Vložte|Jméno|Název|Datum)[^\]\n]{0,40}\]",
     "smaž", 1),
    ("„ponořme se“", True, r"\b[Pp]onořme se\b|\b[Pp]ojďme se (?:\w+ )?ponořit\b",
     "Podívejme se na…, nebo rovnou k věci", 1),
    ("dlouhá pomlčka", False, r"(?<=[^\s—|])[ \u00a0]—[ \u00a0](?=[^\s|])|(?<=[^\W\d])—(?=[^\W\d])",
     f"„ {NDASH} “ (mezi nálezy k posouzení)", 1),
    ("tučné značky **", True, r"\*\*[^*\n]{1,80}\*\*", "skutečné tučné písmo, nebo nic", 1),
    ("úvod o dnešní době", False,
     r"\b[Vv] dnešní (?:rychle se (?:měnící|vyvíjející)|uspěchané|dynamické|digitální) době\b"
     r"|\bVe světě, (?:kde|ve kterém)\b",
     "začni rovnou věcí", 1),
    ("nafouknutá důležitost", False,
     r"\bhr(?:aje|ají|ál\w*|át) (?:\w+ ){0,3}(?:klíčovou|zásadní|stěžejní) roli\b"
     r"|\bnedíln\w+ součást\w*\b(?! (?:\w+ )?(?:[Ss]ml|[Ss]mlouv|[Dd]ohod|[Pp]říloh|[Zz]ápis|[Rr]ozhodnut|[Dd]okument|[Oo]bjednáv|[Nn]abíd|[Pp]odmín|[Řř]ád|[Pp]rotokol|[Ss]tanov))"
     r"|\b[Kk]líčem (?:k úspěchu )?je\b",
     "řekni, co přesně dělá", 1),
    ("poučka „je důležité si uvědomit“", False,
     r"\b[Jj]e (?:\w+ )?důležité (?:si )?(?:uvědomit|zmínit|poznamenat|zdůraznit|mít na paměti)\b"
     r"|\b[Ss]tojí za zmínku\b",
     "rovnou uveď fakt", 1),
    ("„ať už jde o“, „co se týče“", False, r"\bať už (?:jde|se jedná) o\b|\b[Aa] co se týče\b",
     "ať jde o, pokud jde o", 1),
    ("„ať už jste…, nebo…“", False, r"\b[Aa]ť už (?:jste|jsi|\w+(?:íte|áte|ujete|ete))\b[^.!?\n]{0,80}\bnebo\b",
     "oslov jednu skupinu konkrétně", 1),
    ("ohlášení obsahu", False,
     r"\b[Pp]ojďme se (?:\w+ )?(?:podívat|zaměřit)\b|\b[Pp]ojďme na to\b"
     r"|\b[Vv] tomto (?:článku|textu|příspěvku|průvodci) (?:se |si |vám )?(?:podíváme|zaměříme|ukážeme|projdeme|dozvíte)\b",
     "rovnou k věci", 1),
    ("nabídka z chatu", False,
     r"\b[Pp]okud (?:chcete|chceš|budete chtít|budeš chtít), (?:mohu|můžu|rád[a]? |ještě )|\b(?:Chcete|Chceš),? abych\b"
     r"|\b[Dd]oufám, že (?:[Vv]ám|ti) to pomůže\b",
     "smaž, pokud to není osobní dopis", 1),
    ("závěrečné shrnutí", False,
     r"\b(?:[Zz]ávěrem|[Cc]elkově) (?:lze|je možné|můžeme) (?:říci|říct|konstatovat|shrnout)\b"
     r"|\b[Ss]hrnuto a podtrženo\b",
     "skonči novou myšlenkou, ne shrnutím", 1),
    ("marketingová fráze", False,
     r"\bodem(?:knout|yká|kne)\w* (?:\w+ ){0,2}potenciál\w*|\bposun\w* (?:\w+ ){0,2}na (?:další|vyšší|novou|zcela novou) úroveň\b"
     r"|\bgame[- ]?changer|\bpodtrhuj\w* (?:\w+ )?závaz\w*|\bbezešv\w+",
     "konkrétní přínos", 1),
    ("anglický kalk", False,
     r"\badres\w+ (?:\w+ )?(?:problém|otázk|potřeb)\w*|\bna denní bázi\b|\b[Nn]a konci dne (?:jde|záleží)\b"
     r"|\bvyjádři\w* (?:svůj |můj )?zájem o\b|\bzvážení (?:mé|mojí|své) (?:žádosti|kandidatury|přihlášky)\b"
     r"|\b[Cc]háp(?:u|eme),? jak (?:\w+ )?frustrující\b|\b[Rr]ád[ia]? bych(?:om)? [Vv]ás ujistil[ia]?\b",
     "řešit; denně; nakonec; řekni to po česku", 1),
    ("neurčitý zdroj", False,
     r"\b(?:[Oo]dborníci|[Ee]xperti) se shodují\b"
     r"|\b(?:[Ss]tudie|[Vv]ýzkumy) (?:ukazují|potvrzují)\b(?![^.!?\n]{0,200}\(\D{0,80}\d{4})",
     "jmenuj zdroj", 1),
    ("„nejde jen o…, ale…“", False,
     r"\b[Nn]ejde (?:jen|pouze) o\b[^.!?\n]{0,120}\b(?:ale|nýbrž|jde o)\b"
     r"|\b[Nn]ení to [^.!?\n]{1,60}[.!?][  ]+Je to\b"
     r"|\b(?:[Nn]ení|[Nn]ejsou)(?: jen| pouze| jenom)? [^.!?\n—–]{1,60}?(?:[.!?]|[  ][—–])[  ]+(?:[Jj]e|[Jj]sou) (?:to|o)\b"
     r"|\b[Nn]ejde o to,? [^.!?\n]{1,80}[.!?][  ]+[Jj]de o\b",
     "řekni kladné tvrzení přímo", 1),
    ("trojice jednoslovných vět", False,
     rf"(?m)(?:^|(?<=[.!?][ \u00a0]))(?:[{UP}][{LO}]{{3,}}\.[ \u00a0]+){{2}}[{UP}][{LO}]{{3,}}\.",
     "dvě položky nebo jedna konkrétní", 1),
    ("otázka a hned odpověď", False,
     rf"(?m)(?:^|(?<=[.!?][ \u00a0]))(?!(?:Cože|Fakt|Vážně|Opravdu|Proč|Jak|Kdo|Ano|Nebo)\?)"
     rf"[{UP}][{LO}]{{3,}}\?(?=[ \u00a0]+[{UP}])",
     "jedna věta", 1),
    ("výzva ke čtenáři", False, r"\b(?:A co vy|Jak to vidíte(?: vy)?)\?", "smaž", 1),
    ("stejná spojka na začátku odstavců", False, r"(?m)^(?:Navíc|Kromě toho|Dále|Nicméně|Zároveň),",
     "střídej spojky, nebo je vynech", 3),
    ("seznam s tučnými štítky", False,
     r"(?m)^[ \t]*(?:[-*•]|\d+\.)[ \t]+\*\*[^*\n]{1,60}(?::\*\*|\*\*[ \t]*:)",
     "souvislý text nebo prostý seznam", 3),
    ("emoji jako odrážky", False,
     r"(?m)^[ \t]*(?:#{1,6}[ \t]*)?(?:[-*•][ \t]*)?[\U0001F300-\U0001FAFF\u2600-\u27BF]",
     "bez emoji", 1),
    # four capitalised words in a row: two or three are usually a name (Od Kláry Billové)
    ("Velká Písmena V Nadpisu", False, rf"(?m)^#{{1,6}}[ \t]+\S+(?:[ \t]+[{UP}][{LO}]{{3,}}){{3,}}",
     "velké jen první písmeno", 1),
]
AI_DETECTORS = [
    (Detector(AI_CATEGORY, "warning" if strong else "info", kind, re.compile(pattern),
              lambda m, h=hint: h, auto_safe=False), min_count)
    for kind, strong, pattern, hint, min_count in _AI_TELLS
]
# Formatting habits are normal in Markdown documentation: listed, but no part of the verdict.
_AI_FORMAT = {"tučné značky **", "seznam s tučnými štítky", "emoji jako odrážky", "Velká Písmena V Nadpisu"}
_RE_QUOTED = re.compile(f"{LDQ}[^{RDQ}\n]{{0,500}}{RDQ}|(?<![\\w\"])\"[^\"\n]{{1,500}}\"(?![\\w\"])")


def _dialogue_line(text: str, offset: int, newlines: List[int]) -> bool:
    """A line that starts with a dash is dialogue in fiction: its dashes are fine."""
    k = bisect.bisect_left(newlines, offset)
    ls = newlines[k - 1] + 1 if k else 0
    return bool(re.match(r"[ \t]*[—–]", text[ls:ls + 40]))


def scan_ai(text: str, markdown: bool = False) -> Tuple[List[Finding], dict]:
    """AI tells and a density verdict. Quotations are skipped (someone else's words);
    in Markdown, ** is formatting, not a leftover."""
    mask = merge_ranges(build_skip_mask(text) + [(m.start(), m.end()) for m in _RE_QUOTED.finditer(text)])
    newlines = [m.start() for m in re.finditer("\n", text)]
    findings: List[Finding] = []
    for det, min_count in AI_DETECTORS:
        if markdown and det.rule == "tučné značky **":
            continue
        hits = [h for h in det.scan(text, mask)
                if not (det.rule == "dlouhá pomlčka"
                        and _dialogue_line(text, h.offset, newlines))]
        if len(hits) >= min_count:
            findings += hits
    for f in findings:
        k = bisect.bisect_left(newlines, f.offset)
        f.line, f.col = k + 1, f.offset - (newlines[k - 1] if k else -1)
    findings.sort(key=lambda f: f.offset)
    # The verdict follows the research in references/ai-stopy.md: one tell proves nothing;
    # chat leftovers, three kinds of wording, or more than one phrase per 100 words do.
    words = len(re.findall(r"\w+", text))
    fmt = _AI_FORMAT if markdown else _AI_FORMAT - {"tučné značky **"}
    kinds = {f.rule for f in findings} - fmt - {"dlouhá pomlčka"}
    phrases = [f for f in findings if f.rule not in _AI_FORMAT and f.rule != "dlouhá pomlčka"]
    machine_like = ("zbytek z chatu" in kinds or len(kinds) >= 3
                    or (words >= 150 and len(phrases) * 100 > words))
    return findings, {"words": words, "kinds": len(kinds), "machine_like": machine_like}


# ──────────────────────────────────────────────────────────────────────────
# Main scan
# ──────────────────────────────────────────────────────────────────────────

def _suppress_overlaps(findings: List[Finding]) -> List[Finding]:
    """Resolve overlapping findings by priority.

    Structural detectors (dates, thousands, legal refs, HTML entities) own
    their character spans. A lower-priority finding (e.g. the decimal-comma
    detector firing on a sub-span of a date) is dropped when it overlaps an
    accepted finding of strictly higher priority. Same-priority overlaps are
    kept — they are almost always genuinely distinct issues.
    """
    accepted: List[Finding] = []
    starts: List[int] = []      # spans of higher priority, by start, with running max end
    max_ends: List[int] = []
    for prio in sorted({f.priority for f in findings}, reverse=True):
        for f in findings:
            if f.priority != prio:
                continue
            i = bisect.bisect_left(starts, f.offset + f.length)   # spans starting before f ends
            if not (i and max_ends[i - 1] > f.offset):
                accepted.append(f)
        spans = sorted((a.offset, a.offset + a.length) for a in accepted)
        starts = [a for a, _ in spans]
        max_ends = list(accumulate((b for _, b in spans), max))
    return accepted


def scan(text: str, min_severity: str = "info") -> List[Finding]:
    mask = build_skip_mask(text)
    min_lvl = SEVERITY_ORDER[min_severity]
    findings: List[Finding] = []
    for det in DETECTORS:
        if SEVERITY_ORDER[det.severity] < min_lvl:
            continue
        for f in det.scan(text, mask):
            findings.append(f)
    findings = _suppress_overlaps(findings)
    newlines = [m.start() for m in re.finditer("\n", text)]
    for f in findings:
        k = bisect.bisect_left(newlines, f.offset)
        f.line, f.col = k + 1, f.offset - (newlines[k - 1] if k else -1)
    findings.sort(key=lambda f: f.offset)
    return findings


def scan_spelling(text: str) -> List[Tuple[int, str]]:
    """(offset, word) the dictionary does not know, outside code, links and front-matter data."""
    parts, end = [], 0
    for a, b in build_skip_mask(text):
        parts += [text[end:a], re.sub(r"[^\n]", " ", text[a:b])]
        end = b
    return spell.unknown_words("".join(parts) + text[end:])


def summarise(findings: List[Finding]) -> dict:
    by_sev = {"error": 0, "warning": 0, "info": 0}
    by_cat: dict = {}
    for f in findings:
        by_sev[f.severity] = by_sev.get(f.severity, 0) + 1
        by_cat[f.category] = by_cat.get(f.category, 0) + 1
    return {"total": len(findings), "by_severity": by_sev, "by_category": by_cat}


# ──────────────────────────────────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────────────────────────────────

def _vis(s: str) -> str:
    """Make otherwise-invisible characters legible in the text report."""
    return s.replace(NBSP, "␣")


def render_ai(findings: List[Finding], summary: dict) -> str:
    if not findings:
        return ""
    verdict = ("text může působit strojově" if summary["machine_like"]
               else "jednotlivě běžné, text tím strojově nepůsobí")
    k = summary["kinds"]
    lines = [f"\nStopy AI (nejsou to chyby, jen obraty, které čtenáři připisují AI): {summary['words']} slov, "
             f"{k} {'druh' if k == 1 else 'druhy' if 2 <= k <= 4 else 'druhů'} formulací – {verdict}"]
    groups: dict = {}
    for f in findings:
        groups.setdefault(f.rule, []).append(f)
    for rule, fs in groups.items():                        # in order of first occurrence
        icon = "🤖" if fs[0].severity == "warning" else "·"
        where = ", ".join(str(f.line) for f in fs[:6]) + (", …" if len(fs) > 6 else "")
        times = f" ×{len(fs)}" if len(fs) > 1 else ""
        lines.append(f"{icon} [ř. {where}] {rule}{times}: `{_vis(fs[0].found)}` → {fs[0].suggested}")
    return "\n".join(lines) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Czech typography & grammar pre-scan."
    )
    g = ap.add_mutually_exclusive_group(required=False)
    g.add_argument("--file", help="Path to input text file")
    g.add_argument("--text", help="Inline text to scan")
    ap.add_argument("--json", action="store_true", help="JSON output")
    ap.add_argument(
        "--min-severity", choices=["info", "warning", "error"], default="info",
        help="Minimum severity to report (default: info)",
    )
    ap.add_argument(
        "--list-categories", action="store_true",
        help="Print all detector categories and exit",
    )
    ap.add_argument(
        "--no-ai", action="store_true",
        help="Skip the AI-tells check (reported apart from errors; never in --edits-out)",
    )
    ap.add_argument(
        "--edits-out", metavar="PATH",
        help='Also write an edit list {"edits", "review"} for apply_fixes.py --edits',
    )
    args = ap.parse_args(argv)

    if args.list_categories:
        seen = []
        for d in DETECTORS:
            if d.category not in seen:
                seen.append(d.category)
        print("\n".join(seen))
        return 0

    if not args.file and args.text is None:
        ap.error("one of the arguments --file --text is required")

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as fh:
                text = fh.read()
        except FileNotFoundError:
            print(f"File not found: {args.file}", file=sys.stderr)
            return 1
    else:
        text = args.text or ""

    import apply_fixes  # type: ignore  # lazy: apply_fixes imports this module too
    editlist, unknown = apply_fixes.scan_text(text, args.min_severity)
    if args.edits_out:
        with open(args.edits_out, "w", encoding="utf-8") as fh:
            json.dump(editlist, fh, ensure_ascii=False, indent=2)
            fh.write("\n")

    ai, ai_summary = ([], {}) if args.no_ai else scan_ai(
        text, markdown=bool(args.file and args.file.lower().endswith((".md", ".markdown"))))

    if args.json:
        findings = scan(text, min_severity=args.min_severity)
        out = {
            "findings": [f.to_dict() for f in findings],
            "stats": summarise(findings),
        }
        if not args.no_ai:
            out["ai"] = {"findings": [f.to_dict() for f in ai], "summary": ai_summary}
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(apply_fixes.render_scan(editlist, unknown, lambda it: text) + render_ai(ai, ai_summary))

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        try:
            sys.stdout.close()
        finally:
            sys.exit(0)
