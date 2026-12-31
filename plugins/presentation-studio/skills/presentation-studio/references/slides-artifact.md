Read this when Claude Slides was chosen at intake (`intake.md` §3), before writing any deck file for it, and when checking, revising or exporting a Claude Slides deck.

# Claude Slides

Claude Slides is the Slides artifact type: a deck on claude.ai, 16:9 or 4:3, that the speaker can edit in the browser, present, comment on and download as .pptx or PDF. Claude builds it with the Artifact tool. Two sets of instructions meet here:
- **The type's own SKILL.md** governs the file mechanics: the index keys, the publish calls, uploads, installing a design system, revising without losing the speaker's edits. The create result carries it; follow it exactly.
- **This skill** governs what goes on the slides and how they look: claim headlines, archetypes, the craft rules, motion, the checks. Where the type's design hints differ (Inter and Space Grotesk as neutral faces, card rows, a footer band with page numbers, a coloured phrase, eyebrows), `design-craft.md` wins, unless the chosen design system says otherwise (`design-systems.md` §5).

## Contents

1. Availability
2. Order of work
3. From script.md to slide files
4. The slide canvas
5. The look: deck.css
6. Motion, per level
7. Interactive moments (lively)
8. QR codes and polls
9. What Claude Slides can't do that the reveal.js deck can
10. Checking
11. Exports and the day

## 1. Availability

- The artifact tools must be in the session, and their listing of types must show a **Slides** type (a quickstart or guide call for slides, where there is one, also names it). Take the type's id or URL from that listing; don't write it from memory. The tools differ by environment (`environments.md`): the calls below are written in the one-`Artifact`-tool form; where the tools are separate, use the one that does the same job.
- Not there: build the reveal.js deck and say so in one line ("Claude Slides isn't available here, so I built the reveal.js deck"). Intake already said so in the framework question.

## 2. Order of work

1. Intake, storyline and the design-system answer (`intake.md`, `design-systems.md`). The design-system question is answered before the deck exists; the type's own instructions then find it answered and ask nothing more. Pass on the answer: the chosen system, or "none" (then the deck's look is the chosen direction, §5).
2. `script.md` approved at its stop (`slide-script.md`).
3. **Create the deck** from the Slides type, with the talk's title and no files (one-tool form: `Artifact` publish with the Slides `type_url`, a `title` and `auto_open: "after_first_write"`). Read the type's SKILL.md in the result, then its `artifact-type/reference/` files in one read: `fonts.md`, `format.md`, `deck-files.md` and `styles.md` (the count-up recipe, §6). Its `viewer.md` is for claude.ai's sandbox; in Claude Code preview with `preview_slides.py` (§10).
4. **First send:** `project/deck.json` (order, sections, faces, the design-system record when one is installed), `project/deck.css` and the cover slide, in the one call the type's step 4 describes, with the design system's files when there is one.
5. **The other slides,** three per message, in order, as the type says. Images first: upload each file as an asset (§4).
6. Give the link, then check (§10), fix, score (`rubric.md`) and report.

**Files.** The deck's files live under a `<root>` folder the type's instructions place (in Claude Code the scratchpad, or the working directory). The talk's own files stay in `talks/<yyyy-mm-dd>-<slug>/`: brief, storyline, script, `talk.json`, checks, score, extras. Record the deck's link in `brief.md`. The artifact is the master (`formats.md` §2); the speaker may edit it, so before any change read the files back as the type's "Revising" section says. Never publish `talk.json`, the brief or the script into the deck.

**talk.json** for a Claude Slides deck holds what `deck.json` can't: `title`, `lang`, `talk_type`, `mode`, `slot_min`, `qa_min`, `speaker_wpm`, `motion` (calm, visual or lively) and, when one was chosen, `design_system`. `check_deck.py` reads it with `--talk`.

## 3. From script.md to slide files

