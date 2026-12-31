Read this after every build or change of a deck (new-talk step 5, review mode after applying fixes), and before handing any deck over.

# Checks

Scripts measure what can be measured; you look at every slide for the rest. Both are needed, because a slide can pass every number and still look broken. Commands run from the talk folder; `scripts/` is this skill's scripts folder. §1–§4 cover the reveal.js deck and its PDF, §5 a .pptx, §6 Claude Slides, and §7 the motion checks every framework gets.

## 1. The procedure (reveal.js deck)

1. **Build:** `python3 scripts/build_deck.py deck/`
2. **Render:** `python3 scripts/render.py deck/index.html --out renders/ --contact-sheet sheet.png --pdf deck.pdf --check check-inpage.json`
   One PNG per slide, a contact sheet of them all, the PDF, and the in-page check results (overflow, small text, low contrast, missing alt text per slide).
3. **Static checks, merged with the in-page results:** `python3 scripts/check_deck.py deck/ --inpage check-inpage.json --json check.json --md check.md`
   `check.md` lists the anti-slop detectors D1–D24 under "Design" (kickers, footers, stripes, cards, underfilled slides, timid scale, layout runs, text-only and list shares, coloured words, numbers without context, system fonts, default palettes, copy tells), each with the section of `design-craft.md` that explains the fix.
4. **Look at every PNG,** one by one, and note what the scripts can't see (§2). Run the review tests of `design-craft.md` §9 on each: back row, squint, skeleton, category guess, delete.
5. **Look at the contact sheet** (`sheet.png`: all renders at once, each captioned with its number and id; `--cols` sets the grid). Judge the deck as a whole for sameness: the same skeleton slide after slide, no loud slides, seams that don't change colour, one colour scattered everywhere. The detectors catch runs; only the whole sheet shows whether the deck has a rhythm.
   At visual and lively, also play the deck once in a browser and run the motion checks (§7): the renders show every build finished, so they can't show how a slide arrives. Without a way to play it, `render.py deck/index.html --filmstrip film.png` shows each arrival and the first build steps frame by frame.
6. **List the issues** by slide, each with the fix:
   ```
   s04 · overflow: caption 38 px past the slide (in-page) → cut the caption to 8 words
   s05 · D1 kicker: "1 · What we found" above the headline → delete it
   s07 · looked: crop cuts off the sign; headline wraps to 3 lines → recrop; shorten the headline
   s09–s13 · contact sheet: five list slides in one skeleton → make s10 a diagram and s12 a statement
   ```
