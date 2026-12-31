#!/usr/bin/env python3
"""
decompose.py — the deterministic core of the decompose-a-function skill.

Everything here is arithmetic and rule-application: the blended multiplier (three
readings of it), its sensitivity to the weights, value x feasibility ranking,
mechanism selection, and the honesty checks. Doing it by hand is how the number
quoted in Phase 2 stops matching the one in Phase 5.

Usage:
    python scripts/decompose.py analyze <tasks.json> [--json] [--top N] [--session]
    python scripts/decompose.py example [--legal]  # print a fixture to adapt
    python scripts/decompose.py selftest           # verify against the worked examples

Input schema (JSON):
{
  "function": "Customer support - tier 1",
  "tasks": [
    {
      "name": "Draft replies to common tickets",
      "bucket": "agent" | "draft" | "human",
      "band": "high" | "mid" | "flat" | "tail",
      "weight": 4,                     # relative effort share; normalised for you
      "trigger": "ask" | "sched" | "event" | "bulk",   # default "ask"
      "deterministic": false,          # true => it's code, not an agent
      "access": "ok" | "unconfirmed" | "blocked",       # can we reach the data today?
      "owner": "",                     # required for human-only work
      "volume": "low" | "high"         # high volume stresses approval gates
    }
  ]
}

"confirmed" is accepted as a synonym for "ok", so the task file and the build-spec
(validate_spec.py) can share one vocabulary. Unknown values are rejected rather than
guessed at: a typo in "access" used to land a blocked task on the build-now list.

No third-party dependencies. Python 3.8+.
"""

import argparse
import json
import sys
from pathlib import Path

# --- Constants shared with references/method.md -----------------------------------

BANDS = {
    "high": {"label": "High 20-50x", "m": 30.0},
    "mid":  {"label": "Middle 2-3x", "m": 2.5},
    "flat": {"label": "Flat ~1x",    "m": 1.0},
    "tail": {"label": "Tail 0.7x",   "m": 0.7},
}
BUCKETS = {"agent": "Agent does", "draft": "Agent drafts -> human approves", "human": "Human only"}
TRIGGERS = {"ask": "on request", "sched": "on a schedule", "event": "system event", "bulk": "across many"}
ACCESS = {"ok": "ok", "confirmed": "ok", "unconfirmed": "unconfirmed", "blocked": "blocked"}
VOLUMES = {"low", "high"}
VAGUE_OWNERS = {"", "the team", "team", "the group", "someone", "us", "we", "tbd", "n/a", "-"}

# A task is "inert" when its weight barely moves the headline. Relative to the largest
# swing, because an absolute threshold stops firing as soon as the task list grows.
INERT_FRACTION = 0.15

# The three readings of the multiplier. "planned" is the headline; the other two exist
# to show what the plan is protecting you from, and what redesign could add on top.
SCENARIOS = ("blind", "planned", "subtracted")


# --- Core maths ------------------------------------------------------------------

def effective_multiplier(task, scenario):
    """
    What this task's time is divided by under each reading.

    blind      — every task is pointed at an agent at its band's multiplier, as if no one
                 had run the diagnosis. Tail work comes back slower than it went out.
    planned    — what following THIS plan does: tasks the analysis builds get their band,
                 tasks it skips or keeps human stay as they are today (1x). Counting
                 human-only tail work at 0.7x would claim the plan automates it; it doesn't.
    subtracted — planned, but tail-band work stops happening altogether. That is redesign,
                 not automation, and it's why "subtract the tail" is next move #1.
    """
    if scenario == "subtracted" and task["band"] == "tail":
        return None  # the work is gone
    if scenario == "blind":
        return BANDS[task["band"]]["m"]
    _, action, _ = mechanism_of(task)
    return BANDS[task["band"]]["m"] if action == "build" else 1.0


def blended(tasks, scenario="planned"):
    """blended = 1 / sum(share_i / m_i). Human-heavy tasks dominate the denominator."""
    live = [t for t in tasks if t["weight"] > 0]
    if not live:
        return None
    total = sum(t["weight"] for t in live)
    denom = 0.0
    for t in live:
        m = effective_multiplier(t, scenario)
        if m is None:
            continue
        denom += (t["weight"] / total) / m
    return 1.0 / denom if denom else None


