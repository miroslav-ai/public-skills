Read this at step 3 (style), while writing headlines and notes at step 4, and on the renders at step 5. It is the craft layer on top of the principles: P1–P25 decide what a slide must do; this file decides how it should look and read so the deck doesn't look generated.

# Design craft

**A chosen design system wins** over this file's defaults (type, colour, composition, motion) wherever it has a rule; these rules fill what it leaves open. It never wins over the accessibility gates (`style-directions.md` §6). See `design-systems.md`.

Several rules here are adapted, in our own words, from Impeccable by Paul Bakaus (github.com/pbakaus/impeccable, Apache License 2.0). They are marked *(Impeccable)*. Thresholds marked Derived are our own and give warnings, never failures.

A deck looks generated when every choice is the first one a model reaches for: the same label above the headline, the same cream or navy, the same three boxes, the same 48 px text in the top-left corner. Each rule below names one of those reflexes and what to do instead.

## Contents

1. Start from the room and the subject
2. One dominant element, and make it big
3. No furniture
4. Type
5. Colour
6. Composition and rhythm
7. Visuals earn their place
8. Copy
9. Review the renders
10. The detectors
11. Motion and interactivity
- Checklist

## 1. Start from the room and the subject

- Write one sentence about the room before choosing anything: who sits where, how far the back row is, what the light is like. Let it decide light or dark ground and how big things must be. A category ("law firm", "tech talk") never decides. *(Impeccable)*
- Write one sentence about the subject's physical world ("a night crew in hi-vis jackets kneeling over an open valve cover"). Take the field colour from a real object in it (`style-directions.md` §4). A brand kit replaces this step.
- Test the result: if someone could guess the look from the talk type alone, rework it. *(Impeccable)*

## 2. One dominant element, and make it big

- Give every slide one element that wins: a statement at 128 px or more, or a photo, chart, diagram or number covering at least 40% of the live area (Derived). From the back row the audience sees the biggest thing and little else.
- Treat the size floors as minimums. Body at 48 px is the smallest allowed; a slide where everything sits at the floor has no hierarchy.
- Fill the canvas. Content shorter than 55% of the canvas height, stuck in the top-left, reads as an unfinished template (Derived). The archetype (`slide-script.md` §3) decides the placement; the direction lays it out.
- Make adjacent levels clearly different: at least 1.33× in size or 200 in weight, so the order of reading survives a washed-out projector. *(Impeccable: obvious steps)*
- Squint test: blur the render. You should still see what leads and what supports. *(Impeccable)*

## 3. No furniture

Everything that repeats on every slide costs margin and attention, and the room can't read it anyway.

- No kicker or eyebrow label above the headline ("1 · WHAT WE FOUND", "PART 2 · NAME", "BACKUP"). The headline carries its own weight; a label above it is the commonest generated tell. *(Impeccable)*
- No footer, slide number, progress bar or autoslide ring in present mode. Numbers live in the speaker view. Lectures and workshops, where people refer to slides, may set `slide_numbers: true`.
- No coloured band on an edge, short rule under the title, rule under every headline, or bar down one side of a quote or box. *(Impeccable: side stripes)*
- Logo on the title and the close. On every slide only when the brand kit records that rule.
- Allowed: a source line under sourced data or a quotation (24–28 px, repeated in the handout); a QR where people need it; a "2 / 4" marker on seams in lectures and workshops.

## 4. Type

- Use the direction's embedded face. A system font as the deck's voice changes on the venue's PC, and the platform sans is the most generic voice there is. *(Impeccable)*
- Choose faces like objects from the subject's world, and skip the ones every generated page uses (Inter, Space Grotesk, Playfair, Montserrat, Poppins, Fraunces, DM Sans, Instrument Serif, IBM Plex). A subject association is no reason to use one. *(Impeccable)*
- One family per deck is usually enough. A serif headline over a sans body is the template pairing; add a second family only for a job the first can't do, such as code or figures.
- Sentence case. Capitals only for acronyms; no tracked capitals.
- Emphasis by weight. Colour and italics read as decoration from the back, and coloured last words are a template habit.
- Fit statements to the measure (`data-fit`) instead of picking a size and hoping. Check long Czech and German words at the largest size.
- Numbers that are compared use tabular lining figures and the language's format (`3 000` and `61,3 %` in Czech).

## 5. Colour

