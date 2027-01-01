#!/usr/bin/env python3
"""
validate_spec.py — check a build-spec before anyone builds from it.

The spec schema lives in references/building.md section 5. This enforces it, plus the
rules the skill spends four references arguing for: a named human on every gate, no
agent doing deterministic work, no unfilled placeholders, and test prompts wherever the
mechanism is a skill. Catching these here is cheaper than catching them in a review.

Usage:
    python scripts/validate_spec.py <spec.yaml> [<spec2.yaml> ...]
    python scripts/validate_spec.py --schema        # print the blank schema
    python scripts/validate_spec.py --selftest      # regression checks for the checker itself

Exit code 0 = clean (warnings allowed), 1 = errors found, 2 = couldn't read the file.
"""

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("This needs PyYAML:  pip install pyyaml  (in a virtual environment if the system Python refuses)", file=sys.stderr)
    sys.exit(2)

MECHANISMS = {"skill", "scheduled_task", "connector_workflow", "script", "parallel_runs", "project"}
TOOL_TYPES = {"connector", "system", "library", "none"}
ACCESS_STATES = {"confirmed", "blocked", "unconfirmed"}
GATE_REASONS = {"regulatory", "irreversible", "adversarial", "novel judgement", "novel_judgement",
                "regulace", "regulator", "ze zákona", "nevratn", "protistran", "nový úsudek", "odborný úsudek"}
CADENCE = ("day", "week", "month", "quarter", "year", "hour", ":", "daily", "morning",
           "každ", "denně", "týdně", "měsíčně", "čtvrtlet", "ročně", "hodin")
VAGUE = {"the team", "team", "the group", "someone", "us", "we", "tbd", "n/a", "-", "owner", "role",
         "tým", "někdo", "kancelář", "vedení"}
REQUIRED = ["name", "mechanism", "one_liner", "trigger", "steps", "outputs", "success_criteria"]
# Skill hosts reject these words in a skill's name; catching it here beats a failed upload.
RESERVED_IN_SKILL_NAMES = ("claude", "anthropic")
MAX_SKILL_NAME = 64

# What an unfilled template slot looks like. Deliberately narrow: test prompts and
# example messages legitimately contain "...", emails in <angle brackets>, and words
# like TODO, and flagging those as placeholders trains people to ignore the check.
#   - <a few words>     but not <jana@firm.cz>, <https://...>, or <a href=...>
#   - a value that is ONLY "..." / "…"
#   - a value that STARTS with TODO / FIXME / TBD
TEMPLATE_SLOT = re.compile(r"<[^<>@/=:]{1,60}>")
ELLIPSIS_ONLY = re.compile(r"^\s*(\.\.\.|…)\s*$")
LEADING_TODO = re.compile(r"^\s*(TODO|FIXME|TBD)\b")


def _text(node):
    """Flatten any nested structure to searchable text."""
    if isinstance(node, dict):
        return " ".join(_text(v) for v in node.values())
    if isinstance(node, list):
        return " ".join(_text(v) for v in node)
    return str(node)


def _leaves(node):
    """Every scalar value in a nested structure, as text."""
    if isinstance(node, dict):
        for v in node.values():
            yield from _leaves(v)
    elif isinstance(node, list):
        for v in node:
            yield from _leaves(v)
    elif node is not None:
        yield str(node)


def _placeholder(node):
    for leaf in _leaves(node):
        for pattern in (TEMPLATE_SLOT, ELLIPSIS_ONLY, LEADING_TODO):
            hit = pattern.search(leaf)
            if hit:
                return hit.group(0).strip()
    return None


