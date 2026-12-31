Read this at step 4 of new-talk mode (slide script), and in review mode whenever a fix rewrites slides.

# Slide script

`script.md` is the slide-by-slide plan the speaker approves at ⏸. `slides.html` is written from it afterwards (`deck-format.md`). Approving content in plain text first keeps HTML out of the speaker's way.

## Contents

1. script.md format
2. Headlines
3. Archetype and visual evidence
4. Rhythm
5. Privacy rule
6. Notes for this speaker
7. Timing per slide
8. From script to slides

## 1. script.md format

```markdown
# Script: Leaks we hear before we see
Rate 142 wpm (measured 2027-01-10) · speaking budget 45 min · planned 39:30 (88%) · skippable 6:00

## s04 · 50 s · Small leaks lose more water than bursts
Archetype: chart
Headline: Leaks too small to surface lost most of the water in the audit
Visual: the data · column chart drawn in code from [DATA: litres lost a day by leak size, from the network audit]
Alt: Column chart: the smallest leaks lose the most water in total
Notes:
- SAY: "Look at the first column."
- Pause. Point to the tallest column.
- Small leaks run for months because nobody sees them.
- Bridge: so how do you find a leak nobody can see?
Poll: —
Skip: no

## s07 · 30 s · Night listening finds them early
Archetype: image
Headline: A listening sensor sits on every valve in the pilot district
Visual: the thing itself · photo of a sensor on a valve · from the speaker by 10 March; placeholder in the final slot until then
Alt: A palm-sized sensor clamped to a street valve under an open cover
```

| Field | Rule | In `slides.html` |
|---|---|---|
| id | `s01`, `s02` …; stable when slides move | `id` |
| Archetype | one of the 14 in §3 | `data-kind` |
| seconds | planned time (§7); none for backup slides | `data-timing` |
| section | the storyline section | `data-section` |
| Headline | a full-sentence claim (§2) | `<h2>`, or `<h1>` on the title slide |
| Claim | keynote and lightning slides only: the full claim behind a short on-screen phrase | `data-claim` |
| Visual | the evidence (the thing itself, the data, the mechanism or the scale), how it's made, where it comes from (§3) | `<svg>`, `<img>` or `<figure class="placeholder">` |
| Alt | the point the visual makes, not a description of pixels | `alt` / `aria-label` |
| Credit | stock only: author · source · licence | `data-credit` |
| Notes | §6; word-for-word lines start with `SAY:` | `<aside class="notes">`, `SAY` → `<p class="say">` |
| Builds | optional: which element appears on which spoken point | `class="fragment"` |
| Series | optional: slides that build one figure or run one photo sequence | `data-series` |
| Motion | the slide's motion at the talk's level: what moves, in what order, and its job (`design-craft.md` §11); any interactive element, with its still version | `data-motion` and the interactive elements (`deck-format.md`); the slide's own styles in Claude Slides (`slides-artifact.md`) |
| Poll | question, options, service (`live-features.md`) | `data-poll` |
| Skip | `yes` inside a skippable section | `data-skip="true"` |

## 2. Headlines

- Every content slide gets one full sentence stating the claim the body proves (P10): at least 4 words, a verb, at most two lines on screen (three in a split's narrow claim column; in Figure and Ledger keep a split's claim to about 8 words).
- Be specific: name the thing and the direction or size. "Small hidden leaks lose most of the water" says what "Water loss" only labels.
- Stay faithful to the evidence. A number in the headline matches the chart, and "doubled" never sits over a truncated axis, because a slanted title changes what people remember of the same data (research.md §2).
- Each headline is unique: slide titles are how screen readers, the PDF and the .pptx navigate. The one exception is the slide shown during Q&A, which may repeat the big idea (`storyline.md` §5).
- Read the headlines alone, in order. They should tell the argument; for a read-alone deck they must.
- Write the claim plainly. Contrast frames ("X, not Y"), staccato slogans, "Label: claim" colons, reflex threes, a question answered at once and dramatic dash tails all mark copy as generated (`design-craft.md` §8; `check_deck.py` D22–D24).
- Exceptions: the title slide; section seams (a claim of 10 words or fewer, with no "Part 2:" label); quote and statement slides, where the statement is the headline; keynote and lightning slides, which keep a short phrase on screen and the claim in `Claim:`; and genuine lists of discrete facts, which may use short items under a claim headline.
- The close states the big idea and the ask, never "Questions?", "Thank you" or "The end" alone (P8).
- No folklore and no unsourced percentages about memory or attention (P25).

