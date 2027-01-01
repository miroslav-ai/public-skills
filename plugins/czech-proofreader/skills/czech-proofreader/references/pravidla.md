# Pravidla typografie – ČSN 01 6910 + úzus

## Obsah

- 1. Mezery – obecná pravidla
- 2. Nezlomitelná mezera (NBSP, `U+00A0`)
- 3. Uvozovky
- 4. Výpustek (…)
- 5. Pomlčka (—, –) a spojovník (-)
- 6. Datum
- 7. Čas
- 8. Číslice a čísla
- 9. Jednotky
- 10. Procenta vs. promile
- 11. Telefonní čísla
- 12. Číselné rozsahy
- 13. Adresy
- 14. Zkratky
- 15. Iniciály jmen
- 16. Závorky
- 17. Lomítka
- 18. Pomlčka v rozsahu vs. dialogu
- 19. Nadpisy
- 20. Konzistence
- Reference

Reference pro **typografické** chyby, které regex pre-scan zachytí jen
částečně. Doplnění o sémantické pravidlo, příklady a hraniční případy.

Pravidla seřazena podle frekvence výskytu v běžných právních textech.

---

## 1. Mezery – obecná pravidla

**Pravidlo:** Mezi slovy je vždy **právě jedna mezera**. Žádná před interpunkcí
(tečka, čárka, středník, dvojtečka, otazník, vykřičník), právě jedna za ní
(vyjma konce řádku/odstavce).

| Chybně | Správně |
|--------|---------|
| `slovo  ,druhé` | `slovo, druhé` |
| `den .další` | `den. Další` |
| `( text )` | `(text)` |
| `slovo  slovo` | `slovo slovo` |

