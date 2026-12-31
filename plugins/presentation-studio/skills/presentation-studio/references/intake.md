Read this at step 1 of new-talk mode, before asking the speaker anything.

# Intake

One round of questions, then a `brief.md` that every later step reads. Ask little: each question costs the speaker attention, and most answers have a good default. By default the skill drafts first and asks at most three questions (§3).

## Contents

1. Load what's known
2. Two ways to run
3. Draft first: at most three questions
4. Step by step: the full round
5. Nobody to answer, and the consent stops
6. brief.md

## 1. Load what's known

1. **Clients only if there are any.** Most speakers have no clients: skip this. When a profile store is split by client (a consultant, an agency), take the client from the request, the working folder or the claude.ai Project; if it holds several and the request doesn't say which, ask that one question first. Load only that client's files (`profiles.md`).
2. **Load the speaker profile and the brand kit** if they exist, and read everything the speaker attached: an old deck, notes, data, the organiser's brief.
3. **Look before you ask.** These are look-ups, not questions:
   - which design systems could fit this talk: the brand kit, `DESIGN.md` or tokens in the working folder, Design System artifacts, a client template (`design-systems.md`);
   - whether this environment offers Claude Slides, i.e. whether the Artifact tool lists a Slides type (`environments.md` §3).
4. **Show what you know** in at most five lines, above the questions:

```
I already know:
- Speaker: Alex Sample · measured 142 wpm (rehearsal 2027-01-10) · short prompts
- Working on: rushing the close; "basically" about 4 a minute
- Brand: Example & Co. kit (palette, two fonts, .pptx template)
- Last talk: client seminar, 2026-11, score 81
- Stories on file: 3 (titles only)
```

If nothing is on file, say so in one line and go on.

## 2. Two ways to run

- **Draft first** (the default): ask at most three short questions (§3), then build the whole talk in one go: storyline, deck, notes and extras, with every assumption listed. The speaker reacts to a real deck instead of answering a questionnaire. "Run straight through", "just build it" or "use the defaults" means draft first with no questions at all.
- **Step by step:** the full round of questions (§4), then a stop after each step marked ⏸ in `SKILL.md`. Use it when the speaker asks ("step by step", "let's plan it together"). Offer it in one line in the draft's hand-over, and also before you start when the talk is high-stakes (a keynote, an investor pitch, a board decision) and the request gives little to go on.

Both runs keep every consent stop (§5).

## 3. Draft first: at most three questions

Ask only what the request, the profile and the attached files leave open, and only when the answer changes the deck. A request that already answers all three gets no questions.

| # | Question | Default |
|---|---|---|
| A | **What and how long:** what kind of talk, how many minutes, is Q&A inside them? | a 20-minute conference talk, 5 min Q&A inside; with a known slot, Q&A about a quarter of it, inside |
| B | **Who's listening,** and what should they do or remember afterwards? | smart non-specialists from the field, neutral; I propose the big idea |
| C | **How will you show and edit it?** Only when there is a real choice (below). | below |

**Question C, only when it matters.** Choose the output by these rules and say which you chose, and how to switch, in one line of the hand-over:
- the request names PowerPoint, .pptx or a template, or a .pptx/.potx template is among the files → .pptx (`formats.md` §5);
- it names Google Slides → Google Slides;
- it names an HTML file, offline presenting, a venue PC, Ignite or PechaKucha → the reveal.js deck;
- otherwise Claude Slides where this environment has it (`environments.md`), else the reveal.js deck.

Ask C only when none of the first three rules applies **and** Claude Slides exists here, because then the trade-off is real (Claude Slides needs a connection on the day and its notes travel with the link). Ask it in plain words, never "framework":

```
How will you show it?
- In the browser, and I can edit it myself (default): Claude Slides; needs internet on the day
- One file that runs offline on any laptop, with a timer in the speaker view
- PowerPoint (.pptx)
```

