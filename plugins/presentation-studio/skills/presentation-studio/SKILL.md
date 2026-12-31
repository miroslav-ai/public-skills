---
name: presentation-studio
description: >-
  Prepares a talk and its slides from any topic, from a keynote or lecture to a pitch, board
  update or workshop, in Claude Slides, PowerPoint, Google Slides or an HTML deck. Use for "make
  me slides", "pitch deck", "help me prepare a talk", "review my slides", "coach my rehearsal",
  "prezentace", "přednáška", "připrav mi slajdy". Writes the storyline, deck, speaker notes, Q&A
  prep and handout. Not for small edits to an existing .pptx (the pptx skill), posters or video.
---

# Presentation Studio

Turns a topic into a talk someone can give well. That means one clear idea, a story that fits the audience's task, slides that prove each point, notes written for this speaker, and the extras that make the day go right. The same evidence base and rubric drive all three modes:

| Mode | When | Ends with |
|---|---|---|
| **New talk** | a topic, an event, a deadline | storyline, deck, notes, extras |
| **Review and rebuild** | an existing deck, outline or transcript of a talk | a score and numbered fixes, then a **stop** |
| **Rehearsal coaching** | a transcript or recording of a run-through | feedback with concrete rewrites, then a **stop** |

If the mode isn't clear from the request, ask in one line.

The rules come from research, graded by strength of evidence (`references/principles.md`, P1–P25). Most expert disagreements are rules written for different situations. Settle these before applying anything:
- presented, or read alone?
- the goal: decide, learn, act or give?
- the audience: novice or expert, friendly or sceptical?
- how many minutes, with or without Q&A?
- a room, or online?
- which language?

## Before you start

- **Where you are running.** Claude Code has local files, scripts and usually a browser. claude.ai has a code sandbox, uploads and artifacts. If a tool or skill a step needs is missing, read `references/environments.md` and use its fallback. Say so in one line: "No browser here, so I'm running the static checks only."
- **What the artifact tools offer.** Claude Slides and the speaker's Design System artifacts exist only where artifact tools do, and the tools' names and parameters differ between environments. Check the listings with whatever tool this session has rather than assume (`references/environments.md`). Without them, the reveal.js deck and .pptx do everything the talk needs.
- **Each talk gets a folder,** `talks/<yyyy-mm-dd>-<slug>/`, laid out as in `references/deck-format.md` (reveal.js deck) or `references/slides-artifact.md` (Claude Slides). On claude.ai, use the sandbox's working folder and hand over files and artifacts.
- **Scripts** live in `${CLAUDE_SKILL_DIR}/scripts/` (outside Claude Code, the `scripts/` folder beside this SKILL.md); commands written as `scripts/…` in the references mean that folder. Run them with the talk folder as the working directory: `python3 "${CLAUDE_SKILL_DIR}/scripts/build_deck.py" deck/`. They need Python 3.9+ and its standard library, except `check_deck.py --pptx` (python-pptx) and `render.py`/`preview_slides.py` (a Chromium-based browser).

## Draft first, or step by step

**Draft first is the default.** Ask at most three short questions, and only those the request leaves open (`references/intake.md` §3): what kind of talk and how long, who's listening, and how it will be shown, only when that's a real choice. A design-system question is added only when one was found. Then build the whole talk without stopping, list every assumption, and hand it over with the offers to change things. A speaker reacts faster to a deck than to a questionnaire, and every assumption stays visible. "Run straight through" or "just build it" means no questions at all.

**Step by step** when the speaker asks for it, or offered in one line before starting a high-stakes talk (keynote, investor pitch, board decision) that the request says little about: one fuller round of questions (`intake.md` §4), then a stop for approval after each step marked ⏸, showing what was made.

**These stops are never skipped,** in either run, because they involve consent or the speaker's own material:
- before downloading any image
- before sending anything to an outside service (poll services, hosting, Google Drive)
- before saving a profile or brand kit
- review mode: after the score, before changing anything
- coaching mode: after the feedback, before changing notes or slides

In a draft, take the route that needs no consent at such a point (a placeholder, a show of hands, local files), finish everything else, and list what waits for a yes.

## New talk

Steps marked ⏸ stop for approval only when running step by step.

1. **Intake** ⏸ — `references/intake.md`.
   - Load a speaker profile or brand kit if one exists, and show what's already known.
   - Look up, before asking, which design systems exist (`references/design-systems.md`) and whether the Slides artifact type is available (`references/environments.md`).
   - Draft first: at most three questions (§3). Step by step: one round of at most eight (§4). Each has a default; skip anything already known.
   - Choose the output by the rules in `intake.md` §3: PowerPoint when asked for or a template is supplied, Google Slides when asked for, the reveal.js deck for offline or fixed-timing talks, otherwise Claude Slides where it exists, else the reveal.js deck.
   - Write `brief.md`.