| script.md | Claude Slides |
|---|---|
| id | the file `project/slides/<id>.html`, the `<section id>` (equal to the file name) and its place in `deck.json` `order`. Keep `s01`, `s02` … stable. |
| Archetype | a class `a-<archetype>` on the `<section>` (`class="a-chart"`), styled in `deck.css`. Slides styles by class and drops attribute selectors; `check_deck.py` reads the class. |
| seconds | `data-timing="45"` on the section. Slides keeps `data-` attributes it doesn't use; after the speaker edits a slide, `check_deck.py` says if one went missing. |
| section | `deck.json` `sections`: `{"b": {"description": "<the section's claim>", "start": "s05"}}`, the first starting at the cover. Don't write `data-section` on slides: Slides reads it as a section start. |
| Headline | `<h2>`; `<h1>` on the title. |
| Claim | `data-claim` on the section. |
| Visual | an `<svg>` drawn in code, an uploaded image, or a placeholder (§4). |
| Alt | `alt` on `<img>`, `aria-label` on `<svg>`. |
| Credit | a `<p class="source">` under a stock photo, and `credits.md`. |
| Notes | one plain-text `<aside>`, the section's last child, at most 4,000 characters. Write `SAY:` before word-for-word lines and `[click]` where the next step comes. |
| Builds | `class="fragment"` (§6). |
| Series | the same `id` on the matching pinned elements of consecutive slides, and `data-transition="magic"` on each slide but the last (§6). |
| Poll | a join slide or a show of hands (§8). |
| Skip | `data-skip="true"` on the section. |

**Notes are public.** Anyone who opens the deck can read them, and decks get shared by link. Keep out of them: client names and case details when the deck may travel, internal prices, the speaker's private reminders, confidential prompts. Put those in `script.md` or the rehearsal plan and say so. If the speaker wants full notes in the deck, keep the artifact unshared (it is private until shared).

**Images.** Only uploaded files (`/_blob/<id>`) or a design system's installed files (`project/ds/<folder>/…`) show; never a URL, a `data:` URI or a local path. Upload each with `Artifact` publish, `url` = the deck, `file_path` = the image, `asset: true`, and use the returned URL as `src`. A design system's logo and graphics are copied in server side instead (`from_url` and `asset_ids`, `design-systems.md` §4), and placed by its README's logo rules. Downloading a stock image is still a consent stop (SKILL.md). Every `<img>` gets `width`, `height` and `object-fit` (photos `cover`, screenshots and diagrams `contain`).

**Placeholders** take the final slot at the final size and say what, from whom, by when:

```html
<div class="placeholder" data-need="PHOTO: a sensor clamped to a street valve" data-from="Ines" data-by="10 March">
<p>PHOTO: a sensor clamped to a street valve · from Ines by 10 March</p></div>
```

## 4. The slide canvas

- 1920 × 1080 (4:3: 1440 × 1080, `"size": "4:3"` in `deck.json`), with `padding: 128px` as the margins: 1664 × 824 inside. Children flow; `position: absolute` pins a child (give pinned text a `width`). Later children paint over earlier ones, so a full-bleed photo comes first.
- **Sizes:** this skill's floors, not the type's 24 px minimum: 36 px for anything the room reads, body 48 px or more, titles 64 px or more, sources 24–28 px (`style-directions.md` §6). Slides' default `<p>` is 32 px, so set `body { font-size }` in `deck.css`. A footer or page number a design system asks for is 24–28 px in a class named `footer` (as `section.footer::after`), which `check_deck.py` reads as furniture, like a source.
- **Tags:** `<h1>`–`<h3>`, `<p>`, `<ul>`/`<ol>` of plain `<li>`, `<b>` for emphasis (weight, never colour), `<div>`, `<img>`, `<table>`, `<svg aria-label>` (52 KB or less, `width`/`height` equal to the `viewBox`), `<x-embed>`. `<blockquote>`, `<figure>`, `<cite>` and `<strong>` become plain boxes and text: write a quote as `<p class="quote">` and `<p class="cite">`.
- **Text in a drawing:** fonts never load inside an `<svg>`, so labels, values and annotations are `<p>`s pinned over it inside a `position: relative` container (at most 24 pinned children per container; split across containers beyond that). Colours inside the `<svg>` are literal hex from the palette.
- **At most 200 elements per slide.** Draw dense figures as one `<svg>`.

