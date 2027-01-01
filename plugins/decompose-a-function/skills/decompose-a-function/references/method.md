# Method reference — bands, maths, accountability, map

Read this for the specifics behind the **diagnosis** (Phases 1–2 in SKILL.md). Once the function is
diagnosed, `building.md` takes over: it turns this read-out into a ranked, spec'd, build-ready plan
(prioritisation, mechanism choice, the spec schema, and the plan template).

## Contents
1. The three buckets
2. Leverage bands
3. The blended-multiplier maths
4. The accountability test
5. The exposure map
6. Facilitation notes

## 1. The three buckets (get the middle one right)

| Bucket | Test | Typical work |
|---|---|---|
| **Agent does** | Could run unattended and you'd accept the output as-is | Retrieval, extraction, classification, triage, routing, assembly, routine drafting, monitoring |
| **Agent drafts → human approves** | Agent produces it; a *named* person must check and sign before it counts | Risk memos, credit/AML write-ups, customer replies on sensitive cases, reports that inform a decision |
| **Human only** | Someone must be accountable, or it needs judgement/relationship no agent can hold | The decision itself, negotiation, relationship calls, novel or irreversible high-stakes calls |

The single most common mistake is over-filling "agent does". When in doubt, a task belongs in
"drafts → approve". The realism of the whole exercise depends on this.

## 2. Leverage bands

| Band | Multiplier | Midpoint (for maths) | Where it shows up |
|---|---|---|---|
| **High** | 20–50× | 30 | First-draft generation, document assembly, data extraction, first-pass matching |
| **Middle** | 2–3× | 2.5 | Structured review, draft→approve, routine analysis, periodic reporting |
| **Flat** | ~1× | 1 | Coordination, relationship-holding, negotiation |
| **Tail (0.7× trap)** | 0.5–0.8× | 0.7 | Novel judgement, messy exceptions, adversarial / fraud, anything handed back dirtier than it went in |

Most functions are mostly Middle, with a thin High slice and a real Tail. If someone's whole
function looks like High, you're being sold a story — push back and find the exceptions.

## 3. The blended-multiplier maths

Each task *i* has an effort share `w_i` (normalise so they sum to 1) and a band midpoint `m_i`.

> blended = 1 ÷ Σ( w_i ÷ m_i )

Two rules decide each task's `m_i` in the headline:

- **Only what this plan builds gets faster.** That is the shortlist (top three by default). Blocked
  tasks, candidates below the cut, skipped work and human-only work count at 1×.
- **A draft is never faster than Middle.** However quickly the agent writes it, a person still
  reads and signs it, so a *draft → approve* task in the High band counts at 2.5×, not 30×.

The slowest, human-heavy tasks dominate the denominator, so they *cap* the blend no matter how fast
the high-leverage work gets. That cap is the honest headline.

**Worked example — tier-1 support** (weights are relative; they get normalised):

| Task | Bucket | Band | Weight | In the plan | share ÷ m |
|---|---|---|---|---|---|
| Triage & route tickets | agent | High | 3 | built, 30 | 0.0077 |
| Draft replies to common tickets | draft | Middle | 4 | built, 2.5 | 0.1231 |
| Pull account context | agent | High | 2 | built, 30 | 0.0051 |
| Update knowledge base | draft | Middle | 1 | below the cut, 1 | 0.0769 |
| Handle escalations & complaints | human | Flat | 2 | human, 1 | 0.1538 |
| Approve refunds over threshold | human | Flat | 1 | human, 1 | 0.0769 |

Total weight = 13. Σ(share ÷ m) ≈ 0.444, so the arithmetic gives 2.25. Note *why* it lands there
and not at 30: the work that stays human (23% of effort) plus the drafting carry the denominator.
Speeding triage from good to instant barely moves the blend.

**Report it as a range, "roughly 1.9–2.7×", not as 2.25×.** The weights are eyeballed and the bands
are conventions. The engine halves and doubles each weight and also moves every band to its low and
high end (Middle 2 and 3, High 20 and 50), then prints the widest result. In the example, halving
the weight on escalations lifts the blend to ≈2.5×; doubling it drops it to ≈1.9×.

Two things fall out of the sensitivity, and both are worth saying in a session:

- **The extremes drive the number, not the middle.** Triage (0.7× swing) and the human-only
  escalations (0.6×) move it most. Leverage and accountability are the two ends of the same lever.
- **The biggest task by effort is often inert.** "Draft replies" carries the largest weight here and
  moves the blend by 0.1×, because its speed-up already sits near the blend. Rooms spend most of
  their argument on exactly this kind of task. Redirect them.

**Hours beat multipliers.** When the person can say roughly how long the function takes, put it in
`hours_per_week`: the report then gives the saving in hours a week, in total and per task.

### Other readings of the same number

| Reading | What gets faster | What it tells the room |
|---|---|---|
| **Automate everything blindly** | every task at its raw band, tail included (0.7×), no review time | the number a vendor would quote |
| **Follow this plan** (the headline) | only the shortlisted builds | what this plan delivers |
| **Later, with every candidate built** | also the blocked tasks and those below the cut | what clearing the blockers is worth |
| **Also stop doing the tail work** | as the plan, with tail-band work removed entirely | what redesign adds on top of automation |