def sensitivity(tasks):
    """
    Perturb each weight by half and double, and see how far the planned headline moves.

    The perturbed numbers aren't the point. The point is that one arguable weight usually
    swings the blend more than any modelling choice — which is the argument for reporting
    a range, and for not letting a room spend twenty minutes on one weight.
    """
    base = blended(tasks)
    if base is None:
        return None
    lo = hi = base
    drivers = []
    for i, t in enumerate(tasks):
        if t["weight"] <= 0:
            continue
        swings = []
        for factor in (0.5, 2.0):
            perturbed = [dict(x) for x in tasks]
            perturbed[i]["weight"] = t["weight"] * factor
            b = blended(perturbed)
            if b is None:
                continue
            swings.append(b)
            lo, hi = min(lo, b), max(hi, b)
        if swings:
            drivers.append({"name": t["name"], "band": t["band"], "bucket": t["bucket"],
                            "swing": max(swings) - min(swings)})
    drivers.sort(key=lambda d: (-d["swing"], d["name"]))  # stable across runs
    top_swing = drivers[0]["swing"] if drivers else 0.0
    inert = [d for d in drivers if top_swing > 0 and d["swing"] < INERT_FRACTION * top_swing]
    return {"base": base, "low": lo, "high": hi, "drivers": drivers, "inert": inert}


def value_of(task, total_weight):
    """Fraction of the FUNCTION's total time this frees if automated. Negative for tail work."""
    share = task["weight"] / total_weight if total_weight else 0.0
    m = BANDS[task["band"]]["m"]
    return share * (1.0 - 1.0 / m)


def feasibility_of(task):
    """
    How buildable it is today. Returns (label, friction, blockers).

    Friction lowers the label but doesn't park the task: an approval gate is a design
    element, not an obstacle, and an event trigger is setup work someone can do this week.
    Blockers park it as build-later: if the data is out of reach, nothing gets built.
    """
    score, friction, blockers = 3, [], []
    if task["access"] == "blocked":
        blockers.append("data out of reach today")
    elif task["access"] == "unconfirmed":
        score -= 1
        friction.append("access unconfirmed")
    if task["bucket"] == "human":
        score -= 2
        friction.append("accountability sits with a person")
    elif task["bucket"] == "draft":
        score -= 1
        friction.append("needs an approval gate")
    if task["trigger"] == "event":
        score -= 1
        friction.append("needs connector wiring")
    label = "high" if score >= 3 else "med" if score == 2 else "low"
    return label, friction, blockers


def mechanism_of(task):
    """
    Which Claude mechanism would run this, plus flags worth surfacing.

    Mirrors references/claude-capabilities.md section 2. Determinism beats trigger shape:
    if the output must be identical every time, it's code. Flags carry facts the mechanism
    label alone would hide — above all tail-band work, which is this method's signature
    finding and which used to disappear behind "keep human".
    """
    flags = []
    if task["band"] == "tail":
        flags.append("tail")
    if task.get("deterministic"):
        flags.append("deterministic")
    if task.get("access") == "blocked":
        flags.append("access-blocked")
    elif task.get("access") == "unconfirmed":
        flags.append("access-unconfirmed")

    if task["bucket"] == "human":
        return "keep human", "keep", flags
    if task["band"] == "tail":
        return "script, or don't automate", "skip", flags
    if task["band"] == "flat":
        return "question it", "skip", flags

    gate = " -> approve" if task["bucket"] == "draft" else ""
    if task.get("deterministic"):
        return "script" + gate, "build", flags
    base = {"sched": "scheduled task", "event": "connector workflow",
            "bulk": "parallel runs -> skill"}.get(task.get("trigger", "ask"), "skill")
    return base + gate, "build", flags


# --- Honesty checks --------------------------------------------------------------