## 5. The look: deck.css

`deck.css` carries the deck's tokens under this skill's role names, so the slides read one set of names and `check_deck.py` can check contrast, sizes and faces: `--ground`, `--ground-2`, `--ink`, `--ink-2`, `--grey`, `--field`, `--field-ink`, `--hi`, `--chart-1`…, `--font-head`, `--font-body`, `--t-source`, `--t-label`, `--t-body`, `--t-head`, `--t-state`, `--t-number`, on `:root`.

**With a design system** (`design-systems.md` §7): install it as the type says, declare every system token the slides use in `deck.css`, then point the roles at them (`--ground: var(--surface); --field: var(--brand);`). The system's README rules decide which slides take the field, where the logo goes (its file copied in as `design-systems.md` §4 says, never redrawn) and what imagery is allowed.

**Without one,** express the chosen direction (`style-directions.md` §2):
1. Copy the `:root` block of `assets/deck/themes/<direction>.css` into `deck.css` (colours, faces, type scale, weights), not its `@font-face` rules.
2. With a field colour from the subject, derive the roles the way the reveal.js build does and paste them after the direction's tokens: `python3 -c "import sys, json; sys.path.insert(0, '<skill>/scripts'); import build_deck; print(json.dumps(build_deck.derive_palette('#f7d22a'), indent=1))"`.
3. Faces, one `deck.json` `faces` entry per family. All four directions' faces are on Google Fonts, which Slides serves and the exports carry:

| Direction | `faces` entries (`href` = `https://fonts.googleapis.com/css2?family=…&display=swap`) |
|---|---|
| Placard | `Archivo:wdth,wght@62..125,100..900` |
| Figure | `Atkinson+Hyperlegible+Next:ital,wght@0,200..800;1,200..800` and `Atkinson+Hyperlegible+Mono:wght@200..800` |
| Counsel | `Besley:ital,wght@0,400..900;1,400..900` |
| Ledger | `Schibsted+Grotesk:wght@400..900` |

   Example entry: `"archivo": {"family": "Archivo", "href": "https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=swap"}`. If a link is refused, ask only for the weights the deck uses (`:wght@400;700`). Where Google Fonts aren't wanted, upload the bundled file instead (`assets/deck/fonts/<family>/…-latin-….woff2`, `Artifact` publish with `asset: true`) and give the entry `"src": "/_blob/<id>"`. One entry holds one file, and the bundled files are split into Latin and Latin Extended, so an upload suits English-only decks; a Czech, Slovak or Polish deck takes the Google Fonts link.

A starting `deck.css` (Placard's values; take your direction's):

```css
:root { --ground: #ffffff; --ground-2: #ebeff2; --ink: #111921; --ink-2: #4a545d; --grey: #848a90;
  --field: #f7d22a; --field-ink: #111921; --hi: #9e6c00; --chart-1: var(--hi); --chart-2: var(--grey);
  --font-head: "Archivo", Arial, sans-serif; --font-body: "Archivo", Arial, sans-serif;
  --t-source: 26px; --t-label: 40px; --t-body: 56px; --t-head: 108px; --t-state: 200px; --t-number: 400px; }
body { font-family: var(--font-body); font-size: var(--t-body); line-height: 1.3; color: var(--ink); }
section { padding: 128px; background: var(--ground); display: flex; flex-direction: column; justify-content: flex-end; gap: 48px; }
section.field { background: var(--field); color: var(--field-ink); }
h1, h2 { font-family: var(--font-head); line-height: 1.05; }
h1 { font-size: var(--t-state); font-weight: 800; }
h2 { font-size: var(--t-head); font-weight: 750; }
.source { font-size: var(--t-source); color: var(--ink-2); }
.a-statement { justify-content: center; }
.a-statement h2 { font-size: var(--t-state); }
.a-chart, .a-diagram, .a-table, .a-list { justify-content: flex-start; }
.placeholder { background: repeating-linear-gradient(45deg, var(--ground-2) 0 16px, var(--ground) 16px 32px); }
```

