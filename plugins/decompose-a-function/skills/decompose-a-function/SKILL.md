---
name: decompose-a-function
description: >-
  Decides which parts of a job, team or process go to AI and which stay human, then builds the
  top ones as skills, scheduled tasks, connector workflows or scripts. Use for "what could AI take
  over in my work", "what should stay human", automations for a client, an AI workshop; Czech „co
  z mé práce automatizovat“, „co může převzít AI“, „AI workshop pro kancelář“. Not for refactoring
  code, tracker tickets, pricing a build, an already specified skill (skill-creator) or slides
  (presentation-studio).
compatibility: >-
  The bundled scripts need Python 3.8+; validate_spec.py and scaffold_skill.py also need PyYAML.
  Without Python the method still works by hand.
metadata:
  computes: blended multiplier (blind / planned / tail-subtracted), weight sensitivity, value x feasibility ranking, mechanism selection
  emits: automation plan, validated build-specs, scaffolded skill folders with test cases
---

# Decompose a Function — decide what to automate, then build it

Three jobs, in order:

1. **Diagnose** a function honestly: what an agent does, what it drafts for a human to approve,
   what stays human, the blended multiplier, and the accountability line you won't cross.
2. **Map to mechanisms:** for each surviving candidate, name the *specific* Claude capability that
   would run it and what it can't do. "AI could help here" is not an answer; "a scheduled task
   reading the tracker through a connector, with an approval gate before it sends" is.
3. **Build** the top one or two (skills, scheduled tasks, connector workflows, scripts) and run them
   on real input before the conversation ends, whether the work is the person's own or a client's.

The diagnosis keeps the rest honest; skipping it is how people automate work that gets *slower*.
Hold four ideas the whole way through:

1. **The multiplier is a distribution, not a headline.** A few workflows are 20–50×, most a modest
   2–3×, some ~1×, and a real tail is *negative*: the agent creates more review and cleanup than it
   saves (the 0.7× trap). "12×" is a ceiling, not a promise.
2. **The limit isn't capability, it's accountability.** An agent can investigate or draft a
   decision, but it can't *be on the hook* for a call a regulator, customer or court holds a human
   to. You never cross that line; you turn it into an approval gate.
3. **Name the mechanism or you haven't decided anything.** Half the candidates that die, die on
   access or determinism, and you only find that out by naming the mechanism.
4. **Only build above the value bar.** Flat and tail tasks don't enter the build queue.

## Before you start

**References, each loaded when you reach its phase:**

- `references/method.md`: buckets, bands, the multiplier maths and its three readings, the
  accountability test (with a legal-practice section), the exposure map.
- `references/claude-capabilities.md`: each mechanism's wins, losses and setup cost; task shape →
  mechanism; the capability ceiling; what's demonstrable live. **Don't skip it in Phase 4.**
- `references/building.md`: prioritisation scoring, the fine decomposition, the build-spec schema,
  the automation plan template, handoff by mechanism.
- `references/client-work.md`: work for a client, law firms and legal teams, delivery teams, the
  client handover.
- `references/session.md`: run sheets and facilitation for teaching this to a team.

**Bundled tooling: run it, don't re-derive it.** The arithmetic is deterministic, and this skill's
own advice is that deterministic work belongs in code. Scripts are in `${CLAUDE_SKILL_DIR}/scripts/`
(outside Claude Code, the `scripts/` folder beside this SKILL.md).

| Script | Use it for | Phase |
|---|---|---|
| `decompose.py analyze <tasks.json>` | The blended multiplier **as a range**, read three ways (automate blindly / follow this plan / also stop the tail work), band mix, value x feasibility ranking, mechanism per task, and the honesty checks (over-full agent bucket, unnamed owner, rubber-stamp gate, unconfirmed access, tail work hiding behind human-only). Prints the plan's shape. | 2–3 |
| `decompose.py analyze <tasks.json> --session` | The same, **plus a facilitator's running order** from *their* tasks: the negative-tail beat, the access wall, the gate-that-isn't, script-not-agent, what to build live. | enablement |
| `validate_spec.py <spec.yaml>` | Check a build-spec before anyone builds from it: schema, unfilled placeholders, a *named* human on every gate, test prompts for a skill, a valid skill name, and **access stated per tool**. | 5 |
| `scaffold_skill.py <spec.yaml> --out <dir>` | Turn a validated spec into a skill folder: SKILL.md plus one test case per test prompt in the `claude plugin eval` case-folder layout. Refuses non-skill mechanisms. | 6 |

