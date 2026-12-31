Read this before loading or saving a speaker profile or brand kit: at the start of any mode, at the Remember step, and after coaching.

# Speaker profiles and brand kits

Two kinds of file let the skill remember a speaker and an organisation's look across talks. Both are Markdown with YAML front matter, readable by people and by Claude in both apps. Templates: `assets/profile/speaker-profile.md` and `assets/profile/brand-kit.md`.

## 1. What each holds

**Speaker profile:** measured pace and its date, energy and humour, preferred slide density, how full the notes should be, strengths and what they're working on, a list of their stories (a title, one line, where used), past talks with scores, dated coaching notes, and preferences such as formats or poll service.

**Brand kit:** colours by role and the chart palette, fonts with their licences and files, logo files and rules, the .pptx template, the generated `brand.css`, and brand rules (disclaimer wording, imagery rules).

Most speakers need neither clients nor a brand kit: one profile is enough. When the speaker works for several organisations (a consultant, an agency), every file belongs to **exactly one client**, named in `client:` in the front matter; otherwise leave `client:` empty.

## 2. Where they're stored

**Claude Code:** in a folder the speaker picks the first time:

```
<store>/speakers/<speaker>.md
<store>/brand/brand-kit.md   brand.css   logo-*.svg   fonts/   <template>.pptx
```

With clients, one level more: `<store>/<client>/speakers/…` and `<store>/<client>/brand/…`.

- Recommend a folder in the speaker's own workspace; with clients, inside each client's workspace, so the client's material stays together and leaves with it.
- **Never the skill's folder:** updates replace it.
- **With clients, never a global config folder:** it mixes them.
- Remember the chosen path in the talk's `brief.md`, not in a global setting.

**claude.ai:** files don't last across chats. Give the file to download and ask the speaker to add it to a **Project** (one Project per client, when there are clients). Claude's general memory is not used for profiles, because it isn't separated by client.

## 3. Keeping clients apart (when there are clients)

- Load only the current client's folder or Project. If the client is unclear, ask before loading anything (`intake.md` §1).
- If files for another client turn up (in an upload or a shared folder), don't read them; say they were skipped.
- Nothing from one client's profile or brand kit appears in another client's talk: not their stories, colours, templates or past talks.

## 4. Consent

- Saving is a consent stop, also in a draft-first run.
- Show the **exact text** that will be written, as a diff against the current file (or the whole file when it's new), and save only after a yes.
- Set `updated:` and `consent:` to the date of that yes.
- The speaker can ask to see, change or delete any entry at any time.

```diff
 ## Style
-Pace (measured): 150 wpm · Energy: calm
+Pace (measured 2027-02-26, run 3): 142 wpm · Energy: calm, dry humour
 ## Strengths / To work on
+- To work on: the close trails off; learn the last line
```

## 5. What never goes in without explicit consent for that item

- Names of other clients, or of anyone outside the speaker's own organisation.
- Matters, cases, deals and their details.
- Unpublished figures.
- Content from recordings or transcripts beyond patterns ("rushes the close"), never what was said about a matter.

Stories are stored as a title and one neutral line ("a leak heard at night before it surfaced"), not the facts behind them.

## 6. Keeping them current

- **After a talk or rehearsal run:** offer to add the talk to *Past talks* (date, title, audience, length, score) and to update the measured pace.
- **After coaching:** offer to add dated coaching notes (strengths, the 1–3 priorities) and to replace "to work on" items the speaker has fixed.
- **After a new brand source:** offer to update the brand kit and regenerate `brand.css`.
- Keep the profile short enough to read in a minute: fold old coaching notes into the summary lines instead of letting them pile up.
