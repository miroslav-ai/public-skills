Read this at step 6 of new-talk mode (live features), and whenever the speaker asks about the speaker view, the timer, a QR code, polls, interactive elements or a video.

# Live features

What exists depends on the framework chosen at intake (`intake.md` §3). The presenter view is on by default; the QR code is on when there's a handout; polls, interactive elements (motion level lively) and video are chosen per talk.

| Feature | reveal.js deck | Claude Slides | .pptx / Google Slides |
|---|---|---|---|
| Presenter view with notes | `S`: current and next slide, notes (§1) | present mode in the browser; notes held per slide and readable by anyone with the link (`slides-artifact.md`) | the app's own presenter view |
| Time left and per-slide pacing | yes (§1) | no: a timer on the lectern or a phone | PowerPoint's elapsed timer |
| Rehearsal log | `L` (§2) | no: say "next slide" aloud in rehearsal (`coaching.md`) | no |
| QR code | built in from `qr_url` (§3) | an SVG from `scripts/qr_svg.py`, placed as an image | an image from `scripts/qr_svg.py` |
| Polls | all options; own-poll results shown in the deck (§4) | a join slide with QR for any service; results in the service's own window | a join slide, or the vendor's add-in |
| Interactive elements (lively) | clickable and clicker-stepped (§6) | click-step versions and self-running embeds; nothing takes a pointer (§6) | builds only |
| Motion | every level (`design-craft.md` §11) | every level | close to calm |
| Works offline | yes, one file | no: present from a connected laptop; the PDF is the backup | yes |
| Video export | HyperFrames or a screen recording (§5) | a screen recording, or PowerPoint from the .pptx download | PowerPoint Record and Export |

## Contents

1. Presenter view and timer (reveal.js deck)
2. The rehearsal log (reveal.js deck)
3. QR code
4. Polls
5. Video
6. Interactive elements (lively)

## 1. Presenter view and timer (reveal.js deck)

| Key | What it does |
|---|---|
| `S` | Speaker view: current and next slide, notes, elapsed time, **time left** (`slot_min − qa_min` minus elapsed) and per-slide pacing from `data-timing` |
| `C` | Check overlay: outlines overflow, text below the size floor and low contrast, and lists them |
| `L` | Downloads the rehearsal log |
| `B` or `.` | Blank screen |
| `F` | Fullscreen |

- The speaker view opens in a second window, so allow pop-ups for the deck. With a projector, set the displays to *extend* (not mirror), put the audience window on the projector and keep the speaker view on the laptop.
- Time left counts down the speaking budget, so Q&A keeps its minutes. When behind, skip the slides marked skippable in the script (`Skip: yes`), never the close.
- Workshops: `<div class="timer" data-minutes="10"></div>` on an exercise slide counts down while the slide is shown.
- Ignite and PechaKucha: `autoslide_s` in `talk.json` advances every 15 or 20 seconds.
- Try all of this on the machine and display used on the day (`extras.md`, day-before checklist).

## 2. The rehearsal log (reveal.js deck)

- Each run: reload the deck, start at slide 1, give the whole talk aloud, press `L` at the end. Name the file `rehearsal-<yyyy-mm-dd>-run<n>.json` and keep it in the talk folder.
- It records only slide ids and change times (`deck-format.md`), and is also kept in the browser's local storage.
- It lines slides up with the recording in coaching (`pace.py --log`, `coaching.md`). After the first run, replace the estimated `speaker_wpm` and the slide seconds with measured ones.

## 3. QR code

- Point it at a link the speaker controls: their website, or a SharePoint, OneDrive or Google Drive share of the handout PDF. In the reveal.js deck, set `qr_url` in `talk.json`, or `data-url` on one `<div class="qr">`. For Claude Slides, a .pptx or print, draw it locally with `scripts/qr_svg.py` and place the SVG as an image.
- Until the link arrives, leave `qr_url` as `null`; the slide shows "QR: link to come". Never invent a URL.
- **No link shorteners:** they track every scan and break when the service closes. If the URL is long, a short path on the speaker's own domain gives a cleaner code.
- Keep the URL readable as text under the code, for people without a camera app, for the PDF and for the recording.
- The sharing settings are the speaker's decision, including the firm's policy on external links and expiry. Test the link on a phone on mobile data (not the office network) and scan the code from the back row at the tech check.
- Never use an online QR generator: some track scans or redirect through their own servers.
- For material that isn't confidential, an alternative is a claude.ai artifact (the handout) whose link the speaker shares. Publishing it is a consent stop.

## 4. Polls

### 4.1 Choose per talk

The speaker chooses among four options for each talk; a show of hands is always the fallback. Prices and terms as checked on 1 Dec 2026; recheck before recommending a paid plan.

| Option | Cost | Where answers are stored | Fits when |
|---|---|---|---|
| **Particify** (list first for law-firm clients) | free web service; paid only for an organisation's own instance | Germany; guests are pseudonymous | professional audiences who want EU storage at no cost |
| **Slido** | free Basic up to 100 participants; paid annual or one-off event plans, prices vary by source | AWS in Ireland and Germany; some US subprocessors under SCCs/DPF; DPA available | the client already uses it; PowerPoint and Google Slides add-ins |
| **Mentimeter** | free tier with participant limits (recently changed); paid from about €12–15 a month, billed annually | Swedish company; hosting region to confirm from its DPA | the audience already knows it |
| **Own poll** on the client's Cloudflare | Cloudflare free tier (100,000 requests a day); one deploy per client, then a new poll per question | the client's own account, EU storage; no names, sign-ins or IP addresses kept; deleted automatically after 7 days (1–30), or at once after the talk | no third party may see the data, and results should show inside the deck; needs the client's Cloudflare account and a one-time deploy |
| **Show of hands** | free | nowhere | small rooms, no Wi-Fi, or any doubt |

