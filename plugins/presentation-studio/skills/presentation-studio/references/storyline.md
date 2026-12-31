Read this at step 2 of new-talk mode (big idea and storyline), and in review mode when the chosen route is a rebuild.

# Storyline

The output is `storyline.md`, approved at ⏸ before any slide is written. Changing the story now costs a table row; changing it later costs every slide.

## Contents

1. The big idea
2. Choose the structure
3. Sections
4. Timing budget
5. Where Q&A goes
6. storyline.md format

## 1. The big idea

- One sentence of 15 words or fewer that makes a claim, with a verb (P1). "Q3 results" is a topic; "Churn now limits growth more than acquisition does, so move budget to retention" is a claim.
- It has stakes: someone could disagree with it, and it answers the audience's "so what?".
- It is in the audience's words, not the speaker's jargon (rubric S2).
- It is stated in the first and the last 60 seconds (in a suspense structure, the question or promise it answers counts for the first 60 seconds) and comes back at least three times across the sections, because people remember beginnings and ends best (research.md §2).
- Its form follows the goal: for *decide*, the recommendation; for *learn*, the promise ("by the end you'll be able to…"); for *act*, the ask; for *give*, the need and the ask.
- When the speaker hasn't given one, propose two or three candidates from different angles (the recommendation, the surprising finding, the action), mark the one you'd choose and say why in one line.

## 2. Choose the structure

**First by the audience's task (P2):**
- **Answer first** for decisions, boards, steering committees, client advice, invited pitches, read-alone decks, and senior or time-pressed audiences. The answer appears by slide 2.
- **Suspense** for inspiring and teaching talks, and for audiences who don't yet feel the problem. State the question or promise in the first 10% and resolve it by the close. Hold back the answer, never the topic.

**Then the template by talk type** (beats in `talk-types.md`):

| Structure | Use for | Shape |
|---|---|---|
| Answer first (SCQA, pyramid) | internal and board updates, invited pitches, client advice, read-alone decks | answer → 2–4 supporting blocks, each a claim with a case and a number → objections answered → the decision or ask; appendix |
| Sparkline | keynotes; conference talks whose goal is to inspire | alternate *what is* and *what could be*; one designed peak; end on the new world and the call to action |
| Cold pitch (strategic narrative) | the client doesn't yet own the problem | a shift in the world → winners and losers → the promised land → capabilities as the way there → proof → the ask |
| Invited pitch | they asked for help | the answer (SCQA) → proof → the proposal → the next step |
| Teaching cycle | lectures, training webinars, workshop input | promise → organiser (a map phrased as claims) → segments of 5–10 min, each ending with a retrieval question or task → a closing retrieval quiz instead of a summary. Workshops: connection → input (5–10 min) → practice (10–20) → debrief (5–10), 2–4 cycles per half day |
| Research or technical talk | research talks, job talks, technical seminars | a concrete problem example within 2 min → the key idea → examples before the general case → a demo on a rehearsed "golden path" → contributions that mirror the steps; backup slides after the close |
| Client seminar | law-firm and professional-services seminars | disclaimer → short roadmap → what changed (facts, dates) → what it means, by type of client → what to do (checklist, deadlines) → Q&A → final word |
| Lightning | Ignite, PechaKucha, free 5 minutes | hook → one story or a few points → call to action, scripted per slide |

Under all of them runs one model (research.md §2, Derived): big idea → tension → two to five blocks, each pairing a case with a number → one designed peak → a close that returns to the big idea and the action. Only the place where the answer appears changes.

Two further choices (research.md §3):
- **Problem first or shift first.** If they called you in, they own the problem: name it. If the pitch is cold, name an outside shift instead, because problem framing makes buyers defensive.
- **Case or number first (P4).** For *decide* and belief goals with analytic audiences (boards, lawyers, engineers), lead with data and attach one case to each key number. For *act* goals, lead with the case. For *give*, let one case stand alone and move the numbers to a later slide, since statistics next to a single story reduce giving.

Write the reason for the choice in one line: *Answer first: the board has to decide the budget, and it asked the question.*

## 3. Sections

- 2–5 top-level sections, each phrased as a claim; a persuasive summary holds at most three claims (P6).
- Signpost every seam in talks with a slot over 15 minutes, with a seam slide on the field colour or a spoken transition (P7). Field slides stay at most a quarter of the deck (`design-craft.md` §5), so when seams would pass that, the shorter sections get the spoken transition.
- An agenda only for talks of 45 minutes or more, workshops, seminars and read-alone decks, with items phrased as claims. None in persuasive talks of 30 minutes or less.
- The two or three hardest objections are answered, in the talk or in Q&A prep (P5).
- A change of state (question, poll, story, demo, retrieval) every 5–15 minutes, more often later and online; every 3–5 minutes in virtual training (P22). Put a prediction poll before a reveal.
- One designed peak, usually at 55–80% of the talk (research.md §6). Product launches are the exception: the reveal comes early and the rest is proof.

