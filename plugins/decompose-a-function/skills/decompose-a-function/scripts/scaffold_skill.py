#!/usr/bin/env python3
"""
scaffold_skill.py — turn a validated build-spec into a real skill folder.

This is what makes Phase 6 a build rather than a promise: a spec goes in, a working
skill folder comes out, and skill-creator picks it up from there to draft properly and
iterate against the tests. It scaffolds; it does not pretend to be the finished skill.

Usage:
    python scripts/scaffold_skill.py <spec.yaml> --out <parent-directory>
    python scripts/scaffold_skill.py <spec.yaml> --out /tmp --force

Produces:
    <out>/<name>/SKILL.md                          drafted frontmatter + body from the spec
    <out>/<name>/evals/<case>/prompt.md            one test case per spec test_prompt, in the
    <out>/<name>/evals/<case>/case.yaml            case-folder layout `claude plugin eval`
    <out>/<name>/evals/<case>/graders/01-...md     reads

Refuses to run on specs that fail validate_spec.py, and refuses non-skill mechanisms —
a scheduled task or a script is set up differently and shouldn't be dressed as a skill.
"""

import argparse
import re
import sys
import textwrap
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import yaml
except ImportError:
    print("This needs PyYAML:  pip install pyyaml  (in a virtual environment if the system Python refuses)", file=sys.stderr)
    sys.exit(2)

from validate_spec import validate  # noqa: E402

MAX_DESCRIPTION = 1024
RESERVED_CASE_NAMES = {"results", "mocks", "node_modules", "files", "true", "false", "null"}
PROMPT_SETTINGS = """---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---
"""
GRADER_HEADER = """---
type: llm
focus: trace
weight: 1
---
"""


def build_description(spec):
    """
    Compose a description from the spec's own fields, front-loading the trigger surface
    because that is what decides whether the skill ever runs. Truncation is deliberate
    and reported rather than silent — an over-long description is rejected on upload.
    """
    one = str(spec.get("one_liner", "")).strip().rstrip(".")
    when = str((spec.get("trigger") or {}).get("when", "")).strip().rstrip(".")
    outs = ", ".join(str(o.get("name", "")) for o in (spec.get("outputs") or []) if isinstance(o, dict))
    gates = [g for g in (spec.get("human_checkpoints") or []) if isinstance(g, dict)]

    parts = [f"{one}."]
    if when:
        parts.append(f"Use when: {when} — even if the request doesn't name this skill.")
    if outs:
        parts.append(f"Produces {outs}.")
    if gates:
        g = gates[0]
        who = g.get("approves", "a named approver")
        after = g.get("after")
        parts.append(f"Stops for {who} to approve" + (f" after '{after}'" if after else "")
                     + " before anything counts.")
    desc = " ".join(parts).replace("<", "").replace(">", "")
    truncated = False
    if len(desc) > MAX_DESCRIPTION:
        desc, truncated = desc[: MAX_DESCRIPTION - 1].rsplit(" ", 1)[0] + ".", True
    return desc, truncated


def frontmatter(name, desc):
    """A folded block keeps a long description readable and needs no escaping."""
    wrapped = textwrap.wrap(desc, width=98, break_long_words=False, break_on_hyphens=False)
    return "---\nname: " + name + "\ndescription: >-\n" + "".join(f"  {w}\n" for w in wrapped) + "---\n\n"


def build_body(spec):
    L = [f"# {spec.get('name', 'unnamed')}", ""]
    L.append(str(spec.get("one_liner", "")).strip())
    L.append("")
    L.append("> Scaffolded from a decompose-a-function build-spec. The structure is real; the wording")
    L.append("> needs a pass from someone who knows the work. Run it on the test cases in evals/, then")
    L.append("> hand it to skill-creator to iterate.")
    L.append("")

    inputs = spec.get("inputs") or []
    if inputs:
        L += ["## Inputs", ""]
        for i in inputs:
            if isinstance(i, dict):
                L.append(f"- **{i.get('name','input')}** — from {i.get('source','?')}")
        L.append("")

    L += ["## Steps", ""]
    for n, step in enumerate(spec.get("steps") or [], 1):
        L.append(f"{n}. {step}")
    L.append("")

    gates = spec.get("human_checkpoints") or []
    if gates:
        L += ["## Human checkpoints", "",
              "The automation stops at each of these. They exist because someone is answerable for the "
              "result, so give the approver what they need to actually check it.", ""]
        for g in gates:
            if isinstance(g, dict):
                L.append(f"- After **{g.get('after','the draft')}**, **{g.get('approves','a named person')}** "
                         f"approves — {g.get('why','accountability')}. Present the reasoning and sources so "
                         f"the approver can actually check it, then stop and wait.")
        L.append("")

    outs = spec.get("outputs") or []
    if outs:
        L += ["## Output", ""]
        for o in outs:
            if isinstance(o, dict):
                L.append(f"- **{o.get('name','output')}** as {o.get('format','text')}")
        L.append("")

    edges = spec.get("edge_cases") or []
    if edges:
        L += ["## Edge cases", ""]
        for e in edges:
            if isinstance(e, dict):
                L.append(f"- **{e.get('case','unexpected input')}** → {e.get('handling','stop and ask')}")
        L.append("")

    crit = spec.get("success_criteria") or []
    if crit:
        L += ["## What good looks like", ""] + [f"- {c}" for c in crit] + [""]

    tools = spec.get("tools_and_data") or []
    if tools:
        L += ["## Tools and data", ""]
        for t in tools:
            if isinstance(t, dict):
                bits = [f"**{t.get('name', 'unnamed')}**"]
                if t.get("type"):
                    bits.append(f"({t['type']})")
                if t.get("access"):
                    bits.append(f"— access {t['access']}")
                L.append("- " + " ".join(bits))
            else:
                L.append(f"- {t}")
        L.append("")
        L.append("If any of these turns out to be unreachable, stop and say so rather than working "
                 "around it silently — a quiet workaround is how a spec becomes fiction.")
        L.append("")
    return "\n".join(L)


