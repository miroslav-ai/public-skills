---
name: czech-proofreader
description: >-
  Korektura českého textu – pravopis, gramatika a typografie podle PČP, IJP a ČSN 01 6910 i obraty jako z AI; u .docx sledované změny. Použij, když uživatel dá konkrétní český text (v chatu nebo v souboru) a chce ho zkontrolovat: „zkontroluj“, „korektura“, „oprav chyby“, „pravopis“, „čárky“, „nezní to jako AI?“, „proofread this Czech text“. Korekturu .docx dělej tímto skillem, ne skillem docx. Nepoužívej pro obecné dotazy na češtinu bez textu, jiný jazyk, fact-checking ani přepis stylu.
compatibility: Skripty potřebují Python 3 a lxml (pip install python-docx).
---

# Korektura českého textu

Kombinuje **deterministický pre-scan** (regex: typografie a mechanické chyby,
nikdy si nevymyslí pravidlo) s **tvojí sémantickou kontrolou** (i/y, shoda,
čárky, pády, vokativ – tam je většina skutečných chyb). Kontroluješ tři roviny:
typografii (ČSN 01 6910), pravopis a gramatiku.

Dvě zásady, ze kterých vychází celý postup:

- **Opravený soubor vzniká skriptem z opravného seznamu, ne přepsáním textu.**
  Uživatel tak dostane přesně to, co je v reportu, nic navíc, a v .docx se
  nerozbijí obrázky, odkazy, pole ani formátování.
- **Korektura není přepis.** Stylistické návrhy uveď zvlášť jako volitelné;
  do opraveného textu dávej jen opravy chyb.

## Před začátkem

Skripty spouštěj jako `"${CLAUDE_SKILL_DIR}/scripts/…"`. Pokud
`${CLAUDE_SKILL_DIR}` není nahrazené cestou (mimo Claude Code), dosaď složku,
ve které je tento SKILL.md. V příkazech z referencí dosaď za
`${CLAUDE_SKILL_DIR}` tutéž cestu. Cesty `references/…` jsou vzhledem k ní. Skripty
potřebují Python 3 a `lxml` (instaluje se s `python-docx`; chybí-li:
`pip install python-docx`).

---

## 0. Podle vstupu zvol cestu

| Vstup | Výchozí výstup | Postup |
|---|---|---|
| Krátký text v chatu (e-mail, pár odstavců, do ~1 500 znaků) | report + opravený text v bloku kódu | oddíl 1 |
| Delší text v chatu, `.txt`, `.md` | report; opravený soubor, pokud o něj uživatel žádá (jinak ho nabídni) | oddíl 2 |
| `.docx` | report; na požádání opravený dokument se **sledovanými změnami** | oddíl 3 |
| `.pdf` | text vytáhni skillem `pdf`, je-li k dispozici (jinak `pdftotext`); PDF opravit nejde – dej report a nabídni opravený text | oddíl 2 bez kroku 5 |
| Víc souborů | `scripts/scan_batch.py SLOŽKA/` pro přehled, pak soubor po souboru | oddíl 2 / oddíl 3 |

Originál uživatele nikdy neměň – pracuj na kopii a výsledek pojmenuj
`<název>_opraveno.<přípona>`.

---

## 1. Rychlá cesta – krátký text v chatu

Stačí dvě volání nástroje: soubor zapiš heredocem v tomtéž příkazu, který
spouští skript. Oddělovač v uvozovkách (`<<'KONEC_TEXTU'`) zaručí, že shell
text nezmění – uvozovky ani apostrofy nevadí. Pracovní soubory patří do
vlastní dočasné složky (scratchpad, je-li k dispozici; jinak ji vytvoř
`mktemp`), ne do složky uživatele.

1. **Uložení a pre-scan** jedním příkazem (text uživatele vlož beze změny):
   ```bash
   cd "$(mktemp -d "${TMPDIR:-/tmp}/korektura.XXXX")" && pwd
   cat > vstup.txt <<'KONEC_TEXTU'
   …text…
   KONEC_TEXTU
   python3 "${CLAUDE_SKILL_DIR}/scripts/regex_scan.py" --file vstup.txt --min-severity warning \
       --edits-out edits.json
   ```
   Nejdřív vypíše očíslované položky k posouzení (s kontextem), pak nálezy
   a blok „Stopy AI“ (oddíl 4, poslední odstavec).