def checks_for(tasks, total_weight):
    """
    Returns (warnings, notes).

    Warnings need a decision from a person. Notes record what the engine already did on
    their behalf — telling someone to fix something that's already been fixed just trains
    them to stop reading the output.
    """
    warnings, notes = [], []
    agent_share = sum(t["weight"] for t in tasks if t["bucket"] == "agent") / total_weight
    if agent_share > 0.60:
        warnings.append(
            f"{agent_share:.0%} of effort sits in 'agent does'. That bucket is almost always "
            "over-filled — re-test the judgement-adjacent ones against 'drafts -> approve' "
            "(method.md section 1)."
        )
    if not any(t["bucket"] == "human" for t in tasks):
        warnings.append(
            "No human-only work at all. The risk hasn't been found yet, not eliminated — "
            "run the accountability test again (method.md section 4)."
        )
    for t in tasks:
        mech, action, _ = mechanism_of(t)
        if t["bucket"] == "human" and str(t.get("owner", "")).strip().lower() in VAGUE_OWNERS:
            warnings.append(f"'{t['name']}' is human-only with no named owner. 'The team' is not an answer.")
        if t.get("deterministic") and t["bucket"] in ("agent", "draft"):
            if mech.startswith("script"):
                notes.append(
                    f"'{t['name']}' was routed to a **script** rather than an agent because it's "
                    f"deterministic — cheaper, and testable against fixtures."
                )
            else:
                warnings.append(
                    f"'{t['name']}' is deterministic but landed on '{mech}'. Deterministic work "
                    f"belongs in code."
                )
        if t["bucket"] == "draft" and t.get("volume") == "high":
            warnings.append(
                f"'{t['name']}' routes high volume through an approval gate. Ask whether the approver "
                "can realistically check that many; if not, the gate is theatre."
            )
        if t.get("access") == "blocked" and t["bucket"] != "human":
            notes.append(
                f"'{t['name']}' is parked as build-later: the data is out of reach today. Name who can "
                f"clear that access — it's usually a person in the room, not a technical problem."
            )
        if t.get("access") == "unconfirmed" and action == "build":
            warnings.append(
                f"'{t['name']}' assumes access nobody has confirmed. Check the connector or permission "
                f"before building — and if it turns out blocked, it moves to build-later."
            )
    tail_share = sum(t["weight"] for t in tasks if t["band"] == "tail") / total_weight
    if tail_share > 0.20:
        warnings.append(
            f"{tail_share:.0%} of effort is in the tail band, where automation costs more than it "
            "saves. Subtracting that work is a faster win than automating anything."
        )
    return warnings, notes


# --- Analysis --------------------------------------------------------------------

def normalise(task):
    if "name" not in task or not str(task["name"]).strip():
        raise ValueError(f"every task needs a name (got {task!r})")
    raw_access = str(task.get("access", "ok")).strip().lower()
    try:
        weight = float(task.get("weight", 1))
    except (TypeError, ValueError):
        raise ValueError(f"{task['name']}: weight {task.get('weight')!r} isn't a number")
    t = {
        "name": task["name"],
        "bucket": task.get("bucket", "agent"),
        "band": task.get("band", "mid"),
        "weight": weight,
        "trigger": task.get("trigger", "ask"),
        "deterministic": bool(task.get("deterministic", False)),
        "access": ACCESS.get(raw_access, raw_access),
        "owner": task.get("owner", ""),
        "volume": str(task.get("volume", "low")).strip().lower(),
    }
    if t["bucket"] not in BUCKETS:
        raise ValueError(f"{t['name']}: unknown bucket {t['bucket']!r} (use agent/draft/human)")
    if t["band"] not in BANDS:
        raise ValueError(f"{t['name']}: unknown band {t['band']!r} (use high/mid/flat/tail)")
    if t["trigger"] not in TRIGGERS:
        raise ValueError(f"{t['name']}: unknown trigger {t['trigger']!r} (use ask/sched/event/bulk)")
    if raw_access not in ACCESS:
        raise ValueError(f"{t['name']}: unknown access {raw_access!r} (use ok/unconfirmed/blocked). "
                         f"Guessing here is how a blocked task ends up on the build-now list.")
    if t["volume"] not in VOLUMES:
        raise ValueError(f"{t['name']}: unknown volume {t['volume']!r} (use low/high)")
    if t["weight"] < 0:
        raise ValueError(f"{t['name']}: weight can't be negative")
    return t


def analyze(data):
    tasks = [normalise(t) for t in data.get("tasks", [])]
    if not tasks:
        raise ValueError("No tasks provided.")
    total = sum(t["weight"] for t in tasks)
    if total <= 0:
        raise ValueError("All weights are zero — give each task its rough share of the effort.")
    sens = sensitivity(tasks)
    warnings, notes = checks_for(tasks, total)

    rows = []
    for t in tasks:
        mech, action, flags = mechanism_of(t)
        feas, friction, blockers = feasibility_of(t)
        rows.append({
            "name": t["name"], "bucket": t["bucket"], "band": t["band"],
            "share": t["weight"] / total, "value": value_of(t, total),
            "feasibility": feas, "friction": friction, "blockers": blockers,
            "mechanism": mech, "action": action, "flags": flags, "owner": t.get("owner", ""),
            "volume": t["volume"], "deterministic": t["deterministic"], "access": t["access"],
        })
    rows.sort(key=lambda r: r["value"], reverse=True)

    scenarios = {s: blended(tasks, s) for s in SCENARIOS}
    if not any(t["band"] == "tail" for t in tasks):
        scenarios["subtracted"] = None  # nothing to subtract; don't print a duplicate number

    return {
        "function": data.get("function", "(unnamed function)"),
        "blended": sens["base"], "range": [sens["low"], sens["high"]],
        "scenarios": scenarios,
        "drivers": sens["drivers"], "inert": sens["inert"],
        "band_mix": {b: sum(t["weight"] for t in tasks if t["band"] == b) / total for b in BANDS},
        "rows": rows,
        "build_now":   [r for r in rows if r["action"] == "build" and not r["blockers"]],
        "build_later": [r for r in rows if r["action"] == "build" and r["blockers"]],
        "skip":        [r for r in rows if r["action"] in ("skip", "keep")],
        "warnings": warnings, "notes": notes,
    }