`decompose.py example` prints a task file to adapt (`--legal` for a law-firm intake function with
every teaching beat). `assets/spec.template.yaml` is the blank spec; `assets/example-tier1-reply.spec.yaml`
a filled one. The scripts write English: run them for the numbers and structure, then write the
plan in the person's language.

**Carry `access` all the way through.** Phase 2 records per task `ok`, `unconfirmed` or `blocked`;
the spec has a matching per-tool `access: confirmed | unconfirmed | blocked`. Mark it `ok` or
`confirmed` only when you've seen the tool working in this session or the person said it's
connected. The engine lowers feasibility for `unconfirmed`; `validate_spec.py` errors on a blocked
or unstated one. Write the task JSON as you go in Phase 2 (bucket, band, weight, trigger,
`deterministic`, `access`, `owner`) and re-run the analysis whenever a weight changes: watching the
headline move is the most persuasive thing in the method.

## Route first: scope, audience, whose work

Read these off how the person opens; ask only if genuinely unclear.

- **Mode A, one known target** ("automate my weekly status report"): frame it briefly (Phase 1),
  then design and build that one automation (Phases 4–6). If they already know it should be a
  skill and exactly what it does, keep Phases 1 and 4 to a few lines, validate the spec and go to
  Phase 6.
- **Mode B, find the candidates** ("what in my job should I automate?"): run the full
  decomposition (Phases 2–3), surface the best 1–3, then take those deep (Phases 4–6). A passing
  question gets the task table, the honest read and the top pick in the reply, with the full plan
  offered; a function someone will act on or forward gets the full pipeline.
- **Enablement** (teaching a team, a workshop, a demo) layers on either mode: the same pipeline run
  out loud, narrating why each task landed in its bucket, ending by building one thing in front of
  them. Read `references/session.md`.
- **A client's work** changes who signs, whose access counts and what you hand over: read
  `references/client-work.md`.

It's a guided conversation, not a form. If they gave you tasks, use them and infer the rest. If
they only named a function, propose a first task list from how that function usually works and let
them add, cut or fix.

## Steps

