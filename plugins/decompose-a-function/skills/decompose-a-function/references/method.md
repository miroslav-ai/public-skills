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

The intuition: the slowest, human-heavy tasks dominate the denominator, so they *cap* the
blend no matter how fast the high-leverage work gets. That cap is the honest headline.

**Worked example — tier-1 support** (weights are relative; they get normalised):

| Task | Bucket | Band | Weight | share ÷ m |
|---|---|---|---|---|
| Triage & route tickets | agent | High (30) | 3 | 0.0077 |
| Pull account context | agent | High (30) | 2 | 0.0051 |
| Draft replies to common tickets | draft | Middle (2.5) | 4 | 0.1231 |
| Update knowledge base | draft | Middle (2.5) | 1 | 0.0308 |
| Handle escalations & complaints | human | Flat (1) | 2 | 0.1538 |
| Approve refunds over threshold | human | Flat (1) | 1 | 0.0769 |

Total weight = 13. Σ(share ÷ m) ≈ 0.397, so the arithmetic gives 2.52. Note *why* it lands near
2.5 and not 30: the escalations and refunds (23% of effort, human-only, 1×) plus the drafting
middle carry the denominator. Speeding triage from good to instant barely moves the blend. The
ceiling is set by how much must stay human.

`scripts/decompose.py analyze` does all of this — the blend, the range, the sensitivity, and the
band mix — so run it rather than working the arithmetic by hand mid-conversation.

**Now report it as a range — "roughly 2–3×" — not as 2.5×.** The weights are eyeballed and the
band midpoints are conventions, so a decimal claims a precision the inputs can't support, and a
decimal is exactly what gets quoted in a deck three months later. Show the room why: in the
example above, halving the weight on escalations (2 → 1) lifts the blend to ≈2.9×; doubling it
(2 → 4) drops it to ≈2.1×. One arguable weight swings the headline by a third.

Two things fall out of running the sensitivity properly, and both are worth saying in a session:

- **The extremes drive the number, not the middle.** The high-band triage task moves the blend
  exactly as much as the human-only escalations do (±0.8× each). Leverage and accountability are
  the two ends of the same lever.
- **The biggest task by effort is often inert.** "Draft replies" carries the largest single weight
  in this example and moves the blend by 0.01×, because Middle-band work already sits near the
  blended value. Rooms spend most of their argument on exactly this kind of task. Redirect them.

### Three readings of the same number

The formula above uses each task's band. That is a *blind* reading: it assumes an agent is pointed
at every task, including the tail work that comes back slower than it went out. The plan doesn't do
that — it skips tail work and keeps human-only work human — so the engine reports three readings:

| Reading | What each task's time is divided by | What it tells the room |
|---|---|---|
| **Automate everything blindly** | its band multiplier, tail included (0.7×) | what you'd get without the diagnosis |
| **Follow this plan** (the headline) | its band if the plan builds it; **1×** if the plan skips it or keeps it human | what this plan delivers |
| **Also stop doing the tail work** | as the plan, with tail-band work removed entirely | what redesign adds on top of automation |

Worked on the regression fixture in `decompose.py` (one tail task, kept human): blindly ≈1.7×,
the plan ≈1.9×, stop the tail work ≈3.2×. Two lessons fall out, and both are worth saying aloud.
The plan beats blind automation *by automating less* — the tail was pulling the number down. And
the biggest jump comes from work that stops happening, not work that gets faster, which is why
"subtract the tail" is the first move on every report. With no tail work the first two readings
match and the engine prints only the headline.

The headline is always the plan's number. The blind number exists to show what the diagnosis
saved; the subtracted one is a redesign scenario, not a promise.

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
