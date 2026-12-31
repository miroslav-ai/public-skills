#!/usr/bin/env python3
"""Language typography for slides.html text (references/languages.md §2).

  typeset.py deck/slides.html --lang cs            prints the changes as a diff
  typeset.py deck/slides.html --lang cs --write    applies them

Only text between tags changes: never tags or attribute values, nor text inside <script>, <style>, <code>, <pre>
or <svg>. Non-breaking spaces are written as &nbsp; (U+00A0) and &#8239; (U+202F) so they stay visible in the
source. Running it twice changes nothing the second time.

  cs, sk  non-breaking space after one-letter prepositions and conjunctions (k s v z o u a i, also capitals),
          between a number and its unit or %, inside thousands groups (10 000) and before a spaced dash, which
          becomes an en dash (slovo – slovo); straight double quotes become „…“
  pl      non-breaking space after one-letter words (a i o u w z, also capitals)
  fr      narrow no-break space before ; : ! ? and inside « »
  en      curly quotes and apostrophes
Exit code 0, or 2 when the file can't be read or the language has no rules here.
"""
import argparse
import difflib
import html
import re
import sys
from pathlib import Path

NB, NNB = " ", " "
WS = r"[ \t\r\n]+"  # breakable whitespace only: an existing no-break space is left alone
TOKEN = re.compile(r"<!--.*?-->|<[A-Za-z/!?](?:\"[^\"]*\"|'[^']*'|[^'\">])*>", re.S)
TAG = re.compile(r"<(/?)([A-Za-z][\w-]*)")
RAW = {"script", "style"}             # their content isn't markup: skip to the closing tag
SKIP = {"code", "pre", "svg"}         # markup inside, but no typography
ENTITY = re.compile(r"&(?:#\d+|#[xX][0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]*);")
MASK = ""                       # stands in for any other entity while the rules run

UNITS = ("%|‰|°C|°F|°|km|cm|mm|m|kg|mg|g|t|ml|l|h|min|ms|s|Kč|€|EUR|CZK|USD|kB|MB|GB|TB|kHz|MHz|GHz|Hz"
         "|kWh|kW|MW|mil\\.|mld\\.|tis\\.|ks")


def one_letter(letters):
    rx = re.compile(rf"(?<![\w.\-/])([{letters}]){WS}(?=\S|\Z)")  # \Z: the next word may follow an inline tag
    return lambda t: rx.sub(rf"\1{NB}", t)


def quotes(t, q, opening, closing):
    # t[0] is never a quote: it's the context character typeset() puts in front
    return "".join(opening if ch == q and (t[i - 1].isspace() or t[i - 1] in "([{„‚“‘«–—") else
                   closing if ch == q else ch for i, ch in enumerate(t))


_cs_letters = one_letter("KkSsVvZzOoUuAaIi")


def cs(t):
    t = _cs_letters(t)
    t = re.sub(rf"(\d){WS}(?=(?:{UNITS})(?!\w))", rf"\1{NB}", t)
    t = re.sub(r"(?<![\d,.])\d{1,3}(?:[  ]\d{3})+(?!\d)", lambda m: m.group().replace(" ", NB), t)
    t = re.sub(rf"(?<=\S){WS}–{WS}", f"{NB}– ", t)
    t = re.sub(rf"(?<=[^\s\d]){WS}-{WS}(?=\D)", f"{NB}– ", t)  # a spaced hyphen between words is a dash
    return quotes(t, '"', "„", "“")


_pl_letters = one_letter("AaIiOoUuWwZz")


def pl(t):
    return _pl_letters(t)


def fr(t):
    # Followed by a space, the end or more punctuation: leaves URLs (https://), times (10:30) and a?b alone.
    t = re.sub(r"(?<=[^\s;:!?])[  ]*([;:!?])(?=[\s;:!?»\"”’)\]]|\Z)", rf"{NNB}\1", t)
    t = re.sub(r"«\s*", f"«{NNB}", t)
    return re.sub(r"(?<=\S)\s*»", f"{NNB}»", t)


def en(t):
    t = re.sub(r"(?<=\w)'(?=\w)|'(?=\d\ds\b)", "’", t)
    return quotes(quotes(t, '"', "“", "”"), "'", "‘", "’")


RULES = {"cs": cs, "sk": cs, "pl": pl, "fr": fr, "en": en}


def text_rule(rule):
    """Run a rule on text with entities decoded: no-break spaces as characters, any other entity masked.
    before: " " (the text starts fresh) or "x" (it continues a word that ended in an inline tag, as in
    <em>word</em> – …); the rules read it as context and never change it."""
    def apply(text, before):
        kept = []

        def decode(m):
            ch = html.unescape(m.group())
            if ch in (NB, NNB):
                return ch
            kept.append(m.group())
            return MASK
        out = rule(before + ENTITY.sub(decode, text))[1:].replace(NB, "&nbsp;").replace(NNB, "&#8239;")
        rest = iter(kept)
        return re.sub(MASK, lambda m: next(rest), out)
    return apply


def typeset(src, lang):
    apply = text_rule(RULES[lang])
    out, pos, raw, skip, before = [], 0, None, 0, " "
    for m in list(TOKEN.finditer(src)) + [None]:
        text = src[pos:m.start() if m else len(src)]
        out.append(apply(text, before) if text and not raw and not skip else text)
        if m is None:
            break
        if text:
            before = " " if text[-1].isspace() else "x"
        tok = m.group()
        out.append(tok)
        pos = m.end()
        if not tok.startswith("</"):
            before = " "  # after a start tag or comment the text starts fresh; after an end tag it may continue
        t = TAG.match(tok)
        if not t:
            continue
        closing, name = t.group(1) == "/", t.group(2).lower()
        if raw:
            raw = None if closing and name == raw else raw
        elif name in RAW and not closing:
            raw = name
        elif name in SKIP and not tok.endswith("/>"):
            skip = max(0, skip + (-1 if closing else 1))
    return "".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Apply a language's typography to the text of slides.html.")
    ap.add_argument("html", help="slides.html (or any HTML file)")
    ap.add_argument("--lang", required=True, help="cs, sk, pl, fr or en (a BCP 47 tag such as en-GB works)")
    ap.add_argument("--write", action="store_true", help="write the changes; without it they are only shown")
    a = ap.parse_args(argv)
    lang = a.lang.lower().replace("_", "-").split("-")[0]
    if lang not in RULES:
        print(f"typeset: no rules for '{a.lang}' (have: {', '.join(RULES)}); use the self-check in languages.md §6.",
              file=sys.stderr)
        return 2
    path = Path(a.html)
    try:
        src = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"typeset: can't read {path}: {e}", file=sys.stderr)
        return 2
    new = typeset(src, lang)
    diff = list(difflib.unified_diff(src.splitlines(), new.splitlines(), str(path), f"{path} (typeset, {lang})",
                                     n=0, lineterm=""))
    lines = sum(1 for d in diff if d.startswith("-") and not d.startswith("---"))
    if not diff:
        print(f"{path}: nothing to change for '{lang}'.")
    elif a.write:
        path.write_text(new, encoding="utf-8")
        print(f"Wrote {path}: {lines} line(s) changed for '{lang}'.")
    else:
        print("\n".join(diff))
        print(f"\n{lines} line(s) would change for '{lang}'. Run again with --write to apply.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