2. **Sémantická kontrola** podle oddílu 4 – tady najdeš většinu chyb. Pre-scan
   chytí typografii, kondicionál, *mě/mně* po předložce, časté překlepy
   (*vyjímka, zapoměl*) a část chybějících čárek před *že, který, aby,
   protože…*, ale ne chybnou shodu přísudku, *i/y*, pád zájmena ani čárky
   u vsuvek a přístavků.
3. **Filtr** podle oddílu 5. Referenci otevři, jen když si u konkrétního nálezu
   nejsi jistý/á – a stačí v ní vyhledat (grep) dané pravidlo, nemusíš ji
   číst celou.
4. **Opravy a opravený text** jedním příkazem. Do `moje.json` zapiš vlastní
   nálezy (formát jako v oddílu 2, krok 4; `find` je text z originálu, ne už
   opravený). Položky k posouzení, které jsou chyba, nepřepisuj – přijmi je
   čísly z výpisu pre-scanu (`--accept-review 2,5`, nebo `all`):
   ```bash
   cd <složka vypsaná v kroku 1>
   cat > moje.json <<'KONEC_JSON'
   [{"find": "ženy přišli", "replace": "ženy přišly", "reason": "shoda přísudku s podmětem"}]
   KONEC_JSON
   python3 "${CLAUDE_SKILL_DIR}/scripts/apply_fixes.py" --input vstup.txt \
       --edits edits.json --edits moje.json --accept-review <čísla z výpisu> --changes
   ```
   Vypíše tabulku oprav a pod ní opravený text. Nepřepisuj text ručně –
   snadno by se do něj dostala změna, která v reportu není. Když pre-scan
   nic nenašel a ty taky ne, tenhle krok vynech a napiš, že text je v pořádku.
5. **Výstup** podle oddílu 6: souhrn, nálezy, opravený text v bloku kódu,
   stopy AI, body k rozhodnutí.

Nenačítej celé reference u krátkého textu „pro jistotu“ – jsou dlouhé a odpověď
se tím jen zdrží.

---

## 2. Soubor .txt / .md (nebo dlouhý text z chatu)

1. Zkopíruj vstup do dočasné pracovní složky (jako v oddílu 1). Výsledek
   `<název>_opraveno.<přípona>` pak ulož vedle originálu (Claude Code, Cowork),
   na claude.ai do výstupní složky (`/mnt/user-data/outputs`).
2. Pre-scan s opravným seznamem:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/regex_scan.py" --file <název>.md --min-severity warning \
       --edits-out edits.json
   ```
   `edits.json` má dvě části: `"edits"` (mechanické opravy, které jsou
   skoro vždy správně) a `"review"` (nálezy k posouzení: procenta, desetinná
   tečka, vokativ, rozsah čísel, zdvojené slovo, chybějící čárka, dlouhá pomlčka…). Projdi i `"edits"` a položku,
   která v kontextu nesedí (citace, cizojazyčná pasáž, identifikátor),
   z `edits.json` smaž.
3. Přečti celý text a proveď sémantickou kontrolu (oddíl 4); v referenci pro
   daný typ textu (tabulka na konci) vyhledej (grep) pravidla pro to, co
   v textu je – celou ji čti jen u dlouhého dokumentu daného typu. YAML front
   matter: `title` a `description` čte uživatel, zkontroluj je; klíče, slug,
   data a cesty neměň.
4. **Vlastní opravný seznam** zapiš do druhého souboru, např. `moje.json`
   (do `edits.json` vlastní nálezy nepiš, jen z něj mažeš nevhodné položky):
   - položky z `"review"`, které jsou chyba, přijmi v kroku 5 čísly
     (`--accept-review 2,5`, čísla vypsal pre-scan); jen položku s jiným
     `"replace"` zkopíruj do `moje.json` a uprav,
   - přidej vlastní nálezy: `{"find": "ženy přišli pozdě", "replace": "ženy přišly pozdě", "reason": "shoda přísudku s podmětem ženského rodu"}`.
     `find` musí být v textu jednoznačný – přidej pár slov kontextu, nebo
     `"line": N` (číslo řádku), případně `"nth": N`. Položky z pre-scanu
     nesou `"offset"` (pozice znaku od začátku textu) – ten neměň.
5. Aplikuj a zkontroluj:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/apply_fixes.py" --input <název>.md \
       --edits edits.json --edits moje.json --accept-review <čísla z výpisu> \
       --output <název>_opraveno.md --changes
   python3 "${CLAUDE_SKILL_DIR}/scripts/regex_scan.py" --file <název>_opraveno.md --min-severity warning --no-ai
   ```
   `--changes` vypíše tabulku provedených oprav (podklad pro report). Skript
   vypíše i přeskočené položky s důvodem (nenalezeno, nejednoznačné,
   překryv) – vyřeš je, neignoruj. Druhý scan má ukázat jen to, co jsi
   vědomě ponechal/a.