- Commit colour to regions: the field colour owns whole slides (title, section seams, peak statements, close) and appears on white slides only as the one highlight in a chart or diagram. Scattered accents are decoration. *(Impeccable)*
- Set numbers in ink. The highlight belongs on the comparison that gives the number its meaning.
- At most two chromatic hues in the deck besides chart categories, and one or two accents per slide (P14).
- Without a brand reason, avoid the looks models default to: cream ground with serif and signal red; navy with gold; near-black with one neon accent; purple-blue gradients. *(Impeccable)*
- Keep the ground light in lit rooms (P17). Field slides are punctuation: large type only, at most a quarter of the deck, counting title, seams, close and field statements (Derived). This cap wins over the seam rule in §6.
- Design the dark-room variant on its own: type one weight lighter and a little more leading on a dark ground, because light type on dark looks heavier. An inverted light deck looks wrong. *(Impeccable)*

## 6. Composition and rhythm

- Place everything on the 12 × 6 grid (144 px module, 120 px margins). Prefer asymmetry: 5/7 splits, blocks anchored bottom-left. Use 50/50 only for two equal things on one scale.
- Give every slide an archetype in `script.md`. The archetype decides placement, so the deck keeps one system instead of a new layout per slide.
- No more than three slides in a row with the same archetype, and a loud slide (statement, number, photo, seam) at least every five (Derived). Sameness is what makes a deck look like a template.
- In a talk with a slot over 15 minutes, open every section with a seam on the field colour, so the change shows from the back. When that would put more than a quarter of the deck on the field (§5), signpost the shorter sections with a spoken transition and no seam slide; a seam slide that is there always takes the field (D14).
- No cards. Group by space and alignment. Three equal boxes with a heading each are the laziest layout there is, and nested boxes are always wrong. *(Impeccable)*
- No rows of big numbers with small labels. A number needs its comparison: the denominator, a before and after, or a reference value. *(Impeccable: hero-metric template)*
- Make title and close a pair: same ground, same anchoring.

## 7. Visuals earn their place

- Keep a visual only if it is the thing itself, the data, the mechanism or the scale. Delete test: remove it; if the headline loses nothing, leave it out (P13). *(Impeccable: distill)*
- A real subject gets a photograph. A drawn dog, timer or building standing in for the real one is clip art. Ask the speaker for photos, screenshots and documents in the intake round, by slide.
- Diagrams: drawn at canvas scale across the whole area (a 1680 × 696 viewBox on a diagram slide; a timeline spans its full width), 6 px primary strokes, open arrowheads, labels on the parts at 40 px or more, one highlight on what the headline names. Boxes only when the box means a container. No shadows, gradients, 3D or icon-in-circle grids.
- Avoid the stock diagram shapes unless the content has that structure: three-circle Venn, buzzword pyramid, cycle of arrows, data-free 2 × 2, a row of pill nodes with chevrons.
- Charts: the chart fills its area; the named series in the highlight, the rest grey; direct labels; the finding written at the data point; the source underneath.
- Placeholders take the final slot at the final size and say what is needed, from whom, by when (`data-need`, `data-from`, `data-by`). A dashed red box makes the whole draft look broken; a calm hatched frame makes it look planned.

## 8. Copy

The words are designed too. These patterns mark text as generated in any language:

- **Contrast frames:** "X, not Y", "not X but Y", "it isn't X, it's Y". State the claim directly; if the misconception matters, show it once as evidence.
  - "Leaks are found by listening, not by waiting for a flooded street" → "Night listening found 140 leaks before any of them reached the surface".
  - "Cyklostezka je investice, ne náklad" → "Cyklostezka podél řeky ubrala z mostu 900 aut denně".
- **Staccato fragments:** "Get up. Get out. Get done." reads as a slogan. Write one sentence with a verb.
- **Reflex threes:** three only when there are exactly three real items, plus the one three-claim summary P6 supports (mark it `data-summary`). Two or four items are fine.
- **Colon formulas:** "Duty 1: a channel that works" on every slide. Use a colon when the label is real navigation, and rarely.
- **Dash tails:** no em dash in English headlines. In Czech, Slovak or Polish the spaced dash is correct punctuation; still avoid a dramatic tail clause after it in a headline.
- **Question and instant answer:** "Back inside? No." Ask the room a real question on a poll slide instead.
- **Aphorism closers:** "A leak you can't hear is a leak you pay for." End on the big idea and the ask, stated plainly (P8).
- **Agenda lines:** "We'll cover three things." Promise what the audience will be able to do, or drop it (P7).
- **Said three times:** a headline, a big number and a caption that repeat each other. Say it once on screen; the speaker says it again. *(Impeccable)*
- **Stock phrases** in notes: "here's the thing", "let's dive in", "it's worth noting", "in today's world", "game-changer", "unlock", "leverage", "delve", "seamless", "journey", "landscape", "let that sink in".
- Never copy a pattern from an example into a deck, even from this skill's own files.

## 9. Review the renders

Run these on every rendered slide at step 5, then read the Design section of `check.md`:

1. **Back row:** shrink the render to 25%. Can you still read the claim and see the evidence?
2. **Squint:** blur it. One element leads.
3. **Skeleton:** imagine the words removed. Does the structure still say what kind of slide this is and what matters? *(Impeccable)*
4. **Category guess:** would someone guess this look from the talk type alone? Then rework.
5. **Delete:** remove each element in turn. If nothing is lost, it goes.
6. **Contact sheet:** look at all slides at once. You should see the rhythm: loud, medium and quiet slides, seams in the field colour, no long run of one layout.
7. **Play it:** at visual and lively, watch every slide arrive and step through it with the arrow key (`checks.md` §7). Renders show only the end state.

## 10. The detectors

`check_deck.py` and the in-page check report these as D1–D24, each with the section above that explains the fix. All are Derived warnings or info; they score under L5 and L6 (and L3 for visuals, A6 for glyphs) and never fail a gate.

- **Furniture (§3, §6):** D1 kicker, D2 footer, number or progress bar, D3 logo on many slides, D4 stripes and rules, D5 cards.
- **Scale (§2):** D6 no dominant element (short content, or a visual drawn small), D7 top-left cluster, D8 timid type, D9 flat hierarchy.
- **Rhythm (§6, §7):** D10 text-only share over 40%, D11 list share over 25% or a list over 4 items, D12 a run of more than 3 same layouts, D13 five slides without a loud one, D14 seams without the field colour.
- **Colour and type (§4, §5):** D15 more than 2 hues, D16 coloured last words, D17 a number without context, D18 a system or overused face, D19 missing glyphs, D20 cream, signal red or a dark ground without a reason, D21 no photo or screenshot in 12+ slides.
- **Copy (§8):** D22 contrast frames, D23 dash tails, D24 staccato, triads, colon formulas, instant answers, agenda lines, stock phrases.

## 11. Motion and interactivity

The level is calm, visual or lively: the talk type's level in a draft, the speaker's answer when asked (`intake.md` §3–4). Motion earns its place the way a visual does, by doing a job a still slide can't. Rules marked *Convention* are common motion-design practice with no slide study behind the number: warnings, never failures. The evidence is in `research.md` (rows V5, V6, V8, V20, V21, C22) and P14.

### 11.1 What motion is for

Four jobs, and nothing else:
- **Sequence:** the parts appear in the order the speaker says them, so the room looks where the speaker is. Builds tied to speech helped learning (V20, B); saying it while showing it is among the strongest slide findings (V8, A).
- **Emphasis:** the one element the headline names moves or brightens, once, after the slide has settled. Signalling helps when it is sparing (V6, A; P14).
- **Continuity:** the next slide is visibly the same thing, changed: a figure growing in place, a shape moving to its new position, a zoom into the detail under discussion.
- **Revealing data:** change in the data appears as change on screen: bars grow from the zero baseline, a line draws in time order, a number counts up to its sourced value. Animation beats a still picture modestly when the content itself moves or changes (V21, A).

Name the job before adding any movement. If there is none, leave it out: the delete test of §7, applied to motion. Decorative extras cost a little learning (V5, A), and heavy animation hurt in a recorded lecture (V20, B−).

### 11.2 How it moves

