# Principles

Twenty-five rules the skill builds by, reviews against and coaches with. Each gives: **Rule**, **Why**, **Source** (grade) and **Check** (how the skill applies it). Full citations are in `research.md`.

Grades: **A** meta-analysis or replicated experiments · **B** single peer-reviewed study · **C** expert consensus or a formal standard · **D** one expert, or vendor data · **F** folklore · **Derived** our own number from weaker evidence.

**Derived numbers are warnings, never hard errors.** Speakers can override them with a reason.

**How slides look, move and read** (type, colour, composition, rhythm, motion, copy) is in `design-craft.md`. It builds on P13–P18 and adds no new principle; its detectors (D1–D24) score under L5 and L6.

**Most slide and learning evidence comes from student experiments.** Applying it to pitches, board updates or law-firm seminars is an inference, and the skill says so when it matters.

**Before applying any rule, settle six questions.** Most expert disputes are rules written for different situations, and the answers decide which rule applies:
- **Mode:** is the deck presented, or read alone?
- **Goal:** decide, learn, act or give?
- **Audience:** novice or expert? friendly or sceptical?
- **Minutes:** how long, and is Q&A inside them?
- **Room:** a room, or online?
- **Language:** which one?

---

## Contents

- Story and structure
- Slides
- Accessibility
- Delivery
- Anti-patterns

## Story and structure

**P1. One idea, one sentence.**
- **Rule:** The talk has one throughline of 15 words or fewer. It is a claim, not a topic, and every section serves it.
- **Why:** Duarte's big idea, Anderson's throughline and Minto's governing thought are the same rule. Stating the conclusion explicitly persuades a little more than leaving it implicit.
- **Source:** Duarte, Anderson, Minto (C, by agreement); O'Keefe 1997, r ≈ .10 (A).
- **Check:** Claude checks the big idea in `brief.md` has a verb and makes a claim. A script checks that it is stated in the first and last 60 seconds of the notes.

**P2. The audience's task decides answer-first or suspense.**
- **Rule:**
  - Decision talks, boards, client advice and read-alone decks put the answer by slide 2.
  - Inspiring and teaching talks state the question or promise in the first 10% and resolve it by the close.
  - Hold back the answer, never the topic.
- **Why:** Explicit conclusions help, and curiosity helps recall. Spoiler studies conflict.
- **Source:** O'Keefe 1997 (A); Kang et al. 2009 (B); Minto (C/D); Duarte (D).
- **Check:** A script finds where the recommendation or promise first appears. It flags a decision deck whose recommendation first appears in the last third.

**P3. Open a gap within the first minute.**
- **Rule:** Open with a wrong belief, a vote, a promise or a concrete problem. Never a biography, an apology or housekeeping first.
- **Why:** Every landmark talk studied opens a gap early. Experts agree that an "about me" opening wastes the moment of highest attention.
- **Source:** Peyton Jones; Winston; Anderson (C); landmark-talk analysis (D).
- **Check:** A script flags an "about me/us" slide in positions 1–2, and "sorry" or "bear with me" in the opening notes. Claude judges the hook.

**P4. Pair each key claim with one case and one number.**
- **Rule:** Lean on numbers for belief and decision goals, on stories for action and empathy goals. Don't pile statistics onto a story meant to move people.
- **Why:** Stories persuade modestly (r ≈ .17–.23). Statistics move beliefs; narratives move intentions. Statistics can dampen sympathy.
- **Source:** Braddock & Dillard 2016 (A); Zebregs 2015 (A); Small et al. 2007 (B).
- **Check:** Claude flags key claims that have neither a case nor a number. Missing data becomes `[DATA: …]`, never an invented figure.

**P5. Answer the strongest objections.**
- **Rule:** Name the two or three hardest objections and answer them, in the talk or in Q&A prep. Mentioning an objection without answering it backfires.
- **Why:** Two-sided messages that refute objections beat one-sided ones on non-advertising topics.
- **Source:** O'Keefe 1999 (A).
- **Check:** Claude checks that `qa-prep.md` lists the top objections and that each one is answered.

**P6. Three claims persuade; two to five sections organise.**
- **Rule:** A persuasive summary has at most 3 claims. A talk has 2–5 top-level sections.
- **Why:** Three claims beat four when the audience knows it is being persuaded.
- **Source:** Shu & Carlson 2014 (B); Minto (D).
- **Check:** A script counts sections and summary claims.

**P7. Signpost the seams; use an agenda only where it organises.**
- **Rule:**
  - Mark every section boundary in talks over 15 minutes.
  - Use an agenda slide only for talks of 45 minutes or more, workshops, seminars and read-alone decks, with its items phrased as claims.
  - Skip the agenda in persuasive talks of 30 minutes or less.
