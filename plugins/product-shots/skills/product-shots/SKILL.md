---
name: product-shots
description: >-
  Turns real app screenshots into framed, annotated marketing images with sensitive data covered:
  crop, solid redaction boxes, numbered callouts with a legend, an optional window bar, at 2x. Use
  for "make a product shot", "hero image from this screenshot", "annotate this screenshot", "hide
  client data in a screenshot", "screenshot na web", "začerni údaje na screenshotu". Not for taking
  the screenshot itself, diagrams or illustrations. Works on PNG or JPEG files; never logs in.
argument-hint: "screenshot [what the shot should prove]"
compatibility: Node 22.12+ and a Chromium-based browser (CHROME_PATH, Playwright's cache, or an installed Chrome).
---

# Product shots

Frames a screenshot so it proves one claim on a page: cropped to the part that matters, with
names and client details under solid boxes and up to four numbered callouts explained in a legend.

## Before you start

- The script is `${CLAUDE_SKILL_DIR}/scripts/frame.mjs` (outside Claude Code, the `scripts/`
  folder beside this SKILL.md; quote the path, it can contain spaces). `node
  "${CLAUDE_SKILL_DIR}/scripts/frame.mjs" --help` lists the options; read the source only if it fails.
- If `scripts/node_modules` is missing: `cd "${CLAUDE_SKILL_DIR}/scripts" && npm ci`.
- The browser is found through `CHROME_PATH`, Playwright's cache, or an installed Chrome or
  Chromium (macOS, Linux). Self-test: `npm test` in `scripts/` prints `OK`.
- **Best source: a demo project with made-up data.** Redaction is the fallback. Ask the user
  before framing a screenshot of a real client's workspace.

## Steps

1. **Get the screenshot** from the user (macOS: Cmd+Shift+4, then Space to grab one window) and
   ask what the shot should prove.
2. **Grid preview,** to read coordinates in source-image pixels:
   ```bash
   node "${CLAUDE_SKILL_DIR}/scripts/frame.mjs" in.png <scratchpad>/grid.png --grid
   ```
   Read `grid.png`. Add `--crop x,y,w,h` to zoom in on a busy area for more exact numbers.
3. **Render:**
   ```bash
   node "${CLAUDE_SKILL_DIR}/scripts/frame.mjs" in.png out.png --window \
     --crop 0,0,2800,520 \
     --redact 70,274,330,38 --redact 760,274,330,38 \
     --note 1720,162,"Waiting on the client is its own column, so nothing gets lost"
   ```
4. **Verify. This step is not optional.** Read `out.png` and look for any part of a name, email
   or client detail, including the tops or bottoms of letters peeking out of a box. First guesses
   are usually a few pixels off. To zoom in, render again with `--crop` around each covered area.
   Fix the boxes and re-render until nothing shows. Never hand over an image you have not checked.
5. **Deliver** the path. On a website, put the image in the site's assets folder (an Astro site
   converts it to WebP or AVIF at build) and write useful alt text next to it: what the shot
   proves, not "screenshot".

| Option | Use |
|---|---|
| `--redact x,y,w,h` | Solid box (repeatable). A box outside the image is an error, so a typo can't leave data visible. |
| `--note x,y,"text"` | A numbered callout at x,y plus a legend line under the shot (repeatable). A callout outside the shown area is an error. |
| `--crop x,y,w,h` | Show only this part; other coordinates stay in source pixels. |
| `--window` | A plain window bar with three dots and no URL, so no hostnames leak (`--chrome` still works). |
| `--width N` | Display width in CSS px, default 1200; the output is twice that. |
| `--bg`, `--accent` | Hex colours. The defaults are placeholder navy and orange; use the brand's own. |
| `--grid` | A labelled grid for reading coordinates. |

Output is `.png`, `.jpg` or `.webp`, by the file name; the source is never overwritten.

## Rules

- **Cover, never blur.** Cover names, emails, phone numbers, avatars, client and project names,
  issue titles that identify a client, instance URLs and hostnames, and tokens. Blur and
  pixelation can be reversed, so the script only draws solid boxes.
- **The user's brand leads.** The shot shows the work, not the vendor of the tool in it: crop out
  a big third-party logo or keep it small, never the focal point.
- **One idea per shot.** At most 3–4 callouts. Crop to the part that proves the claim the shot
  sits next to.

## After the job

If the user corrected the result, a step failed or this skill misfired, propose one line:
`YYYY-MM-DD: what happened → what the skill should do instead`. Leave out client names and
personal data. On the user's yes, append it to `${CLAUDE_PLUGIN_DATA}/learnings.md` (create
the file if needed). If that folder isn't available, show the line so the user can pass it on.