7. **Fix** in `slides.html`, `talk.json` or `brand_css`, never in `index.html`, and run steps 1–5 again. **At most two fix rounds:** after that, returns shrink and the remaining issues usually need the speaker's material or decision, so they go into the report.
8. **Score** with `rubric.md` and write `score.md` in its report format: the score, the gates, evidence by slide for every criterion below 3, the top fixes left, and "Only you can add".
9. **Report** to the speaker: the score line, any failed gate, the open placeholders (real numbers, photos, stories, the client's own case) and anything that wasn't checked.

**Severity follows the evidence** (research.md, Conclusion): published standards and the gates are errors to fix; Derived thresholds (word bands, pace, poll counts, every design detector) are warnings the speaker may override with a reason, which goes into `score.md`. Design findings score under L5 and L6 (L3 for visuals, A6 for glyphs).

## 2. What to look for in the renders

- Text cut off, overlapping, crammed against an edge, or over a busy part of a photo.
- A headline wrapping to three lines or more (four or more in a split's claim column), or a single word alone on its last line; in Czech and Slovak, a one-letter word left at a line end (`languages.md`).
- Missing glyphs: boxes, or a different font inside a word.
- Charts: labels too small to read, a legend where direct labels would fit, the accent not on the element the headline names, a missing source line, a headline the data doesn't support.
- Images: a bad crop, pixelation, a decorative photo beside a chart, a missing "AI-generated" label.
- Consistency: one type scale and the same colour roles throughout; each archetype laid out the same way wherever it appears.
- Furniture the detectors may miss: a label above a headline, a footer or page number, an edge band, a rule under a headline, a box around text.
- Scale: one element should win on every slide; text sitting at the floor size in the top-left with empty space below is a template, not a design.
- Visuals: a drawn pictogram where a photograph of the real thing belongs; a number with nothing to compare it with.
- Placeholders still showing (expected in a draft; list them).
- The last slide: the big idea or the ask, not "Questions?".
- QR slide: the code large and clean, the URL readable under it, or "QR: link to come".
- Poll slides: join code, link and data notice readable.
- A slide that came out empty or nearly so.
- Copy: read the headlines in order and listen for contrast frames, slogans, colon labels and threes (`design-craft.md` §8).

## 3. Without a browser

`render.py` exits with code 3 when it finds no Chromium-based browser. Then:
- Run the static checks alone: `python3 scripts/check_deck.py deck/ --json check.json --md check.md`.
- If the app has a built-in browser pane, open `deck/index.html` there and screenshot each slide instead; that restores steps 4 and 5.
- Otherwise say so in one line ("No browser here, so I couldn't render or look at the slides; static checks ran, layout is unchecked"), and ask the speaker to open the deck, press `C` on each slide and paste what the panel lists.
- Score the criteria that need the renders or a playing deck (L3, L5, L6, L7, parts of L4, A1 and A5) as provisional, and mark them so in `score.md`: the in-page design detectors didn't run (D5–D9, D15, D19, and the rendered halves of D1, D2, D4, D12 and D17).

## 4. The PDF

Check that there is one page per slide, that no speaker notes appear unless asked for, and that the fonts are embedded. When veraPDF is installed, run it for PDF/UA; otherwise say the tagging wasn't checked (`formats.md` §4).

## 5. A .pptx

1. Render thumbnails of every slide with the pptx skill and look at each, as in §2.
2. Run `python3 scripts/check_deck.py --pptx deck.pptx`: titles, alt text, notes, words per slide, explicit font sizes and colours. It needs `python-pptx`; without it the script says so and skips, and you say so too.
3. Confirm the notes sit in the notes pane and each slide has a unique title.

**No LibreOffice** (the pptx skill can't make thumbnails), take the first fallback that works and say which one in the report:
- **macOS: Quick Look.** `qlmanage -t -s 1600 -o renders/ deck.pptx` writes a PNG of the first slide only; `qlmanage -p deck.pptx` opens a preview of every slide to page through and screenshot. It's approximate: fonts are substituted and charts drawn roughly, so judge layout and crops, not type or chart detail.
- **The reveal.js route:** if the slides also exist as `slides.html`, build and render that deck (§1) for the layout check, and say the .pptx itself wasn't rendered.
- **Otherwise** ask the speaker to export a PDF from PowerPoint or Keynote, and check its pages.

For Google Slides, export a .pptx or PDF (through the connector, or by the speaker) and check that.

**Missing Python or Node packages.** The pptx skill's tooling (python-pptx, pptxgenjs, defusedxml) may not be installed. Installing one is a download: ask the speaker first, naming the package and where it comes from (e.g. "python-pptx from PyPI with pip", "pptxgenjs from npm"), and on a no take the fallback above and say what wasn't checked.

## 6. A Claude Slides deck

The deck lives in the artifact, and people may have edited it in the browser since you last wrote it: read its files again before any fix (`slides-artifact.md`).

1. **Preview** the local project folder with `scripts/preview_slides.py`, as `slides-artifact.md` §10 shows: PNGs of every slide before any click and with every click step taken (`--after-click`), and the contact sheet. Look at each image as in §2, and at all of them together on the sheet (§1, step 5). Text on a fill that changes on a click is only seen in the `--after-click` renders: check its contrast there. It approximates the Slides viewer; overflow, size and contrast aren't measured, so look for them.
2. **Static checks:** run `check_deck.py` on the local folder that holds the deck's `project/`, adding `--talk talk.json` for the talk's settings, as `slides-artifact.md` shows. Read the Design and motion findings as for the reveal.js deck.
3. **Play it** once in present mode at visual and lively, and run §7. Unattended, or with no way to present here: `preview_slides.py --filmstrip film.png` shows each arrival and the first click steps frame by frame (CSS and SMIL); judge the motion from it, try Reduce Motion in the viewer when you can, and mark L7 and A5 provisional in `score.md` until the speaker has paged through in Present.
4. **Downloads:** open the PDF (and the .pptx, if the speaker wants one) and check that every slide shows its end state and that embeds arrived as stills (§4).
5. **Notes:** anyone with the link can read them; check that nothing confidential is in them before the link is shared.
6. **Fix** in the slide files or the shared styles, publish, and check again: at most two rounds, as in §1. If the preview can't run here (no browser: exit code 3), say so in one line, run step 2, and ask the speaker to page through the deck.

## 7. Motion and interactivity

For every framework at visual and lively, and for the transitions of a calm deck. The rules are in `design-craft.md` §11; `check_deck.py` reports what it can measure: transition types, endless loops beside text (`endless-loop`, A5), flashing, and for Claude Slides whether arrival motion matches the level (`motion-level`, L7); a reveal.js deck's level is checked in the page (the `?check` results).

- **Level:** the motion matches the level in `brief.md`; a calm deck has no arrival motion.
- **Jobs:** every movement does one of the four jobs; name it, or remove the movement.
- **Timing:** each slide settles within about 1 s; one movement takes 200–600 ms; nothing makes the speaker wait.
- **Emphasis and builds:** at most one emphasis per slide; each build matches a spoken point in the notes.
- **Data:** bars grow from zero; a count-up ends on the exact number shown still.
- **Never:** decorative motion, anything flashing more than 3 times a second (gate G5), an endless loop beside text.
- **End states:** with reduced motion turned on (the browser's emulation, or the system setting) every slide shows its finished state and builds still step; the PDF shows the same finished state.
- **Interactive elements:** step through each with the arrow key or a clicker, from the keyboard alone; check that its still version prints; at client seminars, that it collects nothing typed.
- Score what you saw under L7 and A5 (`rubric.md`). Without a way to play the deck, mark L7 provisional in `score.md` and say so.