- **Why:** Advance organisers and signalling help modestly, most for long, unfamiliar content. A bare topic list doesn't organise anything.
- **Source:** Luiten 1980 and Schneider 2018 (A, modest); Peyton Jones vs Winston (D, disagree by length).
- **Check:** A script flags an agenda in a persuasive talk of 30 minutes or less, an agenda of bare topics, and long talks without dividers.

**P8. Land the end.**
- **Rule:** Take Q&A before a prepared 60–90-second close. The close returns to the big idea or makes the ask. The last slide is never "Questions?", "Thank you" or "The end". Where custom expects a thank-you, it follows a real final line.
- **Why:** Endings dominate how people remember an experience. Even Jobs and Rosling had weak closes.
- **Source:** Alaybek et al. 2022, peak-end (A, extrapolated from pain and mood to talks); Q&A placement (C); Winston (D).
- **Check:** A script checks the last slide's text and that Q&A sits before the close in the outline.

**P9. Fit the slot.**
- **Rule:**
  - Reserve Q&A time first: about 20–25% of a conference slot, or 10–15 minutes of a 45–60-minute seminar. The speaking budget is what's left of the slot.
  - Planned speaking time is at most 90% of that budget. Going over the budget fails gate G6.
  - Mark one skippable section per 10 minutes.
  - Estimate time as notes words ÷ 150 wpm (English) until the speaker's own rate is measured.
- **Why:** Overrunning is the most common failure experts name. Online lecture speakers averaged 156 wpm.
- **Source:** Guo et al. 2014 (B); conventions (D); budgets (Derived).
- **Check:** `check_deck.py` adds up the time and flags overruns.

## Slides

**P10. Each content slide's headline is a full-sentence claim, and the body proves it.**
- **Rule:** Content slides have a full-sentence headline that states the claim. Exceptions:
  - keynotes and lightning talks keep a short phrase on screen, with the full claim in the notes
  - genuine lists of discrete facts may use short bullets
- **Why:** Assertion–evidence slides helped with complex content and delayed recall. Bullets did as well for simple facts. Message titles shape what people remember of a chart.
- **Source:** Garner & Alley 2013 (B, one group); Borkin 2016, Kong 2018 (B).
- **Check:** A script flags titles under 4 words or with no verb. Claude confirms the headline states a claim.

**P11. Don't project what you will say.**
- **Rule:** Projected slides carry key terms and labels, not the sentences of the notes.
- **Why:** Key terms on screen beat verbatim text. Identical text plus narration hurts, though learners prefer it anyway. The effect shrinks or reverses for:
  - decks read at the reader's own pace
  - short or reworded text
  - second-language audiences
- **Source:** Adesope & Nesbit 2012 (A); Yue, Bjork & Bjork 2013 (B); Mayer 2023, redundancy 8/12 tests, d 0.10 (A, weak).
- **Check:** A script flags any run of 8 or more body words that also appears verbatim in the notes (Derived cut-off).

**P12. One idea per slide; density follows the mode.**
- **Rule:**
  - Projected decks are sparse; read-alone decks are dense.
  - Never build one "slideument" for both: offer a separate read-alone version.
  - Word bands by talk type are in `talk-types.md`.
- **Why:** The harms of redundancy and incoherence apply to narrated decks at the speaker's pace, and fade when reading is self-paced. Across 140 real decks, almost all overloaded the audience.
- **Source:** Noetel 2022 (A); Kosslyn 2012 (D); DocSend send decks (D); bands (Derived).
- **Check:** A script compares body words with the band for the talk type. It offers a read-alone version when the average is over about 50 words or the deck will be emailed.

**P13. Every image explains something.**
- **Rule:** Use pictures that show the content: a diagram, the product, the data, the real place. Put no decorative stock photo beside an explanatory diagram or chart.
- **Why:**
  - Removing irrelevant material helps: coherence held in 18 of 19 of Mayer's tests, d 0.86.
  - Design principles pooled at g 0.37 across 181 studies, all co-authored by Mayer.
  - Seductive details cost a small amount (g −0.16).
- **Source:** Mayer 2023 (A, within-lab); Cromley & Chen 2025 (A); Cheng et al. 2026 (A).
- **Check:** Claude checks the rendered slides. A script flags a stock image on the same slide as a chart or diagram.

