"""Words the Czech Hunspell dictionary (slovnik/, GNU GPL, from LibreOffice) does not know."""

from __future__ import annotations

import functools
import gzip
import os
import re
from collections import defaultdict
from typing import List, Tuple

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slovnik")
WORD = re.compile(r"[^\W\d_]+")
SENTENCE_START = re.compile(r"(?:^|[.!?:„\"])[\s#*>|•–-]*$")
ABBREVIATIONS = set("atd atp čís čj dle event ing mgr judr např násl odst obr odd písm popř pozn prof resp roč "
                    "srov tab tis tzn tzv ust".split())


def _lines(name: str):
    with gzip.open(os.path.join(DATA, name), "rt", encoding="utf-8") as fh:
        yield from fh


@functools.lru_cache(maxsize=None)
def _load():
    """(words: stem → flags, suffixes: ending → rules, prefixes)."""
    words: dict = {}
    for line in _lines("cs_CZ.dic.gz"):
        word, _, flags = line.strip().partition("/")
        words[word] = words.get(word, "") + flags
    suffixes, prefixes = defaultdict(list), []
    for line in _lines("cs_CZ.aff.gz"):
        f = line.split()
        if len(f) < 5 or f[0] not in ("SFX", "PFX") or f[2] == "Y":     # Y = header of a flag
            continue
        ending, _, more = f[3].partition("/")
        ending = "" if ending == "0" else ending
        if f[0] == "PFX":
            prefixes.append((f[1], ending))
        else:
            suffixes[ending].append((f[1], "" if f[2] == "0" else f[2], re.compile(f[4] + "$"), more))
    return words, suffixes, prefixes


def _stem_ok(word: str, need: str = "") -> bool:
    words, suffixes, _ = _load()
    flags = words.get(word)
    if flags is not None and need in flags and "q" not in flags:        # q = FORBIDDENWORD
        return True
    for i in range(max(0, len(word) - 8), len(word) + 1):               # 8 = longest ending
        for flag, strip, condition, more in suffixes.get(word[i:], ()):
            stem = word[:i] + strip
            flags = words.get(stem, "")
            if flag in flags and (need in flags or need in more) and condition.search(stem):
                return True
    return False


@functools.lru_cache(maxsize=None)
def known(word: str) -> bool:
    return any(_stem_ok(w) or any(w.startswith(p) and _stem_ok(w[len(p):], flag) for flag, p in _load()[2])
               for w in dict.fromkeys((word, word.lower())))


def _leave_out(word: str, before: str, after: str) -> bool:
    return bool(word[1:] != word[1:].lower()                            # DPH, iPhone
                or word[0].isupper() and not SENTENCE_START.search(before)   # name
                or re.search(r"[-/@_.\d]$", before) or re.match(r"[-/@_\d]|\.\w", after)
                or word.lower() in ABBREVIATIONS or re.match(r"\.\s+[^\W\dA-ZÁ-Ž]", after))


def unknown_words(text: str) -> List[Tuple[int, str]]:
    """(offset, word) of each word the dictionary does not know.

    Left out: names (a capital inside a sentence), abbreviations, codes and addresses,
    and lines that are mostly unknown (another language, Czech without diacritics).
    """
    out, pos = [], 0
    for line in text.splitlines(keepends=True):
        words = [m for m in WORD.finditer(line) if len(m[0]) > 2]
        bad = [m for m in words if not known(m[0])]
        if len(bad) < 4 or len(bad) * 2 <= len(words):
            out += [(pos + m.start(), m[0]) for m in bad
                    if not _leave_out(m[0], line[:m.start()], line[m.end():])]
        pos += len(line)
    return out


LETTERS = "aábcčdďeéěfghiíjklmnňoópqrřsštťuúůvwxyýzž"
ALIKE = ("aá", "cč", "dď", "eéě", "iíyý", "nň", "oó", "rř", "sšzž", "tť", "uúů")


def suggest(word: str) -> List[str]:
    """Up to three known words one letter away; look-alike letters (i/y, s/z, accents) first."""
    if known(word.capitalize()):                                        # praha, v brně
        return [word.capitalize()]
    w = word.lower()
    cuts = [(w[:i], w[i:]) for i in range(len(w) + 1)]
    alike = {a + x + b[1:] for a, b in cuts if b for group in ALIKE if b[0] in group for x in group}
    other = ({a + x + b[1:] for a, b in cuts if b for x in LETTERS} | {a + x + b for a, b in cuts for x in LETTERS}
             | {a + b[1:] for a, b in cuts if b} | {a + b[1] + b[0] + b[2:] for a, b in cuts if len(b) > 1})
    for candidates in (alike, other):
        found = sorted(c for c in candidates if known(c))
        if found:
            return [c.capitalize() if word[0].isupper() else c for c in found[:3]]
    return []