---

## 3. Soubor .docx – sledované změny

Načti `references/docx-sledovane-zmeny.md` a postupuj podle něj: výpis
odstavců, pre-scan, sémantická kontrola, vlastní opravný seznam a `apply`
se sledovanými změnami (čistá kopie jen na požádání). Na korekturu .docx
používej `scripts/docx_redline.py`, ne obecný skill `docx`: ten neumí
pre-scan ani kontrolu integrity dokumentu.

---

## 4. Sémantická kontrola – co regex neumí

**Typografie:** tečka za nadpisem, konzistence v celém dokumentu (formát data
a času, Vy/vy, pomlčky, zvýrazňování), `×` místo `x` u násobení, `−` pro
minus. Poměr a měřítko s mezerami (`1 : 50 000`, `2 : 3`), skóre a čas bez
mezer (`2:1`, `23:59`). Celé částky `2 000 Kč`; `,-` se spojovníkem je chyba,
`,–` s pomlčkou jen zastaralý zápis (nanejvýš 🔵).

**Pravopis:** i/y po obojetných souhláskách (vč. *f*: *fyzika*), mě/mně
(3. a 6. pád jen *mně*: *o mně*), předpony s-/z-/vz-, bě/bje, vě/vje,
zdvojené souhlásky, přejatá slova, zaměňovaná slova (tip/typ).

**Gramatika:**
- shoda přísudku s podmětem (*ženy přišly*, *města stála*, *děti šly*), u několikanásobného podmětu podle hierarchie rodů,
- čárky: vedlejší věty z obou stran (i před *kdo, co, který, že, aby*),
  vsuvky a přístavky, poměr odporovací a důsledkový před *a*,
- pády zájmen a přívlastků (*přijměte Vaši nabídku* – 4. p. × *o Vaší
  nabídce* – 6. p.),
- vokativ v oslovení (*pane Nováku*); u jasně českého příjmení je
  nominativ chyba, u cizího jména jen upozornění,
- velká písmena (funkce malým, oficiální názvy velkým; *občanský zákoník*
  malým),
- kondicionál (*bychom, byste, abychom, kdybychom*),
- slovosled příklonek: *se, si, mi, ti, ho, jsem, bych…* stojí na druhém
  místě ve větě (*že se termín posouvá*, ne *že termín se posouvá*).

**Podle typu dokumentu** dopiš kontrolu z odpovídající reference (tabulka
níže) – u smlouvy např. § odkazy, Sb., sp. zn., označení stran. U krátkého
textu z chatu v referenci jen vyhledej (grep) konkrétní pravidlo.

**Stopy AI:** obraty, které čtenáři připisují strojově psanému textu
(„Pojďme se ponořit“, „hraje klíčovou roli“, dlouhá pomlčka „ — “, „Doufám,
že vám to pomůže“). Pre-scan (i `docx_redline.py scan`) je vypíše zvlášť
s verdiktem. Nejsou to chyby: do opraveného textu je nedávej, uveď je ve
výstupu zvlášť a nabídni úpravu. Výjimka je dlouhá pomlčka s mezerami: ta je
i mezi položkami k posouzení jako typografie (`pomlcka`, „ – “) – přijmi ji,
pokud nejde o dialog nebo záměrný styl.
Čeho si všimni sám/sama (stejnorodé odstavce, shrnutí na konci každého,
nic konkrétního) a jak to podat: `references/ai-stopy.md`.

---

## 5. Nejčastější falešné poplachy – nehlas je

- čísla článků, bodů a kapitol (`čl. 3.2`, `2.1` na začátku odstavce),
  verze (`Python 3.14`), IP adresy, ISBN, telefonní čísla, čísla jednací
  (formát určuje úřad – neměň ho),
