Read this when the speaker brings an existing deck, outline or talk transcript to be scored or improved (review-and-rebuild mode).

# Review and rebuild

Score first, propose fixes, then **stop and change nothing** until the speaker chooses. It's their deck, and a fix they didn't pick is a fix they have to undo.

## 1. Get the material

| Input | Read the text and notes with | Get an image of each slide with |
|---|---|---|
| .pptx | the pptx skill; `python3 scripts/check_deck.py --pptx deck.pptx` | the pptx skill's thumbnails |
| .pdf | native PDF reading (the pdf skill for extraction) | its pages as images |
| Google Slides | the google-workspace skill and Drive connector, or an export the speaker downloads | export to .pptx or PDF, then as above |
| HTML deck | the file; `check_deck.py` if it follows `deck-format.md` | `render.py`, or the browser pane |
| Claude Slides deck | the Artifact tool's read of the deck's files; `check_deck.py` on the project folder (`slides-artifact.md`) | `preview_slides.py` on the project folder, or the Slides type's own preview |
| outline | the text | — (score Story only) |
| transcript | the text | — (score Story and the coaching set, `coaching.md`) |

Then ask **at most 4 context questions**, skipping any the material or the profile answers, in the way `intake.md` §4 describes:
1. **Audience:** who, how expert, how they feel about the topic?
2. **Slot:** how many minutes, and is Q&A inside them?
3. **Goal:** what should they decide, learn, do or give afterwards?
4. **What has to stay:** a template, a brand, slides someone else owns, a fixed order?

## 2. Read and render

Work through every slide: its text, notes, an image (`checks.md` §1, §3 and §5 for each format) and its timing if any. When images can't be made, say which criteria are then provisional.

## 3. Score

- Score with `rubric.md`: each criterion 0–3 with **evidence by slide number** ("L1: slides 3, 5, 9–12 have topic titles"). Use Reading instead of Delivery for a read-alone deck.
- Check the gates first; a failed gate is reported at the top whatever the score.
- Rank the **top 5 problems by impact**: points gained, then how much the audience would notice.

## 4. Propose fixes

Number every fix, group them by **Story**, **Slides**, **Delivery** and **Accessibility**, and give each an effort:
- **S:** one slide or a few words, minutes.
- **M:** a section, a chart redrawn, notes rewritten; under an hour.
- **L:** a restructure: a new storyline, new slides, a new template.

```
Score 52/100 (rework) · gates: G4 failed (sources at 14 px on slides 6–8)
Story 15/35 · Slides 14/30 · Delivery 12/20 · Accessibility 11/15

Story
 1. [M] State the recommendation on slide 2; it first appears on slide 14 (S3). +3
 2. [S] Replace the closing "Questions?" with the ask; move Q&A before it (S5). +2
Slides
 3. [M] Rewrite topic titles as claims on slides 3, 5, 9–12 (L1). +3
 4. [S] Bars on slide 7 start at 40%: start them at zero (L4). +2
…
Route A, fix in place: 1–9 in your file and template (about 2 h).
Route B, rebuild: new storyline and deck in [format], reusing your content and brand (about half a day with your input).
```

**Two routes:**
- **Fix in place:** keep their file, template and format; apply the chosen fixes.
- **Rebuild:** new storyline and deck, reusing their content and brand (new-talk mode from step 2, with the review's findings as input).

## 5. Stop

⏸ **Always stop here and change nothing.** Let the speaker pick fixes with a multi-select (the question selector, or "reply with the numbers") and choose a route. A draft-first run doesn't skip this stop.

## 6. Apply

- Apply only the chosen fixes, in their format: the pptx skill for a .pptx (on their template, saved as a new file, never over the original), the google-workspace skill for Google Slides (writing to Drive is a consent stop), `slides.html` and a rebuild for an HTML deck.
- Never invent data while fixing: a missing number becomes `[DATA: …]` and goes on the "only you can add" list.
- Re-render, check (`checks.md`) and re-score. Report the score **before and after**, per dimension, and what changed:

```
Before 52 → after 78 (good) · gates: none failed
Story 15 → 27 · Slides 14 → 24 · Delivery 12 → 15 · Accessibility 11 → 12
Applied: 1, 2, 3, 4, 7 · Not applied: 5, 6, 8, 9
Only you can add: the Q3 figures (slide 6), the client story (slide 10)
```

## 7. Then

Offer the extras (`extras.md`) and offer to remember what was learned (`profiles.md`; a consent stop).
