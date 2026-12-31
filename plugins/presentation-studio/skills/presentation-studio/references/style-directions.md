Read this at step 3 of new-talk mode (style), and whenever a brand kit, template or design system has to become a deck direction. Read `design-systems.md` first when the speaker chose a design system, and `design-craft.md` for why the directions look the way they do.

# Style directions

## Contents

1. A design system comes first
2. Four directions
3. Choosing
4. Palette
5. For Claude Slides, .pptx and Google Slides
6. Non-negotiables

## 1. A design system comes first

The design-system question is asked when a system was found (`intake.md` §3); finding, listing, importing and installing are in `design-systems.md`. What the answer means here:

- **A design system was chosen** (a Design System artifact, `DESIGN.md` or tokens, a client template, brand guidelines): its rules win over a direction and over the craft defaults of `design-craft.md`, for fonts, colours, components, layout and motion alike. A direction and the craft rules fill only what the system leaves open: often the archetype placements, the rhythm of loud and quiet slides, and the copy rules. The non-negotiables in §6 hold whatever the system says.
- **A brand kit only** (colours, fonts, logo): it replaces a direction's fonts and colours in the same roles (§4); the direction's composition, signature move and bans stay.
- **None:** preview two or three directions (§3) and let the speaker pick.
- **Whose brand:** a consultancy's own design system is not its client's. Use the system of the organisation the talk speaks for.
- If the source isn't yet a brand kit, offer to save it as one (a consent stop, `profiles.md`).

## 2. Four directions

A direction is a complete art direction: a type voice, a palette logic, composition rules, one signature move and a list of things it never does. Each is a CSS file with embedded fonts, and it lays out the archetypes (`slide-script.md` §3) in its own way.

**Placard: the type is the picture.** A street poster read from across a square.
- Use for keynotes, lightning talks, story-led conference talks, and the opening and closing of any talk; large bright rooms.
- Motion: a statement lands as one block and settles fast; seams cut to the field colour.
- Face: Archivo, one variable family whose width axis lets long Czech or German words narrow before they shrink.
- Palette: white ground and one saturated field colour from the subject, owning title, seams, peak statements and close.
- Signature: statements fitted to the measure (`data-fit`), 144–288 px, with field slides at every seam to give the deck its beat.
- Never: coloured last words, staccato triads, all caps, outlined or shadowed type, black boxes and hard offset shadows, two statements on a slide, kickers, emoji.

**Figure: the diagram is the slide.** A textbook figure plate, built while it is explained.
- Use for lectures, training, technical and research talks, workshops and teaching webinars; mixed sightlines, note-takers, a PDF reread later.
- Motion: the growing figure animates in place; each new part draws in as it is explained.
- Faces: Atkinson Hyperlegible Next, drawn for low-vision readers (I, l and 1 never collide), with its Mono for code, formulas and timers.
- Palette: one subject hue in three steps (dark for text and highlighted parts, mid for marks, light for areas under labels) plus grey; the faculty's or brand's colour becomes that hue.
- Signature: the growing figure. One diagram builds across 2–5 slides in the same place (`data-series`), each headline saying what the new part does, the parts still to come drawn as grey ghosts so the whole shape shows from the first step. It replaces the numbered list of steps.
- Never: icon grids, pill nodes with chevrons as the default flowchart, legend boxes, numbered coloured circles, mono for prose, grid-paper backgrounds, pale cards, top bands.

**Counsel: one sturdy serif argues.** An advocate's written opinion, bound with coloured divider sheets.
- Use for client pitches, client seminars and webinars, and professional-services board talks: talks where the speaker's judgement is on sale; tired projectors and compressed webinar video.
- Motion: quiet; on an exhibit, the operative words take their weight one by one as the speaker reads them.
- Face: Besley, a Clarendon whose heavy serifs survive washed-out projectors, one family for everything.
- Palette: the brand primary as the field on title, seams and the ask, edge to edge; without a brand, a deep low-chroma colour from the subject, never navy.
- Signature: divider sheets and exhibits. Field slides carry each section's claim; exhibit slides show the operative words of a statute, contract or email large, the words that matter in weight 800, marked "exact wording".
- Never: navy with gold, a sans body under the serif by default, side rules on quotes, pale cards or rounded boxes, crests, columns, gavels, scales or handshakes, "Part 1 · Name" kickers, zebra tables, italic for emphasis, an 18 px grey disclaimer (it is spoken and goes in the handout).

**Ledger: the annotated chart is the slide.** A reported news graphic, annotated by someone who has read the data.
- Use for investor pitches, board and internal updates, research results, data-led conference talks and read-alone decks.
- Motion: context draws first, then the named series grows or draws in the highlight, and the annotated number counts up to its value.
- Face: Schibsted Grotesk, a news publisher's grotesk with firm tabular figures and a compact width that keeps finding headlines on two lines.
- Palette: white, ink and context greys; one highlight hue for the series the headline names, a second only for the one comparison it names; no red/green good/bad coding.
- Signature: the annotated chart. The finding is written at the data point, the named series in the highlight, the rest grey; the build shows context first, then the highlight as the speaker names it.
- Never: KPI tiles or card rows, a big number alone, legends where direct labels fit, dual axes, gridline cages, donuts with a number in the hole, gradients or 3D, coloured chart titles.

## 3. Choosing

| Talk type | Default | Alternative |
|---|---|---|
| keynote | Placard | Counsel |
| lightning (Ignite, PechaKucha) | Placard | Figure |
| conference talk | Placard if story-led, Ledger if data-led (both: Placard) | Figure |
| lecture | Figure | Placard |
| technical or research talk | Figure | Ledger |
| workshop | Figure | Placard |
| teaching webinar | Figure | Counsel |
| client webinar, client seminar | Counsel | Figure |
| client pitch | Counsel | Ledger |
| investor pitch | Ledger | Placard |
| internal or board update | Ledger | Counsel |