**Archetypes,** each placed as `deck-format.md` places it, translated to the 128 px margins (one column ≈ 139 px; a 5/7 split ≈ 650 / 920 px with a 96 px gap):

| Class | Inside the section | Placement |
|---|---|---|
| `a-title field`, `a-close field` | `<h1>`/`<h2>`, `<p class="byline">`/`<p class="ask">`, the logo, the QR (§8) | title bottom-left; QR pinned bottom right; the pair matches |
| `a-section field` | optional `<p class="marker">2 / 4</p>`, `<h2>` of 10 words or fewer | as the title |
| `a-qa` | `<h2>`: the big idea again (the one headline that may repeat) or a question to the room; optional `<p>`, the QR | as the close, without the field; before the close, no `data-timing` (`storyline.md` §5) |
| `a-statement` | `<h2>` at `--t-state`; `<p class="attribution">` | centred a little above the middle |
| `a-number` | `<h2>`, `<p class="number">`, `<div class="compare">` with `<p class="ref">` and a caption | number left in ink, comparison right, claim below |
| `a-chart`, `a-diagram` | `<h2>`, `<div class="chart">` (or `diagram`) holding the `<svg>` and its pinned `<p class="label">`s, `<p class="source">` | headline on top, drawing across the full 1664 px |
| `a-image` | the `<img>` pinned full-bleed first, then an `<h2>` of 12 words or fewer pinned in the calm corner | text ink or white by contrast on that corner |
| `a-split` | `<h2>` claim, one piece of evidence (`<div class="exhibit">`, image, `<svg>`, `<table>`) | claim 5 columns, evidence 7 |
| `a-quote` | `<p class="quote">“…”</p>`, `<p class="cite">` | 88–144 px, centred a little above the middle |
| `a-list`, `a-table` | `<h2>`, a list of 4 items or fewer, or a `<table>` with a header row and `<p class="source">` | headline on top |
| `a-exercise` | `<h2>`, `<ol>` of steps, the timer embed (§7), `<p class="materials">` | steps left, timer right |
| `a-poll` | see §8 | |

`data-chart` (type, `y_min`, series, colours as the literal hex used, `values_labelled`, and `outlined` for what is drawn hollow, as `deck-format.md` describes) goes on the chart's container, so `check_deck.py` checks the chart rules.

## 6. Motion, per level

Motion is CSS in `deck.css` that plays when a slide arrives. Rules from the type that this skill relies on:
- **The plain rule is the finished slide.** Put the start state in `from` (or `@starting-style`). The editor, stills, the PDF, the .pptx and viewers with Reduce Motion all show the plain rule. Never write rules under `prefers-reduced-motion`: they never run, and the viewer handles reduced motion itself.
- Animate `opacity`, `transform`, colours, `filter`; never size or position. A box plays at most two animations. Nothing reacts to the pointer, so `:hover` does nothing.
- Never more than three flashes a second; no endless loop beside text (`design-craft.md` §11.3).

**Calm.** Fades between slides (`data-transition="fade"` on the slide being left), and click steps that appear without movement:
```css
.fragment { opacity: 0; transition: opacity 0.3s; }
.fragment.visible { opacity: 1; }
```

**Visual.** Calm, plus:
- **Staged arrival,** in reading order, the slide settled within about 1 s:
  ```css
  @keyframes rise { from { opacity: 0; transform: translateY(24px); } }
  .in { animation: rise 0.5s ease-out both; animation-delay: calc(var(--i, 0) * 120ms); }
  ```
  `<p class="in" style="--i:2">`.
