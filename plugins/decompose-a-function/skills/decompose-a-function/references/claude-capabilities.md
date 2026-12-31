# Capability reference — what the Claude agentic system actually does

Read this in Phase 4, when a task stops being "something we could automate" and becomes "this
mechanism, wired this way". It is also the technical spine of an enablement session: the credibility
of the whole exercise rests on naming *the specific mechanism*, not "AI could help here".

> **Check before you promise.** This is a snapshot (December 2026) of mechanisms that exist across Claude surfaces,
> and availability differs by surface, plan, and org policy — and moves over time. Before naming a
> mechanism in a plan, confirm *this* environment actually has it: are connectors present in the tool
> list, can code be executed here, can a scheduled task be created, are parallel runs available? A
> mechanism that exists somewhere but not here is a **build-later** item with a named blocker, not a
> spec. §5 has the live-demonstration detail.

## Contents
1. [The mechanisms](#1-the-mechanisms)
2. [Task shape → mechanism](#2-task-shape--mechanism)
3. [Composition — most real automations are two or three of these](#3-composition)
4. [The capability ceiling — what none of them fix](#4-the-capability-ceiling)
5. [What's demonstrable live vs what needs setup](#5-demonstrable-live-vs-needs-setup)

---

## 1. The mechanisms

Each entry: what it is, where it wins, where it loses, and what it costs to stand up.

### Skill
A folder of instructions (plus optional scripts, references, assets) that loads when the description
matches what someone asked for. It changes *how well* Claude does a recurring kind of task.

- **Wins:** recurring judgement work with a house standard — reviews, memos, structured drafts,
  domain transforms. Anything where the same person keeps re-explaining the same expectations.
- **Loses:** one-off tasks (just ask), pure deterministic transforms (write a script), and anything
  whose difficulty is *access* rather than *know-how* — a skill can't reach a system a connector
  doesn't cover.
- **Cost:** low. Write it, test it on real prompts, iterate. The honest failure mode is triggering —
  a skill nobody's phrasing matches is a skill that never runs.

### Scheduled / recurring task
Claude runs a saved prompt on a cadence and delivers the result, without anyone starting the
conversation.

- **Wins:** time-triggered work — the Monday digest, the month-end check, the "did anything go
  stale" sweep. It converts a task someone *forgets* into one that arrives.
- **Loses:** anything needing input that only exists in the moment, and anything that shouldn't act
  unattended. A schedule plus a send action is exactly where unreviewed output escapes.
- **Cost:** low, but it needs a durable data source. A scheduled task with nothing to read is a
  reminder, not an automation.

### Connector / MCP integration
A live link into a real system — mail, calendar, drive, a tracker, a CRM — that Claude can read from
and, where permitted, write to.

- **Wins:** the work whose whole substance is "look in system Y and act". This is what turns a
  clever draft into a completed loop.
- **Loses:** systems with no connector and no API; write actions where a wrong call is expensive
  (gate those). Permissions are real — an agent inherits exactly the access it's given, no more.
- **Cost:** medium. Credentials, scopes, admin approval, and a decision about read-only vs write.
  This is the most common reason a good candidate lands in **build later** rather than build now.

### Code execution / script
Claude writes and runs real code — parsing, reconciling, converting, calling an API in a loop.

- **Wins:** deterministic, high-volume, verifiable work. Same input, same output, every time, and you
  can test it.
- **Loses:** anything requiring judgement about ambiguous cases.
- **Cost:** low, and it *lowers* running cost — a script is cheaper and more reliable than asking a
  model to do arithmetic a hundred times. Reaching for an agent where a for-loop would do is the most
  common technical mistake in this whole exercise.

### Parallel agent runs (subagents)
Several independent runs of the same or related work at once, with the results gathered afterwards.

- **Wins:** breadth — screen forty items, research ten firms, check every file against a rule. This
  is the mechanism behind "one operator holds a team's throughput", and it's the honest source of the
  high multipliers in `method.md`.
- **Loses:** work where each step depends on the last, and anything where the review of forty outputs
  costs more than doing five properly. Parallelism multiplies review load too.
- **Cost:** depends on the environment — not every surface offers it. Check before promising it.

### File and artifact output
The automation produces a real deliverable — document, spreadsheet, deck, dataset — not a chat reply.

- **Wins:** when the output has to leave the conversation and be sent, filed, or signed.
- **Loses:** when a chat answer was enough; a document nobody opens is overhead with a filename.
- **Cost:** low.

### Project / standing context
Durable instructions and reference material so a recurring conversation starts pre-briefed.

- **Wins:** when the missing ingredient is *context*, not capability — house style, product facts,
  account history, the rules everyone forgets.
- **Loses:** when the work is a defined procedure. That's a skill.
- **Cost:** low, but it decays. Someone owns keeping it true.

### Approval gate
Not a separate product — a design choice inside any of the above: the automation stops, presents,
and waits for a named person before the thing counts, sends, or writes.

- **Wins:** everywhere the diagnosis found an accountability flag. It's what lets high-stakes work be
  automated *up to the line* instead of not at all.
- **Loses:** if it becomes a rubber stamp. A gate the approver can't realistically evaluate — too
  much volume, no visible reasoning, no source — is theatre, and worse than no automation because it
  launders the output. Design gates so the approver can actually see what to check.
- **Cost:** free to add, expensive to skip.

---

## 2. Task shape → mechanism

| If the task looks like… | Mechanism | Watch for |
|---|---|---|
| "When I ask, do this the way we do it" | Skill | Triggering — will people phrase it that way? |
| "Every Monday, tell me X" | Scheduled task | Is there a durable source to read? |
| "Go look in / update system Y" | Connector | Access, scopes, read vs write |
| "Same transform, every time, at volume" | Script | Don't dress a for-loop as intelligence |
| "Do this across forty things" | Parallel runs | Review load scales too |
| "Produce the actual document" | File output | Does anyone open it? |
| "It should already know our stuff" | Project context | Who keeps it current? |
| "…but someone has to sign it" | Approval gate on the above | Can the approver really check it? |

---

## 3. Composition

Most real automations are two or three mechanisms, not one. Name the **primary** target, then the
pieces. Typical shapes:

- **Scheduled task → connector → file output.** Monday morning, read the tracker, emit the status
  document. The classic recurring-report automation.
- **Skill → script.** The skill handles the judgement and framing; a bundled script does the
  deterministic calculation so the numbers are right every time rather than usually.
- **Connector (read) → skill → approval gate → connector (write).** The full loop, with the human
  placed exactly where the diagnosis said they must be. This is the reference shape for anything
  customer-facing or regulated.
- **Parallel runs → skill.** Screen broadly, then apply the house standard to the ones that survive.

---

## 4. The capability ceiling

Say these out loud in an enablement session. A showcase that only shows upside teaches people to
trust the wrong things, and the first bad surprise costs more credibility than the demo won.

- **Accountability doesn't transfer.** An agent can do the work and explain it; it cannot be the
  person a regulator, customer, or court holds answerable. Every automation around a consequential
  decision ends at a named human. This is a property of responsibility, not a model limitation that a
  better model removes.
- **Access is a hard boundary.** No connector, no API, no access — no automation, however clever the
  prompt. Much of what looks like an AI problem is an access problem.
- **Determinism isn't free.** If the output must be identical every time, that's code. A model is the
  wrong tool for work whose correctness is exact.
- **Adversarial input stays hostile.** Where someone benefits from gaming the process — fraud,
  disputes, negotiation — automation gives them a system to probe. Keep a human in the loop and
  assume the input is trying to win.
- **Review is a real cost.** Output that has to be checked line by line hasn't saved the time you
  think. This is the 0.7× tail in `method.md`, and it is where enthusiasm usually lands.
- **It decays.** Skills, projects, and scheduled tasks drift as the underlying work changes. An
  automation without an owner is a future incident.

---

## 5. Demonstrable live vs needs setup

Useful when planning a session — some mechanisms can be shown in the room, others can only be
described honestly.

| Mechanism | In-session? | How to check, here and now |
|---|---|---|
| Skill | **Yes** — draft, run on a real prompt, show the output. The strongest live beat. | Code runs and you can write files. A skill-proposal tool in your tool list means the person can save it with one click. |
| Script | **Yes** — write and run it on real data. | A shell or code-execution tool is in your tool list. |
| File output | **Yes** — produce the actual document. | A document artifact type or docs connector means it can be a shareable doc, not just a file. |
| Project context | **Yes**, quickly. | — |
| Scheduled task | **Yes, where a scheduling tool exists** — create it, then run its prompt once so they see what would arrive. | A tool for creating scheduled tasks is in your tool list (some load on demand — search for one before saying there isn't). Tools that only schedule inside this conversation don't count: the task dies with the session. |
| Connector | **Only if already connected.** Otherwise describe the loop and name the access blocker — that blocker is itself a useful finding for the room. | The connector's tools are loaded in this session. If not, search the connector registry and offer it; "the product has a connector" is not the same as "this session can use it". |
| Parallel runs | **Environment-dependent.** Check before you promise it. | A subagent or task-spawning tool is in your tool list. |

Never simulate a mechanism you don't have. A described limitation is credible; a faked capability is
found out immediately and takes the honest parts of the session down with it.