- **Duration:** 200–600 ms for one movement; small things faster, large or high-contrast things slower. *Convention*
- **Easing:** ease-out for arrivals (a quick start, a soft landing), ease-in-out for things that travel between two places, linear only for time itself (a timer). *Convention*
- **Staging:** elements arrive in reading order, about 80–150 ms apart, and the whole slide settles within about 1 s, so the speaker never waits for the slide. *Convention*
- **What moves:** opacity and position or scale offsets. Never animate type size or box size: text reflows mid-movement, and a venue laptop stutters. *Convention*
- **Click steps** are the speaker's pace: one per spoken point, and what was revealed stays visible (V20; P14). Arrival motion runs on its own and never hides content the speaker needs behind it.
- **One emphasis per slide,** and at most one or two non-essential builds (Derived; `research.md`, script-checkable thresholds).
- **Honest data motion:** bars grow from zero, never from an axis minimum; a count-up runs from zero to exactly the sourced number shown still in no more than about 1 s (its passing values are motion, not figures; don't count up a number whose point is a comparison, such as a share against a baseline); nothing else passes through or stops at a value the data doesn't contain.
- **Online:** screen sharing drops frames. Prefer fades and click steps to long movement in webinars. *Convention*

### 11.3 Never

- Decorative motion: spin, bounce, elastic overshoot, fly-in from an edge, zoom-through, flipping cubes, typewriter or letter-by-letter headlines, confetti, parallax, a drifting background (P14; no support in `research.md`).
- Anything flashing more than 3 times a second (gate G5; WCAG 2.3.1, C).
- An endless loop beside text. Loop only a mechanism that really cycles, and give anything that moves on its own for more than 5 s a way to pause it (C22).
- Motion in place of a claim: the headline states it; motion only shows it.

### 11.4 End states

- Write the finished slide as the base style and animate from a start state. Every still then shows the finished slide: renders, thumbnails, the PDF, the .pptx download.
- Under reduced motion (`prefers-reduced-motion`, or Reduce Motion on the device) every slide shows its end state at once; click steps still step, without movement (P18; C22). The reveal.js deck does this through `talk.js` (`deck-format.md`); Claude Slides drops motion for such viewers by itself (`slides-artifact.md`).
- Print and PDF show every build and every animation's end state.

### 11.5 Interactive elements (lively)

- Use one only when it serves the talk's goal: a prediction before a reveal makes people commit to an answer (P22; the predict-then-reveal loop of a landmark data talk, `research.md` §6); a calculator when each listener's own number matters; hotspots or a details layer when the room needs one part at a time; a chart toggle when the comparison is the point.
- Each works from a clicker: "next" advances its step, and nothing needs the mouse at the lectern. It works from the keyboard, and on-screen controls are at least 24 × 24 CSS px (WCAG 2.5.8, C).
- Each has a still version for print and PDF: the revealed answer, the calculator's worked example, the chart's main view.
- It counts as a change of state (P22, rubric D4): one every 5–15 minutes is plenty, and never more than one per slide (Derived).
- At client seminars it collects nothing typed and no names (`live-features.md` §4.3).
- In the reveal.js deck: hotspots, quiz reveal, mini calculator, interactive chart toggle and details layer (`deck-format.md`). In Claude Slides nothing on a slide takes a pointer or typing, so the same moments become click steps and self-running embeds (`slides-artifact.md`).

### 11.6 The levels in each framework

| Level | What it adds | reveal.js deck (`deck-format.md`) | Claude Slides (`slides-artifact.md`) |
|---|---|---|---|
| **Calm** | fades between slides; builds that appear without movement where the speaker paces a list or a figure | `"motion": "calm"` in `talk.json` | fade transitions; click steps that appear |
| **Visual** | calm, plus staged arrivals, charts and diagrams that grow or build in place, count-ups, continuity between related slides, one emphasis per slide | `"motion": "visual"`; `data-motion` per slide; builds; the growing figure animated in place | CSS animation on arrival, staged with delays; click steps; a matching-element move between slides; a count-up |
| **Lively** | visual, plus interactive elements and live polls | `"motion": "lively"` and the interactive elements | click-step versions of the interactive elements and self-running embeds; polls through a join slide and QR |

A .pptx or Google Slides master stays close to calm: builds that appear or fade (`formats.md` §5). A read-alone version is always calm.

## Checklist

Motion (§11):
- [ ] The level matches the brief; every movement does one of the four jobs
- [ ] Each slide settles within about 1 s; one emphasis at most; builds follow the speech
- [ ] No decorative motion, no flashing, no endless loop beside text
- [ ] The end state is the finished slide: in print, in downloads and under reduced motion
- [ ] Interactive elements (lively) serve the goal, step with a clicker and have a still version

Design:
- [ ] Room sentence and subject sentence written; ground and field chosen from them or from the brand kit
- [ ] The direction's faces are embedded; no system font as the voice; glyphs checked for the talk's language
- [ ] Every slide has one dominant element; nothing sits at the floor size by default
- [ ] Every content slide leads with type at 128 px or more, or with a visual covering 40% of the live area; content uses at least 55% of the canvas height
- [ ] No kickers, footers, slide numbers, progress bar, edge bands, rules or side bars in present mode
- [ ] No cards, no three-equal-box rows, no number-in-a-box rows
- [ ] Numbers in ink with a comparison; no coloured words
- [ ] At most two chromatic hues; one or two accents per slide
- [ ] Every slide names its archetype; no run of more than three; a loud slide at least every five
- [ ] Sections open with a seam in talks with a slot over 15 minutes, within the quarter cap on field slides; title and close match
- [ ] Each visual passes the delete test; real subjects are photographed
- [ ] Diagrams and charts follow §7; sources under data
- [ ] Placeholders sit in the final slot with what, from whom, by when
- [ ] Dark-room variant designed, if the room is dark

Copy:
- [ ] No contrast frames in headlines; at most two per 1,000 words of notes
- [ ] No staccato slogans, reflex threes, colon formulas or instant-answer questions
- [ ] No em dash in English headlines; no dash tails in any language
- [ ] No aphorism closer; the close states the big idea and the ask
- [ ] No agenda line; no stock phrases in notes
- [ ] Nothing said twice on the same slide