Every direction works at every motion level (`design-craft.md` §11); each has its own way of moving, named above. A deck may borrow another direction's archetype (a Counsel deck with a Ledger chart) but keeps its own type and palette. Old theme names in `talk.json` still build and map to the nearest direction (`deck-format.md`).

**Preview** two or three directions on one page, each composed by its own archetypes with the derived palette and the embedded faces:

```
python3 scripts/build_deck.py --preview placard,counsel,ledger --out preview.html deck/
```

With `deck/` it shows the talk's own title, its strongest statement or number and its key chart or diagram (at step 3, write just those slides into `deck/slides.html` first); without it, the sample slides. Open it in a browser, or publish it as an artifact in claude.ai; without either, describe each direction in two lines and give the file. Ask the speaker to pick, recommendation first. The preview serves both frameworks: for Claude Slides, the chosen direction's tokens become the deck's shared styles (`slides-artifact.md`).

## 4. Palette

1. **Brand kit first.** Brand primary → `field`; the brand's darkest usable colour → `ink`; its light neutral or white → the ground. Text on the field takes white or ink, whichever passes, aiming for 7:1.
2. **No brand: derive from the subject.** Write one sentence of the subject's physical scene and take `field` from one real object in it (a rain-jacket yellow, a court-registry green). Set it in `talk.json` (`"field": "#f7d22a"`); `build_deck.py` derives ink, greys, highlight and tints in OKLCH.
3. **Banned without a brand reason** *(after Impeccable)*: cream, ivory or parchment ground; signal red or terracotta as the default accent; navy with gold; near-black with one neon accent; purple-to-blue gradients. `check_deck.py` flags the first two (D20).
4. **Colour commits to regions:** the field owns whole slides; on white slides it appears only as the one highlight in a chart or diagram, never as coloured words.
5. **Lit rooms (P17):** the ground stays light; field slides are punctuation, at most a quarter of the deck, large type only.
6. **Dark rooms** (`"room": "dark"`): ground = ink, type lighter and slightly looser, field unchanged. Designed per direction; an inverted light deck looks wrong.

**From a design system's tokens.** For the reveal.js deck, `python3 scripts/import_design_system.py tokens.json --out deck/brand/brand.css` writes the system's colours as `--ds-*`, guesses the roles (`--ground`, `--ink`, `--field` …) and its fonts, and prints the `talk.json` lines to add; then apply the README's rules by judgment (`design-systems.md`).

**Brand CSS.** For what the fields can't say (a second brand colour, the brand's fonts), write `brand.css` with role tokens, keep it with the brand kit, and point `talk.json` at it:

```css
/* Example & Co. (fictional) · source: brand manual v3 */
:root { --field: #1F5FA8; --ink: #14213D; --ground: #FFFFFF;
        --font-head: "Brand Serif", Georgia, serif; --font-body: "Brand Serif", Georgia, serif; }
```

```json
"direction": "counsel", "brand_css": "brand/brand.css",
"fonts": [{"family": "Brand Serif", "path": "brand/fonts/BrandSerif.woff2", "weight": "400 700"}]
```

- **Chart colours:** the brand's chart palette if it has one, otherwise the highlight plus greys. Every series needs 3:1 against the ground (or a border or value labels) and must stay distinct under colour-blind simulation; `check_deck.py` tests both.
- **Fonts:** embed brand fonts only if their licence allows web embedding; a desktop licence usually doesn't. Otherwise keep the direction's face, never a copy of the brand face. Check glyph coverage for the language (`languages.md`).
- **Logo:** on the title and close as an `<img class="logo">` whose alt text is the organisation's name. Every slide only if the brand kit records that rule.
- **Brand rules** (a disclaimer line, "no stock photos of people") go into the script, not the CSS.

## 5. For Claude Slides, .pptx and Google Slides

In Claude Slides, a design system is installed into the deck and a direction's roles become its shared styles (`slides-artifact.md`). The same roles drive the pptx skill (`formats.md` §5): colours by role, fonts, sizes in points (px ÷ 2). With a client template, the template wins on everything except §6. PowerPoint needs the faces as TTF files; Google Slides offers all four directions' faces through Google Fonts.

## 6. Non-negotiables

These hold in every direction, brand and format, because each protects someone in the room:
- **Contrast:** text at least 4.5:1 (3:1 for large text), chart marks at least 3:1 or labelled; aim for 7:1 for projected body text (P17, gate G3).
- **Size floors** on the 1920 × 1080 canvas: nothing the room must read below 36 px, body at least 48 px, titles at least 64 px, sources at least 24 px and repeated in the handout (P16; below 36 px fails gate G4). The floors are minimums; the archetypes set the real sizes.
- **Colour-blind-safe charts,** and colour is never the only cue.
- **Licensed fonts only,** with the licence recorded in the brand kit. The bundled faces are OFL (`assets/deck/vendor/NOTICE.md`).
- **Glyph coverage** for the talk's language, including its quotation marks and non-breaking spaces; a fallback font switching mid-word looks broken.
- **Never imitate another company's recognisable look** (its trade dress, signature colour-and-type pairing or layouts). Asked to "make it look like X", take the qualities (minimal, bold, editorial) and build them in this talk's own brand or a direction.
- **No flashing, and an end state without motion:** nothing flashes more than 3 times a second (gate G5); under reduced motion and in print every slide shows its finished state (`design-craft.md` §11).
- **A brand or design system never overrides an accessibility gate.** If its colours, sizes or motion fail, say which and propose the nearest passing value; the brand owner decides about lasting changes.
- **Anti-slop checklist:** run the checklist in `design-craft.md` before showing the preview and again on the renders.
