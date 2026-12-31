# Build reference — prioritise, design, spec, hand off

Read this once the diagnosis (`method.md`) is done and you're turning it into a plan.

## Contents

1. [Prioritise — value × feasibility](#1-prioritise--value--feasibility)
2. [Choose the mechanism](#2-choose-the-mechanism)
3. [Design one automation — the fine decomposition](#3-design-one-automation--the-fine-decomposition)
4. [Human-in-the-loop patterns](#4-human-in-the-loop-patterns)
5. [The build-spec schema (feeds skill-creator)](#5-the-build-spec-schema-feeds-skill-creator)
6. [The automation plan template](#6-the-automation-plan-template)
7. [Handoff by mechanism](#7-handoff-by-mechanism)

---

## 1. Prioritise — value × feasibility

You have a diagnosed task list. Rank it so only the worth-it work reaches the build queue.

**Automation value** — how much *real* time the automation frees, not how fast the model is:

> value ≈ effort-share × (1 − 1 ÷ band-multiplier)

The `(1 − 1/m)` term is the fraction of that task's time the automation actually saves. It's honest by
construction: High (m=30) ≈ 0.97, Middle (2.5) ≈ 0.60, Flat (1) = 0, **Tail (0.7) ≈ −0.43**. Flat work
frees nothing; tail work *costs* you. A big, frequent, high-band task is where the value is.

**Build feasibility** — how buildable it is right now. Two kinds of thing lower it, and the
difference matters:

- **Blockers** park a task as build-later, because nothing gets built until they clear:
  - **Data out of reach** — the inputs live somewhere an agent or connector can't get to, or that
    policy (client confidentiality, say) doesn't allow it to reach.
- **Friction** lowers the feasibility label but doesn't park the task — someone can deal with it
  this week:
  - **Access unconfirmed** — probably reachable, but nobody has checked.
  - **Approval gate** — a draft→approve task needs its gate designed. That's design work, not an
    obstacle; it never makes a task build-later on its own.
  - **Setup cost** — an event trigger needs connector wiring.
  - **Not deterministic enough** — the "right" output varies case-to-case in ways hard to specify.

**Sort into three groups, and say why for each:**

- **Build now** — real value, nothing blocking. Usually agent-does and draft→approve work in the
  High/Middle bands. Show the friction next to the feasibility label so nobody mistakes "med" for
  "ready".
- **Build later** — real value, blocked. Name the blocker and who can clear it.
- **Skip** — flat or tail (automating adds review, not speed → often a script or nothing), or
  human-only (keep it; name the owner).

Take the top **1–3** "build now" items forward. Fewer, shipped, beats many, stalled.

---

## 2. Choose the mechanism

Not everything is a skill. Match each automation to the cheapest mechanism that does the job.

**The mechanism inventory lives in `references/claude-capabilities.md`** — read it here rather than
guessing. It covers each mechanism's wins, losses and setup cost (§1), a task-shape → mechanism lookup
(§2), the composition patterns most real automations follow (§3), the capability ceiling (§4), and
which mechanisms can actually be demonstrated live (§5).

Three rules of thumb when you come back:

- **Prefer a script** for pure mechanical transformation — don't dress a for-loop as intelligence.
- **Expect a combo.** A scheduled task that runs a skill that reads through a connector is one
  automation, not three. Name the primary mechanism, list the pieces.
- **Check access before speccing.** If the mechanism needs a connector or permission that doesn't
  exist yet, this is "build later" with the blocker named — not a spec that quietly assumes it.

---

## 3. Design one automation — the fine decomposition

Phase 2 decomposed the *function*. Here you decompose *one chosen task* into what you'd actually build.
Work through, in order:

1. **Trigger** — request phrase(s), a schedule, or a system event.
2. **Inputs & sources** — each input and exactly where it comes from (user paste, Drive file, Gmail
   thread, connector call, uploaded file).
3. **Steps** — the real sequence, verb-first and small enough to build against.
4. **Human checkpoints** — every accountability flag from the diagnosis, placed as an approval gate:
   *after which step, who signs, why* (see §4).
5. **Outputs & format** — what it emits (doc, table, message, file, JSON) and its shape.
6. **Tools & data** — connectors, systems, libraries it must reach.
7. **Edge cases & failure** — messy input, missing data, low confidence → what it does instead of
   guessing (usually: stop and ask / escalate to the checkpoint owner).
8. **Success criteria** — what "good" looks like, stated testably.
9. **Test prompts** — 2–3 realistic things a user would actually say / that would trigger it. These
   seed skill-creator's evals directly.

---

## 4. Human-in-the-loop patterns

An accountability flag never means "don't automate" — it means "automate up to the gate." Patterns:

- **Draft → approve** — the automation produces the full artifact; a named person reads and signs
  before it counts or sends. The default for anything judgement-adjacent.
- **Threshold gate** — auto-handle below a limit, route above it to a human (refunds < X auto,
  ≥ X to a person).
- **Confidence gate** — proceed when confident; on low confidence or novelty, stop and escalate rather
  than guess.
- **Exception queue** — the clean majority flows through; messy/adversarial cases are pulled out for a
  human. Keeps the tail from poisoning the mainline.

In the spec, every gate names *the step it follows*, *who approves*, and *why* (regulatory /
irreversible / adversarial / novel judgement). "The team" is not an owner.

---

## 5. The build-spec schema (feeds skill-creator)

For each automation you're building, emit this block. The fields map 1:1 onto skill-creator's intake
(what it does, when it triggers, output format, inputs, tools, edge cases, test cases), so it can be
pasted in or read directly. Keep it filled and concrete — no placeholders in the delivered version.

```yaml
automation:
  name: <short-kebab-name>              # → skill folder / task name
  mechanism: skill                     # skill | scheduled_task | connector_workflow | script | parallel_runs | project
  one_liner: <what it does, one sentence>          # → skill-creator description (what)
  trigger:
    when: <request phrase(s) | schedule | system event>   # → skill-creator description (when)
  inputs:
    - name: <input>
      source: <user paste | Drive | Gmail | connector | file>
  steps:
    - <step 1, verb-first>
    - <step 2>
  human_checkpoints:
    - after: <step>
      approves: <a named person, not a group>
      why: <regulatory | irreversible | adversarial | novel judgement>
  outputs:
    - name: <output>
      format: <doc | table | message | file | json>
  tools_and_data:
    - name: <tool or system>
      type: connector                   # connector | system | library | none
      access: unconfirmed               # confirmed | unconfirmed | blocked — see below
  edge_cases:
    - case: <messy input / missing data / low confidence>
      handling: <stop and ask | escalate to owner | skip and log>
  success_criteria:
    - <testable "good" condition>
  test_prompts:
    - <realistic user prompt 1>
    - <realistic user prompt 2>
  value_note: <why it's worth building — effort-share, band, frequency>
```

**`access` is the field that keeps the plan honest.** Write `confirmed` only when you've seen the
tool working in this session or the person has told you it's connected and cleared for this data;
`unconfirmed` when it probably exists but nobody has checked; `blocked` when it isn't reachable or
isn't allowed (a client-data policy counts). The checker errors on `blocked` or a missing value and
warns on `unconfirmed`, so a spec can't quietly promise a connector nobody has.

**Worked example — "draft replies to common support tickets":**

```yaml
automation:
  name: draft-tier1-reply
  mechanism: skill
  one_liner: Drafts a first-pass reply to a common support ticket, grounded in the account's context and the KB.
  trigger:
    when: '"draft a reply to this ticket", or a new tier-1 ticket landing in the queue'
  inputs:
    - name: ticket text
      source: user paste or helpdesk connector
    - name: account context
      source: CRM connector
    - name: known answers
      source: knowledge-base Drive folder
  steps:
    - Classify the ticket against the common-issue list
    - Pull the account's plan, recent tickets, and entitlements
    - Retrieve the matching KB answer(s)
    - Draft a reply in house tone with the specific account details filled in
    - Attach the sources it used
  human_checkpoints:
    - after: draft the reply
      approves: tier-1 agent
      why: novel judgement — agent owns the customer-facing send
  outputs:
    - name: draft reply
      format: message
  tools_and_data:
    - name: helpdesk
      type: connector
      access: confirmed
    - name: CRM
      type: connector
      access: confirmed
    - name: knowledge-base folder
      type: system
      access: confirmed
  edge_cases:
    - case: ticket doesn't match any known issue
      handling: stop and flag for the agent instead of guessing
    - case: angry / escalation language detected
      handling: route to the escalation queue, don't draft
  success_criteria:
    - Draft needs only light edits for >70% of common tickets
    - Never sends on its own — always leaves a draft for the agent
  test_prompts:
    - "Draft a reply to this ticket: 'I was charged twice this month.'"
    - "Customer says their export is failing — draft a first reply."
  value_note: ~30% of tier-1 effort, Middle band (2.5×), high volume — the biggest realistic win here.
```

Run `scripts/validate_spec.py <file>` over every spec before it leaves your hands. The blank schema
is `assets/spec.template.yaml`; `assets/example-tier1-reply.spec.yaml` is a filled one to copy.

**Worked example — a script, not an agent** (deterministic, high volume, exact correctness required):

```yaml
automation:
  name: reconcile-month-end-exports
  mechanism: script
  one_liner: Reconciles the three system exports line by line and reports every mismatch with its source rows.
  trigger:
    when: run at month-end close, on the three exported files
  inputs:
    - name: ledger export / billing export / bank export
      source: files dropped in the close folder
  steps:
    - Normalise the three files to a common schema
    - Match on transaction ID, then on amount+date for the unmatched remainder
    - Emit matched, unmatched, and near-miss sets with the source row for each
  human_checkpoints:
    - after: emit the mismatch report
      approves: financial controller
      why: irreversible — the adjustment posts to the ledger
  outputs:
    - name: mismatch report
      format: table
  edge_cases:
    - case: a file is missing or its columns changed
      handling: stop and report which file, don't partially reconcile
  success_criteria:
    - Identical output for identical input, every run
    - Every unmatched row cites its source file and line
  test_prompts: []          # a script isn't prompted — test with fixture files instead
  value_note: >-
    Large effort share, but the *correctness* must be exact, so this is code, not an agent.
    An agent doing this would need every line re-checked — the 0.7× trap in its purest form.
```

Note what makes it a script: no judgement, exact correctness, high volume, and testable against
fixtures. Reaching for a skill here would look more impressive and work worse.

**Worked example — a scheduled task composing three mechanisms:**

```yaml
automation:
  name: monday-steering-digest
  mechanism: scheduled_task            # composes: connector (read) + skill + file output
  one_liner: Every Monday, reads the tracker and drafts the steering digest for the PM to approve and send.
  trigger:
    when: Mondays 07:00 local
  inputs:
    - name: issue states, movements, blockers since last Monday
      source: tracker connector (read-only)
  steps:
    - Pull issues changed in the last 7 days
    - Group into moved / blocked / newly at risk
    - Draft the digest in the house format, citing issue IDs
    - Deliver the draft to the PM — do not send onward
  human_checkpoints:
    - after: draft the digest
      approves: Jana Nováková (project manager)
      why: novel judgement — the narrative framing is the PM's call, and it goes to the steering group
  outputs:
    - name: steering digest
      format: doc
  tools_and_data:
    - name: tracker (read scope only — no write)
      type: connector
      access: confirmed
  edge_cases:
    - case: connector unavailable or returns nothing
      handling: deliver an empty digest saying so, never a silently short one
  success_criteria:
    - Arrives before the PM starts Monday
    - Never sends to the steering group on its own
  value_note: >-
    Middle band, weekly, ~half a day of the PM's week. The gate is real: the PM reads one
    document, which is a volume they can genuinely evaluate.
```

Note the read-only scope and the deliberate refusal to auto-send. The gate is placed where a person
can actually exercise it — one document a week, not forty a day.

---

## 6. The automation plan template

```
# Automation plan — <function / work>
**Honest read:** following this plan, blended ≈ N–M× (a range — the weights are estimates). Building M automations; keeping K on the human side.
Read three ways: automate everything blindly ≈ A× · follow this plan ≈ B× · also stop doing the tail work ≈ C×.   ← only when there's tail work
<one line on the goal and the single biggest opportunity>

## Worth automating — the shortlist
| # | Automation | Value | Feasibility | Mechanism | Build now? |
|---|---|---|---|---|---|
| 1 | ... | high | ok | skill | yes |
(ranked; value/feasibility as high/med/low)

## Skip — and why
- <task> — flat/tail: automating adds review, not speed (consider a plain script, or leave it).
- <task> — keep human: <accountability reason>; on the hook: <name>.

## Build specs
### 1. <name> · mechanism: <skill | scheduled task | connector workflow | script | parallel runs | project>
<one paragraph: what it does, when it runs, where the human signs>
```yaml
<build-spec block from §5>
```
### 2. <name> · mechanism: ...
...

## Built today
<what now exists and who owns it> — or an honest note on why nothing could be built yet.

## Handoff
1. <name> → paste the spec into skill-creator to build the skill.
2. <name> → set up as a scheduled task (<cadence>) that runs <what>.
3. <name> → build as a script; here's the shape / inputs / outputs.

## Next moves
1. Subtract the negative tail first — fastest win.
2. Build the single highest-value automation end to end before spreading out.
3. Name the accountable human at each checkpoint before automating around it.
```

Write each build-spec out as a **standalone file** (`<name>.spec.yaml`) — the checker and the
scaffolder read files, and a spec pasted only into prose can't be validated.

**Where the report lives.** If the session can make a shareable document (a document artifact type
or a docs connector), the report goes there: it's what gets forwarded to the partner who wasn't in
the room, commented on, and exported. Otherwise write it to a markdown file and send it. Either way,
write it in the person's language — the engine's output is English scaffolding, not the deliverable.

---

## 7. Handoff by mechanism

- **Skill** → hand the spec to **skill-creator** when it is available (otherwise run its loop
  yourself: draft, run the test cases, show the output, revise). Its `name`, `one_liner`, `trigger.when`, `outputs`,
  `tools_and_data`, `edge_cases`, and `test_prompts` line up with skill-creator's Capture-Intent and
  Interview steps, so it can go almost straight to a draft. When the session offers a skill-proposal
  tool, finish by putting the SKILL.md in front of the person as a save card; otherwise package it
  and send the `.skill` file.
- **Scheduled / recurring task** → set it up on the cadence in `trigger.when`; the `steps` become the
  task prompt and the `human_checkpoints` become "send me the draft to approve" rather than auto-send.
  The prompt has to stand alone — each run starts fresh, with none of this conversation — so it names
  its sources, its output format and its gate explicitly. Create it with the session's scheduling tool
  if there is one, run it once now, and say which approval setting it ended up with.
- **Connector / MCP workflow** → confirm the connector in `tools_and_data` is loaded in this session
  (not just that the product has one); if it isn't, search the connector registry and offer it. The
  workflow reads/acts through it, with the checkpoints as confirm-before-write gates. If the system has
  a house-rules skill (how this team names, fields and links issues, say), the workflow follows it.
- **Script** → the `steps`, `inputs`, and `outputs` are effectively the spec for a small program.
  Prefer this for deterministic, high-volume work — it's more reliable and cheaper than an agent.
- **Parallel runs** → run the work across a handful of real items with subagents, and show the
  review load that comes back, not only the speed.
- **Project** → load the `inputs` sources and house rules as standing context/instructions so the
  recurring conversation starts pre-briefed.

**Build it here where you can.** For a skill, `scripts/scaffold_skill.py <spec.yaml> --out <dir>`
turns the validated spec into a real folder, test cases included, for skill-creator to iterate on.
For a script or a document, write it and run it. Either way, don't stop at the spec — show the
result. A working automation someone owns beats
five specs nobody builds, and it's the whole point of ending a session this way. Where the mechanism
needs access you don't have, say so and hand over the spec with a named owner and a date.

Keep the honesty to the end: recommend building the top one or two, not the whole list at once.
