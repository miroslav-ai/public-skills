# Právnická typografie

> **NBSP a .docx:** pravidla níže říkají, kam patří nezlomitelná mezera (␣).
> Do sledovaných změn ji nevkládej, Word ji ukáže jako změnu bez viditelného
> rozdílu. V reportu ji uveď jako 🔵 tip, nebo ji oprav, jen když uživatel chce
> sazečskou úpravu.

## Obsah

- 1. Paragrafy (§)
- 2. Sbírka zákonů (Sb.)
- 3. Spisové značky a č. j.
- 4. Označování stran ve smlouvě
- 5. Latinismy v právních textech
- 6. České právnické zkratky
- 7. Zavedené názvy zákonů (zkratky bez tečky)
- 8. Citace judikátů
- 9. Citace mezinárodního práva
- 10. Označování stran v podání
- 11. Velká písmena v právních termínech
- 12. Číselné označení v právním textu
- 13. Hraniční případy
- Reference

Reference pro **právní texty** – smlouvy, podání, žaloby, rozhodnutí,
právní analýzy, memoranda. Doplňuje obecná typografická pravidla
o specifika právního stylu, citace předpisů, judikatury a latinských
výrazů.

---

## 1. Paragrafy (§)

**Pravidlo:** Mezi symbol `§` a číslo paragrafu **nezlomitelná mezera**.

| Chybně | Správně |
|--------|---------|
| `§123` | `§ 123` |
| `§ .123` | `§ 123` |
| `§123/2024` | `§ 123/2024` |

**Více paragrafů – výčet:**
- `§§ 100 až 110` (NBSP mezi § a 100 i mezi 110 a koncem).
- `§ 100 odst. 1, § 101 odst. 2` (každý § samostatně).
- `§ 100–110` (s pomlčkou bez mezer pro rozsah).

**Postupně podřízené části:**
- `§ 123 odst. 3 písm. a) bod 2`
- Mezi `odst.`/`písm.`/`čl.` a číslem **NBSP**.
- Mezi tečkou a dalším slovem **mezera**.

| Chybně | Správně |
|--------|---------|
| `§ 123 odst.3` | `§ 123 odst. 3` |
| `písm.a)` | `písm. a)` |
| `čl.5` | `čl. 5` |

**Pre-scan kategorie `pravni_paragraf` a `pravni_zkratky` – auto-safe**, oprav.

---

## 2. Sbírka zákonů (Sb.)

**Pravidlo:** Mezi číslo zákona a `Sb.` **NBSP**.

| Chybně | Správně |
|--------|---------|
| `262/2006Sb.` | `262/2006 Sb.` |
| `89/2012 Sb` (bez tečky) | `89/2012 Sb.` |
| `Sbírka zákonů 89/2012` | `89/2012 Sb.` (úsporný) _nebo_ `zákon č. 89/2012 Sb.` |

**Kompletní citace zákona:**

```
zákon č. 262/2006 Sb., zákoník práce, ve znění pozdějších předpisů
```

**Prvky:**
- `zákon č.` – vždy s NBSP, mezi `č.` a číslem také NBSP.
- Číslo zákona + lomítko + rok bez mezer: `262/2006`.
- Mezera + `Sb.`
- Čárka + krátké jméno zákona (kurzívou nebo bez, podle úzu).
- Čárka + `ve znění pozdějších předpisů` (často jen `, v.z.p.p.` v poznámkách).

**Speciální sbírky:**
- `1/1993 Sb.` – Ústava ČR.
- `2/1993 Sb.` – Listina základních práv a svobod (LZPS).
- `89/2012 Sb.` – občanský zákoník (NOZ).
- `90/2012 Sb.` – zákon o obchodních korporacích (ZOK).
- `40/2009 Sb.` – trestní zákoník (TZ).
- `99/1963 Sb.` – občanský soudní řád (OSŘ).
- `141/1961 Sb.` – trestní řád (TŘ).
- `500/2004 Sb.` – správní řád (SŘ).

---

## 3. Spisové značky a č. j.

**Pravidlo:** Mezi slova ve spisové značce **NBSP**.

| Soud | Vzor spisové značky |
|------|---------------------|
| Nejvyšší soud | `30 Cdo 1234/2024` |
| Nejvyšší správní soud | `4 Afs 123/2024-78` |
| Ústavní soud | `Pl. ÚS 12/24`, `IV. ÚS 1234/24` |
| Vrchní soud | `5 Cmo 12/2024` |
| Krajský soud | `12 Co 345/2024` |
| Okresní soud | `5 C 123/2024` |