**Výjimky:**
- Za nadpisem nepíšeme tečku (viz #19).
- V tabulkách / strukturovaném textu může být víc mezer pro vizuální zarovnání (ale lépe použít tabulátor / styl).

---

## 2. Nezlomitelná mezera (NBSP, `U+00A0`)

**Pravidlo:** Tam, kde by řádkový zlom způsobil, že na konci řádku zůstane
osamělý znak, používáme nezlomitelnou mezeru.

**Povinné použití:**
- Za jednopísmennou předložkou nebo spojkou: `v`, `k`, `s`, `u`, `o`, `z`, `a`, `i`.
  - `k_obědu`, `v_Praze`, `s_panem`, `a_to`
- Mezi číslem a jednotkou: `100_km`, `5_kg`, `2024_Kč`.
- Mezi dnem a měsícem: `1._ledna`, `15._3._2025`.
- Před zkratkou a iniciálou: `prof._Novák`, `J._Novák`.
- Uvnitř právní formy: `s._r._o.`, `a._s.`
- Před `%` (čte-li se „procent“): `20_%`.
- Před symbolem měny: `1000_Kč`, `1000_€`.

(_ = NBSP)

**Doporučené použití:**
- Před vlastním jménem po titulu: `Mgr._Jana_Nováková`.
- Mezi řádem tisíců: `1_000_000_Kč`.

**V plain textu** je NBSP neviditelné, takže pre-scan to označí jako 🔵 info.
**V .docx** ji jen zmiň jako 🔵 tip; do sledovaných změn nové nedávej
(`docx-sledovane-zmeny.md`).

---

## 3. Uvozovky

**Pravidlo:** V češtině používáme **dolní otevírací** „ a **horní zavírací**
“ – `„text“`. Ne anglické “text” ani rovné "text".

| Chybně | Správně |
|--------|---------|
| `"citace"` | `„citace“` |
| `'jednoslovní'` | `‚jednoslovní‘` |
| `"text 'vnořeně' dál"` | `„text ‚vnořeně‘ dál“` |

**Vnitřní uvozovky** v rámci citace: jednoduché `‚...‘` (české), ne `'...'`.

**HTML:** `&bdquo;` pro „ a `&ldquo;` pro “, případně přímo Unicode znaky.

**.docx:** zapínat "smart quotes" → autocorrect nebo přímo Unicode.

---

## 4. Výpustek (…)

**Pravidlo:** Tři tečky nepíšeme jako `...` (tři samostatné tečky), ale jako
**jeden znak** `…` (Unicode `U+2026`).

| Chybně | Správně |
|--------|---------|
| `nevím...` | `nevím…` |
| `Sed iste... non agit` | `Sed iste… non agit` |
| `....` (čtyři tečky) | `…` (jen tři) |

**Mezerování:**
- Na konci věty nebo po slově: `slovo…` (bez mezery před, bez tečky za).
- Místo vynechaného slova s mezerou z obou stran: `„Smlouva … zaniká.“`
- V dialogu jako trailing: `Možná… ale nevím.`

Nikdy `...` se čtyřmi a více tečkami – pre-scan to opraví na jeden `…`.

---

## 5. Pomlčka (—, –) a spojovník (-)

| Znak | Unicode | Použití |
|------|---------|---------|
| `-` (spojovník) | `U+002D` | složená slova: `česko-slovenský`, `e-mail`. Identifikátory: ISBN. Spojení s `-li`: `bude-li`. |
| `–` (en dash, pomlčka) | `U+2013` | rozsahy: `1990–2000`, `s._10–15`, `pondělí–pátek`. Větné pomlčky (větu od věty): `slovo – další věta`. |
| `—` (em dash) | `U+2014` | dlouhá větná pomlčka v české sazbě (vzácné, většinou stačí en dash). Ve formálním tisku. |
| `−` (minus) | `U+2212` | matematické znaménko: `−5 °C`, `5 − 3 = 2`. |

**Pravidlo:** Rozsahy **bez mezer**: `1990–2000`. Větné pomlčky **s mezerami**:
`slovo – další slovo`.

| Chybně | Správně |
|--------|---------|
| `1990-2000` | `1990–2000` |
| `s.10-15` | `s. 10–15` |
| `slovo - další` (větná) | `slovo – další` |
| `−5 stupňů` (jako pomlčka) | `–5 stupňů` _nebo_ `−5 stupňů` (jako minus) |

---

## 6. Datum

**Pravidlo:** Český formát `D._M._RRRR` – mezi den, měsíc a rok je tečka
a **nezlomitelná mezera**.

| Chybně | Správně |
|--------|---------|
| `1.1.2025` | `1. 1. 2025` |
| `15.3.2025` | `15. 3. 2025` |
| `01. 01. 2025` | `1. 1. 2025` (úvodní nula a mezery k sobě nepatří) |

**Dvoumístný tvar** `01.01.2025` (vždy dvě číslice, **bez mezer**) připouští ČSN
01 6910 v obchodní a úřední korespondenci (IJP). V běžném textu navrhni `1. 1.
2025` jako 🔵 nebo 🟡, ne jako jistou chybu, a nikdy ho neměň na `01. 01. 2025`.

**Rozsah celých dat** s mezerami kolem pomlčky: `1. 1. 2025 – 31. 12. 2025`.

**Alternativní formát ISO** (`2025-01-15`) – pro databáze, technické zápisy,
korespondenci s mezinárodním partnerem. **Nemíchejte v jednom dokumentu.**

**Měsíc slovem** – `1. ledna 2025`. Tečka a NBSP mezi dnem a měsícem,
mezi měsícem a rokem bez čárky.

---

## 7. Čas

`14:30`, `14.30` – obě varianty přípustné, dvojtečka je mezinárodní úzus,
tečka tradičně česká. **Nemíchejte v jednom dokumentu.**

`14:30:15` – hodiny:minuty:sekundy (tečka tady už ne, jen dvojtečka).

`14 h`, `14 hod.`, `14:00 hodin` – různé úrovně formálnosti. Mezi číslem
a jednotkou **NBSP**.

---

## 8. Číslice a čísla

**Tisíce** se oddělují **nezlomitelnou mezerou**, ne tečkou:

| Chybně | Správně |
|--------|---------|
| `1.000.000` | `1 000 000` |
| `10,000` (EN) | `10 000` (CZ) |

**Desetinná čárka**, ne tečka:

| Chybně (v běžném textu) | Správně |
|-------------------------|---------|
| `3.14` | `3,14` |
| `7.5 %` | `7,5 %` |

**Výjimky:** verze SW (`Python 3.14`), IP adresa, ISBN, datum ISO,
identifikátory – v technickém kontextu desetinná tečka **zůstává**.

**Měna** – `1000 Kč`, `1 000 Kč` (nad tisíc), `1 000 000 Kč`.
Symbol `Kč` jde **za** číslem s NBSP. Pro `€` je úzus stejný (CZ: `100 €`,
mezinárodně se měnový symbol píše před číslem: `€100`).

---

## 9. Jednotky

**Pravidlo:** Mezi číslem a jednotkou je **nezlomitelná mezera**.

| Chybně | Správně |
|--------|---------|
| `100km` | `100 km` |
| `5kg` | `5 kg` |
| `25°C` | `25 °C` |
| `100%v` | `100 % v` |
| `50ms` | `50 ms` |

**Stupně:** Mezi číslem a `°` **mezera**, mezi `°` a `C`/`F` **bez mezery**:
`25 °C`, `45 °F`. (Pre-scan to dělá správně.)

**Procenta:** dvě varianty (viz #2 a `anti-false-positive.md`):
- `20 %` (s mezerou) = „dvacet procent“
- `20%` (bez mezery) = „dvacetiprocentní“ (přídavné jméno)

Záleží na čtení. Pre-scan vždy nabídne `20 %` jako 🟡 warning a `auto_safe = false`.

---

## 10. Procenta vs. promile

`%` = procenta (`1/100`), `‰` = promile (`1/1000`).
Stejné pravidlo o mezeře jako u jiných jednotek.

`5 ‰` = pět promile (alkohol v krvi v právních textech).

---

## 11. Telefonní čísla

| Formát | Použití |
|--------|---------|
| `+420 123 456 789` | mezinárodní, oficiální dokumenty |
| `+420 123 456 789` | totéž, NBSP uvnitř |
| `123 456 789` | tuzemský |
| `123-456-789` | starší úzus, méně doporučované |
| `123/456 789` | _nepoužívat_, špatně čitelné |

Mezery oddělují trojice cifer; **nezlomitelné mezery**, aby se nezalomilo.

---

## 12. Číselné rozsahy

`1990–2000`, `s. 10–15`, `Praha–Brno` (s pomlčkou bez mezer).
`pondělí–pátek` (s pomlčkou bez mezer).
`5–10 km` (s pomlčkou).

**S mezerami**, je-li aspoň jedna strana víceslovná (IJP): `1. ledna – 31. prosince`,
`Praha – Karlovy Vary`, `1. 1. 2025 – 31. 12. 2025`.

---

## 13. Adresy

```
Jan Novák
Sokolovská 1234/56
180 00 Praha 8 – Libeň
```

- Jméno na zvláštní řádce.
- Číslo popisné/orientační odděleno lomítkem **bez mezer**: `1234/56`.
- PSČ **5 cifer s mezerou po třetí**: `180 00`.
- Část obce za **pomlčkou s mezerami**: `Praha 8 – Libeň`.

---

## 14. Zkratky

**Pravidlo:** Za zkratkou končící tečkou je **mezera** (kromě konce věty).
Mezi slovy zkratky složené z více slov je **NBSP**.

| Chybně | Správně |
|--------|---------|
| `s.r.o.` | `s. r. o.` (NBSP mezi) |
| `a.s.` | `a. s.` |
| `tzv.důležité` | `tzv. důležité` |
| `atd.) ` | `atd.)` (před závorkou bez mezery – to je obecné pravidlo, ne zkratka) |
| `Mgr.Novák` | `Mgr. Novák` |
| `čj.123` | `č. j. 123` (i `čj.` je přípustné; `pravnicka-typografie.md`) |

**Speciální zkratky:**
- `tj.` = to jest
- `tzv.` = tak zvaný
- `např.` = například
- `apod.` = a podobně
- `atd.` = a tak dále
- `aj.` = a jiné
- `resp.` = respektive
- `cca` (bez tečky, latinismus _circa_)
- `viz` (bez tečky, je to imperativ)

---

## 15. Iniciály jmen

`J. V. Novák` – iniciály oddělené tečkou + NBSP. Mezi iniciálami a příjmením
také NBSP.

| Chybně | Správně |
|--------|---------|
| `J.V.Novák` | `J. V. Novák` (s NBSP) |
| `Jan V. Novák` | `Jan V. Novák` |

---

## 16. Závorky

**Pravidlo:** Před `(` mezera, za `(` **bez** mezery. Před `)` **bez** mezery,
za `)` mezera (nebo interpunkce).

| Chybně | Správně |
|--------|---------|
| `text(text)` | `text (text)` |
| `text( text )` | `text (text)` |
| `( text )` | `(text)` |
| `text), jak` | `text), jak` ✓ |
| `text)text` | `text) text` |

**Vnořené závorky:** `(viz [Bláha, 2020])` – vnější kulaté, vnitřní hranaté.
V matematice / kódu naopak.

---

## 17. Lomítka

`/` mezi slovy **bez mezer**: `a/nebo`, `cena/výkon`, `2024/2025`.
Mezi delšími celky **s mezerami**: `dlouhý výraz / jiný výraz`.

V citaci data: `1. 1. 2025 / 14:30` (s mezerami u časového údaje).

---

## 18. Pomlčka v rozsahu vs. dialogu

**Rozsah:** `15–20 stran` – bez mezer.
**Dialog (v beletrii):** `— Pojď sem,` – em dash s mezerou na začátku.
**Větná pomlčka:** `Pamatuji si to – jako by to bylo včera.` – s mezerami.

V právním textu se em dash skoro nepoužívá; en dash s mezerami stačí.

---

## 19. Nadpisy

**Pravidlo:** Za nadpisem **se nepíše tečka**. Otazník a vykřičník zůstávají.

| Chybně | Správně |
|--------|---------|
| `# Úvod.` | `# Úvod` |
| `## Závěrečná ustanovení.` | `## Závěrečná ustanovení` |
| `### Smlouva o dílo.` | `### Smlouva o dílo` |

**Hierarchie:**
- Nejvyšší úroveň – `# Nadpis 1` (Heading 1 v .docx).
- Postupně níž – `## Nadpis 2`, `### Nadpis 3`.
- Nepřeskakovat úrovně (po `#` ne hned `###`).

**Velikosti písma:** sestupně, nikdy větší než nadpis vyšší úrovně.

---

## 20. Konzistence

Když v jednom dokumentu jsou **dvě správné varianty**, vyberte jednu a
držte ji. Příklady:

- Datum: `1. 1. 2025` _nebo_ `1. ledna 2025` – ne obojí.
- Čas: `14:30` _nebo_ `14.30` – ne obojí.
- Procenta: `20 %` _nebo_ `20%` – ale podle významu (*dvacet procent* × *dvacetiprocentní*), ne podle vzhledu.
- Iniciála/jméno: `J. Novák` _nebo_ `Jan Novák` – vyber rovinu formálnosti.
- Tučně / kurzívou pro zvýraznění: jeden způsob.

**Hlas nekonzistenci** jako 🟡 warning, ne jako chybu – sjednocení je rozhodnutí
uživatele.

---

## Reference

- **ČSN 01 6910:2014** – Úprava dokumentů zpracovaných textovými procesory.
- **Internetová jazyková příručka** (prirucka.ujc.cas.cz) – sekce „Pravopis“
  → „Typografie“.
- **Pravidla českého pravopisu** (Academia, poslední vydání) – kapitola
  „Typografie a interpunkce“.