- čas `9.30` i `9:30` je správně – hlas jen nekonzistenci v dokumentu,
- čísla domů a označení budov (`Korunní 15B`, `budova C2`),
- přípustné varianty: *jakýkoli/jakýkoliv*, *mohou/můžou* (hovorové, ne chyba),
  *e-mail/email*, *Vy/vy* (obojí správně; *Vy* je v dopise zdvořilejší –
  hlas jen nekonzistenci, jednotné malé *vy* v obchodním dopise nanejvýš
  jako 🔵 tip), *20% sleva*
  (přídavné jméno) vs. *20 % zákazníků*,
- *Ahoj Petře* (čárka po jednoslovném pozdravu je volitelná) – na rozdíl
  od *Dobrý den, pane Nováku* (povinná),
- čárka před spojkou za vytýkacím slovem nebo v ustáleném spojení (*přišel,
  právě když…*, *i když*, *jen pokud*, *místo aby*, *ne že by*, *samozřejmě
  že*) a *který* jako určení, ne vedlejší věta (*kdo kterou práci dělá*),
- citace, přímá řeč, cizojazyčné pasáže, kód, URL, e-maily,
- stylistika (pasivum, dlouhá souvětí) – není chyba; nanejvýš volitelný tip.

Celý seznam s rozhodovacím stromem je v `references/anti-false-positive.md` –
přečti ho u dokumentů delších než asi strana nebo když si u nálezu nejsi
jistý/á. Když nevíš, zda jde o záměr (cizí jméno, citace, identifikátor),
zeptej se nebo nález uveď jako 🟡 s otázkou – nikdy ho neopravuj potichu.

---

## 6. Výstup

1. **Souhrn** (1–3 věty): kolik chyb a jakých (typografie / pravopis /
   gramatika), co je nejdůležitější opravit.
2. **Nálezy** – u 4 a více tabulka seřazená podle pořadí v textu, u 1–3 stačí věty:

   | Kde | Závažnost | Kategorie | Nalezeno | Správně | Pravidlo |
   |---:|:---:|---|---|---|---|
   | 3 | 🔴 | gramatika | `výsledky které` | `výsledky, které` | Čárka před vedlejší větou |
   | 5 | 🟡 | vokativ | `pane Smith` | `pane Smithe` | Cizí jméno – oprav, jen pokud ho chceš skloňovat |

   🔴 jistá chyba · 🟡 pravděpodobná chyba nebo věc k rozhodnutí · 🔵 doporučení.
   **Bez emoji** (když je prostředí nepovoluje) piš *Chyba / Ověřit / Tip*.
   Závažnost určuješ ty podle toho, jak jistá chyba je v tomto textu –
   „warning“ z pre-scanu znamená jen, že regex nevidí kontext (vokativ
   u jasně českého příjmení je 🔴, u cizího 🟡).
   **Kde:** u krátkého textu v chatu piš místo čísla řádku „oslovení“,
   „1. odstavec“, „závěr“; u .docx číslování dokumentu („čl. 3“, „bod 4.2“,
   „nadpis čl. 5“) – pozor, „odst.“ má ve smlouvě právní význam, takže pro
   `document:10` piš raději „10. odstavec dokumentu“. U 30+ nálezů přidej přehled po kategoriích.
3. **Opravený text** (text z chatu): v bloku kódu, aby šel zkopírovat. Obsahuje
   opravy z tabulky; u 🟡 položek použij doporučenou variantu (u cizího jména
   jí může být i ponechání beze změny) a v bodu 5 napiš, co jsi zvolil/a.
   🔵 tipy ani stopy AI do něj nedávej.
4. **Stopy AI** (jen když je pre-scan nebo čtení našlo): věta s verdiktem,
   tabulka *Kde · Obrat · Návrh*, nabídka úpravy. Nepiš, že text napsala AI.
5. **K rozhodnutí:** 🟡 položky s jasnou volbou („pokud jde o cizí jméno,
   ponech; jinak *Smithe*“).
6. **Postřehy k obsahu** (nepovinné, max. 2–3 body): věcné nesrovnalosti,
   kterých sis všiml/a (chybějící IČO, datum v minulosti, odkaz na
   neexistující přílohu). Neopravuj je – korektura je jazyková.