2. **Big idea and storyline** ⏸ — `references/storyline.md`, `references/talk-types.md`.
   - Write the big idea in one sentence.
   - Choose the structure and give the reason.
   - Outline the sections with minutes, adding up to at most 90% of the speaking budget (slot minus Q&A).
   - Write out the opening and the close in full.
3. **Style** ⏸ — `references/design-systems.md`, then `references/design-craft.md` and `references/style-directions.md`.
   - **A design system was chosen:** bring it in as `design-systems.md` says (installed into a Claude Slides deck; imported with `import_design_system.py` for the reveal.js deck). Its rules win over the directions and the craft defaults, except the accessibility gates; where it is silent, the skill's rules fill the gap.
   - **None:** preview two or three of the four directions (Placard, Figure, Counsel, Ledger) on the talk's title, strongest statement and key chart (`build_deck.py --preview`), with the field colour taken from the subject. In a draft, build with the talk type's default direction and leave `preview.html` so the speaker can compare the others afterwards.
4. **Slide script** ⏸ — `references/slide-script.md`. For each slide:
   - a claim headline
   - its archetype (title, statement, number, chart, diagram, image, split, quote, section, close, poll, exercise, list, table)
   - the visual that proves it, and where it comes from
   - its motion at the talk's level, and any interactive element (`references/design-craft.md` §11)
   - notes
   - seconds
   - poll questions, if polls were chosen

   Mark missing material with placeholders (`[DATA: …]`, `[PHOTO: …]`).
5. **Deck** ⏸ — `references/formats.md`, then the framework's own file: `references/slides-artifact.md` (Claude Slides) or `references/deck-format.md` (reveal.js deck); `formats.md` §5–6 for a .pptx or Google Slides master. Then `references/checks.md` and `references/design-craft.md`.
   1. **Build** in the chosen framework, with the chosen design system or direction, at the chosen motion level.
   2. **Look at every slide,** then at all of them as a contact sheet: rendered with `render.py` for the reveal.js deck, with `preview_slides.py` for Claude Slides (`checks.md` §6). Check overflow, contrast, size from the back row, colour-blind safety and alt text; run the review tests of `design-craft.md` §9 and read the Design findings (D1–D24) in the `check.md` report that `check_deck.py` writes. At visual and lively, watch every slide play once (`checks.md` §7): renders show only the end state.
   3. **Score** with `references/rubric.md` and fix what fails, at most two rounds.
   4. **Report** the score and a short list of what only the speaker can add: real figures, photos, their own stories.
6. **Live features** — `references/live-features.md`, which says what each framework offers.
   - Presenter view with notes: on by default; time left and the rehearsal log come with the reveal.js deck.
   - QR code to the slides or handout (`qr_svg.py` draws it for Claude Slides and .pptx).
   - Polls, using the service the speaker chooses, or a show of hands.
   - Interactive elements at the lively level.
   - Video export: suggested, not started unasked.
7. **Extras** — `references/extras.md`: Q&A prep, rehearsal plan, read-alone handout.
8. **Remember** ⏸ — `references/profiles.md`.
   - Offer to save or update the speaker profile and brand kit.
   - Show exactly what would be saved, and save only after a yes.
   - Keep each client's files apart from other clients'.

## Review and rebuild

Follow `references/review.md`.
1. Read and render the material.
2. Score it with the rubric, citing the slides behind each score.
3. List the top problems and numbered fixes with effort, and offer two routes: fix in place, or rebuild.
4. **Stop.** Change nothing until the speaker picks the fixes. A draft-first request doesn't skip this stop, because the deck is theirs.
5. Then apply the chosen fixes, re-check, and show the score before and after.

## Rehearsal coaching

Follow `references/coaching.md`.
1. **Get a transcript.** Transcribe locally only if a tool is installed; otherwise ask for a transcript and say how to get one.
2. **Line it up with the plan** (rehearsal log, slide markers, or an estimate).
3. **Run `scripts/pace.py`** and judge the rest: clarity, the first and last minute, Q&A answers.
4. **Give feedback:** 3 strengths and 3 priorities, each with a concrete rewrite or drill.
5. **Stop** before changing any notes or slides.

## Rules

- **Never invent.** No statistics, quotes, results, client names or legal facts the speaker didn't give, or that you didn't verify and cite. A visible placeholder costs the speaker a minute; an invented number on a slide can cost them their credibility.
- **No folklore** (P25). Don't use "22× more memorable", "60,000× faster", the 10-minute attention span, 7-38-55, learning styles or power poses. Flag any memory or attention percentage that has no source.
- **Confidentiality.**
  - Never put client names or confidential content into stock searches, image prompts, poll questions or anything hosted outside.
  - Ask before any download, and record its source and licence in `credits.md`.
  - Speaker notes can be read in shared .pptx files and Claude Slides decks, so strip them from shared copies unless asked.
