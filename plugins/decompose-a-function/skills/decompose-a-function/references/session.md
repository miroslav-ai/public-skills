# Session reference — running this as internal enablement

Read this when the person is running the skill *as a teaching session* — the enablement layer — rather than to get a
plan for themselves. The goal of enablement isn't the report — it's that the people in the room can
make the automate / don't-automate call **without you** next time, and that they leave having seen one
real thing get built.

## Contents
1. Run sheets
2. Teaching beats that land
3. Facilitation
4. Closing an enablement session

Three principles hold the whole session together:

1. **Run it on their real work.** A generic example teaches nothing that sticks. Take a function
   someone in the room actually owns, with its real mess. The awkward parts are the lesson.
2. **Narrate the decision, not just the answer.** Say why a task went to *draft → approve* rather than
   *agent does*. The reasoning is the transferable part; the bucket is not.
3. **Build one thing.** A session that ends in a document ends. A session that ends with a working
   automation someone owns changes what happens next week.

---

## 1. Run sheets

### 25 minutes — one person, one function
Enough to teach the model and produce a shortlist. No live build.

| Time | Beat |
|---|---|
| 0–3 | Frame the function, the goal, the constraints. |
| 3–10 | Decompose into 5–12 verb tasks. Sort into the three buckets *with them*, arguing the middle. |
| 10–15 | Bands, weights, blended multiplier. Land the honest number and why it's capped. |
| 15–20 | Accountability line. Name the human on each flag. |
| 20–25 | Top 1–3 candidates, each with its mechanism named. Agree who builds the first one. |

### 60 minutes — a team, one function, one build
The default enablement shape.

| Time | Beat |
|---|---|
| 0–5 | Frame. Set the expectation that some answers will be "don't automate this". |
| 5–20 | Decompose and bucket, re-rendering the task table as the room argues. Let them argue; you structure. |
| 20–30 | Multiplier and exposure map. This is where the "it's a distribution, not a headline" lesson lands. |
| 30–38 | Accountability pass. Names, not roles. |
| 38–45 | Shortlist with mechanisms — value × feasibility, and the skip list *with reasons*. |
| 45–58 | **Build the top one live.** Spec it, then actually build it and run it on a real input. |
| 58–60 | Handoff: who owns it, what the next two are. |

### 90 minutes — workshop, several functions
Run the 60-minute shape, but decompose two or three functions in parallel across small groups
(15 min each), then reconvene: compare multipliers, notice that the *same* task types recur across
functions, and build the one shared automation that serves more than one group. The cross-function
pattern is the insight worth the extra half hour.

### For a law firm or in-house legal team
Same shapes, three adjustments:

- **Settle the data question in the first five minutes.** Ask which client data may go into which
  tools before decomposing anything — the answer decides `access` for half the tasks, and it's
  better heard from the managing partner at minute three than discovered at minute fifty.
- **Expect most tasks in draft → approve.** Lawyers sign. The live argument is rarely "can an agent
  do it" and almost always "could the approver really check this" — so spend the gate beat there.
  Time entries are usually the best example in the room (`method.md` §4).
- **If their own function isn't ready**, save `decompose.py example --legal` to a file and run
  `decompose.py analyze <file> --session` on it. The law-firm intake example has a confidentiality
  wall, regulatory gates, a script, a theatre gate and a tail, so every beat lands on something
  lawyers recognise.

Teams in the EU may also ask whether the session "counts" for the AI Act's AI-literacy expectation
(Article 4, applying since February 2025 and recalibrated by the 2026 AI omnibus — organisations
deploying AI are still expected to take measures that build their staff's AI literacy). A session
like this is reasonable evidence of such a measure; say that much, and leave the legal assessment to
the lawyers present rather than certifying anything.

---

## 2. Teaching beats that land

Six moments where people change their minds. The reasoning behind each lives in `method.md` and
`claude-capabilities.md` — what's here is *when to reach for it and what it does to a room*.

| Beat | Reach for it when | Why it lands |
|---|---|---|
| **The capped multiplier** (`method.md` §3) | Someone says AI will 10× the team | Show the maths: making the high-leverage tasks instant barely moves the blend. It's arithmetic, not opinion, so it doesn't get argued with |
| **The number you can't bank** (`method.md` §3, other readings) | Someone asks "why not just automate all of it?" | Put the blind reading next to the plan's. The gap is unreviewed drafts, blocked data and calls nobody may hand over. Then show what clearing one blocker, or stopping the tail work, would add |
| **The negative tail** (`method.md` §2) | Enthusiasm is running ahead of the evidence | Naming a task in *their* function where automation would cost more than it saves is what makes every other recommendation credible |
| **The access wall** (`claude-capabilities.md` §1) | A good candidate stalls on a missing connector | It reframes automation as a permissions problem — usually true, and usually actionable by someone in the room |
| **The gate that isn't** (`method.md` §4) | An approval step is proposed for high-volume work | Ask whether that person could really check forty a day. The silence does the teaching |
| **The script, not the agent** (`claude-capabilities.md` §2) | Deterministic work is being pointed at an agent | Declining to recommend the flashy thing buys more trust than any successful demo |

Let the room reach the conclusion where you can. A multiplier someone computed themselves is one they
will defend to a colleague next week; one you announced is one they'll forget by Friday.

## 3. Facilitation

- **Own the structure, not the content.** They own the weights, bands, and buckets. When you disagree,
  say why once, then let them decide — a number they chose is a number they'll defend later.
- **Push tools back to verbs.** "The CRM" isn't a task. "Log the call and update the stage" is two.
- **Watch for the over-full "agent does" bucket.** It's the most common failure and it makes everything
  downstream fantasy. When in doubt, move it to draft → approve.
- **Don't let the room build a queue of ten.** Two shipped beats ten specced. Say it explicitly; the
  enthusiasm at the end of a good session is exactly what produces the abandoned backlog.
- **Capture the objections.** In internal enablement the sceptic is the most useful person present —
  their objection is usually a real constraint (access, compliance, volume) that belongs in the
  feasibility score. Write it down where they can see you write it down.

---

## 4. Closing an enablement session

End with four things, explicitly:

1. **The honest number** — the blended multiplier, and one sentence on what caps it.
2. **The built thing** — what exists now that didn't 60 minutes ago, and who owns it.
3. **The next two** — named, with their mechanism and their blocker if any.
4. **The line** — which work stays human, and who's on the hook for it.

If nothing got built (no tooling, no time, connector missing), say so plainly and hand over the spec
with a named owner and a date. An honest "here's why we couldn't build it live" is a better enablement
outcome than a demo that quietly faked the mechanism.