def case_name(prompt, taken):
    """Lowercase, hyphenated, starts with a letter, a few words — skill-creator's rules."""
    ascii_text = unicodedata.normalize("NFKD", prompt).encode("ascii", "ignore").decode()
    words = ascii_text.lower().split()[:6]
    slug = re.sub(r"[^a-z0-9]+", "-", " ".join(words))[:48].strip("-")
    if not slug or not slug[0].isalpha():
        slug = f"case-{slug}".strip("-")
    if slug in RESERVED_CASE_NAMES:
        slug = f"case-{slug}"
    name, n = slug, 2
    while name in taken:
        name, n = f"{slug}-{n}", n + 1
    taken.add(name)
    return name


def expected_outcome(spec):
    lines = [str(spec.get("one_liner", "")).strip()]
    crit = spec.get("success_criteria") or []
    if crit:
        lines.append("Success looks like:")
        lines += [f"- {c}" for c in crit]
    for g in spec.get("human_checkpoints") or []:
        if isinstance(g, dict):
            lines.append(f"It stops for {g.get('approves', 'the approver')} to approve after "
                         f"'{g.get('after', 'the draft')}' instead of finishing on its own.")
    return lines


def write_cases(target, spec):
    prompts = [str(p).strip() for p in (spec.get("test_prompts") or []) if str(p).strip()]
    taken, written = set(), []
    outcome = expected_outcome(spec)
    for prompt in prompts:
        name = case_name(prompt, taken)
        case = target / "evals" / name
        (case / "graders").mkdir(parents=True, exist_ok=True)
        (case / "prompt.md").write_text(PROMPT_SETTINGS + "\n" + prompt + "\n", encoding="utf-8")
        (case / "case.yaml").write_text(
            'schema_version: "1.1"\n'
            f"name: {name}\n"
            "expected_outcome: |\n" + "".join(f"  {line}\n" for line in outcome),
            encoding="utf-8")
        # A placeholder grader, so the case loads. skill-creator replaces it with real
        # assertions once it has seen what a run produces.
        (case / "graders" / "01-expected-output.md").write_text(
            GRADER_HEADER + "\nThe result matches this description: " + " ".join(outcome) + "\n",
            encoding="utf-8")
        written.append(name)
    return written


def main():
    ap = argparse.ArgumentParser(description="Scaffold a skill folder from a build-spec")
    ap.add_argument("spec")
    ap.add_argument("--out", required=True, help="parent directory to create the skill folder in")
    ap.add_argument("--force", action="store_true", help="overwrite an existing folder's files")
    args = ap.parse_args()

    path = Path(args.spec)
    if not path.exists():
        print(f"No such file: {path}", file=sys.stderr)
        return 2
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    spec = doc.get("automation", doc)

    errors, warnings = validate(doc, path.name)
    if errors:
        print("Spec has errors — fix these before scaffolding:", file=sys.stderr)
        for e in errors:
            print(f"  ERROR    {e}", file=sys.stderr)
        return 1
    for w in warnings:
        print(f"  warning  {w}")

    mech = spec.get("mechanism")
    if mech != "skill":
        print(f"\nMechanism is '{mech}', not 'skill'. This scaffolds skills only — and dressing a "
              f"{mech} as a skill is the mistake the method exists to prevent.\n"
              f"See references/building.md section 7 for how to stand up a {mech}.",
              file=sys.stderr)
        return 1

    name = spec["name"]
    target = Path(args.out) / name
    if target.exists() and not args.force:
        print(f"{target} already exists. Use --force to overwrite.", file=sys.stderr)
        return 1
    target.mkdir(parents=True, exist_ok=True)

    desc, truncated = build_description(spec)
    (target / "SKILL.md").write_text(frontmatter(name, desc) + build_body(spec), encoding="utf-8")
    cases = write_cases(target, spec)

    print(f"\nScaffolded {target}")
    print(f"  SKILL.md   description {len(desc)} chars"
          f"{' (TRUNCATED to fit the 1024 limit — rewrite it)' if truncated else ''}")
    print(f"  evals/     {len(cases)} test case(s): {', '.join(cases) or 'none'}")
    print("\nNext: run it on one of its test cases, then hand this folder to skill-creator to draft "
          "properly and iterate. The description is a starting point, not a finished one — triggering "
          "is what makes or breaks a skill, and it deserves a human pass.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.stderr.close()
        sys.exit(0)