**Design system: ask only when one exists.** Look first (`design-systems.md`). If you found a brand kit, Design System artifact, `DESIGN.md`, tokens or a client template and the request doesn't settle it, ask one question: the default system first, then "none: use the skill's styles". If you found nothing, don't ask: use the skill's styles and say in the hand-over that the speaker can send a brand manual, template or colours.

**Motion: never asked in a draft.** Use the talk type's level (`talk-types.md`; calm for a read-alone deck) and name it in the hand-over: "Motion: visual (slides assemble, charts grow). Say 'calmer' or 'livelier' to change it."

**Everything else is proposed, not asked:** the goal (from the talk type, below), the big idea (three candidates in `storyline.md`), the speaker's style (experienced, conversational), the material (placeholders: `[DATA: …]`, `[PHOTO: …]`, `[STORY: …]`), the direction within the skill's styles (the talk type's default; `preview.html` left for later). Q&A prep, rehearsal plan and handout are on; live features follow from the output (`live-features.md`): presenter view on, QR on when there's a handout, polls and video off unless the talk type or the speaker asks.

**Goal defaults by talk type:** decide for board and internal updates and invited or investor pitches; learn for lectures, technical talks, workshops and webinars; learn, then act, for client seminars; act for conference talks, keynotes, cold pitches and lightning talks. Use *give* (donate, volunteer, fund) only when the speaker says so.

**Room size:** ask for the distance to the farthest viewer only when the room is large (over ~200 people) or unusual. Otherwise use a viewing ratio of 6 (P16).

**The hand-over** of a draft lists, in this order: what was built and where; the assumptions (one line each, the ones most likely wrong first); what only the speaker can supply (the placeholders); then the offers: change any assumption, see two other style directions, go through it step by step, save a profile.

## 4. Step by step: the full round

One round of at most eight questions, each with a default, skipping anything already known. The six setup questions that decide which rules apply (`principles.md`, intro) are folded into questions 1–3.

| # | Question | Default | Decides |
|---|---|---|---|
| 1 | **Setting:** what kind of talk, how many minutes, is Q&A inside them, in a room or online, how many people, in which language? Is the deck also sent ahead or read alone? | 20-minute conference talk, 5 min Q&A inside, room with a projector, ~100 people; the language of the request; presented only | talk type, budget, interaction rhythm, text size, typography, read-alone version |
| 2 | **Audience:** who are they, how expert (novice, mixed, expert), how do they feel about the topic (friendly, neutral, sceptical), what do they care about? | smart non-specialists from the field, neutral | depth, jargon, which objections to answer |
| 3 | **Goal and big idea:** should they decide, learn, act or give? What one sentence should they remember, or what should they do afterwards? | goal from the talk type (§3); I propose 3 big-idea candidates | answer-first or suspense (P2), case or number first (P4) |
| 4 | **Speaker:** who presents, how experienced, what style? | you; experienced; conversational | how full the notes are (P19) |
| 5 | **Material:** expertise, stories, data, photos, screenshots, an old deck? | I draft with marked placeholders | what is real and what waits for the speaker |
| 6 | **Design system,** when one was found (§3) | the system marked default; else the client's brand kit; else none | fonts, colours, components |
| 7 | **How will you show and edit it?** (§3, question C) | by the rules in §3 | where the deck is built and edited; live features |
| 8 | **Motion:** calm, visual or lively? | the talk type's level | builds, animation, interactive elements |

Motion options, in plain words:

```
How much should the slides move? Every movement shows order, emphasis or change, never decoration.
- Visual (default for a conference talk): slides assemble in a second; bars grow; a diagram builds in place; a number counts up
- Calm: fades only; points appear as you reach them
- Lively: visual, plus a quiz reveal, hotspots, a small calculator or a live poll
```

**Design system options,** at most four: each system found, the default first and labelled "(default)" (with more than two, the default and the best fit, naming the others in the question text); "None: use the skill's styles"; "I'll give you a file or link". If a system belongs to another organisation than the talk's (a consultancy's own system, a talk for its client), say so in that option's line. A chosen system's rules win over the directions (`style-directions.md`) and the craft defaults (`design-craft.md`), except the accessibility gates. With "a file or link", go on with the storyline and use the file at the style step.