7. **Soubory** předej nástrojem, kterým prostředí předává soubory uživateli,
   a v chatu řekni, co v nich je (sledované změny / čistá kopie, počet oprav,
   co zůstalo k rozhodnutí).

**Přísnost.** Výchozí je `--min-severity warning` (bez tipů na nezlomitelné
mezery). Chce-li uživatel přísnou nebo sazečskou kontrolu, použij `info`
a nezlomitelné mezery zmiň; chce-li „jen hrubé chyby“, použij `error`
a vynech 🔵.

---

## Speciální situace

- **Uživatel se ptá na pravidlo** u svého textu: odpověz s příklady; existuje-li
  víc přípustných variant, uveď všechny.
- **Čeština + angličtina:** české pasáže podle českých pravidel, anglické podle
  anglických (uvozovky, desetinná tečka) – upozorni na rozdíl, neopravuj je
  na české.
- **Nejednoznačné případy:** uveď preferovanou variantu a že alternativa je
  rovněž správná; za chybu ji neoznačuj.

---

## Pravidla

- Originál uživatele nikdy neměň; výsledek je `<název>_opraveno.<přípona>`.
- Opravený text i soubor vzniká skriptem z opravného seznamu, nikdy ručním
  přepsáním.
- Korektura není přepis: stylistické návrhy jen zvlášť a volitelně.
- Co je nejisté (cizí jméno, citace, identifikátor), neopravuj potichu:
  zeptej se nebo to dej jako 🟡.
- Do sledovaných změn nedávej nové nezlomitelné mezery.

## Reference – načítej podle potřeby

| Soubor | Kdy |
|---|---|
| `references/docx-sledovane-zmeny.md` | vstup je `.docx` (oddíl 3) |
| `references/anti-false-positive.md` | dokumenty delší než ~1 strana; nejistý nález |
| `references/pravidla.md` | typografie (ČSN 01 6910): mezery, uvozovky, pomlčky, čísla, data |
| `references/pravopis-gramatika.md` | i/y, mě/mně, předpony, shoda, čárky, kondicionál, vokativ |
| `references/gramatika-pokrocila.md` | delší texty se složitými souvětími: hierarchie rodů, vsuvky, vazby, svůj/jeho, anglické kalky |
| `references/pravnicka-typografie.md` | smlouvy, podání, rozhodnutí: §, Sb., sp. zn., č. j., zkratky zákonů, označení stran |
| `references/emaily-korespondence.md` | e-maily a dopisy: oslovení, pozdravy, podpis, struktura |
| `references/web-marketing.md` | web, newsletter, sociální sítě: nadpisy, HTML entity, CTA |
| `references/bibliografie-citace.md` | odborné texty: ČSN ISO 690, citace, seznam literatury |
| `references/ai-stopy.md` | pre-scan hlásí „Stopy AI“; uživatel chce, aby text nepůsobil strojově |

## Skripty

| Skript | K čemu |
|---|---|
| `scripts/regex_scan.py` | pre-scan textu (typografie, kondicionál, *mě/mně*, časté překlepy, část čárek) a stopy AI (`--no-ai` je vypne); `--edits-out` zapíše opravný seznam; `--list-categories` |
| `scripts/apply_fixes.py` | aplikuje opravné seznamy na .txt/.md; `--accept-review 2,5` přijme položky k posouzení; `--changes` vypíše tabulku oprav |
| `scripts/docx_redline.py` | .docx: `extract`, `scan`, `apply` (sledované změny nebo `--mode clean`, komentáře, kontrola integrity) |
| `scripts/scan_batch.py` | přehled nálezů pro celou složku |

## Zdroje pravidel

- ČSN 01 6910:2014 – Úprava dokumentů zpracovaných textovými procesory
- Pravidla českého pravopisu (Academia)
- Internetová jazyková příručka ÚJČ AV ČR (prirucka.ujc.cas.cz)
- Akademická příručka českého jazyka (Academia, 2014)

## Po práci

Pokud uživatel výsledek opravil, některý krok selhal nebo se skill spustil
zbytečně, navrhni jeden řádek: `RRRR-MM-DD: co se stalo → co má skill dělat
jinak`. Bez jmen klientů a osobních údajů. Když uživatel souhlasí, připiš ho
do `${CLAUDE_PLUGIN_DATA}/learnings.md` (soubor případně vytvoř). Pokud ta
složka není k dispozici, ukaž řádek uživateli, ať ho předá dál.