# --- Rendering -------------------------------------------------------------------

def _flagstr(row):
    shown = [f for f in row["flags"] if f != "access-blocked"]  # build-later says it already
    return f" _[{', '.join(shown)}]_" if shown else ""


def _x(v):
    return "n/a" if v is None else f"{v:.1f}×"


def _plain(lo, hi):
    """
    The same range in words a partner or office manager uses: the share of time saved.
    1.5x means the work takes two thirds as long, i.e. a third saved. Rounded to 5% so it
    doesn't claim more precision than the multiplier does.
    """
    def saved(m):
        return max(0, round((1 - 1 / m) * 20) * 5) if m and m > 0 else 0
    a, b = saved(lo), saved(hi)
    if b <= 0:
        return "saves no time overall"
    return f"cuts the time by roughly {a}%" if a == b else f"cuts the time by roughly {a}–{b}%"


def _readings(a):
    """The three readings, and one sentence on why they differ. Empty when they don't."""
    s = a["scenarios"]
    blind, planned, sub = s["blind"], s["planned"], s["subtracted"]
    differs = blind is not None and planned is not None and abs(blind - planned) >= 0.05
    if not differs and sub is None:
        return []
    parts = [f"automate everything blindly ≈ {_x(blind)}", f"follow this plan ≈ {_x(planned)}"]
    if sub is not None:
        parts.append(f"also stop doing the tail work ≈ {_x(sub)}")
    lines = [("Read it three ways: " if len(parts) == 3 else "Compare: ") + " · ".join(parts) + "."]
    why = []
    if differs and blind < planned:
        why.append("Blind automation scores lower because tail work comes back slower than it went out "
                   "— the plan leaves it alone.")
    elif differs and blind > planned:
        why.append("Blind automation only scores higher by pretending the human-only work gets automated. "
                   "It doesn't; that's the accountability line.")
    if sub is not None:
        why.append("The last number is redesign, not automation: it's what happens if the tail work stops "
                   "existing, which is why subtracting it is the first move.")
    if why:
        lines.append(" ".join(why))
    return lines