- **Label what's generated.** AI images get an "AI-generated" label; synthetic voices are named as such.
- **The speaker's brand leads.** A chosen design system wins over the skill's own style rules. Never imitate another company's recognisable look; use trademarks as their owners require.
- **Accessibility gates are not optional:** contrast, the 18 pt floor, nothing flashing more than 3 times a second, and every slide readable in its end state without motion (reduced motion, print). No design system or motion level overrides them. Our own numbers (words per slide, pace bands, filler limits, motion timings) are warnings that the speaker can overrule with a reason.
- **Language.** Write in the language the talk will be given in, with that language's typography (`references/languages.md`). If a proofreading skill for the language is installed, use it; otherwise say no dedicated proofreader was used.
- **Other skills.** Hand a step to another skill when it needs one: `pptx` for .pptx, `google-workspace` for Google Slides, a proofreader for the language. Suggest optional add-ons in one line rather than starting them, such as a research skill for the topic or a video tool for a recording.

## Files

| File | Read when |
|---|---|
| `references/principles.md` | Building or judging anything: the 25 rules and the anti-patterns |
| `references/rubric.md` | Scoring in any mode |
| `references/talk-types.md` | Choosing structure, length, density and defaults for a talk type |
| `references/intake.md` | Step 1, including the three questions always asked |
| `references/design-systems.md` | Steps 1 and 3: finding and listing design systems, importing or installing the chosen one |
| `references/storyline.md` | Step 2 |
| `references/design-craft.md` | Steps 3–5: the anti-slop rules for look and copy, motion and interactivity (§11), the render review and the design detectors |
| `references/style-directions.md` | Step 3: the four directions, palette, preview; turning a brand kit into a direction |
| `references/slide-script.md` | Step 4 |
| `references/formats.md` | Choosing the framework and outputs: Claude Slides, reveal.js deck, PDF, .pptx, Google Slides |
| `references/slides-artifact.md` | Building, checking and presenting a Claude Slides deck |
| `references/deck-format.md` | Writing the reveal.js deck: `slides.html`, `talk.json`, motion and interactive elements |
| `references/deck-reference.md` | The built deck's keys and URL options, every script command and the full list of checks |
| `references/checks.md` | Step 5: render, check, score, fix |
| `references/live-features.md` | Presenter view, QR, polls, interactive elements, video; what each framework offers |
| `references/extras.md` | Q&A prep, rehearsal plan, handout |
| `references/review.md` | Review-and-rebuild mode |
| `references/coaching.md` | Coaching mode |
| `references/languages.md` | Any talk not in English, and typography in general |
| `references/environments.md` | A tool or skill is missing; Claude Code vs claude.ai; where Claude Slides and design-system listings exist |
| `references/profiles.md` | Loading or saving a speaker profile or brand kit |
| `references/research.md` | Checking a claim, or explaining why a rule exists (long; search it) |

**Scripts:**
- `build_deck.py` builds the single-file reveal.js deck and previews of the directions, and gives the handout the deck's look (`--handout`).
- `render.py` produces slide images, a contact sheet, a motion filmstrip, the PDF and the in-page checks of the reveal.js deck (needs a Chromium-based browser).
- `preview_slides.py` renders a Claude Slides project folder the same way (stills before and after the clicks, contact sheet, filmstrip), as an approximation of the Slides viewer.
- `check_deck.py` runs the static checks on a reveal.js deck, a Claude Slides project folder or a .pptx, including the design detectors (D1–D24) and the motion checks, and merges the in-page results.
- `import_design_system.py` brings a chosen design system's tokens and fonts into the reveal.js deck (`design-systems.md`).
- `qr_svg.py` draws a QR code as SVG, locally, for Claude Slides, .pptx and print.
- `typeset.py` applies the language's typography (non-breaking spaces, quotes) to `slides.html`.
- `pace.py` measures a rehearsal.

**Assets:**
- `assets/deck/`: `template.html` (grid and archetypes), `talk.js`, the four directions in `themes/`, their embedded faces in `fonts/` (OFL), and the bundled reveal.js and QR code library (see `assets/deck/vendor/NOTICE.md`)
- `assets/preview/`, `assets/handout/`
- `assets/profile/`: profile and brand-kit templates
- `assets/poll/`: the optional own-poll service

## After the job

If the user corrected the result, a step failed or this skill misfired, propose one line:
`YYYY-MM-DD: what happened → what the skill should do instead`. Leave out client names and
personal data. On the user's yes, append it to `${CLAUDE_PLUGIN_DATA}/learnings.md` (create
the file if needed). If that folder isn't available, show the line so the user can pass it on.