## 3. Archetype and visual evidence

Every slide is one of 14 archetypes. The direction lays each one out on the 12 × 6 grid, so pick the archetype and fill it; don't improvise a layout.

| Archetype | `data-kind` | When the slide claims… | Content limit | Loudness |
|---|---|---|---|---|
| Title | `title` | the talk's name | title ≤ 12 words, one speaker line | loud |
| Statement | `statement` | one idea that needs no evidence on screen | ≤ 12 words | loud |
| Number in context | `number` | one striking number | the number, one comparison, one claim line | loud |
| Big chart | `chart` | a comparison, a change or a share in data | one chart, one finding | medium |
| Diagram | `diagram` | a process, a cause or a structure | one system | medium |
| Full-bleed image | `image` | that a real thing looks like this | one photo, ≤ 12 words | loud |
| Split | `split` | a claim beside its evidence; 50/50 only for a before and after | evidence + claim | medium |
| Quote | `quote` | what someone said, or the exact wording of a clause | ≤ 30 words | medium |
| Section seam | `section` | the claim of the next section | ≤ 10 words | loud |
| Close / ask | `close` | the big idea and one action | big idea + one ask | loud |
| Poll / question | `poll` | a question for the room | question ≤ 15 words, ≤ 5 options | medium |
| Exercise | `exercise` | a task with a timer | ≤ 4 steps of ≤ 8 words | quiet |
| List | `list` | genuinely discrete facts | ≤ 4 items of ≤ 7 words | quiet |
| Table | `table` | a lookup | ≤ 5 rows × 4 columns | quiet |

**Visual evidence.** A visual stays only if it is one of four things, and the Visual field names which:
1. **the thing itself:** a photo of the real object, place, person or document; a screenshot of the real product; the exact wording of a clause;
2. **the data:** a chart of the numbers behind the headline;
3. **the mechanism:** a diagram of the cause, sequence or structure the headline claims;
4. **the scale:** a comparison that gives a number its meaning (a denominator, a before and after, a familiar reference).

Delete test: remove it; if the headline loses nothing, it goes (P13). A drawn pictogram standing in for a real thing (a dog, a timer, a building) fails the test: ask for the photograph and keep a placeholder in its slot. A number never stands alone: the Number archetype always carries its comparison.

Chart rules (P15): position and length before angle and area; at most two non-grey hues, the named series in the highlight and the rest grey; direct labels for four series or fewer; the finding written at the data point; small multiples for more than about five lines; no 3D or decorated marks; a `source` line under every chart. If a dataviz skill is installed, use it for chart form and colour.

**Where the visual comes from**, in order of preference:

1. **The speaker's material:** photos, screenshots, documents, their own data. Ask for it early, by slot (slide, what, from whom, by when), so it arrives before the build. Until then, put a placeholder of the final size in the final slot (`deck-format.md`). Screenshots can show client data: if a product-shots skill is installed, use it to cover the data; otherwise write "check for client data before use" in the placeholder.
2. **Drawn in code:** inline SVG charts and diagrams, with a `data-chart` spec for charts (`deck-format.md`). Always available, sharp at any size and in the direction's colours. Draw the data, the mechanism or the scale; never icons standing in for real things.
3. **Free stock** from Unsplash, Pexels, Openverse or Wikimedia Commons, only when a real photo explains something (a place, an object, a situation the audience needs to see). Never a decorative photo beside a chart or diagram (P13), and never against a brand rule such as "no stock photos of people".
   - Search with generic words only (§5).
   - Check the licence of each image. The Unsplash and Pexels licences allow use without attribution (credit anyway). Openverse and Wikimedia carry a licence per file: CC BY needs attribution, BY-SA shares alike, NC (non-commercial) is unsafe for any business event, and ND rules out cropping or text over the image.
   - Recognisable people, logos, brands and artworks may need permissions no stock licence gives. Prefer images without them.
   - **Ask before any download.** List the candidates (what each shows, author, source link, licence, file size if known) and wait for a yes. In a draft-first run, leave a placeholder with the links in its `data-need`.
   - After the yes, save the file in `deck/img/`, set `data-credit` and add a row to `credits.md`.
4. **AI-generated**, only when an image tool is installed in this environment, and never for real people, real events, data or evidence. Mark it `data-generated="<tool>"` so the slide shows "AI-generated", and add a `credits.md` row with the tool.