def render(a, top=3):
    """Emits the report shape documented in SKILL.md and building.md — one source of truth."""
    L = []
    lo, hi = a["range"]
    L.append(f"# Automation plan — {a['function']}")
    L.append("")
    L.append(f"**Honest read:** following this plan {_plain(lo, hi)} (blended ≈ {lo:.1f}–{hi:.1f}×; "
             f"point estimate {a['blended']:.1f}×; the weights are eyeballed, so quote the range).")
    L += _readings(a)
    drivers = [d for d in a["drivers"] if d["swing"] > 0][:2]
    if drivers:
        named = " and ".join(f"**{d['name']}** ({d['swing']:.1f}×)" for d in drivers)
        L.append(f"Most sensitive to {named} — getting either weight wrong by half moves the result "
                 f"more than any modelling choice. That sensitivity is the finding.")
    if a["inert"]:
        names = ", ".join(f"**{d['name']}**" for d in a["inert"][:2])
        L.append(f"Barely moves it at all: {names}. Middle-band work sits close to the blend already, "
                 f"so the biggest task by effort often isn't the one that sets the number — which is "
                 f"where rooms waste their argument.")
    mix = ", ".join(f"{BANDS[b]['label'].split()[0]} {a['band_mix'][b]:.0%}"
                    for b in ("high", "mid", "flat", "tail") if a["band_mix"][b] > 0)
    L.append(f"Effort by leverage band: {mix}.")
    L.append("")

    L += ["## Worth automating — the shortlist", "",
          "| # | Task | Frees | Feasibility | Mechanism |", "|---|---|---|---|---|"]
    for i, r in enumerate(a["build_now"][:top], 1):
        feas = r["feasibility"] + (f" — {'; '.join(r['friction'])}" if r["friction"] else "")
        L.append(f"| {i} | {r['name']}{_flagstr(r)} | {r['value']:+.0%} | {feas} | {r['mechanism']} |")
    if not a["build_now"]:
        L.append("| — | *nothing clears the bar yet* | | | |")
    L.append("")
    if len(a["build_now"]) > top:
        L.append(f"*{len(a['build_now']) - top} further candidate(s) below the cut — build the ones "
                 f"above first.*")
        L.append("")

    if a["build_later"]:
        L += ["## Build later — real value, blocked", ""]
        for r in a["build_later"]:
            L.append(f"- **{r['name']}** → *{r['mechanism']}*; frees {r['value']:+.0%}. "
                     f"Blocked: {'; '.join(r['blockers'])}. Name who clears it.")
        L.append("")

    L += ["## Skip — and why", ""]
    for r in a["skip"]:
        if r["action"] == "keep":
            owner = r["owner"] or "**UNNAMED — fix this**"
            line = f"- **{r['name']}** — stays human; on the hook: {owner}."
            if "tail" in r["flags"]:
                line += (" It's also **tail-band**: automating it would create more review than it saves, "
                         "so it's out twice over. Subtracting this work beats automating it.")
            L.append(line)
        else:
            why = "costs more than it saves" if r["value"] < 0 else "frees nothing"
            L.append(f"- **{r['name']}** — {r['mechanism']}: {r['value']:+.0%} ({why}).")
    L.append("")

    if a["notes"]:
        L += ["## What the analysis already decided", ""] + [f"- {n}" for n in a["notes"]] + [""]
    if a["warnings"]:
        L += ["## Check these before building", ""] + [f"- {w}" for w in a["warnings"]] + [""]

    L += ["## Built today", "",
          "_Fill in after Phase 6: what now exists that didn't, and who owns it — or, honestly, why "
          "nothing could be built yet and who unblocks it._", "",
          "## Next moves", "",
          "1. Subtract the negative tail first — the fastest win is work that stops happening.",
          "2. Build the single highest-value automation end to end before spreading out.",
          "3. Name the accountable human at each checkpoint before automating around it.", ""]
    return "\n".join(L)


