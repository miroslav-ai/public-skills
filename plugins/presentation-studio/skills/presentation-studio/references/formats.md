Read this when choosing the deck framework and other outputs (`intake.md` §3) and before building or converting a deck in any format.

# Formats

## Contents

1. Choosing the framework
2. One master per talk
3. reveal.js deck
4. PDF
5. .pptx
6. Google Slides
7. Read-alone version
8. Claude Slides

## 1. Choosing the framework

The framework for each talk is chosen at intake by the rules in `intake.md` §3, or by the speaker when asked. There are two main ones; .pptx, Google Slides and PDF stay available as further outputs, or as the master when a template or the editors require it.

| Framework | Choose it when… | Build with | Derived |
|---|---|---|---|
| **Claude Slides** (the Slides artifact type, where it exists) | the speaker wants to edit in the browser; a design system should be installed; the deck is presented online or from a connected laptop | `slides-artifact.md` (§8) | .pptx and PDF downloads |
| **reveal.js deck** (one HTML file) | presenting offline or from a venue PC; time left in the speaker view; the rehearsal log for coaching; own-poll results inside the deck; interactive elements the speaker clicks; Ignite or PechaKucha auto-advance | `deck-format.md` (§3) | PDF |
| **.pptx** | a client template is required, others edit offline, or the venue machine has only PowerPoint | the pptx skill (§5) | PDF |
| **Google Slides** | colleagues edit together, or the deck is shared in Google | §6 | PDF |
| **Read-alone version** | sent ahead, read alone, printed | §7 | PDF |

**Motion and interactivity** (the talk type's level, or the speaker's answer) work in both main frameworks at every level; `design-craft.md` §11 says what each level adds and how it maps to each:
- **Calm:** fades between slides; points appear as the speaker reaches them, without movement.
- **Visual:** staged arrivals, charts and diagrams that build or grow, count-ups, continuity between related slides.
- **Lively:** visual, plus interactive elements (hotspots, a quiz reveal, a small calculator, a chart toggle, a details layer) and live polls. In Claude Slides nothing on a slide takes a pointer, so these become click steps and self-running embeds (`slides-artifact.md`).

A .pptx or Google Slides master stays close to calm (simple builds), and a read-alone version is always calm, because print shows only end states.

When needs conflict (a client template *and* live polls), say what each choice costs and let the speaker pick: the .pptx keeps the template, and its polls become a show of hands or the vendor's add-in; Claude Slides or the reveal.js deck keeps the polls and takes the template's colours and fonts as a design system (`design-systems.md`).

## 2. One master per talk

Each talk has exactly one editable master, and every other format is derived from it. Edits go into the master and the derivatives are rebuilt; edits made in a derived file are lost at the next rebuild, so tell the speaker which file is the master. In Claude Slides the master is the artifact itself, and people may edit it in the browser, so re-read it before every change (`slides-artifact.md`). The live features differ by framework (`live-features.md`): the reveal.js deck has them all; Claude Slides has a subset; in a .pptx the QR code is an image, PowerPoint's presenter view supplies the timer, and polls become a show-of-hands slide or the vendor's add-in.

## 3. reveal.js deck

- Write `deck/talk.json` and `deck/slides.html` from the brief and the script, exactly as `deck-format.md` specifies, then build: `python3 scripts/build_deck.py deck/`.
- `deck/index.html` is generated and self-contained. Never edit it by hand.
- Check it (`checks.md`), and derive the PDF (§4) as the backup and the file to send.
- To present: open `index.html` in a Chromium-based browser or Firefox, press `F` for fullscreen and `S` for the speaker view (`live-features.md`). It runs offline.
- In claude.ai, also publish `index.html` as an artifact and give the file for download. Keep it under the artifact size limit by compressing large photos before the build.

## 4. PDF

- From the reveal.js deck: `python3 scripts/render.py deck/index.html --out renders/ --pdf deck.pdf`.
- From Claude Slides: its PDF download. Animations and embeds arrive as their end state, as in every print (`design-craft.md` §11).
- Without that script's browser: open the deck with `?print-pdf` added to the address and print to PDF from a Chromium-based browser (margins none, background graphics on).
- The shared PDF has no speaker notes unless the speaker asks.
- Accessibility (P18): the shared file should be a tagged PDF. Whether a browser's print-to-PDF writes tags depends on the browser and version, so when veraPDF is installed, check the file; otherwise say it wasn't checked. For a .pptx master, export from PowerPoint with the option for document-structure tags, never through a "Print to PDF" printer driver. On a Mac, PowerPoint's accessible PDF option uses a Microsoft online service; name that when the deck is confidential.

## 5. .pptx

Hand the build to the pptx skill. Give it:
- `script.md`: headlines in the title placeholders, body, visuals with their alt text, and notes into the **notes pane**;
- the direction's tokens (`deck-format.md`, Direction tokens): colours by role, fonts, the type scale converted to points (px ÷ 2 on the 1920 × 1080 canvas), the 16:9 slide (13.333 × 7.5 in) or 4:3;
- the placement of each archetype (`data-kind`: title, statement, number, chart, diagram, image, split, quote, section, close, poll, exercise, list, table) on the 12 × 6 grid;
- charts as native, editable charts in the chart colours, with a source line;
- the **QR code as an image**, drawn locally with `scripts/qr_svg.py` (or cropped from the rendered QR slide of the reveal.js deck), never with an online QR generator (it can track scans or route the link through a third party);
- motion: simple builds only (appear or fade per spoken point); a .pptx master is planned as calm (§1).