## 4. Timing budget

- **Speaking budget** = slot − Q&A (when Q&A is inside the slot). Plan at most 90% of it: the 10% buffer covers a late start, a slow poll and nerves (P9). `check_deck.py` warns above 90% and fails gate G6 above 100%. Example: a 60-minute seminar with 15 minutes of Q&A has a 45-minute budget, so plan at most 40.5 minutes.
- **Q&A:** about 20–25% of a conference slot unless the host runs it separately; 10–15 minutes of a 45–60-minute seminar or webinar. In a board meeting the discussion *is* the meeting. Lightning talks have none.
- **Opening:** substance within 60–90 s for talks of 20 minutes or less, within 3–4 minutes for 45 minutes. Research talks name the problem within about 300 spoken words; job talks show the vision and evidence of results within 5 minutes. Motivation takes at most about 25% of a research talk before the key idea.
- **Close:** 60–90 s, about 5–10% of the time, written out word for word.
- **Interaction:** a poll with discussion takes 2–4 min; a full vote–discuss–revote cycle 4–6 min, at most one per 45–60 minutes. Workshops give at least half their minutes to participant activity.
- **Fixed formats:** Ignite is 20 slides × 15 s and PechaKucha 20 × 20 s, with no Q&A inside.
- **Skippable sections:** mark one per 10 minutes of speaking. Choose material the big idea survives without: a second example, a detail, a side story. Never the opening, the answer, the objection answers or the close. In the script these slides get `Skip: yes` (`data-skip="true"`).

## 5. Where Q&A goes

- **Default:** Q&A comes before a prepared 60–90-second close (P8). The last slide is the close, never "Questions?" or "Thank you" alone; where custom expects thanks, it follows a real final line. Backup slides for expected questions sit after the close.
- **The slide shown during Q&A** is `data-kind="qa"` (`class="a-qa"` in Claude Slides), placed before the close with no `data-timing`: it stays up while questions run and isn't counted in the speaking budget.
- **The host runs Q&A after your slot:** your close ends the talk. Keep a 30-second final line ready in case the microphone comes back to you.
- **Discussion sessions:** Q&A may run to the end, but still give a 30-second final line.
- **Client seminars:** general answers in public, the asker's own facts in private (`extras.md`).

## 6. storyline.md format

```markdown
# Storyline: Leaks we hear before we see

Big idea: Small hidden leaks lose most of our water, so listen for them every night. (14 words)
Goal: learn, then act · Structure: client seminar, answer first, because network managers want the fix first.
Budget: slot 60 min · Q&A 15 min inside, before the close · speaking budget 45 min · planned 39.5 min (88%) · skippable 6 min

| # | Section (a claim) | Beats | Min | Skip | Interaction |
|---|---|---|---|---|---|
| 0 | Opening | hook: where does a town's lost water go? | 3 | — | poll 1 (prediction) |
| 1 | Small leaks lose more water than bursts | the network audit [DATA]; story 1 | 9 | — | reveal poll 1 |
| 2 | Night listening finds them early | the method; how two districts ran it | 11 | 2b: second district (3 min) | poll 2 (judgement) |
| 3 | You can start with one district | checklist; the first steps | 9 | 3c: sensor detail (3 min) | — |
| 4 | The usual objections have answers | "our smart meters already catch leaks" | 6 | — | — |
| Q&A | | general answers; each network's own figures after the talk | 15 | | |
| 5 | Close | back to the big idea; the ask: choose one district this month | 1.5 | — | — |
| | **Planned speaking** | | **39.5** | 6 | |

## Opening (word for word)
"…"

## Close (word for word)
"…"

## Peak
Section 2, the two-district comparison (~60% through).

## Objections
1. "Our smart meters already catch leaks." → section 4
2. "Night crews cost too much." → qa-prep.md

## Material needed
- [DATA: litres lost a day by leak size, from the network audit]
- [STORY: a leak heard at night before it surfaced, street anonymised]
```

Minutes per section must add up to the planned total, and the planned total must stay within 90% of the speaking budget. The slide script then splits each section's minutes across its slides (`slide-script.md`).