def render_session(a):
    """
    A facilitator's running order, mapped onto THIS function's actual tasks.

    Generic teaching beats don't land; a beat aimed at a task someone in the room owns
    does. Where a beat has no matching task, say so rather than inventing one — a missing
    tail is itself worth asking about.
    """
    L = [f"# Session running order — {a['function']}", "",
         "Beats mapped onto this function's own tasks. Use what fits; skip the rest.", ""]
    lo, hi = a["range"]
    # Prefer a different task for each beat. Running the same example twice makes a
    # session feel thin, and the whole point is that the beats hit different work.
    used = set()

    def pick(candidates):
        """Return (task, note). Falls back to reuse rather than dropping a beat, but says so —
        a facilitator re-using an example on purpose reads very differently from one who
        didn't notice."""
        for c in candidates:
            if c["name"] not in used:
                used.add(c["name"])
                return c, ""
        if candidates:
            return candidates[0], " *(same task as an earlier beat — it's the clearest example of both; "\
                                  "say so rather than pretending it's new.)*"
        return None, ""

    L += ["## 1. Land the honest number", "",
          f"Blended ≈ **{lo:.1f}–{hi:.1f}×** if they follow the plan — in plain words, it "
          f"{_plain(lo, hi)}. Say the range, never a decimal."]
    s = a["scenarios"]
    if s["subtracted"] is not None:
        L.append(f"Then the three readings: blind automation ≈ {_x(s['blind'])}, the plan ≈ "
                 f"{_x(s['planned'])}, stop doing the tail work ≈ {_x(s['subtracted'])}. The gap between "
                 f"the first two is what the diagnosis just saved them; the third is what redesign could add.")
    if a["drivers"]:
        d = a["drivers"][0]
        L.append(f"When someone argues a weight, use **{d['name']}** — it swings the result by "
                 f"{d['swing']:.1f}× on its own, which is the point about precision.")
    if a["inert"]:
        L.append(f"Then show **{a['inert'][0]['name']}**: the room will want to argue about it, and it "
                 f"moves the number by almost nothing. That contrast does more than any slide.")
    L.append("")

    tail, tail_note = pick([r for r in a["rows"] if "tail" in r["flags"]])
    L += ["## 2. The negative tail", ""]
    L.append(f"Use **{tail['name']}** ({tail['value']:+.0%}). Automating it would cost more than it "
             f"saves. Being told what *not* to automate is what makes everything else credible."
             + tail_note if tail else
             "No tail-band work in this list. That's unusual — ask what the messy, novel, or adversarial "
             "cases are. An absent tail usually means it hasn't been found yet.")
    L.append("")

    # Leave a deterministic task for beat 5 if there is more than one blocked candidate.
    blocked_all = [r for r in a["rows"] if "access-blocked" in r["flags"]]
    blocked, blocked_note = pick(sorted(blocked_all, key=lambda r: r["deterministic"]))
    L += ["## 3. The access wall", ""]
    if blocked:
        L.append(f"Use **{blocked['name']}** — real value, blocked on access. Let it stall visibly, then ask "
                 f"who in the room can clear it. This reframes automation as a permissions problem."
                 + blocked_note)
    else:
        unconf, unconf_note = pick([r for r in a["rows"] if "access-unconfirmed" in r["flags"]])
        L.append(f"Nothing is outright blocked, but **{unconf['name']}** assumes access nobody has confirmed. "
                 f"Ask, in the room, who would have to say yes — that answer decides whether it's built "
                 f"this month." + unconf_note if unconf else
                 "Nothing is access-blocked here, which is rare. Pressure-test whether the data is genuinely "
                 "reachable or just assumed to be.")
    L.append("")

    gates, gates_note = pick([r for r in a["rows"] if r["bucket"] == "draft" and r["volume"] == "high"])
    L += ["## 4. The gate that isn't", ""]
    L.append(f"Use **{gates['name']}**: high volume through one approver. Ask whether that person could "
             f"really check them all. The silence does the teaching."
             + gates_note if gates else
             "No high-volume approval gates flagged. Ask anyway how many items a day each gate carries — "
             "theatre shows up at volume.")
    L.append("")

    det, det_note = pick([r for r in a["rows"] if r["deterministic"]])
    L += ["## 5. Script, not agent", ""]
    L.append(f"Use **{det['name']}** — deterministic, so it's code. Declining to recommend the flashy "
             f"option buys more trust than a successful demo."
             + det_note if det else
             "Nothing deterministic flagged. Ask which steps produce identical output every time — those "
             "are scripts, and there are usually more than people think.")
    L.append("")

    L += ["## 6. Build one thing", ""]
    if a["build_now"]:
        b = a["build_now"][0]
        L.append(f"Build **{b['name']}** live — *{b['mechanism']}*, frees {b['value']:+.0%}. Spec it, build "
                 f"it, run it on real input in front of them.")
        if b["mechanism"].startswith("skill"):
            L.append("Chain: write the spec → `validate_spec.py` → `scaffold_skill.py` → skill-creator.")
        elif b["mechanism"].startswith("scheduled"):
            L.append("Create the scheduled task for real if the session can, with the approval gate written "
                     "into its prompt, then run it once now so they see what would arrive.")
    else:
        L.append("Nothing clears the bar for a live build. Say so, and spend the time on the access blockers "
                 "instead — that's the honest use of the room.")
    L += ["", "## 7. Close", "",
          "State four things: the honest number, what got built and who owns it, the next two candidates, "
          "and which work stays human with whom on the hook.", ""]
    return "\n".join(L)


# --- Fixtures + selftest ---------------------------------------------------------

EXAMPLE = {
    "function": "Customer support - tier 1",
    "tasks": [
        {"name": "Triage & route incoming tickets", "bucket": "agent", "band": "high", "weight": 3, "trigger": "event"},
        {"name": "Pull account context for the reply", "bucket": "agent", "band": "high", "weight": 2},
        {"name": "Draft replies to common tickets", "bucket": "draft", "band": "mid", "weight": 4, "volume": "high"},
        {"name": "Update the knowledge base", "bucket": "draft", "band": "mid", "weight": 1, "trigger": "sched"},
        {"name": "Handle escalations & complaints", "bucket": "human", "band": "flat", "weight": 2, "owner": "Support lead"},
        {"name": "Approve refunds over threshold", "bucket": "human", "band": "flat", "weight": 1, "owner": "Support lead"},
    ],
}