**Struktura:**
- Senát + senátní označení (Cdo, Afs, ÚS, Co, C, T, …) + číslo + lomítko + rok.
- Případně + spojovník + číslo listu: `4 Afs 123/2024-78`.

**Chybně psané:**
- `30Cdo123/2024` (bez mezer) → `30 Cdo 123/2024`.
- `30 Cdo/2024` (chybí číslo) → uveď chybu, neopravuj automaticky.

**Pre-scan kategorie `pravni_judikatura` – auto-safe** pro standardní vzory.
Méně časté senáty (Tcu, Tpjn) jsou v detektoru zachyceny také.

**Č. j. (číslo jednací):**

| Chybně | Správně |
|--------|---------|
| `č.j.` | `č. j.` |
| `čj.` | `č. j.` (preferovaně) _nebo_ `čj.` (zkratka přípustná) |
| `čj. 123-2024-MS` | `č. j. 123/2024-MS` (mezera + lomítko) |

---

## 4. Označování stran ve smlouvě

**Pravidlo:** První zmínka strany **s plnou identifikací**; další zmínky
**kratším výrazem v uvozovkách**.

**Vzor pro s.r.o.:**

```
1. AgiLawyer s. r. o.,
   IČO 12345678, DIČ CZ12345678,
   se sídlem Václavské náměstí 1, 110 00 Praha 1,
   zapsaná v obchodním rejstříku vedeném Městským soudem v Praze, sp. zn. C 12345,
   zastoupená Mgr. Janem Novákem, jednatelem
   (dále jen „Strana 1“ nebo „Klient“)
```

**Klíčové prvky:**
- Plná obchodní firma (s `s. r. o.` rozdělenou mezerami).
- IČO osm číslic bez mezer; DIČ `CZ` + 8–10 číslic bez mezer.
- Sídlo s plnou adresou.
- Zápis v rejstříku se spisovou značkou.
- Zastoupení – kdo jedná, v jakém postavení.
- Zkrácený název v uvozovkách: „Strana 1“ / „Prodávající“ / „Klient“.

**Vzor pro fyzickou osobu (OSVČ):**

```
2. Jan Novák,
   datum narození 1. 1. 1980,
   bytem Karlova 5, 110 00 Praha 1,
   IČO 87654321 (podnikající jako OSVČ),
   (dále jen „Strana 2“ nebo „Zhotovitel“)
```

