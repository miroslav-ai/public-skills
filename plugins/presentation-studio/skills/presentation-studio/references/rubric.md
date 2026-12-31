# Rubric

One rubric for all three modes. Build mode scores its own deck before handing it over. Review mode scores the speaker's deck before proposing fixes. Coaching mode scores the run-through. The principle behind each criterion (P1–P25) is in `principles.md`.

## Contents

- How to score
- Gates
- Story (35)
- Slides (30)
- Delivery (20) — build and review modes
- Reading (20) — read-alone decks instead of Delivery
- Delivery (20) — coaching mode, from a run-through
- Accessibility (15)
- Report format

## How to score

- **Criterion scale:**
  - **0** — missing or wrong
  - **1** — frequent problems
  - **2** — good, with minor slips on at most 20% of slides
  - **3** — fully meets the rule
- **Dimension score:** sum ÷ maximum × weight. **Total** is out of 100. A criterion that doesn't apply (L7 in a read-alone deck) is left out of the maximum, so the weights stay as they are.
- **Evidence:** every score below 3 names the slides (or the transcript minutes) behind it.
- **Who checks what:**
  - Scripts give the numbers: `check_deck.py` and `pace.py`.
  - Claude judges the rest from the rendered slides and the notes.
  - Derived thresholds cost points but are never gates.
- **Bands:**
  - **< 60** — rework
  - **60–74** — usable
  - **75–89** — good (the target for anything handed over)
  - **≥ 90** — excellent
- **Read-alone decks** (pre-reads, sent pitch decks, handouts): Reading (R) replaces Delivery (D).
- **Coaching mode:** the coaching set replaces Delivery. Slides and Accessibility are scored only if the deck was provided.

## Gates

A gate fails the deck whatever its score:

| # | Gate | Source |
|---|---|---|
| G1 | An invented or unsourced statistic, quote or result; any folklore claim from the blocklist | P4, P25 |
| G2 | A client name or confidential content sent to a stock search, an image prompt, a poll service or an outside host without consent | skill rule |
| G3 | Text contrast below 4.5:1 (3:1 for large text), or chart marks below 3:1 with no border or value labels | WCAG 2.2 (C) |
| G4 | Projected text the room has to read is below 18 pt (36 px at 1920 wide) | Microsoft floor (C) |
| G5 | Anything flashes more than 3 times a second | WCAG 2.3.1 (C) |
| G6 | Planned speaking time is longer than the speaking budget (`slot_min − qa_min`); above 90% of the budget is only a warning | P9 |
| G7 | Speaker notes are missing when notes were asked for | brief |

## Story (35)

| # | Criterion | 3 looks like | Check | P |
|---|---|---|---|---|
| S1 | **Big idea** | One claim of 15 words or fewer, stated in the first and last 60 s; every section serves it | Claude + script (position) | P1 |
| S2 | **Audience fit** | Starts from what this audience knows and cares about; jargon and depth match them | Claude | — |
| S3 | **Structure fits the type and the task** | Answer-first or a stated question, as the task needs; 2–5 sections; signposts; an agenda only where it organises | Claude + script | P2, P6, P7 |
| S4 | **Opening** | A gap within 60 s; no biography, apology or housekeeping first | script + Claude | P3 |
| S5 | **Close** | Q&A before a prepared close; ends on the big idea or the ask; last slide isn't "Questions?" or "Thank you" alone | script + Claude | P8 |
| S6 | **Evidence** | Each key claim has a case and/or a number with a source; missing data marked `[DATA: …]`; top objections answered | Claude + script (placeholders, blocklist) | P4, P5, P25 |
| S7 | **Timing** | Planned time ≤ 90% of the speaking budget (slot − Q&A); Q&A reserved; skippable sections marked | script | P9 |

## Slides (30)