- **Bars that grow from zero:** draw columns as painted `<div>`s so their labels are real text.
  ```css
  .bars { display: flex; align-items: flex-end; gap: 48px; height: 640px; }
  .col { flex: 1; display: flex; flex-direction: column; justify-content: flex-end; }
  .bar { background: var(--grey); transform-origin: 50% 100%;
         animation: grow 0.6s cubic-bezier(0.2, 0.7, 0.2, 1) both; animation-delay: calc(200ms + var(--i) * 80ms); }
  .bar.hi { background: var(--hi); }
  @keyframes grow { from { transform: scaleY(0); } }
  .val, .cat { font-size: var(--t-label); text-align: center; }
  ```
  ```html
  <div class="chart bars" data-chart='{"type":"column","y_min":0,"series":["Visits"],"colors":["#9e6c00","#848a90"],"values_labelled":true}'>
    <div class="col" style="--i:0"><p class="val">40</p><div class="bar" style="height:180px"></div><p class="cat">Week 1</p></div>
    <div class="col" style="--i:7"><p class="val">130</p><div class="bar hi" style="height:580px"></div><p class="cat">Week 8</p></div>
  </div>
  ```
  Heights are to scale from zero. Ledger's build (context first, the highlight as the speaker names it) is the highlighted bar as a fragment: `.bar.hi.fragment { background: var(--grey); transition: background-color 0.3s; }` and `.bar.hi.fragment.visible { background: var(--hi); }`.
- **A line that draws in time order:** SMIL inside the `<svg>`, with the finished line in the attributes, and the `<svg>` itself held back until the drawing starts (a SMIL `begin` alone leaves the line showing until then):
  ```html
  <svg class="draw" width="1664" height="600" viewBox="0 0 1664 600" role="img" aria-label="Line chart: …">
    <path d="M0 540 L238 500 L476 430 L714 380" fill="none" stroke="#1f4f8c" stroke-width="6"
          pathLength="100" stroke-dasharray="100" stroke-dashoffset="0">
      <animate attributeName="stroke-dashoffset" from="100" to="0" dur="1s" begin="0.4s"/></path></svg>
  ```
  ```css
  @keyframes appear { from { opacity: 0; } }
  .draw { animation: appear 0.2s both; animation-delay: 0.4s; }
  ```
- **Count-up:** use the type's own recipe exactly (`artifact-type/reference/styles.md`, "A number that counts up"): it ends on the number written in the slide, so the still shows the sourced figure. About 1 s; the comparison arrives after it (`animation-delay`). For a change, start the recipe's animation at the earlier value instead of zero (31 → 12 counts down from 31), so a drop never looks like a rise and passes only through values between the two.
- **Click steps synced to speech:** one fragment per spoken point, marked `[click]` in the notes. A fragment's own rule is its look before the click, `.visible` after, `.current-fragment` while newest, so earlier points can dim: `.step.fragment.visible { opacity: 0.45; }` then `.step.fragment.current-fragment { opacity: 1; }`. Put the fragment on the element that moves, not on its child; a fragment on a `<ul>` reveals the whole list as one step and keeps it a list for screen readers.
- **Continuity between related slides:** `data-transition="magic"` on the slide being left, and the same `id` on the matching pinned element of both slides. Figure's growing figure is a series of slides whose diagram parts keep their ids while new parts arrive.
- **One emphasis per slide,** after it has settled.

**Lively.** Visual, plus the interactive moments of §7 and polls (§8). Keep transitions to fade and magic; `push` only for a real change of place.

## 7. Interactive moments (lively)

In Claude Slides nothing on a slide takes a pointer or typing, and the type's format notes say viewers can't click or type into an `<x-embed>` either; check in the viewer before relying on a click. So interactive moments become **click steps the speaker paces** and **embeds that run on their own**.

An `<x-embed>` is a small sandboxed page: a direct child of the `<section>`, pinned with left, top, width and height inside the margins, 16 KB or less, at most 8 a slide. It has no network and no access to the deck's fonts or styles: use a system font stack and keep its text to numerals and short labels at 24 px or more. The PDF and .pptx flatten it, so its HTML before the script runs should already show the finished state. Embeds may start when the deck loads rather than when their slide appears: start them on visibility, as below, and check in the viewer. One embed per slide, and one moment every 5–15 minutes (`design-craft.md` §11.5).