**Archetype to layout.** Without a client template, start from a blank 16:9 presentation, set the direction's fonts and colours in the theme, and use these layouts. The 1920 × 1080 canvas is 13.333 × 7.5 in, so 1 px = 0.5 pt and one grid column is about 1.0 in with 0.25 in gutters inside 0.67 in margins.

| Archetype | Layout | Content and sizes |
|---|---|---|
| title | Title Slide | title 40–54 pt, byline 18–20 pt, logo top-left |
| statement, quote | Title Only (title box enlarged to the middle) | the statement as the title, 36–56 pt; quote attribution 18 pt |
| number | Title Only | the number 96–160 pt in ink, its comparison beside it at 24 pt, the claim below at 32 pt |
| chart, diagram | Title Only | claim title 32–36 pt on top; a native chart (§ below) or a picture of the diagram filling the rest; source line 12–14 pt at the bottom, never under 12 pt, and repeated in the handout |
| image | Blank | photo full-bleed; a text box of 12 words or fewer in the calm corner, ink or white by measured contrast; still put the claim in a title placeholder (it can sit off-slide) so the slide has a title |
| split | Two Content | claim left, evidence right |
| section, close | Section Header | claim 40–54 pt; close adds the ask at 24 pt and the QR image bottom right |
| list | Title and Content | 4 items or fewer, 24–28 pt, no nested bullets |
| table | Title Only, then a native table | header row, figures right-aligned, 18 pt minimum |
| poll, exercise | Title and Content | the question or steps; polls become a show of hands or the vendor's add-in (§1) |

**Every .pptx, template or not:** a unique title per slide in the title placeholder (screen readers and the outline read it first); notes in the notes pane; alt text on every picture and chart; reading order title first; nothing under 18 pt except source lines; charts editable. Strip the notes from a copy that is shared, unless the speaker asks otherwise.

**Client template route:** build on the template's own slide masters and layouts, map each archetype to the nearest layout, and keep its fonts and colours. Titles go in title placeholders so every slide has a unique title first in reading order. Never edit the speaker's original file: save as a new file.

**Fixed formats:** for Ignite or PechaKucha, set each slide to advance after 15 or 20 seconds.

Then check the result (`checks.md` §5). If the pptx skill isn't available, deliver Claude Slides (whose .pptx download may do) or the reveal.js deck plus PDF, and say that a built .pptx needs the pptx skill (`environments.md`). If the pptx skill is there but the libraries it builds with (pptxgenjs, python-pptx) are missing, installing one is a download: ask first, naming the package and its source. On a no, deliver the reveal.js deck plus PDF and say the .pptx waits for that install; don't hand-write the OOXML.

## 6. Google Slides

- **With the google-workspace skill and a Google Drive connector:** build in Google Slides directly. Writing to the speaker's Drive is a consent stop, also in a draft-first run.
- **Otherwise:** build the .pptx (§5) and tell the speaker: Drive › New › File upload, then right-click the file › Open with › Google Slides.
- Use fonts that Google Slides offers (Google Fonts), or imported text falls back to another face. Native PowerPoint charts may arrive as pictures; if they have to stay editable, keep the data in a Google Sheet and link the chart.
- Speaker notes go into Google Slides' speaker notes.

## 7. Read-alone version

A deck that is presented and a deck that is read are different artefacts (P12); never build one "slideument" for both. Offer a read-alone version when the deck will be sent ahead, emailed after the talk, or averages over about 50 body words per slide.

- **Page-shaped** (investor send deck, board pre-read, leave-behind): a second deck folder, e.g. `deck-read/`, with `"mode": "read"` in its `talk.json`, built with `build_deck.py` and printed with `render.py`. Full-sentence titles that tell the argument when read alone, about 50 words per page, the answer on page 1–2, sources and an appendix; no table of contents in an investor deck.
- **Document-shaped** (handout after a talk or seminar): `handout.html` (`extras.md`).
- Score it with the rubric's Reading dimension instead of Delivery. Reading time is words ÷ 200–250 wpm; flag a sent pitch deck that takes more than about 4 minutes.

## 8. Claude Slides

Claude Slides is the Slides artifact type: a deck on claude.ai that the speaker can open, edit, present and download. It is one of the two main frameworks wherever the Artifact tool lists the type (`environments.md` §3). `slides-artifact.md` says how to build it, install a design system into it, give it motion and embeds, and check it.

- **Strengths:** editing in the browser without Claude; a design system installed as the deck's own styles; motion on arrival, click steps and transitions between slides; small live embeds; .pptx and PDF downloads; speaker notes per slide; 16:9 or 4:3.
- **Limits, said in the framework question:** presenting needs a connection; no time-left clock, per-slide pacing or rehearsal log; nothing on a slide takes a pointer or typing, so interactive elements become click steps and self-running embeds; embeds have no network, so own-poll results stay in the poll's own page; downloads show motion and embeds as their end state.
- **Its notes are readable by anyone with the link.** Keep confidential prompts out of them, or keep the artifact unshared.
- **QR:** an SVG drawn locally with `scripts/qr_svg.py` and placed as an image (`live-features.md` §3).