**Pozor na:**
- `s. r. o.`, `a. s.` – vždy s NBSP mezi jednotlivá písmena (pravidla.md #14).
- IČO bez mezer; DIČ s prefixem `CZ` bez mezery.
- Adresa: PSČ s mezerou po třetí číslici.
- Sídlo: `se sídlem` ne `s sídlem`.

---

## 5. Latinismy v právních textech

**Pravidlo:** Latinské výrazy **kurzívou**, bez tečky za nimi (pokud nejsou
na konci věty).

| Latinismus | Význam | Pozn. |
|-----------|--------|-------|
| _ad hoc_ | k tomuto účelu | bez kurzívy se píše také, ale tradičně kurzívou |
| _de facto_ | ve skutečnosti | |
| _de iure_ / _de jure_ | podle práva | obě varianty |
| _ex lege_ | ze zákona | |
| _ex officio_ | z úřední povinnosti | |
| _in dubio pro reo_ | v pochybnostech ve prospěch obviněného | TŘ |
| _ius soli_ | právo území (státoob.) | |
| _ius sanguinis_ | právo krve (státoob.) | |
| _ipso facto_ | tím samotným | |
| _lex specialis_ | zvláštní zákon | |
| _lex generalis_ | obecný zákon | |
| _mutatis mutandis_ | s patřičnými změnami | |
| _nullum crimen sine lege_ | žádný trestný čin bez zákona | TZ |
| _pacta sunt servanda_ | smlouvy se mají dodržovat | NOZ |
| _per analogiam_ | podle analogie | |
| _per se_ | sám/sama o sobě | |
| _pro forma_ | pro formu, formálně | |
| _ratione materiae_ | věcná příslušnost | |
| _ratione personae_ | osobní příslušnost | |
| _ratione temporis_ | časová příslušnost | |
| _res iudicata_ | věc rozhodnutá | |
| _sui generis_ | svého druhu | |
| _ultima ratio_ | poslední možnost | |
| _vacatio legis_ | doba do účinnosti zákona | |

**Hraniční případy:** některé latinismy zlidověly natolik, že se kurzíva
vynechává (`ad hoc`, `de facto`). Sjednoť v jednom dokumentu.

---

## 6. České právnické zkratky

Časté zkratky používané v právním textu – všechny **s mezerou** za tečkou:

| Zkratka | Význam |
|---------|--------|
| `čl.` | článek |
| `odst.` | odstavec |
| `písm.` | písmeno |
| `bod` | bod (bez tečky, není to zkratka) |
| `věta první` | věta první (bez zkratky) |
| `pododst.` | pododstavec |
| `§` | paragraf |
| `Sb.` | Sbírka zákonů |
| `Sb. m. s.` | Sbírka mezinárodních smluv |
| `Ú. l.` | Úřední list (před rokem 1968) |
| `příl.` | příloha |
| `pozn.` | poznámka |
| `pozn. p. č.` | poznámka pod čarou číslo |
| `kniha` | (bez zkratky) |
| `díl` | (bez zkratky) |
| `hlava` | (bez zkratky) |
| `část` | (bez zkratky) |
| `oddíl` | (bez zkratky) |
| `nález` | nález (bez zkratky) – _u ÚS_ |
| `rozs.` | rozsudek |
| `usn.` | usnesení |
| `r.` | rozhodnutí |
| `z.` | zákon (jen v poznámkách / citacích) |
| `v.z.p.p.` | ve znění pozdějších předpisů (zkráceně) |
| `t.č.` | tohoto čísla _nebo_ toho času (kontext) |
| `čj.` / `č. j.` | číslo jednací |
| `sp. zn.` | spisová značka |
| `t. r.` | toho roku |

**Pre-scan kategorie `pravni_zkratky`** zachytí typické chyby (`č.j.`,
`odst.3`); ostatní zkratky se kontrolují sémanticky.

---

## 7. Zavedené názvy zákonů (zkratky bez tečky)

Některé předpisy se citují **zkráceným názvem** – používají se bez tečky,
jakoby byly vlastním názvem:

| Zkratka | Plný název |
|---------|-----------|
| **NOZ** | nový občanský zákoník (zákon č. 89/2012 Sb.) |
| **ZOK** | zákon o obchodních korporacích (zákon č. 90/2012 Sb.) |
| **TZ** | trestní zákoník (zákon č. 40/2009 Sb.) |
| **TŘ** | trestní řád (zákon č. 141/1961 Sb.) |
| **OZ** | (zrušený) občanský zákoník (zákon č. 40/1964 Sb.) |
| **OSŘ** | občanský soudní řád (zákon č. 99/1963 Sb.) |
| **SŘ** | správní řád (zákon č. 500/2004 Sb.) |
| **SŘS** | soudní řád správní (zákon č. 150/2002 Sb.) |
| **ZP** | zákoník práce (zákon č. 262/2006 Sb.) |
| **AML** | zákon o boji proti praní špinavých peněz (zákon č. 253/2008 Sb.) |
| **ZOOÚ** | (zrušený) zákon o ochraně osobních údajů |
| **GDPR** | nařízení EU 2016/679 |
| **ZoU** | zákon o účetnictví (zákon č. 563/1991 Sb.) |
| **AZ** | autorský zákon (zákon č. 121/2000 Sb.) |
| **ZVZ** | zákon o veřejných zakázkách (zákon č. 134/2016 Sb.) |
| **EŘ** | exekuční řád (zákon č. 120/2001 Sb.) |
| **IZ** | insolvenční zákon (zákon č. 182/2006 Sb.) |
| **ZSŘ** | zákon o střetu zájmů |
| **ZP** | _někdy_ zákon o pozemních komunikacích – kolize zkratek, raději rozepiš |

**Pravidlo:** Při prvním výskytu uveď plnou citaci s číslem ve Sb. a zkratkou
v závorce; dále jen zkratka.

```
... podle zákona č. 89/2012 Sb., občanského zákoníku, ve znění pozdějších předpisů
(dále jen „NOZ“). Podle § 1 NOZ platí, že ...
```

---

## 8. Citace judikátů

**Plná citace nálezu/rozsudku:**

```
Nález Ústavního soudu ze dne 1. 1. 2024, sp. zn. Pl. ÚS 12/24, dostupný na
nalus.usoud.cz.
```

**Komponenty:**
- Druh rozhodnutí (`nález`, `usnesení`, `rozsudek`).
- Soud (plně rozepsaný nebo zkratkou).
- Datum (`ze dne D. M. RRRR`).
- Spisová značka (`sp. zn. ...`).
- Volitelně: zdroj (databáze, sbírka).

**Krátká citace v poznámce:**

```
NS, 30 Cdo 1234/2024, 1. 1. 2024
```

**Pravidla typografie:**
- Datum vždy česky: `D. M. RRRR` s NBSP.
- Spisová značka **s mezerami** mezi částmi: `30 Cdo 1234/2024`.
- Soud kurzívou nebo bez (jednotně).

---

## 9. Citace mezinárodního práva

**EU právo:**

```
Nařízení Evropského parlamentu a Rady (EU) 2016/679 ze dne 27. dubna 2016
o ochraně fyzických osob v souvislosti se zpracováním osobních údajů (GDPR)
```

- Číslo nařízení: `2016/679` (rok/číslo).
- Ze dne `D. měsíc RRRR` (česky).
- V závorce zkratka.

**Mezinárodní smlouva:**

```
Vídeňská úmluva o smluvním právu, 23. května 1969, vyhlášená jako sdělení FMZV
č. 15/1988 Sb.
```

---

## 10. Označování stran v podání

**Pravidlo:** V soudním podání se strany označují **funkčně + jménem**:

| Označení | Použití |
|----------|---------|
| `žalobce` / `žalobkyně` | občanské soudní řízení (OSŘ) |
| `žalovaný` / `žalovaná` | občanské soudní řízení |
| `navrhovatel` / `navrhovatelka` | správní řízení (SŘ) |
| `účastník` | obecně, správní řízení |
| `obžalovaný` / `obžalovaná` | trestní řízení |
| `obviněný` / `obviněná` | trestní řízení, do podání obžaloby |
| `poškozený` / `poškozená` | trestní řízení |
| `oprávněný` / `oprávněná` | exekuční řízení |
| `povinný` / `povinná` | exekuční řízení |

**V záhlaví podání:**

```
Žalobce: AgiLawyer s. r. o., IČO 12345678, ...
        zastoupený Mgr. Janem Novákem, advokátem,
        ev. č. ČAK 12345

Žalovaná: Druhá Strana s. r. o., IČO 87654321, ...
```

---

## 11. Velká písmena v právních termínech

**Jména konkrétních zákonů, smluv, soudů:**
- `Ústava ČR` – velké Ú.
- `Listina základních práv a svobod` – velké L.
- `Občanský zákoník` (při použití jako vlastní název) – velké O; ale v běžné prozaické zmínce: `občanský zákoník` – malé o.
- `Nejvyšší soud`, `Ústavní soud` – velké N, Ú (oficiální názvy).
- `obecný soud`, `okresní soud v Praze 1` – malé o (obecný popis).

**Funkce, instituce:**
- `Ministerstvo spravedlnosti` – velké M (oficiální název).
- `ministerstvo spravedlnosti` – malé m (obecná zmínka).

**Smlouvy a dohody:**
- `Kupní smlouva ze dne 1. 1. 2025` – v textu, kde už byla definována jako „Smlouva“, velké S.
- `kupní smlouva` – obecná zmínka, malé k.

---

## 12. Číselné označení v právním textu

**Pravidla:**
- Číslice u všech čísel, i jednociferných: `§ 1`, `§ 5`, `§ 10`.
- Číslice v odkazech: `odst. 1`, `písm. a)`, `bod 2`.
- Slovem pouze v ustálených spojeních: `dvojnásobek pokuty`, `polovina dluhu`.

**Měnové částky:**
- `1 000 Kč`, `1 000 000 Kč` (mezery oddělující tisíce, NBSP).
- `100 000 Kč včetně DPH` – slovní upřesnění s mezerou.
- `slovem: jednomilion korun českých` – slovní vyjádření za závorkami nebo dvojtečkou.

---

## 13. Hraniční případy

### „a“, „nebo“, „a/nebo“

V právním textu mají přesný význam:
- `a` – současně, oboje musí platit.
- `nebo` – alespoň jedno.
- `a/nebo` – anglický kalk, _doporučováno nahradit_ „nebo, případně oboje“.

### „resp.“ (respektive)

Užívá se v právním textu pro vyjmenování paralelních možností:
`zákonný zástupce, resp. opatrovník`. Nezaměňovat s „nebo“ – `resp.` má
význam „lépe řečeno / jinými slovy“.

### „atd.“ / „aj.“ na konci výčtu

V právním textu **se vyhýbejte** otevřeným výčtům – soudní praxe je
interpretuje různě (úzce vs. demonstrativně). Lepší formulace:
`(zejména) zákonných zástupců, opatrovníků a osob v obdobném postavení`
— závazný výčet s explicitní extenzí.

---

## Reference

- **Legislativní pravidla vlády** (lpv.vlada.cz) – formální typografie
  zákonů.
- **Sbírka zákonů ČR** (zakonyprolidi.cz, aspi.cz, zaa-aplikace.justice.cz).
- **NS-online, NSS-online, US-online** – citační praxe judikatury.
- **Etický kodex advokátů**, profesní pravidla ČAK pro psaní podání.