# A law-firm function, with every teaching beat present: confidentiality as an access
# wall, regulatory gates (conflicts, client identification), a deterministic setup step,
# a high-volume gate that turns into theatre (time entries), and a real tail.
LEGAL_EXAMPLE = {
    "function": "Law firm - new client & matter intake",
    "tasks": [
        {"name": "Search client and counterparty records for conflicts", "bucket": "agent", "band": "high",
         "weight": 2, "deterministic": True, "access": "blocked"},
        {"name": "Decide whether a conflict of interest exists", "bucket": "human", "band": "flat",
         "weight": 1, "owner": "Mgr. Pavel Dvořák (managing partner)"},
        {"name": "Identify the client and beneficial owners (AML)", "bucket": "draft", "band": "mid",
         "weight": 2},
        {"name": "Draft the engagement letter and power of attorney", "bucket": "draft", "band": "high",
         "weight": 2},
        {"name": "Open the matter in the case-management system", "bucket": "agent", "band": "high",
         "weight": 1, "deterministic": True, "trigger": "event", "access": "unconfirmed"},
        {"name": "Chase the client for missing documents", "bucket": "agent", "band": "mid",
         "weight": 1, "trigger": "sched"},
        {"name": "Draft time entries from calendar and email", "bucket": "draft", "band": "mid",
         "weight": 3, "trigger": "sched", "volume": "high"},
        {"name": "Scope the matter with the client on the first call", "bucket": "human", "band": "flat",
         "weight": 2, "owner": "JUDr. Eva Malá (matter partner)"},
        {"name": "Agree the fee estimate with the client", "bucket": "human", "band": "flat",
         "weight": 1, "owner": "JUDr. Eva Malá (matter partner)"},
        {"name": "Untangle unusual ownership structures (trusts, offshore)", "bucket": "human", "band": "tail",
         "weight": 1, "owner": "Ing. Tomáš Beneš (AML compliance officer)"},
    ],
}

# Harder fixture: tail work hidden behind human-only, blocked access, deterministic work.
REGRESSION = {
    "function": "Regression fixture",
    "tasks": [
        {"name": "Bespoke exceptions", "bucket": "human", "band": "tail", "weight": 2, "owner": "Ops lead"},
        {"name": "Sync two systems", "bucket": "agent", "band": "high", "weight": 2, "deterministic": True, "access": "blocked"},
        {"name": "Draft the pack", "bucket": "draft", "band": "high", "weight": 3},
        {"name": "Kickoff call", "bucket": "human", "band": "flat", "weight": 3, "owner": "AM"},
    ],
}


def _raises(data):
    try:
        analyze(data)
    except ValueError:
        return True
    return False


