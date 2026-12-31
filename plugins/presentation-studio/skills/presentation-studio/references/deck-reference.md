Read this when presenting the reveal.js deck, debugging a build, or reading what a check found. Writing the deck is `deck-format.md`.

# reveal.js deck: keys, scripts and checks

## Keys and URL options in the built deck

| Key / URL | What it does |
|---|---|
| `S` | Speaker view: current and next slide, notes, elapsed time, **time left** (`slot_min − qa_min` minus elapsed), per-slide pacing from `data-timing`, and the slide number. |
| `C` | Check overlay: outlines overflowing, too small and low-contrast text, kickers, stripes and cards, draws the content box (D6, D7), and lists the findings for the slide. |
| `L` | Downloads the rehearsal log: slide-change times since the first slide was shown. |
| `1`–`9` | On a slide with an interactive element: the quiz answer, hotspot *n*, chart view *n*, calculator case *n*. |
| `D` | Opens or closes the details layer. |
| `Backspace` | On a detail slide opened from a hotspot: back to the hotspot (so do →, ←, Page Up, Page Down and Space there). |
| `B` / `.` | Blank screen. |
| `F` | Fullscreen. |
| `?check` | Runs every check on every slide and writes JSON into `<pre id="talk-check-results">` (below). `render.py` reads it. |
| `?print-pdf` | reveal's print layout, one slide per page, every build shown. Used for the PDF. |
| `?still` | The live deck with no motion and every build and interactive step shown on arrival: `render.py` uses it for the PNGs. |

`window.talkReady` turns `true` once the embedded faces have loaded and every slide is fitted; `render.py` waits for it. Under `prefers-reduced-motion` there is no motion at all: no transitions, arrivals, count-ups, continuity or zoom, every slide shown finished at once; builds and interactive steps still step, without animation.

**Rehearsal log** (also kept in localStorage):

```json
{"title": "…", "started": "2027-03-01T09:00:00Z",
 "events": [{"t": 0.0, "id": "s01", "index": 0}, {"t": 41.3, "id": "s02", "index": 1}]}
```

**In-page check results** (`?check`, written by `render.py --check`):

```json
{"canvas": [1920, 1080],
 "slides": [{"id": "s03", "index": 2,
   "overflow": [{"selector": "figure.exhibit > figcaption", "by_px": 38}],
   "small_text": [{"selector": "p.source", "px": 20, "floor_px": 24}],
   "low_contrast": [{"selector": "h2", "ratio": 3.1, "fg": "#7a7a7a", "bg": "#ffffff", "large": true}],
   "missing_alt": 0,
   "notes": ["SVG text not contrast-checked"]}],
 "design": {
   "slides": [{"id": "s03", "index": 2, "kind": "chart", "layout": "chart", "bbox": [120, 97, 1680, 863],
     "height_share": 0.8, "visual_share": 0.75, "max_font_px": 72, "second_font_px": 40,
     "kickers": [], "stripes": [], "cards": 0, "hues": [165], "accents": 1, "big_coloured": [],
     "signature": "chart|h2@1-11,1-1 svg@1-12,2-6", "text_only": false, "list": false,
     "motion": 15, "motion_ms": 1000, "builds": 0, "interactive": 1, "repeating": []}],
   "deck": {"ratios": {"underfilled": 0.08, "text_only": 0.38, "list": 0.13, "variety": 0.92, "median_max_font_px": 144},
     "hues": [165], "glyph_fallback": [{"family": "Besley", "lang": "cs", "missing": "ť"}], "furniture": [],
     "motion": {"level": "lively", "interactive": true, "transition": "fade", "auto_animate": 3},
     "findings": [{"id": "D6", "level": "info", "slide": "s09", "message": "…"}]}}}
```