**Output options:** the three in §3, each with its trade-off in one line. Name the further outputs in the question text: a PDF comes with every deck; a .pptx, Google Slides or a read-alone version on request (`formats.md`). If Claude Slides isn't available here, say so and leave it out.

### Skip rules

- Skip a question when the request, the profile, the organiser's brief or an attached file already answers it. Record where each answer came from in `brief.md`. A profile or a marked default pre-selects an option; it doesn't answer the question.
- Ask only when the answer changes the result. A request written in Czech doesn't need a language question.
- Don't ask for what you can propose: the big idea (offer candidates), the structure, the direction within the skill's styles (previewed at step 3).
- Never a second round. The one exception is a contradiction that blocks the plan (a 10-minute slot with an hour of required content): ask that single follow-up. Asking for the file promised at question 6 is not a new question.

### How to ask

- **With a question selector** (when the app offers one): one item per question, the default as the first option labelled "(default)", two to four options, free text allowed. If the selector takes fewer questions per call than you need, send consecutive calls in the same turn; it is still one round.
- **Without one:** a numbered list with each default in brackets, ending with: *Reply "ok" to accept every default, or answer by number, e.g. "1: 45 min, Q&A outside · 7: PowerPoint".*

```
1. Setting? [20-min conference talk, 5 min Q&A inside, room, ~100 people, English]
2. Audience? [smart non-specialists from the field, neutral]
3. Goal and big idea? [act · I'll propose 3 candidates]
…
7. How will you show it? [in the browser, editable (default) · one offline file · PowerPoint]
8. Motion? [visual (default) · calm · lively]
```

## 5. Nobody to answer, and the consent stops

- **If nobody can answer** (an unattended or scheduled run), or the speaker skips the selector or it times out: take the defaults, list them as assumptions, and never ask again for this talk.
- **Never skip a consent stop,** in either way of running: downloading an image; sending anything to an outside service (a poll service, hosting, Google Drive, a shared link); saving a profile; the stop after the score in review mode and after the feedback in coaching mode. At such a stop in a draft, take the route that needs no consent (a placeholder, a show of hands, local files), finish everything else, and list what is waiting for a yes.

## 6. brief.md

Create the talk folder `talks/<yyyy-mm-dd>-<slug>/` (the talk's date, or today's if unknown) and write `brief.md`. The fictional example below shows the shape.

```markdown
---
title: Leaks we hear before we see
client: example-firm
speaker: alex-sample
date: 2027-03-01
lang: en
run: draft-first
---
# Brief

| Item | Value | From |
|---|---|---|
| Talk type | client seminar | said |
| Mode | presented; handout to read alone | default |
| Slot | 60 min; Q&A 15 min inside, before the close | said / default |
| Room | room with projector, ~40 people, viewing ratio 6 | said / default |
| Audience | network managers at water utilities; expert in pipes, new to acoustic sensors; neutral | said |
| Goal | learn, then act | talk type |
| Big idea | three candidates in storyline.md | — |
| Speaker | Alex Sample; experienced; short prompts; 142 wpm | profile |
| Material | network audit (figures pending); two anonymised client stories | said |
| Design system | Example & Co. brand kit | asked, default |
| Output | reveal.js deck + PDF; handout | asked (C) |
| Motion | visual | talk type |
| Live features | presenter view, time left, QR; 2 polls (service to choose) | said / default |
| Language | en | request |
| Extras | Q&A prep, rehearsal plan, handout | default |

## Assumptions
- Q&A sits before the close.

## Only the speaker can supply
- [DATA: litres lost a day by leak size, from the network audit]
- [PHOTO: a listening sensor on a valve in the pilot district]

## talk.json settings
talk_type: seminar · mode: present · slot_min: 60 · qa_min: 15 · speaker_wpm: 142 · lang: en · view_ratio: 6 · motion: visual · design_system: Harbour Lane Advisory
```

The last block feeds `talk.json` (`deck-format.md`), or the Claude Slides deck's settings (`slides-artifact.md`), so the numbers are decided once.
