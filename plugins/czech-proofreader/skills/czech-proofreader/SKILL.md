---
name: czech-proofreader
description: >-
  Korektura českého textu – pravopis, gramatika a typografie podle PČP, IJP a ČSN 01 6910 i obraty jako z AI; u .docx sledované změny. Použij, když uživatel dá konkrétní český text (v chatu nebo v souboru) a chce ho zkontrolovat: „zkontroluj“, „korektura“, „oprav chyby“, „pravopis“, „čárky“, „nezní to jako AI?“, „proofread this Czech text“. Korekturu .docx dělej tímto skillem, ne skillem docx. Nepoužívej pro obecné dotazy na češtinu bez textu, jiný jazyk, fact-checking ani přepis stylu.
compatibility: Skripty potřebují Python 3 a lxml (pip install python-docx).
---

# Korektura českého textu

Oprav chyby v pravopisu, gramatice a typografii (ČSN 01 6910), každou nejmenší možnou
změnou. **Korektura není přepis:** styl, volbu slov ani obsah neměň a nekomentuj, pokud
o to uživatel nestojí. Jeho soubor nikdy nepřepisuj, výsledek ulož jako
`<název>_opraveno.<přípona>`.

| Vstup | Postup |
|---|---|
| text v chatu do asi 5 000 znaků | oddíl 1, bez skriptů |
| `.txt`, `.md`; delší text z chatu (ulož ho do souboru přesně, jak je) | oddíl 2 |
| `.docx` | oddíl 3, sledované změny |
| `.pdf` | vytáhni text (skill `pdf`, jinak `pdftotext`); PDF opravit nejde, dej nálezy a nabídni opravený text |
| víc souborů | `scripts/scan_batch.py SLOŽKA/` pro přehled, pak soubor po souboru |

## 1. Text v chatu

Projdi text větu po větě podle oddílů 4 a 5 a rovnou odpověz podle oddílu 6. Nástroje,
skripty ani pracovní soubory nepotřebuješ. Opravený text opiš přesně: liší se od
originálu jen tím, co uvádíš v opravách.

## 2. Soubor .txt nebo .md

Stačí dvě volání. Opravy provádí skript, soubor sám nepřepisuj.

1. ```bash
   cat text.md; python3 "${CLAUDE_SKILL_DIR}/scripts/regex_scan.py" --file text.md --min-severity warning
   ```
   Skript vypíše, co opraví sám, očíslované položky k posouzení (i překlepy, které
   nezná slovník) a neznámá slova. Shodu, pády, většinu čárek a záměny existujících
   slov (*měly/měli, být/bít*) najdeš jen ty: čti každou větu, i titulek a popis v YAML
   hlavičce (zbytek hlavičky neměň).
2. Přijmi správné položky čísly a přidej vlastní nálezy; co opraví skript, neopisuj:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/apply_fixes.py" --input text.md --scan --accept-review 1,3 \
       --edits - --output text_opraveno.md <<'KONEC'
   [{"find": "ženy přišli", "replace": "ženy přišly"}]
   KONEC
   ```
   `find` musí být v originálu jen jednou: přidej okolní slova, `"line": N` nebo
   `"nth": N`. Tvoje položka má přednost před skriptem; `replace` stejné jako `find`
   nechá místo beze změny (citace, identifikátor). Skript nakonec vypíše přeskočené
   položky a co v opraveném souboru zbývá. Chybí-li něco, spusť příkaz znovu s doplněným
   seznamem; jinou kontrolu nedělej.

Dlouhý soubor čti po částech. Není-li složka zapisovatelná, ulož výsledek tam, kam
prostředí dává výstupy (claude.ai: `/mnt/user-data/outputs`). `${CLAUDE_SKILL_DIR}` je
složka s tímto SKILL.md.

## 3. Soubor .docx

Výsledek jsou sledované změny ve Wordu, čistá kopie (`--mode clean`) jen na požádání.
Používej tento skript, ne skill `docx`. Potřebuje `lxml` (`pip install python-docx`).

1. ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/docx_redline.py" scan smlouva.docx --text
   ```
2. ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/docx_redline.py" apply smlouva.docx --scan --accept-review 1,3 \
       - -o smlouva_opraveno.docx <<'KONEC'
   [{"p": "document:10", "find": "rozhodnutí které", "replace": "rozhodnutí, které"}]
   KONEC
   ```

Platí totéž co v oddílu 2, jen místo `"line"` je `"p"` z výpisu. Skript ověří, že
přijetím změn vznikne opravený text a odmítnutím originál, jinak soubor neuloží.
Nezlomitelné mezery do změn nepřidávej. Komentáře, značky ve výpisu (`␣ ▣ ⇥ ↵ ⟦…⟧`)
a dokument, který už změny obsahuje: `references/docx-sledovane-zmeny.md`.

## 4. Co hledat

**Gramatika**
- shoda přísudku s podmětem i přes vloženou větu (*ženy, které čekaly*; *strany se
  dohodly*; *práva vznikla*, ale *práva a povinnosti vznikly*; *vedení rozhodlo*);
  několikanásobný podmět: s mužským životným *-i*, jinak *-y*; *-a* jen u samých
  středních rodů v množném čísle (*auta a letadla stála*, ale *auta a jízdní kolo stály*),
- čárky: vedlejší věta **z obou stran** (*Smlouva, kterou jsme podepsali, je neplatná*),
  před *že, aby, který, jak, kdo, kdy*, před důsledkovým a odporovacím *a* (*a proto,
  a přesto*), kolem vsuvky a přístavku; ne v *to ale nejde*,
- pády: *za Vaši nabídku* × *o Vaší nabídce*; *dejte mi* × *zajímá mě*, 3. a 6. pád *mně*;
  *viděl ji* × *dal jí*; *s sebou* (vzít) × *sebou* (trhnout),
- oslovení 5. pádem včetně titulu a křestního jména (*pane doktore, Petře*); cizí příjmení
  jen k rozhodnutí,
- *bychom, byste, abychom, kdybyste*; *kdyby ses, aby sis*,
- příklonka na druhém místě (*že se termín posouvá*).

**Pravopis:** *i/y*, *s-/z-/vz-*, *bě/bje*, *mě/mně*, zdvojené souhlásky, *ú/ů*, délky,
překlepy, záměny (*zhlédnout/shlédnout, tip/typ, proto/pro to*); velká písmena (*Krajský
soud v Brně*, ale *občanský zákoník, jižní Čechy, pondělí, leden*, funkce malým).

**Typografie:** `1. 1. 2027`; `12 500,50 Kč`, `2 000 Kč` (ne `,-`); `20 % zákazníků` ×
`20% sleva`; „české uvozovky“; `9–17 hodin`, `2025–2027`, věta – vsuvka – věta; `§ 5`,
`č. 89/2012 Sb.`; `10 kg`; mezera po interpunkci, ne před ní; bez tečky za nadpisem.
V celém dokumentu stejně: formát data a času, *Vy/vy*, názvy.

**Stopy AI** („Pojďme se ponořit“, „hraje klíčovou roli“, „V dnešní době“, „Nejde jen
o…, ale o…“, „Výsledek?“, „Doufám, že vám to pomůže“, pomlčka „ — “) nejsou chyby: uveď
je zvlášť. Ptá-li se uživatel právě na ně, načti `references/ai-stopy.md` a za přehled přidej
druhou verzi textu bez nich, označenou jako návrh; opravený text i tak obsahuje jen opravy chyb.

## 5. Co není chyba

- čísla článků a kapitol (`čl. 3.2`), verze, IP adresy, ISBN, telefony, spisové značky
  a čísla jednací: neměň je ani nekomentuj,
- `9.30` i `9:30`, `Korunní 15B`,
- *jakýkoli/jakýkoliv*, *mohou/můžou*, *e-mail/email*, *Vy/vy* (jen nejednotnost),
- *Ahoj Petře* bez čárky (ale *Dobrý den, pane Nováku* s čárkou),
- čárka před celou spojkou, ne uvnitř (*i když, jen pokud, místo aby, právě když*),
- citace a přímá řeč včetně hovorových tvarů, cizojazyčné pasáže, kód, URL,
- styl (trpný rod, dlouhá souvětí).

Kde nevíš, zda jde o záměr (jméno, citace, identifikátor), neopravuj potichu a dej to
k rozhodnutí. Nejistý nález ověř grepem v `references/anti-false-positive.md` nebo v tabulce níže.

## 6. Odpověď

Řiď se přáním: „jen opravený text“ je blok kódu a nejvýš jedna věta. Jinak v tomto
pořadí, prázdné body vynech:

1. **Jedna věta:** co v textu převažovalo. Počet oprav uváděj jen ze skriptu, sám je
   nepočítej. Když text chyby nemá, řekni to a text neopakuj.
2. **Opravený text** z chatu v bloku kódu, bez zvýraznění. U věcí k rozhodnutí v něm použij
   variantu, kterou doporučuješ. Náhrady za stopy AI do něj nedávej. Text uložený
   v souboru už do odpovědi nevypisuj.
3. **Opravy:** každé pravidlo jednou, všechny jeho výskyty v jednom řádku:

   | Opraveno | Proč |
   |---|---|
   | `výsledky, které`, `tvrdí, že` | čárka před vedlejší větou |
   | `stoly zůstali` → `zůstaly`, `ženy čekali` → `čekaly` | shoda s podmětem |

   U 1–3 oprav stačí věty. U dlouhého dokumentu přidej místo (`čl. 3`, `ř. 12`).
4. **K rozhodnutí:** co je nejisté, co jsi zvolil/a a kdy to vrátit.
5. **Stopy AI:** obrat a prostší náhrada, jako nabídka. Netvrď, že text psala AI.
6. **K obsahu:** jen rozpor přímo v textu (den nesedí s datem, dva různé údaje), nejvýš dva.
   Neopravuj ho. Právní ani jiné věcné rady nepřidávej.
7. **Soubor** předej dřív, než napíšeš odpověď, a řekni, kolik oprav v něm je. Celý přehled
   patří do poslední zprávy.

„Jen hrubé chyby“: v obou voláních `--min-severity error`. Přísná sazečská kontrola:
`info`, včetně nezlomitelných mezer.

## Reference (jen když je potřeba; hledej v nich grepem)

| Soubor `references/…` | Obsah |
|---|---|
| `pravopis-gramatika.md`, `gramatika-pokrocila.md` | pravopis, shoda, čárky; složitá souvětí, vazby, kalky |
| `pravidla.md` | typografie podle ČSN 01 6910 |
| `pravnicka-typografie.md` | smlouvy a podání: §, Sb., sp. zn., zkratky zákonů, označení stran |
| `emaily-korespondence.md`, `web-marketing.md`, `bibliografie-citace.md` | dopisy; web a newslettery; citace a literatura |
| `anti-false-positive.md`, `ai-stopy.md`, `docx-sledovane-zmeny.md` | falešné poplachy; stopy AI; .docx podrobně |

## Po práci

Pokud uživatel výsledek opravil, některý krok selhal nebo se skill spustil
zbytečně, navrhni jeden řádek: `RRRR-MM-DD: co se stalo → co má skill dělat
jinak`. Bez jmen klientů a osobních údajů. Když uživatel souhlasí, připiš ho
do `${CLAUDE_PLUGIN_DATA}/learnings.md` (soubor případně vytvoř). Pokud ta
složka není k dispozici, ukaž řádek uživateli, ať ho předá dál.