### Phase 1: Frame
One function at a time ("customer onboarding", "month-end close", "new matter intake"). Establish
the **goal** (save time, cut errors, scale throughput, kill toil), the **tools and data systems**,
and the **constraints** (sensitive data, regulated domain, systems an agent can't reach) in a few
lines. For a law firm, legal team or delivery team, ask the two questions in
`references/client-work.md` §2–3 here: which data may go into which tools, and who signs.

### Phase 2: Decompose and diagnose *(Mode B; brief context in A)*
Break the function into 5–12 concrete tasks written as **verbs** ("pull registry data", "draft the
reply", "approve the refund"), not tools. Then per task, per `references/method.md`:

- **Sort into a bucket:** *agent does* / *agent drafts → human approves* / *human only*. Be strict
  about the middle one; most judgement-adjacent work lives there.
- **Give it a band and an effort weight:** High 20–50×, Middle 2–3×, Flat ~1×, Tail 0.7×; weight =
  its rough share of the function's effort.
- **Compute the blended multiplier** with `decompose.py analyze`, and **report it as a range, never
  a single decimal** (`method.md` §3). Most real functions land at 2–4× once human-only work counts,
  and that cap *is the point*.
- **Read it three ways** when there's tail work: automate blindly, follow this plan (the headline),
  also stop the tail work. The gap between the first two is what the diagnosis saved.
- **Find the accountability line:** flag every human-only task and name the human on the hook. If
  that bucket looks empty, you haven't found the risk yet.
- **Place the work on the exposure map:** automate and redesign / draft → approve / moat / question it.

### Phase 3: Prioritise into a build shortlist
Read the engine's ranking and argue with it where you disagree. It weighs **automation value**
against **build feasibility** (data reachable, deterministic enough, accountability weight, setup
cost; scoring in `references/building.md` §1). Three groups with reasons: **build now**; **build
later**, with the blocker named; **skip** (flat or tail work, or human-only with its owner named).
Take the top 1–3 into Phase 4.

### Phase 4: Design each chosen automation and name its mechanism
A second, finer decomposition of one task you're going to build (`references/building.md` §3, and
read `references/claude-capabilities.md` now):

- **Trigger**, **inputs and sources**, **steps** (verb-first), **outputs**, **tools and data**,
  **edge cases** (usually: stop and ask, don't guess).
- **Human checkpoints:** every accountability flag from Phase 2 becomes an approval gate (after
  which step, who signs, why). Then test it: *could this person realistically check this volume,
  with what they'd see?* If not, it's theatre; make the reasoning visible or reduce what flows
  through it.
- **The mechanism:** skill, scheduled task, connector workflow, script, parallel runs or project
  context, from the fit tables. Most automations compose two or three; name the primary mechanism
  and the pieces. Pure deterministic transformation is a **script**, not an agent. A mechanism
  that needs access you don't have is **build later**, with the blocker named now.
- **Check what's actually here,** not what exists somewhere: which connectors are loaded (search
  the connector registry for a missing one and suggest it), whether a scheduling tool exists,
  whether code runs, whether subagents can run (`claude-capabilities.md` §5). If the person's
  tracker has its own house-rules skill, the automation follows it.

### Phase 5: Write the automation plan
The deliverable, from the template in `references/building.md` §6: the honest read, the ranked
shortlist, the skip list with reasons, and per automation a paragraph plus a **YAML build-spec**
(`building.md` §5). Write each spec to its own `<name>.spec.yaml` and run `validate_spec.py` on it
before handing it to anyone: it catches an unnamed approver, an unfilled placeholder, a skill with
no test prompts, a connector assumed rather than confirmed.

A Mode B plan gets forwarded, so when the session can make a shareable document (a document
artifact type or a docs connector), put it there, with the spec files beside it; otherwise a
Markdown file. A short Mode A answer can stay in the reply. Whatever form it takes, the build-now
group holds one to three automations, each named with its mechanism ("Conflict search (script)");
the rest go under later, each with its blocker. If the organisation has a brand or
house-style skill, apply it.

### Phase 6: Build it
Don't stop at the plan. Check `claude-capabilities.md` §5 for what's buildable here, then build the
top automation (or the top two, if they ship together). Per mechanism, as `building.md` §7
describes:

- **Skill:** run `scaffold_skill.py <spec.yaml> --out <dir>`. If the skill-creator skill is
  available, load it and run its loop on that folder: write the real SKILL.md, run it on its test
  cases, show the person the output, revise. Otherwise do that loop yourself on the scaffold, and
  suggest skill-creator for a fuller benchmark later. One or two rounds on real prompts is usually
  right in a session. Deliver it with a save card when the session can propose skills, otherwise
  as a packaged `.skill` file.
- **Script:** write it and run it on real input. Deterministic work leaves finished, not specced.
- **File output:** produce the actual document.
- **Scheduled task:** with a scheduling tool, create it for real with the gate written into its
  prompt ("draft it and deliver it to me; never send it onward"), run the prompt once now, and say
  which approval setting it got. Without one, hand over the finished prompt and cadence.
- **Connector workflow:** only if the connector is connected; otherwise offer the one that fits
  from the registry, and it's build later until confirmed.
- **Parallel runs:** if subagents are available, run the work across a handful of real items and
  show the review load that comes back, not only the speed.

For a client, the handover differs: `references/client-work.md` §4.

## Output

The automation plan (Phase 5) with its spec files, and what was built today: what now exists, where
it lives and who owns it, or honestly why nothing could be built yet. With a group, keep the task
table visible and re-render it as buckets, bands and weights change: people believe a number they
watched change more than one they were handed.

## Rules

- **Numbers are for thinking, not reporting.** Ranges, not decimals, and say the weights are
  eyeballed (`method.md` §3). The headline is what *this plan* delivers, never the blind or the
  tail-subtracted number. Lead with plain words ("cuts intake time by about a third", "zkrátí
  příjem věci zhruba o třetinu") and put the × range in brackets (about 2.5–3.5×), never one number.
- **Fewer, shipped.** Two automations that exist beat ten specced. Recommending *against*
  automating something is the finding that makes everything else credible.
- **The accountability line becomes a gate, never a deletion,** with a named person and a volume
  they could realistically check (`method.md` §4).
- **Never claim a mechanism you don't have** (`claude-capabilities.md` §4–5), and never simulate
  one to rescue the moment. When it can't be built here, say so the moment you know and hand over
  precisely: which mechanism, whose access, who owns it, by when.
- **Anything created for real** (a scheduled task, a connector write, a message) gets the
  confirmation a colleague would expect: say what you're about to create and where, then create it.

## After the job

If the user corrected the result, a step failed or this skill misfired, propose one line:
`YYYY-MM-DD: what happened → what the skill should do instead`. Leave out client names and
personal data. On the user's yes, append it to `${CLAUDE_PLUGIN_DATA}/learnings.md` (create
the file if needed). If that folder isn't available, show the line so the user can pass it on.