**P14. Signal sparingly; move with a purpose; build with speech.**
- **Rule:**
  - Use at most one or two accents (colour, arrow, box) per slide, on the element the headline names.
  - A build reveals an element as the speaker reaches it, and it stays visible.
  - Every movement does a job: sequence, emphasis, continuity or revealing data. At most one emphasis per slide.
  - How much moves is the speaker's choice (calm, visual or lively). At visual and lively, motion that does a job is expected, not avoided.
  - No decorative motion (spin, bounce, fly-in).
- **Why:** Signalling helps when used sparingly. Builds synchronised with speech helped (d = 0.49), while heavy animation in a recorded lecture hurt recall, so the evidence supports builds tied to speech, not builds as such. Animation beats a still picture modestly when the content itself moves or changes; decorative transitions have no support.
- **Source:** Mayer 2023, signalling d 0.70 (A); Ito & Ichikawa 2026 (B); Mahar 2009 (B−); Höffler & Leutner 2007 and Berney & Bétrancourt 2016 (A); Kosslyn (D). Durations and staging are conventions (`design-craft.md` §11).
- **Check:** A script counts accents and builds per slide and checks transitions and motion settings; Claude watches the deck play at visual and lively (`checks.md` §7).

**P15. Charts encode for accuracy and title the message.**
- **Rule:**
  - Prefer position and length (bars, dots, lines) to angle, area or colour intensity.
  - Bars, columns and areas start at zero; lines need not.
  - No 3D, and no pictures or shapes inside the marks.
  - Label directly when there are 4 series or fewer.
  - Use at most 2 non-grey hues for a single message.
  - The title is a sentence that states the finding, with the source shown.
- **Why:**
  - The accuracy ranking of encodings is replicated.
  - Truncated bars exaggerate differences even when viewers know.
  - Decorated marks hurt accuracy, while a relevant image beside plain marks aids memory.
- **Source:** Cleveland & McGill 1984 (A); Correll 2020 and Franconeri 2021 (A); Skau 2015 and Borkin 2016 (B). Tufte's minimalism is D. "Never use pies" and "every axis from zero" are F.
- **Check:** A script checks chart specs (axis minimum, chart type, series count, hue count). Claude checks the title and the source line.

## Accessibility

**P16. Readable from the back row.**
- **Rule:**
  - Size text by the room: the smallest element is at least 1080 × VR × 0.005 px, where VR is the farthest viewer ÷ image height (default 6 if unknown).
  - Floors on a 1920×1080 canvas: nothing the room must read under 18 pt (36 px); body at least 24 pt (48 px); titles at least 32 pt (64 px); sources at least 12 pt and only if repeated in the handout.
  - Convert points to pixels by canvas height ÷ 540: 2 px per pt at 1080 high, on 16:9 and 4:3 alike.
- **Why:** AVIXA makes text size a function of viewing distance. Microsoft's floor is 18 pt. Kawasaki (30 pt) and Winston (40–50 pt) are stricter opinions.
- **Source:** AVIXA DISCAS V202.01:2026 (C); Microsoft (C); body and title floors (Derived). The standard doesn't say whether to measure x-height or cap height, a swing of about 40%.
- **Check:** `check_deck.py` converts declared sizes by canvas width. When the room size is unknown, it warns below 28 pt body text.

**P17. Contrast and colour work for everyone and survive the projector.**
- **Rule:**
  - Text contrast at least 4.5:1 (3:1 for 18 pt+, or 14 pt+ bold), not rounded; aim for 7:1 for projected body text.
  - Chart marks at least 3:1 against neighbouring colours, or separated by borders.
  - Colour is never the only cue.
  - Series stay distinct under simulated colour blindness.
  - Default to dark text on a light background; use light on dark only for a darkened room.
- **Why:** WCAG 2.2 sets the ratios. Projectors wash out contrast. Red-green colour blindness affects about 8% of European men. Okabe–Ito orange, sky blue and yellow fail 3:1 on white.
- **Source:** WCAG 2.2 SC 1.4.3, 1.4.11, 1.4.1 (C); Birch 2012 (B); Machado 2009 (B); the 7:1 projection target and the simulation threshold (Derived, to calibrate).
- **Check:** `check_deck.py` computes contrast, simulates colour blindness and measures colour differences between series.

**P18. Files are accessible too.**
- **Rule:**
  - Every slide has a unique title (it may be hidden), placed first in reading order.
  - Every meaningful image has alt text stating its point; decorative images are flagged as such.
  - Tables have header rows and no merged cells.
  - Video has captions.
  - PDFs are tagged (never "Print to PDF" for the shared file).
  - HTML has `lang`, works fully from the keyboard and, under reduced motion, shows every slide's end state without movement.
  - Nothing flashes more than 3 times a second.
