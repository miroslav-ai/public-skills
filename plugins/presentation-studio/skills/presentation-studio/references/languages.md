Read this whenever the talk isn't in English, has text in more than one language, or is about to be proofread.

# Languages

The skill works in any language. Language changes four things: typography, fonts, the word and pace numbers, and who proofreads.

## 1. Set the language

- Set `lang` in `talk.json` as a BCP 47 tag (`en`, `en-GB`, `cs`, `de-CH`). It becomes the page's `lang`, which screen readers, hyphenation and the checks rely on (P18, rubric A6).
- Mark passages in another language: `<span lang="en">…</span>` inside a Czech deck, so they are read and hyphenated correctly.
- Write notes, the handout and the Q&A prep in the talk's language unless the speaker asks otherwise.
- Right-to-left scripts and CJK: check that the deck's faces and layout handle right-to-left text, line breaking and the script before promising a deck, and count characters rather than words.

## 2. Typography by language

Defaults; the organisation's house style wins where it differs.

| | Quotes (inner) | Dashes | Numbers | Dates | %, units | Non-breaking spaces |
|---|---|---|---|---|---|---|
| **en** | “ ” (‘ ’); UK often ‘ ’ first | em dash unspaced (US) or spaced en dash (UK); en dash for ranges: 10–15 | 3.5 · 10,000 | US March 1, 2027 · UK 1 March 2027 | 10% · 10 km | number + unit |
| **cs** | „ “ (‚ ‘) | spaced en dash – ; ranges 10–15 unspaced | 3,5 · 10 000 (four digits may stay 1000) | 1. 3. 2027 · 1. března 2027 | 10 % (= ten per cent), 10% (= ten-per-cent, adjective) · 10 km | after one-letter prepositions and conjunctions **k, s, v, z, o, u, a, i**; number + unit; inside dates; § 5; č. 3 |
| **sk** | „ “ (‚ ‘) | spaced en dash – | 3,5 · 10 000 | 1. 3. 2027 · 1. marca 2027 | 10 % · 10 km | after **a, i, k, o, s, u, v, z**; number + unit; inside dates; § 5 |
| **de** | „ “ (‚ ‘); books also » «; Switzerland « » | spaced en dash – | 3,5 · 10.000 (spaces also allowed) | 01.03.2027 · 1. März 2027 | 10 % · 10 km | number + unit; z. B.; S. 5; § 5 |
| **pl** | „ ” (« ») | spaced en dash – | 3,5 · 10 000 | 1.03.2027 · 1 marca 2027 | 10% or 10 %, consistently · 10 km | after one-letter words **a, i, o, u, w, z**; number + unit |
| **fr** | « » with spaces inside (“ ”) | spaced en dash – or em dash | 3,5 · 10 000 (narrow space) | 1er mars 2027 · 01/03/2027 | 10 % · 10 km | inside « »; before : ; ! ? (narrow before ; ! ? in France; Swiss usage differs); number + unit |
| **es** | « » first, then “ ”, then ‘ ’; opening ¿ and ¡ | raya — for asides, attached to the aside | decimal comma in Spain, point in Mexico and much of Latin America; 10 000 for five digits and more | 1 de marzo de 2027 · 01/03/2027 | 10 % · 10 km | number + unit |
| **it** | « » or “ ” (‘ ’) | spaced en dash – | 3,5 · 10.000 | 1º marzo 2027 · 01/03/2027 | usually 10% · 10 km | number + unit |

In HTML a non-breaking space is `&nbsp;` (U+00A0) and the narrow one `&#8239;` (U+202F). PowerPoint and Google Slides keep U+00A0. The Czech and Slovak one-letter rule matters most on slides, where large type leaves few words per line; look for a stranded "a" or "v" at a line end in the renders (`checks.md` §2).

**`scripts/typeset.py`** applies part of this table to the text of `slides.html` before the build: `python3 scripts/typeset.py deck/slides.html --lang cs` shows the changes as a diff, and `--write` applies them; running it again changes nothing.
- **cs, sk:** non-breaking space after one-letter prepositions and conjunctions, between a number and its unit or %, inside thousands groups, and before a spaced dash (a spaced hyphen becomes an en dash); straight double quotes become „…“.
- **pl:** non-breaking space after one-letter words. **fr:** narrow no-break space before ; : ! ? and inside « ». **en:** curly quotes and apostrophes.

