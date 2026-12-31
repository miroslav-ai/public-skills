Read this at step 7 of new-talk mode (extras), and when the speaker asks for Q&A prep, a rehearsal plan or a handout on their own.

# Extras

Three files, on by default: `qa-prep.md`, `rehearsal-plan.md` and the handout. Preparation and rehearsal are among the best-supported levers of a good talk (research.md, Conclusion), so they aren't optional polish. When the speaker lists the outputs they want, that list wins: build what it names and offer the others in one line.

## 1. Q&A prep (`qa-prep.md`)

- **About 10 likely questions** from this audience, and **the 3 hardest objections**: the ones a sceptic in the room would raise, and the ones the talk only half answers (P5). Each gets an answer; mentioning an objection without answering it backfires.
- **Answer format** (P23):
  1. Restate the question in one line, so the room hears it and you get a second to think.
  2. The first sentence answers it. A bridge must come *after* an answer: fluent dodges often pass, but obvious ones are punished.
  3. One reason, case or number.
  4. Back to the big idea, if it fits naturally.

  At most 60–90 seconds, about 150–225 words at 150 wpm. No "great question" openers.
- **Don't accept a loaded premise:** correct it in one sentence, then answer.
- **"I don't know"** plus when and how you'll follow up beats a guess.
- **Bridge line** for questions outside the talk's scope: *"That's outside what I covered today; the short version is …, and I'm glad to go deeper after the session."*
- **Lawyers' line** for questions about the asker's own facts: *"I can't advise on your matter here, but let's talk after the session."* The seminar opens with the firm's "general information, not legal advice" wording.
- **Backup slides** for the two or three questions that need a chart or table go after the close (`data-kind="backup"`).
- Never invent facts in answers; use `[DATA: …]` placeholders as in the slides.

```markdown
## Objection 1: "Our smart meters already catch leaks."
Restate: Why listen at night when the meters already measure flow?
Answer: The meters show that a district is losing water; the sensors show which street. In the audit, [DATA: share] of the lost water came from leaks no meter had flagged.
Support: story 2: the meter showed a steady loss for months, and one night of listening found it.
Back: listen for small leaks every night. (spoken: about 60 s)
```

## 2. Rehearsal plan (`rehearsal-plan.md`)

- **At least three full run-throughs aloud, on different days** (P20): spaced practice beats cramming, and speaking aloud beats reading silently.
- **At least one in front of a listener,** ideally someone who doesn't know the topic, because insiders fill gaps the audience won't.
- **Record and time each run** with a phone recording, and in a reveal.js deck also with the rehearsal log (`L`, `live-features.md`); with Claude Slides, note the slide-change times by saying "next slide" aloud; offer coaching on any of them (`coaching.md`). After run 1, replace the estimated pace and slide seconds with measured ones. A run above 95% of the speaking budget means cutting, not speeding up.
- **Learn by heart:** the first 60 seconds, the transitions between sections, the last 60 seconds, and any legally sensitive wording (the `SAY` lines). The rest stays prompts.
- **Practise Q&A aloud:** have the listener ask the three hardest objections.
- **Nerves** (P24): they are common and respond to practice. Rehearsing in front of people is itself exposure; slow breathing with long exhales can calm. Never recommend power posing; don't promise that calling nerves "excitement" improves the talk.

```markdown
| Run | When | How | Focus |
|---|---|---|---|
| 1 | Mon | alone, aloud, recorded, log on | does it fit the budget? |
| 2 | Wed | alone, aloud, recorded | opening, transitions and close by heart |
| 3 | Fri | in front of a colleague from another team | clarity; Q&A drill on the 3 objections |
```

**Day before:**
- The deck on the laptop and on a USB stick, plus the PDF as a backup; a reveal.js deck's single `index.html` works offline; a Claude Slides deck needs a connection, so bring its downloaded .pptx or PDF too.
- Ask the venue about connectors, a clicker, screen ratio (16:9 or 4:3), Wi-Fi for polls, and whether you can use your own laptop.
- Poll room created and tested from a phone; join code and notice checked; the show-of-hands fallback ready.
- QR link opens on mobile data.
- For online talks: the platform tested, screen sharing of the browser window, the speaker view on a second screen, notifications off.
- One more timed run of the opening and the close.

**On the day:**
- Arrive early. Test the projector with the deck: extended display, the speaker view on the laptop, fullscreen on the projector.
- Read one slide from the back row and scan the QR code from there.
- Do not disturb on; notifications and other apps closed.
- Open the poll room. Reload the deck at slide 1 so the log starts clean.
- Water within reach.

**After the talk:**
- **Delete the poll room and its raw data;** keep only aggregates if anything.
- In a reveal.js deck, press `L` and save the log; save a recording if there is one.
- Offer coaching on the recording, and offer to note the talk in the speaker profile (`profiles.md`, with consent).

## 3. Handout

A version that reads on its own (P12), not a print of the slides.
- Keep the assertion headlines as section and paragraph heads; reading them alone should give the argument.
- Turn the notes into prose: full sentences, nothing that depends on a speaker being there.
- Include the key visuals with their alt text, the checklist or next steps, sources for every figure, and the image credits from `credits.md`.
- **No speaker notes** unless the speaker asks; the shared file goes to people the speaker never meets.
- For law firms, the firm's "general information, not legal advice" wording at the top.
- Copy `assets/handout/handout.html` into the talk folder as `handout.html` and write its body. Give it the deck's look with `python3 scripts/build_deck.py deck/ --handout handout.html` (the deck's colours, embedded faces, `lang` and title; never paste them by hand), then print: `python3 scripts/render.py handout.html --pdf handout.pdf`. For a Claude Slides deck, copy the `:root` block of `project/deck.css` between the handout's `deck:start` and `deck:end` marks instead, and its `deck.json` faces as `<link>`s in the head.
- Score it with the rubric's Reading dimension; reading time is words ÷ 200–250 wpm.
- If its link goes behind the QR code, the speaker hosts it (`live-features.md` §3).