A service the client already pays for (Wooclap, for instance: free Starter, Pro about €25 a month, EU or US hosting) is fine too.

### 4.2 Setting it up

- **Particify, Slido, Mentimeter:** write the questions and the join slide; the speaker creates the room (about 5 minutes), sets it to anonymous without sign-in with results hidden until revealed, and gives you the join link and code. Then rebuild. You never sign in to the service.
- **Own poll:** deployed once per client into the client's own Cloudflare account, following `assets/poll/README.md` (the firm's IT person, or Claude Code with wrangler after the firm has logged in). Deploying is a consent stop. For each question, prepare the create command from the README (multiple choice only, 2–6 options; voter page in `en` or `cs`); the speaker or IT person runs it with the admin token, which you never handle, and gives you `join_url` and `results_url`. The reveal.js deck then shows the results live; with Claude Slides, show `results_url` in a second browser tab. In claude.ai, use it only if it is already deployed.
- **Show of hands:** `"service": "hands"`; `talk.js` shows the options for the room to vote on by hand.

```html
<section id="s02" data-kind="poll" data-timing="150" data-poll='{
  "service": "particify", "question": "Where does most of a town's lost water go?",
  "options": ["Burst mains", "Small hidden leaks", "Meter errors", "Unbilled use"],
  "join_url": "https://…", "code": "…",
  "notice": "Anonymous · no sign-in · stored by Particify in Germany · deleted after the event"}'>
```

### 4.3 Poll design (P22)

- Ask questions that need thought: a prediction, a judgement or a self-assessment. Recall questions work as recaps after the content, not as openers.
- For a discussion question, aim for 35–70% right on the first vote.
- Follow every poll with discussion or a reveal and 30–90 seconds of explanation; polls help most when people justify their answers.
- Hide results until after a revote; show opinion polls once voting closes. Seeing the histogram makes people switch to the majority.
- Plan 2–4 polls per 45–60 minutes, with at most one full vote–discuss–revote cycle (4–6 minutes).
- Give every poll a show-of-hands fallback, in case the network fails.
- In rooms under about 15 people use hands or cards: a "1 person voted B" result can single someone out.
- At client seminars: closed questions only, never free text or word clouds, because open text can capture names, health data or case details.
- Put a one-line notice on the join slide: what is collected, where it's stored, when it's deleted.
- Delete the poll room and its raw data after the event, and keep only aggregates (`extras.md`, after the talk).
- Poll text never contains client names or confidential content (gate G2).

### 4.4 Data protection

Not legal advice, and the skill says so. A poll is anonymous only if nobody can reasonably identify the respondents; services may log IP addresses, which can be personal data. Whether the firm needs a data processing agreement with the vendor or an entry in its record of processing is **the firm's decision**: name the question, don't answer it. For professional audiences prefer EU hosting and a vendor that offers a DPA.

## 5. Video

- **HyperFrames installed** (Claude Code): suggest it in one line with a ready brief, and never start it unasked:
  ```
  Ready for /hyperframes: render talks/2027-03-01-night-leaks/deck/index.html to MP4 at 1920×1080; slide durations from rehearsal-2027-02-26-run3.json; narration from the speaker's recording narration.m4a; English captions from the narration; keep the "AI-generated" label on s12; a chapter at each section.
  ```
  Narration is the speaker's own recording by preference. Local Kokoro TTS is the alternative, labelled "synthetic voice" on screen; it doesn't cover Czech or German, so check its language list first.
- **Otherwise,** from the .pptx (built, or downloaded from Claude Slides): PowerPoint › Record (narration and timings per slide), then File › Export › Create a Video. Or record either deck with a screen recorder while presenting; that keeps its motion.
- Every video gets captions (P18). Synthetic voices and AI-generated images are labelled. Long recordings such as webinars get chapters of under about 6 minutes.

## 6. Interactive elements (lively)

At the lively motion level, a few moments in the talk can be interactive. Choose them in the slide script (`slide-script.md`), by the rules in `design-craft.md` §11.5: each serves the goal, steps with a clicker, has a still version for the PDF, and counts as one of the talk's changes of state (P22).

- **reveal.js deck** (`deck-format.md`): hotspots, a quiz reveal, a mini calculator, an interactive chart toggle and a details layer. Each advances with the clicker's "next"; the speaker may also click them.
- **Claude Slides** (`slides-artifact.md`): nothing on a slide takes a pointer or typing. A quiz reveal and hotspots become click steps; a calculator shows prepared cases step by step; a chart toggle becomes two click steps on the same chart; a small embed can run on its own (an animated mechanism).
- **Live polls** are the interactive element for the whole room in both frameworks (§4).
- A .pptx or Google Slides master has builds only: show the same moments as appear-builds, or move the interaction off the slides (a show of hands, cards).

