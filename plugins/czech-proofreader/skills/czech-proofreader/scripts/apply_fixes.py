#!/usr/bin/env python3
"""
apply_fixes.py — Apply regex_scan.py findings to a .txt/.md file.

Workflow:
    # 1. Generate findings
    python3 regex_scan.py --file input.txt --json > fixes.json

    # 2. Apply (skipping unsafe categories by default)
    python3 apply_fixes.py --input input.txt --fixes fixes.json \\
        --output out.txt --only warning --report

Options:
    --only LEVEL      Minimum severity applied: error | warning | info
    --exclude CAT     Skip a category (repeatable)
    --iterate N       Re-scan + re-apply N times (default 2; useful for
                      overlapping fixes)
    --diff            Print unified diff instead of writing file
    --markdown-diff   Print a markdown diff table (good for chat)
    --report          Print summary after writing

Auto-safety:
    Categories with auto_safe=False are never auto-applied (vokativ,
    dvojitý zápor, desetinná tečka, procenta, nespisovné tvary, NBSP in
    plain text). They're listed in the report for the user to review.

Edit lists (the workflow in SKILL.md):
    python3 regex_scan.py --file in.md --min-severity warning
    python3 apply_fixes.py --input in.md --scan --accept-review 1,3 --edits - \\
        --output in_opraveno.md < moje.json
    (--scan runs the same pre-scan again; --edits-out and --edits FILE do it through a file)

    An edit list is {"edits": [...], "review": [...]} (or a bare list of
    edits). Only "edits" are applied; "review" items only when accepted with
    --accept-review all or --accept-review 1,3,4 (numbered from 1 across the
    --edits files in the order given, then in file order; an unknown number
    stops with an error and nothing is written). Each edit is
    {"find", "replace", "reason"} and may pin its place with "offset" (from the pre-scan), "line" or "nth".
    "␣" in find/replace means a non-breaking space. Skipped items are
    printed with the reason. Your own edit beats an overlapping pre-scan edit;
    own "replace" equal to "find" keeps that place as it is.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import sys
from collections import Counter
from typing import List, Set, Dict, Any

# Categories never auto-applied to plain text (heuristic / ambiguous)
DEFAULT_SKIP_CATEGORIES: Set[str] = {
    "vokativ",
    "dvojity_zapor",
    "cisla",            # decimal dot — may be a version number
    "procenta",
    "nespisovne",       # may be intentional dialogue
    "nezlom_mezera",    # invisible in plain text; usually only useful for .docx
    "osloveni",
    "matematika",       # × vs x — context-dependent
}

SEV_ORDER = {"info": 0, "warning": 1, "error": 2}


def cz_plural(n: int, one: str, few: str, many: str) -> str:
    """Czech form for a count: 1 oprava, 2–4 opravy, 0 and 5+ oprav."""
    return one if n == 1 else few if 2 <= n <= 4 else many


def load_fixes(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data.get("findings", [])


def filter_fixes(
    fixes: List[Dict[str, Any]],
    min_sev: str,
    excludes: Set[str],
    include_unsafe: bool = False,
) -> List[Dict[str, Any]]:
    min_lvl = SEV_ORDER[min_sev]
    out = []
    for f in fixes:
        if SEV_ORDER.get(f["severity"], 0) < min_lvl:
            continue
        if f["category"] in excludes:
            continue
        if not include_unsafe and not f.get("auto_safe", True):
            continue
        out.append(f)
    return out


def apply_fixes_to_text(text: str, fixes: List[Dict[str, Any]]) -> str:
    """
    Apply non-overlapping fixes by sorting by offset (descending), so earlier
    offsets aren't invalidated.
    """
    fixes_sorted = sorted(fixes, key=lambda f: -f["offset"])
    out = text
    applied_ranges: List[tuple] = []
    for f in fixes_sorted:
        start, length = f["offset"], f["length"]
        end = start + length
        # Skip if overlaps an already-applied (later) range — sorted desc so
        # "earlier offset" overlap means an already-applied later patch covers
        # a region we'd touch. With descending order this rarely happens
        # except for nested patterns; guard anyway.
        if any(not (end <= s or start >= e) for s, e in applied_ranges):
            continue
        # Sanity: text at this slice should still match `found`
        if out[start:end] != f["found"]:
            continue
        out = out[:start] + f["suggested"] + out[end:]
        applied_ranges.append((start, end))
    return out


def run_regex_scan(text: str, min_severity: str = "info") -> List[Dict[str, Any]]:
    """Re-scan inside this process (avoids subprocess for --iterate)."""
    # Import lazily so this script also runs without the sibling import.
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import regex_scan  # type: ignore
    findings = regex_scan.scan(text, min_severity=min_severity)
    return [f.to_dict() for f in findings]


def diff_markdown(before: str, after: str) -> str:
    """Markdown table of changed lines."""
    bl = before.splitlines()
    al = after.splitlines()
    rows = ["| Ř. | Před | Po |", "|---:|------|-----|"]
    sm = difflib.SequenceMatcher(None, bl, al)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        for off in range(max(i2 - i1, j2 - j1)):
            a = bl[i1 + off] if i1 + off < i2 else ""
            b = al[j1 + off] if j1 + off < j2 else ""
            ln = i1 + off + 1
            rows.append(f"| {ln} | `{a}` | `{b}` |")
    return "\n".join(rows) + ("\n" if len(rows) > 2 else "  *(žádné změny)*\n")


# ──────────────────────────────────────────────────────────────────────────
# Edit lists — shared with regex_scan.py (--edits-out) and docx_redline.py
# ──────────────────────────────────────────────────────────────────────────

NBSP = "\u00a0"
NBSP_MARK = "␣"
_SPACES = {" ", NBSP, NBSP_MARK}
# Pre-scan findings that go to "review" instead of "edits": the heuristic
# categories above, plus company forms, which a contract often spells exactly
# as the commercial register does (ALFA s.r.o.).
REVIEW_CATEGORIES: Set[str] = DEFAULT_SKIP_CATEGORIES | {"zkratky_firem"}


def editlist_from_findings(findings: List[Dict[str, Any]], where: Dict[str, Any] = None) -> Dict[str, list]:
    """Split regex_scan findings into {"edits": [...], "review": [...]}."""
    out: Dict[str, list] = {"edits": [], "review": []}
    for f in findings:
        item = {"find": f["found"], "replace": f["suggested"], "offset": f["offset"],
                "reason": f["rule"], "category": f["category"], "severity": f["severity"]}
        item.update(where if where is not None else {"line": f["line"]})
        safe = f.get("auto_safe", True) and f["category"] not in REVIEW_CATEGORIES
        out["edits" if safe else "review"].append(item)
    return out


def add_spelling(editlist: Dict[str, list], text: str, where=None) -> List[Dict[str, Any]]:
    """Misspelled words with one clear correction go to "review"; returns the other unknown words.

    where(offset) gives the place, {"line": n} by default.
    """
    import regex_scan  # type: ignore
    import spell  # type: ignore
    where = where or (lambda o: {"line": text.count("\n", 0, o) + 1})
    taken = {x for it in editlist["edits"] + editlist["review"]
             if it["replace"].rstrip(",") != it["find"]         # a missing comma does not fix the word
             for x in range(it["offset"], it["offset"] + len(it["find"]))}
    unknown = []
    spelled = regex_scan.scan_spelling(text)
    times = Counter(word for _, word in spelled)
    for offset, word in spelled:
        if not taken.isdisjoint(range(offset, offset + len(word))):
            continue
        near = spell.suggest(word)
        item = {"find": word, "offset": offset, "category": "preklep", "severity": "warning",
                "reason": "Slovník slovo nezná", **where(offset)}
        if len(near) == 1 and times[word] < 4:              # more often: a term, not a typo
            editlist["review"].append({**item, "replace": near[0]})
        else:
            unknown.append({**item, "replace": " / ".join(near)})
    editlist["review"].sort(key=lambda it: it["offset"])
    return unknown


def scan_text(text: str, min_severity: str = "warning"):
    """Edit list of a text and the unknown words outside it."""
    editlist = editlist_from_findings(run_regex_scan(text, min_severity))
    return editlist, add_spelling(editlist, text)


def render_scan(editlist: Dict[str, list], unknown: List[Dict[str, Any]], text_of) -> str:
    """What is fixed by itself, what to judge (numbered as --accept-review counts it), unknown words.

    text_of(item) is the text that item["offset"] points into.
    """
    def line(mark, it, arrow=" → "):
        text, o = text_of(it).replace("\n", " "), it["offset"]
        place = it.get("p") or f"ř. {it['line']}"
        change = f"`{it['find']}`" + (f"{arrow}`{it['replace']}`" if it["replace"] or arrow == " → " else "")
        return f"  {mark} [{place}] {change}   …{text[max(0, o - 20):o + len(it['find']) + 20]}…\n"
    out = ""
    if editlist["edits"]:
        out += f"Opraví se samo ({len(editlist['edits'])}):\n" + "".join(line("-", it) for it in editlist["edits"])
    if editlist["review"]:
        out += "K posouzení (přijmi čísly):\n" + "".join(
            line(f"{n}.", it) for n, it in enumerate(editlist["review"], 1))
    once = {it["find"].lower(): it for it in reversed(unknown)}
    if once:
        out += "Slovník nezná (překlep, nebo jméno či odborné slovo):\n" + "".join(
            line("?", it, " → nejspíš ") for it in list(reversed(once.values()))[:60])
    return (out or "Žádné nálezy.\n").replace(NBSP, NBSP_MARK)


def review_numbers(spec: str, count: int) -> List[int]:
    """1-based review numbers from "all" or "1,3,4"; ValueError if any is unknown."""
    if spec.strip().lower() == "all":
        return list(range(1, count + 1))
    try:
        nums = [int(x) for x in spec.split(",") if x.strip()]
    except ValueError:
        raise ValueError(f'--accept-review: čekám "all" nebo čísla oddělená čárkou, ne "{spec}"')
    bad = [n for n in nums if not 1 <= n <= count]
    if bad:
        raise ValueError(f"--accept-review: neznámé číslo {', '.join(map(str, bad))} "
                         f"(k posouzení je {count} {cz_plural(count, 'položka', 'položky', 'položek')}) "
                         "— nic nezapsáno")
    return sorted(set(nums))


def read_list(path: str) -> str:
    """Edit list as text; "-" is standard input."""
    if path == "-":
        return sys.stdin.buffer.read().decode("utf-8")
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def load_edit_files(paths: List[str], accept_review: str = None, scanned: Dict[str, list] = None):
    """Return (edits, comments) from edit-list files, after the pre-scan list if there is one.

    "review" items are applied only when accepted: accept_review is "all" or
    "1,3,4", numbering review items across the files in the order given, then
    in file order. Accepted items are added to the edits unchanged.
    """
    edits: List[Dict[str, Any]] = []
    comments: List[Dict[str, Any]] = []
    review: List[tuple] = []

    def checked(path, key, field, item):
        if (not isinstance(item, dict) or not isinstance(item.get("find"), str)
                or not item["find"] or not isinstance(item.get(field), str)):
            raise ValueError(f'{path}: položka v "{key}" potřebuje neprázdné "find" '
                             f'a textové "{field}": {item!r}')
        return item

    for path in ([] if scanned is None else [None]) + list(paths):
        data = scanned if path is None else json.loads(read_list(path))
        if isinstance(data, list):
            data = {"edits": data}
        for key, bucket, field in (("edits", edits, "replace"), ("comments", comments, "text")):
            bucket += [checked(path, key, field, item) for item in data.get(key, [])]
        review += [(path, item) for item in data.get("review", [])]
    if accept_review:
        for n in review_numbers(accept_review, len(review)):
            path, item = review[n - 1]
            edits.append(checked(path, "review", "replace", item))
    return edits, comments


def _norm(s: str) -> str:
    return s.replace(NBSP, " ").replace(NBSP_MARK, " ")


def find_hits(text: str, find: str) -> List[int]:
    """Start positions of find in text; a plain space also matches a non-breaking one."""
    for hay, needle in ((text, find), (_norm(text), _norm(find))):
        hits, i = [], hay.find(needle)
        while i != -1:
            hits.append(i)
            i = hay.find(needle, i + 1)
        if hits:
            return hits
    return []


def pick_hit(hits: list, item: Dict[str, Any]):
    """Choose one hit using "nth"; returns (hit, error)."""
    nth = item.get("nth")
    if nth is not None:
        if isinstance(nth, int) and 1 <= nth <= len(hits):
            return hits[nth - 1], None
        return None, f'"nth" mimo rozsah (výskytů: {len(hits)})'
    if not hits:
        return None, "nenalezeno"
    if len(hits) > 1:
        return None, f'nejednoznačné ({len(hits)}×) — přidej kontext, "nth" nebo místo ("line"/"p")'
    return hits[0], None


def resolve_span(text: str, item: Dict[str, Any], find: str):
    """Locate an edit in text; returns (start, error). "offset" wins over search."""
    off = item.get("offset")
    if isinstance(off, int):
        if _norm(text[off:off + len(find)]) == _norm(find):
            return off, None
        return None, 'text na pozici "offset" nesedí (změnil se mezitím?)'
    hits = find_hits(text, find)
    line = item.get("line")
    if isinstance(line, int):
        hits = [h for h in hits if text.count("\n", 0, h) + 1 == line]
    return pick_hit(hits, item)


def minimal_change(old: str, new: str):
    """Smallest (i, j, ins) turning old into new: old[i:j] is replaced by ins.

    Spaces and non-breaking spaces count as equal at the edges, so a list
    item typed with a plain space never strips an existing NBSP. A change
    inside a word widens to the whole word ("přišli" → "přišly", not "i" → "y").
    """
    def same(a, b):
        return a == b or (a in _SPACES and b in _SPACES)
    p = 0
    while p < len(old) and p < len(new) and same(old[p], new[p]):
        p += 1
    s = 0
    while s < len(old) - p and s < len(new) - p and same(old[-1 - s], new[-1 - s]):
        s += 1
    i, j, k = p, len(old) - s, len(new) - s
    changed = old[i:j] + new[p:k]
    if changed and changed[0].isalpha():
        while i > 0 and old[i - 1].isalpha():
            i, p = i - 1, p - 1
    if changed and changed[-1].isalpha():
        while j < len(old) and old[j].isalpha():
            j, k = j + 1, k + 1
    return i, j, new[p:k]


def plan_edits(text: str, items: List[Dict[str, Any]], nbsp_as_mark: bool = False):
    """Resolve edits against one text. Returns (ops, skipped).

    ops: dicts with a/b (old[a:b] is replaced), new, item — sorted, non-overlapping.
    With nbsp_as_mark the text shows NBSP as "␣" (docx display text).
    """
    resolved, skipped = [], []
    for item in items:
        find, repl = item["find"], item["replace"]
        if not nbsp_as_mark:
            find, repl = find.replace(NBSP_MARK, NBSP), repl.replace(NBSP_MARK, NBSP)
        start, err = resolve_span(text, item, find)
        if err:
            skipped.append((item, err))
            continue
        resolved.append((start, start + len(find), repl, item))
    ops = []
    for start, end, repl, item in sorted(resolved, key=lambda r: (r[0], r[1])):
        if ops and start < ops[-1]["end"] and "offset" in ops[-1]["item"] and "offset" not in item:
            ops.pop()
        if ops and start < ops[-1]["end"]:
            if "offset" in item and "offset" not in ops[-1]["item"]:
                continue                                    # own edit wins over the pre-scan
            same = (start, end, repl) == (ops[-1]["start"], ops[-1]["end"], ops[-1]["repl"])
            skipped.append((item, "duplicitní položka" if same else "překrývá se s jinou opravou"))
            continue
        i, j, new = minimal_change(text[start:end], repl)
        ops.append({"start": start, "end": end, "repl": repl, "a": start + i, "b": start + j,
                    "new": new, "item": item})      # no change = a guard, it only keeps its place
    return [op for op in ops if op["new"] or op["a"] != op["b"]], skipped


def apply_ops(text: str, ops: List[Dict[str, Any]]) -> str:
    for op in sorted(ops, key=lambda o: -o["a"]):
        text = text[:op["a"]] + op["new"] + text[op["b"]:]
    return text


def _cell(s: str) -> str:
    return "`" + s.replace(NBSP, NBSP_MARK).replace("|", "\\|").replace("\n", "↵") + "`" if s else "—"


def changes_table(rows, where_label: str) -> str:
    """rows: (where, find, replace, reason). Markdown table for the report."""
    if not rows:
        return "*(žádné změny)*\n"
    out = [f"| {where_label} | Původně | Nově | Důvod |", "|---:|---|---|---|"]
    for where, old, new, reason in rows:
        out.append(f"| {where} | {_cell(old)} | {_cell(new)} | {reason or ''} |")
    return "\n".join(out) + "\n"


def print_skipped(skipped, where=lambda item: "") -> None:
    if not skipped:
        return
    sys.stdout.flush()
    sys.stderr.write(f"\nPřeskočeno ({len(skipped)}) — vyřeš je, neignoruj:\n")
    for item, reason in skipped:
        sys.stderr.write(f"  - {where(item)}`{item.get('find', '')}`: {reason}\n")


def run_edit_lists(args) -> int:
    with open(args.input, "r", encoding="utf-8") as fh:
        original = fh.read()
    try:
        edits, comments = load_edit_files(args.edits, args.accept_review,
                                          scan_text(original, args.only)[0] if args.scan else None)
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 2
    if comments:
        sys.stderr.write('Pozn.: "comments" platí jen pro .docx (docx_redline.py) — vynechány.\n')
    ops, skipped = plan_edits(original, edits)
    text = apply_ops(original, ops)
    if args.changes:
        rows = [(original.count("\n", 0, o["start"]) + 1, original[o["start"]:o["end"]], o["repl"],
                 o["item"].get("reason")) for o in ops]
        sys.stdout.write(changes_table(rows, "Ř."))
    if args.output:
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
        sys.stderr.write(f"Uloženo {args.output} ({len(ops)} "
                         f"{cz_plural(len(ops), 'oprava', 'opravy', 'oprav')}).\n")
    else:
        if args.changes:
            sys.stdout.write("\n")
        sys.stdout.write(text)
    print_skipped(skipped, lambda item: f"ř. {item['line']}: " if "line" in item else "")
    if args.scan and args.output:
        print("\nZbývá v opraveném souboru:\n" + render_scan(*scan_text(text, args.only), lambda it: text), end="")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Apply Czech-typography fixes.")
    ap.add_argument("--input", required=True, help="Input .txt/.md file")
    ap.add_argument("--fixes", help="JSON file with findings (skip if --iterate uses internal scan)")
    ap.add_argument("--output", help="Output file (omit for stdout / use with --diff)")
    ap.add_argument("--only", "--min-severity", choices=["info", "warning", "error"], default="warning")
    ap.add_argument("--exclude", action="append", default=[],
                    help="Category to skip (repeatable)")
    ap.add_argument("--include-unsafe", action="store_true",
                    help="Also apply categories marked auto_safe=False (NOT recommended)")
    ap.add_argument("--iterate", type=int, default=2,
                    help="Re-scan/apply passes (default 2)")
    ap.add_argument("--diff", action="store_true", help="Print unified diff")
    ap.add_argument("--markdown-diff", action="store_true", help="Print markdown diff table")
    ap.add_argument("--report", action="store_true", help="Print summary after apply")
    ap.add_argument("--edits", action="append", default=[],
                    help="Edit-list JSON to apply, \"-\" for stdin (repeatable); replaces --fixes/--iterate")
    ap.add_argument("--scan", action="store_true",
                    help="Edit-list mode with the pre-scan as the first list; prints what is left in --output")
    ap.add_argument("--changes", action="store_true",
                    help="With --edits: print a table of the changes made")
    ap.add_argument("--accept-review", metavar="SPEC",
                    help='With --edits: also apply "review" items by number, "all" or "1,3,4" '
                         "(numbered across the --edits files in the order given, then in file order)")
    args = ap.parse_args(argv)

    if args.edits or args.scan:
        return run_edit_lists(args)

    with open(args.input, "r", encoding="utf-8") as fh:
        original = fh.read()

    excludes: Set[str] = set(DEFAULT_SKIP_CATEGORIES) | set(args.exclude)

    text = original
    total_applied = 0
    held: List[Dict[str, Any]] = []   # findings present but not auto-applied

    for i in range(max(1, args.iterate)):
        if args.fixes and i == 0:
            fixes = load_fixes(args.fixes)
        else:
            fixes = run_regex_scan(text, min_severity=args.only)

        eligible = filter_fixes(fixes, args.only, excludes,
                                include_unsafe=args.include_unsafe)
        if i == 0:
            # capture held-back items for reporting
            for f in fixes:
                if (f["category"] in excludes
                        or (not f.get("auto_safe", True)
                            and not args.include_unsafe)
                        or SEV_ORDER.get(f["severity"], 0) < SEV_ORDER[args.only]):
                    held.append(f)
        if not eligible:
            break
        new_text = apply_fixes_to_text(text, eligible)
        if new_text == text:
            break
        text = new_text
        total_applied += len(eligible)

    # Output
    if args.diff:
        sys.stdout.writelines(
            difflib.unified_diff(
                original.splitlines(keepends=True),
                text.splitlines(keepends=True),
                fromfile=args.input, tofile=args.output or "<stdout>",
            )
        )
    elif args.markdown_diff:
        sys.stdout.write(diff_markdown(original, text))
    elif args.output:
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)

    if args.report:
        sys.stderr.write(f"\n# Apply report\n")
        sys.stderr.write(f"- Aplikováno celkem: **{total_applied}** "
                         f"{cz_plural(total_applied, 'oprava', 'opravy', 'oprav')} přes {args.iterate} "
                         f"{cz_plural(args.iterate, 'průchod', 'průchody', 'průchodů')}.\n")
        if held:
            by_cat: Dict[str, int] = {}
            for h in held:
                by_cat[h["category"]] = by_cat.get(h["category"], 0) + 1
            sys.stderr.write(f"- K ručnímu posouzení ({len(held)}):\n")
            for cat, n in sorted(by_cat.items(), key=lambda x: -x[1]):
                sys.stderr.write(f"  - {cat}: {n}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
