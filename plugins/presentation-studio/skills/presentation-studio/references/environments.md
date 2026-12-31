Read this at the start of a session when unsure what this environment can do, and whenever a step needs a tool, skill or connector that may be missing.

# Environments

The skill runs in Claude Code and in claude.ai. In claude.ai, skills need code execution turned on; without it no script runs, and the skill can only write the brief, storyline, script and extras.

**Claude Slides and design-system listings come with the Artifact tool.** Where it is present (claude.ai, and Claude Code where artifacts are enabled), its type listing shows whether the Slides type exists, and its listing of Design System artifacts shows the speaker's design systems and which one is marked default. Where it is absent, there is no Claude Slides and no artifact listing: the framework question offers the reveal.js deck and .pptx or Google Slides, and the design-system question lists only what the files hold. Check at intake, never assume (§3).

**The artifact tools differ by environment.** Some sessions have one `Artifact` tool with actions (`list`, `read`, `publish`); others have separate tools that do the same jobs (list types, list artifacts of a type, create from a type, read a file, upload or copy an asset, publish). This skill names the operation, sometimes with the one-tool form as an example. Use whichever tool in this session does that job, take its parameters from its own description, and never guess them. If no tool lists artifact types, there is no Claude Slides here.

**Rule: when a step falls back, say so in one line**, e.g. *"No browser in this sandbox, so I ran the static checks only; layout is unchecked."*

## 1. Each step, each environment

| Step | Claude Code | claude.ai | Fallback |
|---|---|---|---|
| Read the speaker's files | the local folder | uploads, Project files | ask for uploads |
| Profile and brand kit | the client's folder (`profiles.md`) | a file in the client's Project | ask; give a file to download |
| Find a design system | brand kit, `DESIGN.md` or tokens, .pptx template; Design System artifacts where the Artifact tool is present (`design-systems.md`) | uploads, Project files, Design System artifacts | the question still offers "none: the skill's styles" and "I'll give you a file or link" |
| Claude Slides | where the Artifact tool lists the Slides type; built and checked as `slides-artifact.md` says | the same | the reveal.js deck, saying Claude Slides isn't available here |
| Style preview | `build_deck.py --preview`, opened in a browser | the same, shown as an artifact | describe each direction in words |
| Build the reveal.js deck | `build_deck.py` → `deck/index.html` | the same; publish as an artifact plus a file to download | — |
| Render and check the reveal.js deck | `render.py` with a local Chromium-based browser (or `CHROME_PATH`), `check_deck.py --inpage`; the app's built-in browser pane if it has one | `render.py` if the sandbox has Chromium; otherwise `check_deck.py` and the speaker presses `C` | static checks only, gaps named (`checks.md` §3) |
| Check a Claude Slides deck | `preview_slides.py` with a local Chromium-based browser, `check_deck.py` on the folder holding the deck's `project/` (`checks.md` §6) | the type's own preview (`viewer.md`) or `preview_slides.py`, if the sandbox has Chromium | `check_deck.py` alone, and the speaker pages through the deck; say the layout is unchecked |
| PDF | `render.py --pdf`; Claude Slides' PDF download | `render.py` if Chromium; Claude Slides' PDF download; LibreOffice through the pptx skill for a .pptx | the speaker prints the reveal.js deck with `?print-pdf` |
| .pptx | the pptx skill; Claude Slides' .pptx download | the built-in pptx skill; Claude Slides' .pptx download | Claude Slides or the reveal.js deck plus PDF, saying a built .pptx needs the pptx skill |
| Check a .pptx | pptx skill thumbnails, `check_deck.py --pptx` (needs python-pptx) | the same, if LibreOffice and python-pptx are there | without LibreOffice: Quick Look on macOS (approximate), the reveal.js deck's renders, or a PDF exported by the speaker (`checks.md` §5) |
| Google Slides | google-workspace skill and a Drive connector | the same, if connected | upload the .pptx to Drive, open with Google Slides |
| Images | download after consent into `deck/img/`, credits recorded | links for the speaker to download and upload (the sandbox network may be closed) | placeholders |
| Polls | all four options; the own poll is deployed with wrangler | the three services; the own poll only if already deployed | show of hands |
| QR code | built into the reveal.js deck; `qr_svg.py` for Claude Slides and .pptx (needs node or the segno package) | the same | a QR image from the speaker's own browser (its share-as-QR feature makes it locally), or the URL as text |
| Video | HyperFrames if installed (suggested, never started unasked) | — | PowerPoint export instructions |
| Coaching audio | local transcription if installed | — | ask for a transcript |
| Coaching numbers | `pace.py` | `pace.py` in code execution | estimates from the transcript, labelled approximate |
| Proofreading | a language skill if installed | the same, if available | the self-check in `languages.md` |
| Save a profile | the client's folder, after a yes | a file to add to the client's Project | a file to download |