```markdown
# Credits
| Slide | File | Shows | Author | Source | Licence | Changes |
|---|---|---|---|---|---|---|
| s07 | img/s07-valve.jpg | an open valve cover in a street | (photographer) | https://… | Unsplash License | cropped |
| s12 | img/s12-pipes.png | abstract illustration of a pipe network | AI-generated (tool name) | — | the tool's terms | — |
```

## 4. Rhythm

Read the `Archetype:` lines of the script top to bottom before approving it. Sameness is what makes a deck look like a template.
- No more than 3 slides in a row with the same archetype (Derived). A declared `data-series` (a growing figure, an Ignite photo run) is the exception.
- A loud slide (title, statement, number, full-bleed image, seam, close) at least every 5 slides (Derived).
- In talks with a slot over 15 minutes every section opens with a seam on the field colour, so the room sees the change from the back (P7). Field slides (title, seams, close, field statements) stay at most a quarter of the deck; when the seams would pass that, signpost the shorter sections with a spoken transition and no seam slide (`design-craft.md` §5).
- Text-only slides (statements, quotes and lists) are at most 40% of the content slides (Derived). Tables, exhibits, numbers and timers count as visuals.
- Three peaks get the deck's biggest scale: the opening gap (slides 1–3), the key evidence, the close. Title and close share ground and composition.
- Fixed formats (Ignite, PechaKucha): at least two archetypes in every 4 slides (Derived).

## 5. Privacy rule

Client names, matter details, people's names, unpublished figures and anything confidential never go into a stock search, an image prompt, poll text, a web search or any other outside service. Use generic terms: "contract signing" in place of the client's deal. Breaking this fails the deck whatever its score (rubric gate G2). The speaker's own material can sit in the local deck; mark any slide that shows a client name with "cleared to show?" in its notes.

## 6. Notes for this speaker

- Notes are prompts for the speaker (P19). Script word for word (`SAY:`) only the first 2–4 sentences, the last 2–3, the transitions between sections, and legally sensitive wording.
- Match the speaker (profile, or intake question 4). A newer speaker gets fuller sentences and stage directions ("pause", "click", "look up", "wait for hands"). An experienced one gets 3–6 short prompts per slide.
- Don't repeat the slide: no run of 8 or more words from the slide body (P11). The close's ask is the exception: say it as it stands on the slide, and leave the check's `notes-repeat-slide` warning on the close as it is.
- Write for the ear: short sentences, the verb early, numbers rounded and said one way ("about one in four").
- Say what is true, once. Contrast frames as a habit (more than two per 1,000 words), dash afterthoughts and stock phrases ("let's dive in", "here's the thing") make notes sound generated (`design-craft.md` §8).
- The last slide of each section ends with a bridge line into the next.
- A question to the room comes with a wait: at least 3 seconds, longer when you want real answers.
- Write in the talk's language. Seminar notes carry the firm's approved disclaimer exactly; until it's given, `[QUOTE: firm-approved disclaimer]`.
- Never invent a figure, quote, case or result (gate G1). Write `[DATA: …]`, `[STORY: …]`, `[NAME: …]` or `[QUOTE: …]` instead.

## 7. Timing per slide

- **seconds** = spoken words ÷ rate × 60, plus planned pauses and activities (poll, exercise, demo, video).
- **Spoken words:** count `SAY` lines exactly and estimate what the speaker will say around the prompts. It stays an estimate until the first timed rehearsal; then use the logged times (`coaching.md`).
- **Rate:** the speaker's measured rate; otherwise 150 wpm in English (P9). In other languages use the speaker's measured rate in that language or `speaker_syl_per_s`; without either, use 150 wpm and label the timing an estimate (`languages.md`).
- **Dense passages** (numbers, names, legal terms): plan them at about 170 wpm or the speaker's own rate, whichever is lower (P21).
- **Fixed formats:** every slide exactly 15 s (Ignite) or 20 s (PechaKucha), with about 37–45 or 50–60 spoken words.
- Each section's slides add up to its storyline minutes (±10%), and the total stays within 90% of the speaking budget (slot − Q&A; `storyline.md` §4). Backup slides carry no seconds.

## 8. From script to slides

After the script is approved, write `slides.html` per `deck-format.md`: one `<section>` per script entry, same ids, the archetype as `data-kind`. On screen go key terms and labels; the sentences stay in the notes (P11), within the word band for the talk type and mode (`talk-types.md`). Then build and check (`checks.md`).
