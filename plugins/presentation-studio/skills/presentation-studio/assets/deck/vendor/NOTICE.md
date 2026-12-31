# Third-party files

`build_deck.py` inlines these files into every built deck.

| File | Project | Version | Licence | Copyright |
|---|---|---|---|---|
| `reveal.js`, `reveal.css`, `reset.css` | reveal.js, https://revealjs.com | 6.0.2 | MIT (`reveal.LICENSE`) | Copyright (C) 2011-2026 Hakim El Hattab, http://hakim.se, and reveal.js contributors |
| `notes.js` | reveal.js notes plugin (`plugin/notes`), bundles marked | 6.0.2 | MIT (`reveal.LICENSE`); marked is MIT | as above; marked: Copyright (c) 2018+ MarkedJS, Copyright (c) 2011-2018 Christopher Jeffrey |
| `qrcode.js` | qrcode-generator, https://github.com/kazuhikoarase/qrcode-generator | 2.0.4 | MIT (header of `qrcode.js`) | Copyright (c) 2009 Kazuhiko Arase |

"QR Code" is a registered trademark of DENSO WAVE INCORPORATED.

## Fonts (`../fonts/`)

Each direction embeds only its own faces; a brand kit's fonts replace them. Files come unchanged from the npm packages `@fontsource-variable/<family>@5.3.0` (folder `files/`; Latin and Latin Extended subsets, declared under one family with their `unicode-range` in the direction CSS). The licence travels with each family as `OFL.txt` (the package's `LICENSE`).

| Folder | Family | Designer | Version | Source | Files | Licence |
|---|---|---|---|---|---|---|
| `archivo/` | Archivo (variable: width 62–125, weight 100–900) | Omnibus-Type | 5.3.0 | `@fontsource-variable/archivo@5.3.0` | `archivo-latin-wdth-normal.woff2`, `archivo-latin-ext-wdth-normal.woff2` | SIL OFL 1.1, Copyright 2020 The Archivo Project Authors |
| `atkinson-hyperlegible-next/` | Atkinson Hyperlegible Next (weight 200–800, roman and italic) | Braille Institute, Applied Design Works, Elliott Scott, Megan Eiswerth, Letters From Sweden | 5.3.0 | `@fontsource-variable/atkinson-hyperlegible-next@5.3.0` | `…-latin-wght-normal`, `…-latin-ext-wght-normal`, `…-latin-wght-italic`, `…-latin-ext-wght-italic` (`.woff2`) | SIL OFL 1.1, Copyright 2020-2024 The Atkinson Hyperlegible Next Project Authors |
| `atkinson-hyperlegible-mono/` | Atkinson Hyperlegible Mono (weight 200–800) | as above | 5.3.0 | `@fontsource-variable/atkinson-hyperlegible-mono@5.3.0` | `…-latin-wght-normal`, `…-latin-ext-wght-normal` (`.woff2`) | SIL OFL 1.1, Copyright 2020-2024 The Atkinson Hyperlegible Mono Project Authors |
| `besley/` | Besley (weight 400–900, roman and italic) | Owen Earl, indestructible type* | 5.3.0 | `@fontsource-variable/besley@5.3.0` | `besley-latin-wght-normal`, `besley-latin-ext-wght-normal`, `besley-latin-wght-italic`, `besley-latin-ext-wght-italic` (`.woff2`) | SIL OFL 1.1, Copyright 2020 The Besley Project Authors |
| `schibsted-grotesk/` | Schibsted Grotesk (weight 400–900) | Bakken & Bæck, Henrik Kongsvoll for Schibsted | 5.3.0 | `@fontsource-variable/schibsted-grotesk@5.3.0` | `schibsted-grotesk-latin-wght-normal.woff2`, `schibsted-grotesk-latin-ext-wght-normal.woff2` | SIL OFL 1.1, Copyright 2023 The Schibsted-Grotesk Project Authors |

The OFL allows embedding the fonts in a deck and redistributing them with the skill; the fonts may not be sold on their own.

## Local change to `notes.js`

The speaker view shows **time left**: the talk minutes (`slot_min − qa_min`, passed as the reveal config key `talkMinutes` by `build_deck.py`) minus the elapsed timer. It turns red when negative, and the timer's "click to reset" resets it too. Every changed spot is marked `/* presentation-studio: time left */`:

1. In the speaker-view HTML, after the pacing block: a `Time left` label and a `div.pacing.time-left` with hours, minutes and seconds spans (hidden until `talkMinutes` is set).
2. In `setupTimer()`: one `getConfig` call that reads `talkMinutes` and shows the block.
3. In `_updateTimer()`: three lines that display `talkMinutes − elapsed` with the existing `_displayTime()`.

When updating reveal.js, copy the new `plugin/notes/notes.js` and re-apply these three edits.