## 2. Other skills and tools

Nothing here is required for the core (brief → storyline → script → reveal.js deck → PDF → extras). Use what is installed; otherwise take the fallback and say so.

| Skill or tool | Used for | When it's missing |
|---|---|---|
| **pptx** (Anthropic) | .pptx output, client .pptx templates, reading and thumbnailing decks | Built into claude.ai; in Claude Code it comes with the desktop app, or install `document-skills` from `anthropics/skills`. Otherwise Claude Slides or the reveal.js deck, plus PDF. |
| **pdf** (Anthropic) | extracting from, combining or filling PDFs | Optional: PDFs come from `render.py`, and Claude reads PDFs natively. |
| **google-workspace** + a Drive connector | building in Google Slides | .pptx plus upload instructions (`formats.md` §6). |
| **`<language>-proofreader`** (e.g. czech-proofreader) | proofreading in that language | The self-check in `languages.md`, saying no dedicated proofreader was used. |
| **Design System** artifact type | listing the speaker's design systems and their default (`design-systems.md`) | brand kit, `DESIGN.md` or tokens, client template; "none" (the four directions) or "I'll give you a file or link". |
| **Slides** artifact type | Claude Slides, one of the two main frameworks (`formats.md` §8, `slides-artifact.md`) | the reveal.js deck. |
| python-pptx, pptxgenjs, defusedxml | `check_deck.py --pptx`; the pptx skill's own scripts | Installing one is a download: ask the speaker first, naming the package and its source (PyPI with pip, npm). On a no, `check_deck.py --pptx` says so and skips; review the thumbnails by eye and say what wasn't checked. |
| LibreOffice | .pptx thumbnails and PDF through the pptx skill | `checks.md` §5: Quick Look on macOS (`qlmanage -t` gives the first slide, `-p` a preview of all; fonts substituted, charts approximate), the reveal.js deck's renders, or a PDF the speaker exports from PowerPoint or Keynote. |
| fontTools | glyph coverage check | render a test line and look (`languages.md` §4). |
| veraPDF | PDF/UA check | say the PDF's tagging wasn't checked. |
| a Chromium-based browser | `render.py` | `checks.md` §3. |

### Optional add-ons

Nice to have, never needed, and most people won't have them. When one would help, suggest it in one line and never start it unasked. The own poll service (`assets/poll/`, a Cloudflare account) and local voice or transcription tools belong here too.

| Add-on | Used for | Without it |
|---|---|---|
| **deep-research** | deep topic research | Not needed at runtime. Ordinary web search covers most talks; for a deep topic, suggest it in one line. |
| **hyperframes** | video export | PowerPoint Record and Export to video, or a screen recorder (`live-features.md` §5). |
| **theme-factory** | extra style directions | the four directions in `style-directions.md`. |
| **dataviz** | chart form and colour | the chart rules in `slide-script.md` §3 and `check_deck.py`. |
| **product-shots** | covering client data in screenshots | mark the screenshot "check for client data before use". |

Interview-style co-authoring and poster skills aren't used: the intake and the deck cover them.

## 3. Known unknowns

Check these in each new environment before relying on them; each has a fallback.

| Unknown | How to tell | Fallback |
|---|---|---|
| Chromium in the claude.ai sandbox, for `render.py` | `render.py` exits with code 3 | `check_deck.py` plus `C` in the deck; say layout is unchecked |
| LibreOffice, for .pptx → PDF and thumbnails | the pptx skill reports it, or `soffice` isn't found | on macOS, Quick Look (approximate); the speaker exports a PDF from PowerPoint, Keynote or Google Slides; or the Slides artifact's PDF |
| pip and network (python-pptx, pptxgenjs, defusedxml, fontTools, image downloads) | an import fails; an install or a download fails | ask before installing anything (package and source); otherwise skip that check and say so; give links for the speaker to download images |
| Pop-ups for the reveal.js speaker view inside an artifact | `S` opens nothing | download `index.html` and present from a local browser |
| Speaker view from a local file (`file://`) in the speaker's browser | `S` on the venue machine | a Chromium-based browser, or serve the folder locally |
| The artifact size limit for a deck with inlined images | the publish is refused | compress photos and rebuild; or give the file only |
| Whether this environment has the Artifact tool at all | the tool is in the session's tool list | no Claude Slides, no artifact listings: the reveal.js deck; design systems from files only |
| Whether the account has the Slides artifact type | the artifact tools' listing of types | the reveal.js deck |
| Whether the speaker has Design System artifacts, and a default | the Artifact tool's listing of the Design System type; the listing names the default, or says the speaker chose none | design systems from files; the question still offers "none" and "a file or link" |
| Local transcription and its languages | the tool's own help | ask for a transcript (`coaching.md` §1) |
| Kokoro voice languages | HyperFrames' TTS documentation | the speaker's own narration |