def selftest():
    a = analyze(EXAMPLE)
    r = analyze(REGRESSION)
    lg = analyze(LEGAL_EXAMPLE)
    rep, ses = render(r), render_session(r)
    lrep, lses = render(lg), render_session(lg)
    longer = analyze({"function": "x", "tasks": EXAMPLE["tasks"] +
                      [{"name": f"filler {i}", "bucket": "agent", "band": "mid", "weight": 1}
                       for i in range(6)]})
    gated_event = analyze({"tasks": [
        {"name": "Draft on event", "bucket": "draft", "band": "mid", "weight": 3, "trigger": "event"},
        {"name": "Call", "bucket": "human", "band": "flat", "weight": 1, "owner": "Ana"}]})
    unconfirmed = analyze({"tasks": [
        {"name": "Needs a connector", "bucket": "agent", "band": "high", "weight": 2, "access": "unconfirmed"},
        {"name": "Call", "bucket": "human", "band": "flat", "weight": 1, "owner": "Ana"}]})
    checks = [
        ("blended matches method.md (~2.5x)", abs(a["blended"] - 2.52) < 0.02),
        ("range straddles the point estimate", a["range"][0] < a["blended"] < a["range"][1]),
        ("both extremes identified as swing drivers",
         {d["name"] for d in a["drivers"][:2]} ==
         {"Triage & route incoming tickets", "Handle escalations & complaints"}),
        ("largest-effort task identified as inert",
         any(d["name"] == "Draft replies to common tickets" for d in a["inert"])),
        ("inert detection survives a longer task list (relative threshold)", bool(longer["inert"])),
        ("human-only work kept out of the build queue", all(x["bucket"] != "human" for x in a["build_now"])),
        ("event trigger -> connector workflow", any(x["mechanism"].startswith("connector") for x in a["rows"])),
        ("scheduled trigger -> scheduled task", any(x["mechanism"].startswith("scheduled") for x in a["rows"])),
        ("high-volume gate warning fires", any("theatre" in w for w in a["warnings"])),
        ("tail flag survives a human-only bucket",
         any("tail" in x["flags"] for x in r["rows"] if x["name"] == "Bespoke exceptions")),
        ("tail work called out in the rendered skip list", "tail-band" in rep),
        ("deterministic work becomes a note, not a warning",
         any("routed to a **script**" in n for n in r["notes"]) and
         not any("deterministic" in w for w in r["warnings"])),
        ("build-later rows name their mechanism", "→ *script*" in rep),
        ("report emits Built today and Next moves", "## Built today" in rep and "## Next moves" in rep),
        ("session mode names the tail task", "Bespoke exceptions" in ses),
        ("session mode names the blocked task", "Sync two systems" in ses),
        ("session mode handles a missing beat honestly", "No high-volume approval gates" in ses),
        # Three readings
        ("no tail -> blind equals planned, no subtracted number",
         abs(a["scenarios"]["blind"] - a["scenarios"]["planned"]) < 1e-9 and a["scenarios"]["subtracted"] is None),
        ("human-only tail work stays at 1x in the plan (1.9x, not 1.7x)",
         abs(r["scenarios"]["planned"] - 1.94) < 0.02 and abs(r["scenarios"]["blind"] - 1.66) < 0.02),
        ("subtracting the tail lifts the plan", r["scenarios"]["subtracted"] > r["scenarios"]["planned"]),
        ("headline range is on the planned reading", abs(r["blended"] - r["scenarios"]["planned"]) < 1e-9),
        ("report prints all three readings", "Read it three ways" in rep and "≈ 1.7×" in rep and "≈ 1.9×" in rep),
        # Feasibility and access
        ("an approval gate is friction, not a blocker", bool(gated_event["build_now"]) and not gated_event["build_later"]),
        ("unconfirmed access can't score high feasibility",
         unconfirmed["build_now"][0]["feasibility"] != "high" and
         any("assumes access nobody has confirmed" in w for w in unconfirmed["warnings"])),
        ("'confirmed' is accepted as a synonym for 'ok'",
         analyze({"tasks": [{"name": "x", "access": "confirmed"}]})["rows"][0]["access"] == "ok"),
        # Input hygiene
        ("a typo in access is rejected, not guessed", _raises({"tasks": [{"name": "x", "access": "block"}]})),
        ("a typo in volume is rejected", _raises({"tasks": [{"name": "x", "volume": "hi"}]})),
        ("all-zero weights are a clear error, not a crash",
         _raises({"tasks": [{"name": "a", "weight": 0}, {"name": "b", "weight": 0}]})),
        ("negative weights are rejected", _raises({"tasks": [{"name": "a", "weight": -1}]})),
        # Legal fixture
        ("legal: confidentiality wall parks the conflict search",
         any(x["name"].startswith("Search client") for x in lg["build_later"])),
        ("legal: time-entry gate flagged as possible theatre",
         any("time entries" in w and "theatre" in w for w in lg["warnings"])),
        ("legal: every beat maps to a real task",
         all(s not in lses for s in ("No tail-band", "Nothing is access-blocked", "No high-volume",
                                     "Nothing deterministic"))),
        ("legal: regulatory sign-offs never land in the build-now list as agent-does",
         all(x["bucket"] != "agent" for x in lg["build_now"] if "AML" in x["name"] or "conflict" in x["name"])),
        ("legal: report renders", "## Skip — and why" in lrep),
        # Plain words
        ("plain words: 1.5x-2x reads as a third to a half saved", _plain(1.5, 2.0) == "cuts the time by roughly 35–50%"),
        ("plain words: ~1x reads as no saving", _plain(0.9, 1.0) == "saves no time overall"),
        ("report leads with the plain-words saving", "cuts the time by roughly" in rep.split("\n")[2]),
    ]
    ok = True
    for label, passed in checks:
        print(("  PASS  " if passed else "  FAIL  ") + label)
        ok &= bool(passed)
    print("\nAll checks passed." if ok else "\nFAILURES — the engine disagrees with the documented method.")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="Decompose-a-function analysis engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    an = sub.add_parser("analyze", help="analyse a task file and emit the report")
    an.add_argument("path")
    an.add_argument("--json", action="store_true", help="emit raw analysis instead of markdown")
    an.add_argument("--top", type=int, default=3, help="how many candidates to shortlist (default 3)")
    an.add_argument("--session", action="store_true",
                    help="also emit a facilitator's running order for an enablement session")
    ex = sub.add_parser("example", help="print an example task file")
    ex.add_argument("--legal", action="store_true", help="the law-firm intake example instead of tier-1 support")
    sub.add_parser("selftest", help="verify the engine against the documented worked example")
    args = ap.parse_args()

    if args.cmd == "example":
        print(json.dumps(LEGAL_EXAMPLE if args.legal else EXAMPLE, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "selftest":
        return selftest()

    try:
        a = analyze(json.loads(Path(args.path).read_text(encoding="utf-8")))
    except (ValueError, KeyError, json.JSONDecodeError) as e:
        print(f"Input problem: {e}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        print(render(a, top=args.top))
        if args.session:
            print("\n---\n")
            print(render_session(a))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.stderr.close()
        sys.exit(0)