- **Why:** These are published standards. reveal.js lacks reduced-motion handling, which the skill adds; Claude Slides drops motion for viewers with Reduce Motion on.
- **Source:** WCAG 2.2 SC 2.3.1 (C); Microsoft guidance (C); PDF/UA (C).
- **Check:** `check_deck.py` runs on the reveal.js deck, a Claude Slides project folder and a .pptx; veraPDF is used when installed.

## Delivery

**P19. Notes are written for this speaker's mouth.**
- **Rule:**
  - Notes are prompts, not a script.
  - Script word for word only the first and last sentences and any legally sensitive wording.
  - Newer speakers get fuller cues and stage directions ("pause", "click"); experienced speakers get short prompts.
- **Why:** Speaking from notes goes with better-rated speeches. Read scripts run faster with fewer pauses.
- **Source:** Menzel & Carrell 1994 (B, correlational); AUC Philologica 2025 (B); textbooks (C).
- **Check:** Claude checks the notes against the speaker profile.

**P20. Rehearse aloud, spaced, before a listener, and timed.**
- **Rule:** The rehearsal plan has at least 3 full run-throughs aloud on different days, at least one in front of a real listener, each recorded and timed. The opening, the transitions and the close are learned by heart.
- **Why:** Spaced practice beats massed practice. Rehearsing aloud and in front of people goes with better speeches.
- **Source:** Cepeda 2006 (A); Smith & Frymier 2006 and Menzel & Carrell 1994 (B); counts (Derived).
- **Check:** A script checks that `rehearsal-plan.md` has the run-throughs. In coaching, the plan flags a run-through above 95% of the slot.

**P21. Measure pace and fillers; don't moralise.**
- **Rule:**
  - **Pace in English:** target 130–175 wpm overall. Flag under 110. Flag over 195 sustained for 2 minutes or more. Suggest about 170 wpm in passages dense with numbers or legal terms.
  - **Other languages:** never use English wpm bands. Use syllables per second or the speaker's own baseline. For Czech, a provisional flag is above about 6 syllables per second.
  - **Fillers:** 3 a minute or fewer is normal; 3–6 is worth showing in clusters; over 6 is likely distracting. Fillers in the first 60 seconds, in key sentences and at the start of Q&A answers are always flagged.
  - **Pauses:** pause before key claims and at section seams.
  - **Goal:** fewer fillers, never zero.
- **Why:**
  - Listeners rated 170–190 wpm as normal; recall was best at about 170 for dense content and 190 for light.
  - Languages trade syllable speed against information per syllable.
  - Normal speech has 2–6 disfluencies per 100 words, and fillers even help listeners predict what comes next, though frequent ones read as unprepared.
- **Source:** Rodero 2016, Guo 2014, Foulke & Sticht 1969, Pellegrino 2011, Coupé 2019, Fox Tree 2001, MacGregor 2010 (B); bands and thresholds (Derived).
- **Check:** `pace.py` reports overall and articulation rate and fillers per minute. It first confirms the transcript keeps disfluencies.

**P22. Change state regularly; poll only to make people think.**
- **Rule:**
  - Put a question, poll, story, demo or retrieval moment every 5–15 minutes: more often later in the talk and online, every 3–5 minutes in virtual training.
  - A poll should need thought: prediction, judgement or self-assessment. It is followed by discussion or a reveal and 30–90 seconds of explanation.
  - Hide poll results until after a revote.
  - Plan 2–4 polls per 45–60 minutes.
  - Use show of hands in rooms under about 15 people, and never free text at client seminars.
- **Why:**
  - Active learning and classroom quizzing help.
  - Polls help understanding modestly and engagement more, mainly when people discuss or justify their answers.
  - Short quizzes halved mind-wandering in an online lecture.
  - Flashcards worked as well as clickers.
- **Source:** Freeman 2014 (A); Yang 2021 (A); Hunsu 2016 and Chien 2016 (A); Szpunar 2013 (B); Lasry 2008 (B); Crouch & Mazur 2001 (B); Perez 2010 (B); GDPR Arts. 5, 13, 25 (law); intervals and counts (Derived/C).
- **Check:** A script counts interaction markers in the script and flags long stretches without one. Claude checks each poll question.

**P23. Q&A: restate, answer first, stay short.**
- **Rule:**
  - Restate the question.
  - The first sentence answers it; the whole answer takes 60–90 seconds.
  - No "great question" openers.
  - Prepare the hardest objections.
  - Lawyers give general answers in public and take the asker's own facts privately. A "general information, not legal advice" line opens the seminar.
