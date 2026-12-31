#!/usr/bin/env python3
"""
scan_batch.py — Run the deterministic pre-scan over many files at once.

Built for multi-file workflows (e.g. "zkontroluj všechny dokumenty v téhle
složce"). Emits a compact per-file + per-category summary, and optionally the
full findings as JSON for downstream fixing.

Usage:
    python3 scripts/scan_batch.py docs/ --min-severity warning
    python3 scripts/scan_batch.py "docs/**/*.md" --json > findings.json
    python3 scripts/scan_batch.py a.txt b.txt c.docx --min-severity error

Reads .txt and .md directly. A .docx is read the way docx_redline.py reads it
(tables, headers, footers and footnotes too; tracked changes as accepted); without
lxml it is skipped with a note. Fix files one by one with docx_redline.py.
"""
import argparse
import glob
import importlib.util
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from apply_fixes import cz_plural  # noqa: E402


def load_scanner():
    spec = importlib.util.spec_from_file_location(
        "regex_scan", os.path.join(HERE, "regex_scan.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["regex_scan"] = mod
    spec.loader.exec_module(mod)
    return mod


def read_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".txt", ".md", ".csv", ".tex", ".html", ".htm"):
        return open(path, encoding="utf-8", errors="replace").read()
    if ext == ".docx":
        try:
            import docx_redline as dr
        except ImportError:  # lxml missing
            return None
        doc = dr.Doc(path)
        return "\n".join(dr.display(dr.para_chars(p)).translate(dr.SCAN_MAP) for _, p in doc.paras())
    return None


def expand(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for f in files:
                    if os.path.splitext(f)[1].lower() in (
                            ".txt", ".md", ".csv", ".tex", ".html", ".htm", ".docx"):
                        out.append(os.path.join(root, f))
        elif any(ch in p for ch in "*?["):
            out.extend(glob.glob(p, recursive=True))
        else:
            out.append(p)
    # dedupe, stable
    seen, uniq = set(), []
    for p in out:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return uniq


def main(argv=None):
    ap = argparse.ArgumentParser(description="Batch Czech pre-scan over many files.")
    ap.add_argument("paths", nargs="+", help="files, folders, or globs")
    ap.add_argument("--min-severity", choices=["info", "warning", "error"], default="warning")
    ap.add_argument("--json", action="store_true", help="emit full findings as JSON")
    args = ap.parse_args(argv)

    scanner = load_scanner()
    files = expand(args.paths)

    report = {"min_severity": args.min_severity, "files": [], "totals": Counter()}
    skipped = []

    for path in files:
        text = read_text(path)
        if text is None:
            skipped.append(path)
            continue
        findings = scanner.scan(text, min_severity=args.min_severity)
        by_cat = Counter(f.category for f in findings)
        report["totals"].update(by_cat)
        report["files"].append({
            "path": path,
            "n": len(findings),
            "by_category": dict(by_cat),
            "findings": [f.to_dict() for f in findings] if args.json else None,
        })

    if args.json:
        report["totals"] = dict(report["totals"])
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    # human summary
    n = len(report["files"])
    print(f"{cz_plural(n, 'Prohledán', 'Prohledány', 'Prohledáno')} {n} "
          f"{cz_plural(n, 'soubor', 'soubory', 'souborů')} (severity ≥ {args.min_severity}).\n")
    for fr in sorted(report["files"], key=lambda x: -x["n"]):
        if fr["n"] == 0:
            print(f"  ✓ {fr['path']}  — bez nálezů")
        else:
            cats = ", ".join(f"{k}×{v}" for k, v in sorted(fr["by_category"].items(), key=lambda kv: -kv[1]))
            print(f"  ⚠ {fr['path']}  — {fr['n']} {cz_plural(fr['n'], 'nález', 'nálezy', 'nálezů')}  ({cats})")
    if report["totals"]:
        print("\nCelkem podle kategorií:")
        for k, v in sorted(report["totals"].items(), key=lambda kv: -kv[1]):
            print(f"    {k:18s} {v}")
    if skipped:
        print(f"\nPřeskočeno ({len(skipped)}, nepodporovaný formát / chybí python-docx):")
        for p in skipped:
            print(f"    {p}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        try:
            sys.stdout.close()
        finally:
            sys.exit(0)