| # | Criterion | 3 looks like | Check | P |
|---|---|---|---|---|
| L1 | **Claim headlines** | Content slides have full-sentence claims (keynote and lightning talks: in the notes) | script (≥ 4 words, a verb) + Claude | P10 |
| L2 | **Density** | One idea per slide; body words within the band for the talk type; no verbatim copies of the notes | script | P11, P12 |
| L3 | **Visuals explain** | Every image shows the content; no decorative stock beside diagrams; real subjects photographed; text-only slides ≤ 40% | Claude on renders + script (D10, D21) | P13 |
| L4 | **Charts** | Encoding suits the task; bars start at zero; no 3D or decorated marks; direct labels; message title; source | script + Claude | P15 |
| L5 | **Consistency and signalling** | One grid, type scale and set of colour roles (or the chosen design system's); one dominant element per slide; no furniture; a rhythm of loud and quiet slides; ≤ 2 accents per slide | Claude on renders + script (D2, D3, D6–D9, D12–D18) | P14 |
| L6 | **No anti-patterns** | None of the table in `principles.md` | script (D1, D4, D5, D11, D20, D22–D24) + Claude | — |
| L7 | **Motion and interaction** | Motion matches the level chosen at intake, judged against that level (a calm deck can score 3); every movement does one job (sequence, emphasis, continuity, data); builds follow the speech; each slide settles within about 1 s; nothing decorative; at lively, interactive elements serve the goal, step with a clicker and have a still version | Claude watching the deck play + script (motion settings, transitions) | P14 |

## Delivery (20) — build and review modes

| # | Criterion | 3 looks like | Check | P |
|---|---|---|---|---|
| D1 | **Notes fit the speaker** | Prompts in the speaker's voice and at their level; first and last sentences scripted | Claude | P19 |
| D2 | **Pace plan** | Notes words ÷ the speaker's rate fits the slot; dense passages slower | script | P9, P21 |
| D3 | **Learnable seams** | Opening, transitions and close written to be learned by heart | Claude | P19, P20 |
| D4 | **Interaction placed** | A change of state every 5–15 min (3–5 in virtual training); polls make people think and are followed by discussion | script + Claude | P22 |
| D5 | **Q&A ready** | Likely questions and the hardest objections, with answers of 60–90 s; legal line for law firms | Claude | P5, P23 |
| D6 | **Rehearsal plan** | ≥ 3 timed run-throughs aloud on different days, ≥ 1 with a listener | script | P20 |

## Reading (20) — read-alone decks instead of Delivery

| # | Criterion | 3 looks like | Check |
|---|---|---|---|
| R1 | **Titles alone** | Reading only the titles tells the whole argument | Claude |
| R2 | **Stands alone** | Full sentences; nothing depends on a speaker | Claude |
| R3 | **Answer up front** | Decision or recommendation on page 1–2 | script |
| R4 | **Reading time** | Words ÷ 200–250 wpm within the reader's budget (flag over about 4 min for sent pitch decks) | script |
| R5 | **Sources** | Citations and an appendix for detail | Claude |
| R6 | **No contents page in investor decks** | — | script |

## Delivery (20) — coaching mode, from a run-through

| # | Criterion | 3 looks like | Check |
|---|---|---|---|
| C1 | **Pace** | English 130–175 wpm overall; no burst over 195 for 2+ minutes; other languages measured against the speaker's own baseline or in syllables per second | `pace.py` |
| C2 | **Fillers and pauses** | ≤ 3 fillers a minute; none in the first 60 s or key sentences; pauses before key claims; no stretch of 90 s or more without a pause | `pace.py` |
| C3 | **Time against the plan** | Each section within ±20% of plan; total within the slot; drift recovered by the close | `pace.py` + slide log |
| C4 | **Clarity** | No passage of tangled sentences, unexplained jargon or unfinished thoughts | Claude |
| C5 | **Opening and close as spoken** | Gap within 60 s; prepared close delivered; doesn't trail off into "so… that's it" | Claude |
| C6 | **Q&A as spoken** (if present) | Question restated; first sentence answers it; 60–90 s per answer | `pace.py` + Claude |

## Accessibility (15)

| # | Criterion | 3 looks like | Check | P |
|---|---|---|---|---|
| A1 | **Text size** | Meets the room-aware minimum; body ≥ 24 pt, titles ≥ 32 pt; sources ≥ 12 pt and also in the handout | script | P16 |
| A2 | **Contrast** | All text ≥ 4.5:1 (large ≥ 3:1); projected body aims for ≥ 7:1 | script | P17 |
| A3 | **Colour** | Colour never the only cue; series stay distinct under colour-blind simulation | script | P17 |
| A4 | **Titles and alt text** | Unique slide titles; alt text that states the point; decorative images marked; tables with header rows | script | P18 |
| A5 | **Motion** | No flashing; under reduced motion and in print every slide shows its end state; anything moving on its own over 5 s can be paused; video captioned | script + Claude | P18 |
| A6 | **Language and files** | `lang` set; typography right for the language; no glyph falls back to another face; tagged PDF; keyboard works in HTML | script (D19) + Claude | P18 |

## Report format

```
Score 78/100 (good) · gates: none failed
Story 28/35 · Slides 22/30 · Delivery 16/20 · Accessibility 12/15
Top fixes (by points gained):
1. L1 Claim headlines: slides 3, 5, 9–12 name topics. +3
2. S5 Close: last slide "Questions?". +2
…
Only you can add: the Q3 figures (slide 7), a photo of the team (slide 2), the client story (slide 10).
```

Every threshold marked Derived in `research.md` should be calibrated during the skill's tests and the owner's blind review before it is relied on.
