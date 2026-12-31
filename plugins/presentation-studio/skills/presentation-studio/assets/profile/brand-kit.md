---
type: brand-kit
client: example-firm                                       # EXAMPLE · exactly one client per file
source: brand manual v3 (PDF supplied by the client), 2026-12-01   # EXAMPLE · where each value comes from
updated: 2026-12-01                                        # EXAMPLE
consent: 2026-12-01                                        # EXAMPLE · date the speaker approved saving it
---
<!-- Template for presentation-studio. Every value below is a FICTIONAL EXAMPLE: replace or delete it.
     Store in <store>/<client>/brand/ with the logo, font and template files (Claude Code), or in that client's Project (claude.ai).
     See references/style-directions.md for turning this into brand.css. -->

# Example & Co. brand kit (example)

## Colours (hex · role · contrast on white)
- #14213D · darkest, for text (ink) · 16:1
- #4A5568 · secondary text · 7.5:1
- #1F5FA8 · primary (the field colour); text on it #FFFFFF (6.4:1)
- #FFFFFF · ground · #F3F5F8 second ground
- Charts, in order: #1F5FA8 · #8A5A00 · #5B6B7F · #2E7D5B · #7A3E8E · #808A96 (each ≥ 3:1 on white; check colour-blind distinctness with check_deck.py)

## Fonts
- Headings: Brand Serif (example name) · licence: web embedding allowed (licence file: fonts/LICENSE.txt) · files: fonts/BrandSerif-Bold.woff2
- Body: Brand Sans (example name) · licence: SIL Open Font License · files: fonts/BrandSans-Regular.woff2, fonts/BrandSans-Bold.woff2
- Fallbacks: Georgia (headings) · Arial (body)
- Glyph coverage checked for: en, cs (2026-12-01)

## Logo
- Files: logo-dark.svg (on light), logo-light.svg (on dark)
- Minimum width 120 px · clear space = logo height · title and close slides only

## Template
- example-template.pptx (for .pptx output); layouts: Title, Title and Content, Two Content, Section Header, Blank

## Generated
- brand.css (role tokens: --field #1F5FA8, --ink #14213D, --ground #FFFFFF; --font-head "Brand Serif", --font-body "Brand Sans"), generated 2026-12-01
- Direction: counsel; talk.json gets "brand_css": "brand/brand.css" and one "fonts" entry per font file, with its "family"

## Rules
- Disclaimer on the first and last slide and in the handout, exact wording: [QUOTE: the firm's approved disclaimer]
- No stock photos of people
- Poll service: Particify; DPA and processing-register entry are the firm's decision (status: [to confirm with the firm])