It leaves tags, attributes (alt text, `data-poll`), `<code>`, `<pre>`, `<svg>`, `<script>` and `<style>` alone. Dates, `§ 5`, `č. 3`, ranges and the other languages remain for the self-check in §6.

**Headlines are sentences,** so use sentence case in every language. English title case on a full sentence reads oddly, and Slavic languages never use it. German capitalises nouns as usual.

## 3. Hyphenation and line breaks

- `hyphens: auto` works only with the right `lang`, and browsers ship different hyphenation dictionaries, so confirm it in the renders.
- No automatic hyphenation in headlines. For long German or Czech compounds in a headline, place a soft hyphen (`&shy;`) at a sensible joint, or rephrase.

## 4. Fonts and glyph coverage

A font that lacks a character falls back to another face mid-word, which looks broken from the back row. Check every font used (the direction's or the brand's) against a test line in the language, including its quotation marks, dashes, `§`, `€` and the non-breaking spaces:

| Lang | Test line |
|---|---|
| cs | „Příliš žluťoučký kůň úpěl ďábelské ódy“ – 10 % · § 5 |
| sk | „Kŕdeľ šťastných ďateľov učí pri ústí Váhu mĺkveho koňa obhrýzať kôru a žrať čerstvé mäso.“ |
| de | „Zwölf Boxkämpfer jagen Viktor quer über den großen Sylter Deich.“ |
| pl | „Zażółć gęślą jaźń” – 3,5 % |
| fr | « Voix ambiguë d’un cœur qui, au zéphyr, préfère les jattes de kiwis » |
| es | ¿«Jovencillo emponzoñado de whisky»? ¡Qué figurota exhibe! |
| it | «Quel vituperabile xenofobo zelante assaggia il whisky ed esclama: alleluja!» à è é ì ò ù |
| en | “Quotes” ‘inside’ – — … € £ § × ≤ |

With fontTools installed (woff2 files also need brotli), compare each font's character map with the line. Otherwise put the line on a scratch slide, render it and look for boxes or a change of face.

## 5. Numbers that don't transfer

- **Word bands** in `talk-types.md` are English and approximate. Czech, German, Polish and Finnish words are longer, so a slide inside the band can still overflow; judge by characters, ideas per slide and the overflow check.
- **Speaking rate:** never apply English wpm bands to another language (P21). Languages trade syllable speed for information per syllable, so measure syllables per second or the speaker's own baseline and set `speaker_syl_per_s` once measured. Czech's only anchor is professional newsreaders at about 5.7 syllables/s; flag a sustained rate above about 6, with no evidence-based lower bound. Until a run is measured, slide timings in other languages are estimates, and the script says so.
- **Fillers:** `pace.py --lang` uses a list per language. The Czech markers (*jako*, *prostě*, *vlastně*, *takže*, *tak*) are also ordinary words, so counts need context. The German, French, Spanish and Polish lists are unverified compilations (research.md §7): present those counts as indicative.

## 6. Proofreading

- If a proofreader skill for the language is installed (for example `czech-proofreader`), hand it the slide text, notes, handout and Q&A prep, say they are presentation slides (non-breaking-space rules apply), and apply its corrections in `script.md` and `slides.html`, not in the generated files.
- Otherwise run this self-check and say in one line that no dedicated proofreader was used:
  - the language's quotation marks and apostrophes, no straight `"` or `'`;
  - dash or hyphen in the right place; ranges with an en dash;
  - non-breaking spaces per §2;
  - one decimal separator and one digit grouping, matching the audience's country;
  - dates and times in the language's format;
  - sentence case; full diacritics everywhere (never "Prilis zlutoucky");
  - the same terms across slides, notes and handout;
  - agreement in every headline (subject and verb, gender, case);
  - the `SAY` lines read aloud for rhythm.