The engine prints a reading only when it differs from the headline. On the law-firm example
(`example --legal`): blindly ≈2.0×, the plan ≈1.4×, every candidate later ≈1.9×, the plan without the
tail ≈1.5×. The gap between the plan and "later" is what the blocked conflict search and the two
tasks below the cut are worth, which is the argument for clearing the access.

Quote only the plan's number as the result. The others are comparisons, not promises.

To get *near* the top of the range you must **reshape**: subtract the tail entirely, push more
work into the High band by redesigning the process around the agent, and run many agent
streams in parallel so one operator holds a team's throughput. That is redesign, not a faster
model — and it still can't move the accountable core.

## 4. The accountability test

A task must stay human (or at least human-approved) if *any* of these is true:

- **Regulatory / contractual** — a rule or contract requires a named person answerable for it.
  In financial services, for instance, the EU AI Act treats uses such as credit scoring as
  high-risk, carrying a duty of *meaningful* human oversight: a competent, trained, authorised
  person who can understand and override — not a rubber stamp. (State the principle; don't give
  legal advice.)
- **Irreversible & high-stakes** — the cost of a wrong call is large and asymmetric and can't
  be undone.
- **Adversarial** — an opponent is actively gaming the system (fraud, disputes, gaming of rules).
- **Novel judgement** — no precedent to pattern-match; someone has to *decide*.

Always name the specific human on the hook. "The team" is not an answer. If the human-only
bucket is empty, the risk hasn't been found yet — look again.

### Legal practice — law firms and in-house teams

All four triggers apply, and in legal work they show up in predictable places. Name them in the
room; state the principle and leave the specific rule to the lawyers present.

- **Professional responsibility is personal.** Advice, filings and anything signed go out under
  a lawyer's name and licence, and the profession's rules hold that lawyer answerable however the
  draft was produced. An agent can research, draft and check; a named lawyer signs. So most legal
  work sits in *draft → approve*, not *agent does* — and the design problem becomes whether the
  approver can actually check the draft: sources linked, reasoning visible, changes marked.
- **Confidentiality decides access before any connector does.** Client files fall under the
  duty of confidentiality, and usually under a firm policy on which tools may hold client data. A
  connector that technically exists but isn't cleared for client data is `blocked` — or
  `unconfirmed` until someone with authority says yes. This is the most common access wall in
  legal work, and the person who can clear it (managing partner, IT, the data protection officer)
  is often in the room.
- **Client identification and conflict checks carry named responsibility.** The search and the
  file assembly can be automated — often as a script against the client records. The AML sign-off
  and the decision that no conflict exists stay with a named person.
- **Check what the rules actually require before automating compliance work.** Lawyers' AML duties
  typically apply only to certain kinds of matters (handling client money, property and company
  transactions, setting up or managing companies and trusts), not to every engagement. If a firm
  runs full AML checks on every new client, that may be firm policy rather than law. Raise it with
  the AML officer rather than deciding it: if it is policy, the extra checks are a candidate for
  subtraction, which beats automating them.
- **Time entries are the classic theatre gate.** Auto-drafted entries approved one by one, forty a
  day, become a rubber stamp, and the errors land on the client's invoice. Redesign the gate: a
  daily summary with the exceptions pulled out (unusual durations, no matter number, the wrong
  client), so the lawyer spends their attention where it's needed.
- **Disputes are adversarial by default.** Anything shaped by the other side — their
  submissions, a negotiation, settlement positions — stays with a human, and its inputs are
  treated as trying to win.

`scripts/decompose.py example --legal` is a law-firm intake function with each of these in it —
a starting task list to correct, or a session example while the room's own function is prepared.

## 5. The exposure map

Axes: **agent leverage** (low → high, x) and **accountability weight** (low → high, y).

| | Low leverage | High leverage |
|---|---|---|
| **High accountability** | **Moat / defend** — judgement, relationship, the accountable call. Your durable edge. | **Draft → approve** — agent does the work; a human owns the decision. |
| **Low accountability** | **Question it** — little leverage, little at stake. Why does this work exist? | **Automate & redesign** — the 20–50× core. Reshape around these. |

"Exposed" is the whole high-leverage (right) side. "Moats" are top-left. The key move for an
incumbent: a single function *decomposes across zones* — so "is my job safe?" is the wrong
question; "which of my tasks are safe, and which are exposed?" is the right one. Your ceiling
as a team or company is set by how little of your work sits in the top-left moat.

## 6. Facilitation notes

- Do it on **one function at a time**. Cross-function views come from stacking several runs.
- Keep tasks as **verbs**, not tools. Push "the CRM" back to "what you do in the CRM".
- Let the person **own the weights and bands** — your job is to structure and pressure-test,
  not to dictate. When you disagree, say why and let them decide.
- With a group, **re-render the task table after every change** rather than sorting everything and
  computing once at the end. Watching the blended multiplier move when a task is pulled out of
  "agent does" is what teaches the lesson; a number delivered at the end is just an assertion.