**Timer** (exercise slides):
```html
<x-embed style="position:absolute; left:1056px; top:256px; width:608px; height:400px">
<style>body{margin:0;height:100vh;display:flex;align-items:center;justify-content:center;
  font:700 280px/1 system-ui,sans-serif;color:#111921;font-variant-numeric:tabular-nums}</style>
<div id="t">8:00</div>
<script>let s=480;const t=document.getElementById('t');
const tick=()=>{t.textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0');if(s===60)t.style.color='#9e6c00';if(s-->0)setTimeout(tick,1000)};
new IntersectionObserver((e,o)=>{if(e[0].isIntersecting){o.disconnect();tick()}}).observe(document.body);</script>
</x-embed>
```
The colour changes once in the last minute; nothing blinks.

**Quiz reveal:** the question as the `<h2>`, the options as an `<ol>` the room votes on by hand, the answer as a fragment the speaker clicks after the vote, then 30–90 seconds of explanation (`live-features.md` §4.3). Add the timer embed set to 0:20 beside the options if the room needs a countdown.
```html
<ol class="options"><li>Under a month</li><li>One to three months</li><li>Longer</li></ol>
<p class="answer fragment">Most took three to five months: the data export took longest</p>
```

**Hotspot diagram:** the diagram as one `<svg>`, each hotspot a pinned ring and its label as one fragment `<div>`, in the order the speaker explains them; `.current-fragment` bright, earlier ones dimmed (§6). This is the click-step version of the reveal.js deck's hotspots, and it is the one to use: the speaker paces it. A self-running tour in an embed suits only a slide shown while people arrive; it runs once and stops on the fully labelled diagram.

**Small calculator:** an embed can't take input, so it becomes a what-if the speaker narrates: the embed steps through the speaker's own scenarios (never invented ones), each result counting up, and stops on the last.
```html
<x-embed style="position:absolute; left:128px; top:420px; width:1664px; height:400px">
<style>body{margin:0;font:600 64px/1.2 system-ui,sans-serif;color:#111921}b{display:block;font-size:160px}</style>
<p id="q">25 staff, 4 hours a week</p><b id="a">5,200 hours a year</b>
<script>const rows=[["10 staff, 2 hours a week",1040],["25 staff, 2 hours a week",2600],["25 staff, 4 hours a week",5200]];
const q=document.getElementById('q'),a=document.getElementById('a');
const show=i=>{q.textContent=rows[i][0];const t0=performance.now();const step=t=>{const k=Math.min(1,(t-t0)/800);
 a.textContent=Math.round(rows[i][1]*k).toLocaleString('en')+' hours a year';
 if(k<1)requestAnimationFrame(step);else if(i<rows.length-1)setTimeout(()=>show(i+1),4000)};requestAnimationFrame(step)};
new IntersectionObserver((e,o)=>{if(e[0].isIntersecting){o.disconnect();show(0)}}).observe(document.body);</script>
</x-embed>
```
The figures above are an example; use the speaker's. A calculator each listener uses with their own number needs the reveal.js deck, or a small separate page shared by QR (publishing and sharing it is a consent stop).

## 8. QR codes and polls