Per slide: `bbox` is `[x, y, w, h]` of the visible content in canvas px (an SVG counts by what it draws), `height_share` its height ÷ canvas height, `visual_share` the biggest visual's area ÷ the live area, `max_font_px` and `second_font_px` the two largest text sizes, `kickers`, `stripes` and `big_coloured` selectors, `cards` the most boxed text blocks in one group, `hues` the chromatic OKLCH hues, `accents` the coloured elements, `signature` the top-level blocks snapped to the grid. The deck block carries the ratios, the deck's hues, missing glyphs for the talk's language, furniture on screen, and the findings of the in-page detectors (D1, D2, D4–D9, D12, D15, D17, D19; `slide` is `null` for deck findings). A slide without an `id` is named `#n`.

Motion, per slide (measured by playing each slide's arrival once at its level; all 0 or empty on a calm slide except `builds` and `interactive`): `motion` the elements that animate when the slide arrives (count-ups and the emphasis included), `motion_ms` when the arrival settles in ms (the lively emphasis and photo zoom left out; aim ≤ 1000), `builds` the speaker's build steps (interactive steps left out), `interactive` the interactive elements (hotspot figure, quiz, calculator, chart views, details layer: one each), `repeating` any animation that runs more than once, `[{"selector", "period_ms", "iterations"}]` (`iterations` may be `"infinite"`; the engine has none, so an entry comes from brand or slide CSS: a flash risk under 333 ms). Deck `motion`: the talk's `level`, whether it asked for `interactive` elements, the `transition`, and how many slides `auto_animate`.

`check_deck.py --inpage` keeps these rows and findings under the same names in the `design` block of `check.json`: `{"slides": [the static and in-page keys per slide], "deck": {"ratios", "hues", "glyph_fallback", "furniture", "findings": [{"id", "level", "slide", "message", "criterion"}]}}`. A finding the static pass already made for the same detector and slide is listed once.

`low_contrast` skips text inside `<svg>`: it sits on shapes the check can't see. Such a slide gets the note instead; `check_deck.py` checks chart colours statically, and you look at the text in the render.

## Scripts

Python ≥ 3.9 and the standard library only, unless noted (`--pptx` needs python-pptx; rendering needs a Chromium-based browser).

| Command | Does |
|---|---|
| `python3 scripts/build_deck.py deck/` | Builds `deck/index.html` from `talk.json` and `slides.html`: reveal.js, notes, the QR library, `talk.js`, the direction with its embedded faces, the talk's palette, the brand CSS and fonts, and the images as data URIs. `--no-inline-images` keeps `img/` as links. |
| `python3 scripts/build_deck.py --preview placard,counsel,ledger --out preview.html [deck/]` | Two to four directions side by side, each composed by its own archetypes: the talk's own slides when `deck/` is given, otherwise the sample slides. |
| `python3 scripts/render.py deck/index.html --out renders/ [--pdf deck.pdf] [--check check-inpage.json]` | Needs a Chromium-based browser (Chrome, Chromium, Edge, Brave; or `CHROME_PATH`). One PNG per slide with every build and interactive step shown (the finished state), a tagged PDF and the in-page check results. With no browser it exits with code 3 and says so. |
| `python3 scripts/render.py deck/index.html --out renders/ --contact-sheet sheet.png [--cols 4]` | The renders plus one grid of them all, each captioned with its number and id: the view for judging the deck as a whole (`checks.md` §1, step 5). |
| `python3 scripts/render.py deck/index.html --filmstrip film.png [--film-at 150,450,900] [--film-slides s03,s05]` | The motion made visible: for each slide (or the ones named) a row of frames at those ms after it arrives from the slide before, then a row per build step (up to three). Every animation is paused and set to the same moment, so the frames are exact. Look at it at visual and lively: what moves, in what order, and that each slide has settled by the last frame. |
| `python3 scripts/build_deck.py deck/ --handout handout.html` | Gives the handout (a copy of `assets/handout/handout.html`) the deck's look: writes the direction's tokens, the talk's palette (always the light one: it is printed), the brand's tokens and the embedded faces between its `deck:start` and `deck:end` marks, and sets its `lang` and title. Run it again after changing `talk.json` or the brand. |
| `python3 scripts/render.py handout.html --pdf handout.pdf` | Prints the handout as a tagged PDF. Check PDFs with veraPDF when it's installed; otherwise say the tagging wasn't verified. |
| `python3 scripts/render.py preview.html --out renders/` | A full-page PNG of any other HTML page (style preview, handout). |
| `python3 scripts/check_deck.py deck/ [--inpage check-inpage.json] [--json check.json] [--md check.md]` | The static checks (below), with the in-page results merged when given. It reads the direction, palette and brand tokens the way the build does. |
| `python3 scripts/check_deck.py --pptx deck.pptx` | Checks a .pptx: titles, alt text, notes, words per slide, explicit font sizes and colours. Needs `python-pptx`; without it, says so and skips. |
| `python3 scripts/typeset.py deck/slides.html --lang cs [--write]` | The language's typography in the slide text (`languages.md` §2): non-breaking spaces (cs, sk, pl, fr), quotes (cs, sk, en). Shows a diff; `--write` applies it. Leaves tags, attributes, `<code>`, `<pre>`, `<svg>`, `<script>` and `<style>` alone. Safe to run again. |
| `python3 scripts/import_design_system.py tokens.json --out deck/brand/brand.css [--theme light] [--field-token NAME]` | A design system's tokens as `brand.css` for this deck: every colour as `--ds-*`, the engine's roles guessed, fonts copied; prints the `talk.json` lines to add. |
| `python3 scripts/qr_svg.py URL [--out qr.svg]` | An inline SVG QR code for Claude Slides and .pptx (node with the bundled library, else the `segno` package; exit 3 means neither, so ask the speaker for a QR image). |
| `python3 scripts/check_deck.py <slides-project-folder> --talk talk.json` | The same static checks on a Claude Slides deck (`slides-artifact.md`). |
| `python3 scripts/preview_slides.py <slides-project-folder> --out preview/ [--after-click] [--contact-sheet sheet.png] [--filmstrip film.png]` | Renders a Claude Slides deck from its local files: one PNG per slide before any click (or with every click step taken), the contact sheet and the filmstrip, through `render.py`. An approximation of the Slides viewer (`slides-artifact.md` §10). |
| `python3 scripts/pace.py transcript.(txt\|vtt\|srt\|json) [--log rehearsal-log.json] [--deck deck/] [--lang cs] [--json pace.json] [--md pace.md]` | Coaching numbers: pace, fillers, pauses, and time per slide against the plan. |

**Static checks in `check_deck.py`:**
- words per slide against the band for the talk type and mode
- headline under 4 words, or with no verb (English only; other languages get a reminder to confirm each headline states a claim)
- notes repeating 8+ consecutive words from the slide; missing notes; timing total against `slot_min − qa_min` (always reported; a warning above 90%, gate G6 above 100%)
- last slide being "Questions?" or "Thank you"; "about me" in slides 1–2; an agenda in a short persuasive talk
- the folklore blocklist; percentages about memory or attention without a source
- placeholders left, and placeholders that don't say what's needed
- missing alt text; generated images without a label; stock images without a credit
- chart rules from `data-chart`; colour-blind simulation of chart colours
- contrast of `--ink` and `--ink-2` on `--ground` and `--ground-2`, and of `--field-ink` on `--field`; the type-scale tokens against the size floors
- the design detectors D1–D4, D10–D14, D16–D18 and D20–D24 (`design-craft.md` §10): warnings and info only, listed under "Design" in `check.md`
- `lang` set; flashing or decorative transitions; endless loops beside text (`endless-loop`)
- for Claude Slides decks: missing or misnamed slide files, notes over 4,000 characters, more than 200 elements, embed and SVG sizes, image sources, scripts outside embeds, and arrival motion against the level (`motion-level`)