def validate(spec_doc, label):
    errors, warnings = [], []
    spec = spec_doc.get("automation", spec_doc) if isinstance(spec_doc, dict) else None
    if not isinstance(spec, dict):
        return [f"{label}: top level should be a mapping, optionally under 'automation:'"], []

    for field in REQUIRED:
        if not spec.get(field):
            errors.append(f"missing required field: {field}")

    for field in ("inputs", "steps", "human_checkpoints", "outputs", "tools_and_data", "edge_cases",
                  "success_criteria", "test_prompts"):
        if spec.get(field) and not isinstance(spec[field], list):
            errors.append(f"'{field}' should be a list, one item per '- ' line")
            spec = {**spec, field: []}
    trigger = spec.get("trigger")
    if trigger and not (isinstance(trigger, dict) and trigger.get("when")):
        errors.append("trigger needs a 'when': request phrases, a schedule or a system event")

    mech = str(spec.get("mechanism", "")).strip()
    if mech and mech not in MECHANISMS:
        errors.append(f"mechanism '{mech}' is not one of: {', '.join(sorted(MECHANISMS))}")

    name = str(spec.get("name", ""))
    if name and not re.match(r"^[a-z0-9-]+$", name):
        errors.append(f"name '{name}' should be kebab-case — it becomes a folder or task name")
    if mech == "skill" and name:
        reserved = [w for w in RESERVED_IN_SKILL_NAMES if w in name]
        if reserved:
            errors.append(f"skill name '{name}' contains '{reserved[0]}', which skill hosts reject — "
                          f"rename it before scaffolding")
        if len(name) > MAX_SKILL_NAME:
            errors.append(f"skill name is {len(name)} characters; the limit is {MAX_SKILL_NAME}")

    # Placeholders left in a delivered spec mean nobody filled it in.
    for key, value in spec.items():
        hit = _placeholder(value)
        if hit:
            errors.append(f"unfilled placeholder in '{key}': {hit!r}")

    # Accountability: every gate needs a real, named person and a stated reason.
    gates = spec.get("human_checkpoints") or []
    for g in gates:
        if not isinstance(g, dict):
            errors.append("each human_checkpoint should be a mapping with after/approves/why")
            continue
        who = str(g.get("approves", "")).strip()
        if not who:
            errors.append("a human_checkpoint has no 'approves' — name the person on the hook")
        elif who.lower() in VAGUE:
            errors.append(f"human_checkpoint approver '{who}' is not a person. 'The team' is not an answer")
        # Both spellings are standard English; only one used to be accepted.
        why = str(g.get("why", "")).strip().lower().replace("judgment", "judgement")
        if not why:
            errors.append(f"checkpoint approved by '{who}' has no 'why'")
        elif not any(r in why for r in GATE_REASONS):
            warnings.append(f"checkpoint reason '{why}' isn't one of the four accountability triggers "
                            f"(regulatory / irreversible / adversarial / novel judgement) — is it a real gate?")
        if not str(g.get("after", "")).strip():
            warnings.append(f"checkpoint approved by '{who}' doesn't say which step it follows")

    # Mechanism-specific expectations.
    prompts = spec.get("test_prompts") or []
    if mech == "skill":
        if not prompts:
            errors.append("a skill spec needs test_prompts — they seed skill-creator's evals directly")
        elif len(prompts) < 2:
            warnings.append("only one test prompt; two or three exercise the triggering better")
    if mech == "script" and prompts:
        warnings.append("a script isn't prompted — test it with fixture files instead of test_prompts")
    if mech == "scheduled_task":
        when = _text(spec.get("trigger", "")).lower()
        if not any(k in when for k in CADENCE):
            warnings.append("scheduled_task trigger doesn't state a cadence")
    if mech in ("skill", "scheduled_task", "parallel_runs") and not spec.get("human_checkpoints"):
        warnings.append("no human checkpoint at all. If nothing needs approval, say why — an empty "
                        "accountability bucket usually means the risk hasn't been found")

    if not spec.get("edge_cases"):
        warnings.append("no edge_cases — what happens on messy input, missing data, or low confidence?")

    # Access is the finding that most often gets lost between the diagnosis and the spec:
    # Phase 3 knows a connector is out of reach, and unless the spec carries that forward,
    # nothing downstream can tell an assumption from a fact. So it is checked structurally,
    # never by looking for the word "connector" in prose — that mis-fires in both
    # directions (a spec saying "no connector needed" is not a connector dependency).
    tools = spec.get("tools_and_data") or []
    unstructured = [t for t in tools if not isinstance(t, dict)]
    if unstructured:
        warnings.append(
            f"{len(unstructured)} tools_and_data entr{'y is' if len(unstructured) == 1 else 'ies are'} "
            f"plain text, so access can't be verified. Use: "
            f"- name: <tool>, type: connector|system|library|none, access: confirmed|blocked|unconfirmed"
        )
    if not tools:
        warnings.append("no tools_and_data, so nobody can tell which access this needs. List each tool, "
                        "or one entry with type: none if it needs nothing")
    for t in tools:
        if not isinstance(t, dict):
            continue
        name = t.get("name", "unnamed tool")
        ttype = str(t.get("type", "")).strip().lower()
        access = str(t.get("access", "")).strip().lower()
        if ttype and ttype not in TOOL_TYPES:
            errors.append(f"tool '{name}' has type '{ttype}' (use: {', '.join(sorted(TOOL_TYPES))})")
        if access and access not in ACCESS_STATES:
            errors.append(f"tool '{name}' has access '{access}' (use: {', '.join(sorted(ACCESS_STATES))})")
        if ttype == "none":
            continue
        if not access:
            errors.append(f"tool '{name}' doesn't state its access. An unstated assumption is the "
                          f"thing this check exists to catch")
        elif access == "blocked":
            errors.append(f"tool '{name}' is access-BLOCKED, so this spec can't be built as written. "
                          f"It's a build-later item: name who clears the access, or respec it around "
                          f"what is reachable today")
        elif access == "unconfirmed":
            warnings.append(f"tool '{name}' has unconfirmed access — verify it before anyone builds, "
                            f"or treat this as build-later")

    if mech == "connector_workflow" and not any(
            isinstance(t, dict) and t.get("type") == "connector" for t in tools):
        warnings.append("mechanism is connector_workflow but no tool is typed as a connector")

    return [f"{label}: {e}" for e in errors], [f"{label}: {w}" for w in warnings]