- **Why:** Listeners often miss a dodged question but punish an obvious dodge. Bar guidance covers public legal talks.
- **Source:** Rogers & Norton 2011 (B); Abrahams (D); MSBA 2007-18 (C).
- **Check:** Claude checks the format of `qa-prep.md`. In coaching, `pace.py` times the answers.

**P24. Nerves are normal and treatable.**
- **Rule:**
  - Treat speaking fear with what works: rehearsal as exposure, slow breathing, practice in front of people.
  - Reframing nerves as excitement may help the speaker feel better; don't promise it improves the talk.
  - Never recommend power posing.
- **Why:** About 30% of people report a lifetime fear of public speaking. Psychological treatment has large effects. The hormone claims behind power posing failed to replicate. The excitement reframe failed a direct replication on judges' ratings.
- **Source:** Kessler 1998 (B); Ebrahimi 2019, g 0.74 → 1.11 at follow-up (A); Ranehill 2015 (B, power posing = F); Poynter & Smith Pasqualini 2025 (B).
- **Check:** The rehearsal plan's wording. The folklore blocklist catches "power pose".

**P25. Never repeat presentation folklore.**
- **Rule:** No:
  - "22 times more memorable"
  - "60,000 times faster"
  - "90% visual"
  - learning pyramid percentages
  - goldfish or 8-second attention spans
  - the 10-minute attention rule
  - learning styles
  - 7-38-55 or "93% nonverbal"
  - "more than death"
  - power poses
  - the 6×6 rule

  Flag any percentage or multiplier about memory or attention that comes without a citation, and offer the sourced replacement.
- **Why:** These claims are untraceable, misapplied or failed to replicate. They return in paraphrase.
- **Source:** `research.md` §4 (F, with the debunking source for each).
- **Check:** A script runs the blocklist. Claude catches paraphrases.

---

## Anti-patterns

| Anti-pattern | How it's detected | Fix |
|---|---|---|
| Wall of bullets | Body words above the band for the talk type; lists of more than 4 items, more than 2 lines each or more than 2 levels | Split into one idea per slide; turn the list into a table, a diagram or one statement |
| Title that only names a topic ("Market", "Results") | Title under 4 words or with no verb | Rewrite as the claim the slide proves |
| Agenda that says nothing | Agenda of bare topic nouns, or any agenda in a persuasive talk of 30 minutes or less | Drop it, or phrase each item as a claim (long talks, read-alone decks) |
| Reading the slides aloud | 8+ consecutive body words repeated verbatim in the notes | Keep key terms on screen and the sentences in the notes |
| Chart junk | 3D, decorated or pictured marks, truncated bars, legends where labels fit, more than 2 accent hues, missing source | Plain marks, zero baseline for bars, direct labels, a message title, a source line |
| Ending on "Questions?" | The last slide's text | Q&A before the close; last slide = takeaways, contributions or the ask |
| Biography or apology first | "About me" in slides 1–2; "sorry" or "bear with me" in the opening notes | Open with the gap (P3); move credentials to one spoken line or the end |
| One "slideument" for both uses | Average over about 50 words per slide in a deck that will be presented | Two artefacts: a sparse projected deck and a read-alone handout |
| Decorative stock photo | A stock image beside a chart or diagram; Claude judges relevance | Remove it, or replace it with an image that shows the content |
| Invented or folklore numbers | A blocklist hit; a percentage with no source; a figure not in the speaker's material | `[DATA: …]` placeholder or the sourced replacement |
| No ask | No call to action or decision sought in the last 90 seconds of a pitch, update or seminar | Add the ask or the next step |
| Over time | Notes words ÷ rate above 90% of the speaking budget (slot − Q&A) | Cut the marked skip section; trim the notes |
| Decorative or flashing motion | Transition and animation types; flash rate; motion without a job; endless loops | Remove it, or give it one of the four jobs (`design-craft.md` §11); the end state shows under reduced motion and in print |
| Template furniture | Kickers, footers, slide numbers, progress bars, edge stripes, rules under headlines, cards (D1–D5) | Delete them; the headline and the archetype carry the slide (`design-craft.md` §3) |
| One skeleton on every slide | Runs of one layout, no loud slide in 5, text-only share over 40%, underfilled or timid slides (D6–D14) | Pick the archetype that fits each slide and let one element win (`design-craft.md` §2, §6) |
| The default generated look | Cream ground, signal red, a system or overused face, coloured last words, a number with no comparison (D15–D21) | Field colour from the subject or brand, the direction's face, numbers in ink beside their comparison (`design-craft.md` §4, §5) |
| Generated copy | "X, not Y" contrasts, staccato slogans, colon formulas, reflex threes, instant answers, dash tails, stock phrases (D22–D24) | State the claim directly, once (`design-craft.md` §8) |