**QR:** draw it locally and paste the `<svg>` into the slide:
```
python3 scripts/qr_svg.py "https://example.org/handout" --px 400 --out qr.svg
```
It uses the bundled QR library through node, or the segno package, never an online generator. It keeps a white quiet zone (so it scans on a field slide), whole-pixel modules, `width`/`height` equal to the `viewBox` and an `aria-label` with the URL, well under 52 KB. Pin it bottom right on the close (`style="position:absolute; right:128px; bottom:128px"`) and print the URL under it as `<p class="source">`. Exit code 3 means no generator here: ask the speaker for a QR image made locally (upload it as an asset), or show the URL as text. The link rules of `live-features.md` §3 apply (the speaker's own link, no shorteners).

**Polls** (`live-features.md` §4):
- **Service poll** (Particify, Slido, Mentimeter): a join slide, class `a-poll`: the question as `<h2>`, the lettered options as an `<ol>`, the join QR from `qr_svg.py`, the code in large type, and the one-line data notice. Results show in the service's own window, not in the deck.
- **Show of hands:** the same slide without QR; the answer or the tally as a fragment.
- **Own poll:** its live results can't show inside a Claude Slides deck, because embeds have no network. Show the results page in another window, or choose the reveal.js deck for this talk.

## 9. What Claude Slides can't do that the reveal.js deck can

Say these plainly when they matter for the talk:
- **Offline.** It is presented from claude.ai and needs a connection. The .pptx and PDF downloads are the offline fallback, with motion and embeds as end states. If the share menu offers a web-page export, check in the viewer whether it runs offline with motion before relying on it.
- **Speaker view and time.** Check in the viewer what Present's speaker view shows (notes, next slide, a clock). Time left against the speaking budget and per-slide pacing from `data-timing` belong to the reveal.js deck.
- **Rehearsal log.** No slide-change log for coaching; `pace.py` still works from a transcript alone, with estimated slide times.
- **Own-poll results** and **clickable interactive elements** (§7, §8).
- **Fixed-rhythm talks** (Ignite, PechaKucha): check in the viewer whether slides can advance on their own; otherwise the reveal.js deck or .pptx.
- **Text fitting** (`data-fit`), the hatched placeholder rendering, the `C` check overlay and the in-page checks: size boxes yourself (the type's sizing rules) and look at the preview.

## 10. Checking

1. **Preview** the local project folder (needs a Chromium-based browser, as `render.py` does):
   ```
   python3 scripts/preview_slides.py <root> --out preview/ --contact-sheet sheet.png
   python3 scripts/preview_slides.py <root> --out preview-clicked/ --after-click
   python3 scripts/preview_slides.py <root> --filmstrip film.png --film-slides s03,s07
   ```
   It lays every slide out on the canvas under `deck.css` and renders it: one PNG per slide as it lands (motion finished, no click taken), the same with every click step taken, a contact sheet, and at visual and lively a filmstrip of the arrivals and first click steps. Look at every slide and then the sheet: `checks.md` §2 and the review tests of `design-craft.md` §9. Uploaded files (`/_blob/…`) show only with `--blobs <folder>` holding them as `<id>.<ext>`; embeds show their HTML before the script runs. It approximates the viewer: line breaks and spacing can differ a little, and the deck on claude.ai is the final judge. In claude.ai's sandbox the type's `viewer.md` preview does the same. With no browser (exit code 3), say so, and ask the speaker to page through in Present and tell you what looks off.
2. **Static checks** on the local project folder, with the talk's settings:
   ```
   python3 scripts/check_deck.py <root> --talk talks/<…>/talk.json --json check.json --md check.md
   ```
   It reads `deck.json` order, the slide files, the notes in each last `<aside>`, the sections and `deck.css` tokens, and runs the static checks and design detectors plus the Slides limits: slide files and ids, notes length, elements per slide, embed and SVG sizes, image sources, scripts outside embeds, font sizes set in `deck.css` or inline, endless or flashing animation, and arrival motion against the `motion` level. It skips what belongs to the reveal.js engine and says so in `check.md`. With a design system recorded (`deck.json` `designSystems`, or `design_system` in `talk.json`), its fonts and palette are info only (D18, D20).
3. **What neither measures:** text overflowing its box, rendered contrast of text on photos and of text on a fragment's after-click fill (a cell that turns to the field colour when its step comes: look at the `--after-click` renders), glyphs falling back to another face. Look for them in the preview; score those criteria as provisional if the preview didn't run (`checks.md` §3).
4. **Fix** in the project files, re-reading them first as the type's "Revising" section says, so the speaker's edits survive. At most two fix rounds; then report.

## 11. Exports and the day

- **Downloads:** .pptx and PDF from the deck's Share › Export menu. Motion and embeds arrive as end states; check the PDF (`checks.md` §4). The .pptx carries the notes: strip them from copies shared outside unless the speaker asks. Linked Google Fonts travel in the PDF; PowerPoint on a machine without them substitutes, so install the faces on the venue PC or present from the browser.
- **Presenting:** open the deck, Present, and test on the day's machine and network (`extras.md`, day-before checklist). Keep the PDF on a stick as the fallback.
- **Read-alone version:** a second deck, or the handout (`formats.md` §7).
