Read this when the speaker brings a rehearsal or a delivered talk (a recording or transcript) for feedback (coaching mode).

# Coaching

Measure, compare with the plan, give focused feedback, then **stop** before changing any notes or slides. A transcript can coach pace, pauses, fillers, timing and wording; gaze, gesture and voice need video or a listener, so say so.

## 1. Get a transcript

- **A transcript works directly;** one with timestamps (VTT or SRT) works best.
- **A recording** is transcribed locally only if a tool is installed (HyperFrames `transcribe`, whisper, mlx-whisper). The audio never leaves the machine.
- **Otherwise ask for a transcript** and say how to get one:
  - Teams, Zoom or Google Meet: record the rehearsal as a meeting with transcription on, then download the transcript (VTT where offered).
  - Word for the web: Dictate › Transcribe, then upload the audio file.
  - A phone's dictation or voice-memo transcription.
- **In claude.ai, always ask for a transcript.**
- **Check that fillers survived.** Many engines, Whisper-family models among them, delete "um" and "uh". If the transcript has almost none, say that filler counts aren't valid for it (P21).
- A plain-text transcript without timestamps needs the run's total duration; pace is then overall only.

## 2. Line it up with the plan

- **The plan** is this skill's `script.md` with seconds per slide, or one derived from the speaker's deck and slot (`review.md` §1).
- **Slide timing** comes, best first, from: the rehearsal log of a reveal.js deck (`L`, `live-features.md` §2); the speaker saying "next slide" aloud during the run; or an estimate matching each slide's notes to the transcript. Name which one you used.

## 3. Run pace.py

```
python3 scripts/pace.py transcript.vtt --log rehearsal-2027-02-26-run2.json --deck deck/ --lang en --json pace.json --md pace.md
```

It reports words per minute overall and per slide, articulation rate (pauses removed), fillers per minute from the language's list, long pauses, and time per slide against the plan with cumulative drift. Without code execution, estimate from the transcript and label the numbers approximate.

## 4. The checklist

| Area | Look for | Source |
|---|---|---|
| **Pace** | English: 130–175 wpm overall is the target; flag under 110, and over 195 sustained for 2 min or more; dense passages (numbers, legal terms) near 170 or slower | P21, research.md "Speaking rate" |
| **Other languages** | Never English wpm bands. Use syllables per second (`speaker_syl_per_s`) or the speaker's own baseline; Czech: provisional flag above about 6 syllables/s, no evidence-based lower bound | P21, `languages.md` |
| **Fillers** | ≤ 3 a minute is normal; 3–6 worth showing in clusters; over 6 likely distracting. Always flag fillers in the first 60 s, in key sentences and as the first word of a Q&A answer. Count discourse markers ("basically", "you know"; in Czech *jako*, *prostě*, *vlastně*, *takže*) in context, since they are also ordinary words. Goal: fewer at key moments, never zero | P21 |
| **Pauses** | a pause before each key claim and at section seams; flag 90 s or more without a pause of 0.7 s; flag silences over 3 s mid-clause (lost thread); after a question to the room, at least 3 s of waiting | research.md "Pauses, fillers and Q&A" |
| **Time per slide and drift** | sections within ±20% of plan; where drift starts and whether it's recovered by the close; a run above 95% of the speaking budget means cutting | rubric C3, P20 |
| **Script reading** | faster than usual with few pauses suggests reading; flag it | research.md §2 |
| **Unclear passages** | tangled sentences, unexplained jargon, hedging ("sort of", "I think maybe"), unfinished thoughts | rubric C4 |
| **First 60 seconds** | a gap or hook, or a bio, an apology, housekeeping? | P3 |
| **Last 60 seconds** | the prepared close and the ask, or "so… that's it… questions?" | P8 |
| **Q&A** (if recorded) | question restated; first sentence answers it; 60–90 s per answer, flag over 2 min; no "great question"; lawyers keep to general answers | P23 |

Score the coaching set of `rubric.md` (C1–C6) and the Story criteria the transcript shows; score Slides and Accessibility only if the deck came too.

## 5. Feedback

Keep it to what the speaker can act on before the next run:

```
Run 2 · 21:40 of a 20-min slot (2 min Q&A inside, speaking budget 18:00) · 158 wpm · 4.1 fillers/min · score: Delivery 13/20

Strengths
1. The predict-then-reveal at slide 5: clear pause, then the number.
2. …
3. …

Priorities
1. Opening: 40 s of housekeeping before the hook (0:00–0:40).
   Instead: "Last year, [DATA: share] of our water leaked away before it reached a tap. Today: where it goes, and how we find it at night."
2. Slides 4–6 ran 2:10 over: cut the second example (6b, marked skippable) and the aside on tooling.
3. Close trails off at 21:20 ("so… yeah… questions?"). Learn this line: "Choose one district and listen to it every night, starting this month."

Drills for run 3
- Say the first 60 s three times, recorded, until it's under 50 s with no "so" at the start.
- Read slide 5's notes aloud with a full stop and a breath where each "and" was.
```

Each priority comes with a concrete rewrite (new opening lines, a cut, a learnable close), not just a label.

## 6. Stop

⏸ **Always stop here,** before changing any notes or slides; the speaker decides what to keep. Then offer:
- trim specific notes or slides to fit the budget;
- rewrite the opening or the close;
- update `script.md` seconds and `speaker_wpm` from the measured run;
- update the rehearsal plan;
- save coaching notes to the speaker profile (`profiles.md`; show the exact text and save only after a yes).

## 7. Privacy of recordings

- Recordings and transcripts can contain client names and confidential matter. Transcribe locally where possible, and never send them to an outside service without consent.
- In claude.ai, suggest removing client names from the transcript before uploading.
- Coaching notes that go into a profile hold patterns ("rushes the close"), not content from the talk.
- Suggest deleting recordings once the coaching is done unless the speaker wants to keep them.