SCHEMA = """automation:
  name: <short-kebab-name>
  mechanism: skill            # skill | scheduled_task | connector_workflow | script | parallel_runs | project
  one_liner: <what it does, one sentence>
  trigger:
    when: <request phrase(s) | schedule | system event>
  inputs:
    - name: <input>
      source: <user paste | Drive | Gmail | connector | file>
  steps:
    - <step 1, verb-first>
  human_checkpoints:
    - after: <step>
      approves: <a named person, not a group>
      why: <regulatory | irreversible | adversarial | novel judgement>
  outputs:
    - name: <output>
      format: <doc | table | message | file | json>
  tools_and_data:
    - name: <tool or system>
      type: connector          # connector | system | library | none
      access: unconfirmed      # confirmed | blocked | unconfirmed — an unstated assumption is the bug
  edge_cases:
    - case: <messy input / missing data / low confidence>
      handling: <stop and ask | escalate to owner | skip and log>
  success_criteria:
    - <testable condition>
  test_prompts:
    - <realistic user prompt>
  value_note: <why it clears the value bar>
"""


def selftest():
    """Regression checks for the false positives and gaps this checker has had."""
    import copy
    here = Path(__file__).resolve().parent.parent
    example = yaml.safe_load((here / "assets" / "example-tier1-reply.spec.yaml").read_text(encoding="utf-8"))
    template = yaml.safe_load((here / "assets" / "spec.template.yaml").read_text(encoding="utf-8"))

    def variant(fn):
        doc = copy.deepcopy(example)
        fn(doc["automation"])
        return validate(doc, "t")

    def no_error_about(result, word):
        return not any(word in e for e in result[0])

    checks = [
        ("the filled example is clean", validate(example, "t") == ([], [])),
        ("the blank template is caught as unfilled",
         any("unfilled placeholder" in e for e in validate(template, "t")[0])),
        ("'...' inside a test prompt is not a placeholder",
         no_error_about(variant(lambda s: s["test_prompts"].append("It fails... draft a reply?")), "placeholder")),
        ("an email in <angle brackets> is not a placeholder",
         no_error_about(variant(lambda s: s["test_prompts"].append("Reply to <jana@firm.cz> today")), "placeholder")),
        ("the word TODO mid-sentence is not a placeholder",
         no_error_about(variant(lambda s: s["test_prompts"].append("Turn my TODO list into tasks")), "placeholder")),
        ("a value that starts with TODO is a placeholder",
         not no_error_about(variant(lambda s: s.update(one_liner="TODO write this")), "placeholder")),
        ("a value that is only '...' is a placeholder",
         not no_error_about(variant(lambda s: s["steps"].append("...")), "placeholder")),
        ("'novel judgment' (US spelling) is a recognised gate reason",
         not any("accountability triggers" in w for w in
                 variant(lambda s: s["human_checkpoints"][0].update(why="novel judgment"))[1])),
        ("a skill named with a reserved word is rejected",
         not no_error_about(variant(lambda s: s.update(name="claude-reply-drafter")), "hosts reject")),
        ("a tool with no stated access is an error",
         not no_error_about(variant(lambda s: s["tools_and_data"][0].pop("access")), "access")),
        ("a blocked tool is an error",
         not no_error_about(variant(lambda s: s["tools_and_data"][0].update(access="blocked")), "BLOCKED")),
        ("a vague Czech approver is caught",
         not no_error_about(variant(lambda s: s["human_checkpoints"][0].update(approves="tým")), "not a person")),
        ("a Czech cadence and gate reason are recognised",
         variant(lambda s: (s.update(mechanism="scheduled_task", trigger={"when": "každé pondělí ráno"}),
                            s["human_checkpoints"][0].update(why="nevratné rozhodnutí"))) == ([], [])),
        ("a file that isn't a mapping is an error, not a crash", bool(validate(["a"], "t")[0])),
        ("steps written as one string are an error",
         not no_error_about(variant(lambda s: s.update(steps="Read and write")), "should be a list")),
        ("a trigger without 'when' is an error",
         not no_error_about(variant(lambda s: s.update(trigger={"when": None, "x": 1})), "needs a 'when'")),
        ("missing tools_and_data is a warning",
         any("no tools_and_data" in w for w in variant(lambda s: s.pop("tools_and_data"))[1])),
    ]
    ok = True
    for label, passed in checks:
        print(("  PASS  " if passed else "  FAIL  ") + label)
        ok &= bool(passed)
    print("\nAll checks passed." if ok else "\nFAILURES in the spec checker.")
    return 0 if ok else 1


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--schema":
        print(SCHEMA)
        return 0
    if argv[0] == "--selftest":
        return selftest()

    all_errors, all_warnings = [], []
    for path in argv:
        p = Path(path)
        if not p.exists():
            print(f"No such file: {path}", file=sys.stderr)
            return 2
        try:
            docs = [d for d in yaml.safe_load_all(p.read_text(encoding="utf-8")) if d]
        except yaml.YAMLError as e:
            print(f"{p.name}: invalid YAML — {e}", file=sys.stderr)
            return 2
        if not docs:
            all_errors.append(f"{p.name}: file is empty")
        for i, doc in enumerate(docs):
            label = p.name if len(docs) == 1 else f"{p.name}[{i}]"
            e, w = validate(doc, label)
            all_errors += e
            all_warnings += w

    for e in all_errors:
        print(f"  ERROR    {e}")
    for w in all_warnings:
        print(f"  warning  {w}")
    if not all_errors and not all_warnings:
        print("  Spec is clean — safe to build from.")
    elif not all_errors:
        print(f"\n{len(all_warnings)} warning(s), no errors. Buildable, but read them first.")
    else:
        print(f"\n{len(all_errors)} error(s) — fix before building.")
    return 1 if all_errors else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except BrokenPipeError:
        # Piped into head/less and the reader closed early — not an error.
        sys.stderr.close()
        sys.exit(0)
