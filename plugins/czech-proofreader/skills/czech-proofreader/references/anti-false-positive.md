# Anti-False-Positive – Co NEHLÁSIT jako chybu

## Obsah

- A) Pravidlem povolené alternativy – NEHLÁS
- B) Technické zápisy – NEHLÁS
- C) Záměrné nesklonné tvary
- D) Stylistika není pravopis
- E) Rozhodovací strom – mám to hlásit?
- F) Speciální případ – text uvnitř `code bloku`
- G) Last but not least – když si nejsi jistý/á

Načti ho u dokumentů delších než asi strana, nebo když si u nálezu nejsi
jistý/á (viz SKILL.md, oddíl 5). Filtruje nálezy
z pre-scanu i ze sémantické kontroly, které vypadají jako chyby, ale ve
skutečnosti jsou:

1. Pravidlem **explicitně povolené alternativy**,
2. **Technické zápisy** (kód, verze, identifikátory), kde jakýkoli zásah
   text rozbije,
3. **Citace** převzaté beze změn – opravovat se nesmí,
4. **Záměrné nesklonné** tvary u cizích jmen, slangu, fiktivních postav.

---

## A) Pravidlem povolené alternativy – NEHLÁS

Tyto případy mají **více správných variant**. Když text používá jednu
z nich, neoznačuj to za chybu. V reportu uveď nanejvýš jako 🔵 _info_
s poznámkou „obě varianty jsou správné podle ÚJČ / ČSN“.

### Procenta – „20 %\“ vs. „20%\“

- **`20 %`** (s nezlomitelnou mezerou) – číslo + jednotka, čte se „dvacet procent“.
  Klasický slovní vztah: „**20 %** zákazníků odešlo“.
- **`20%`** (bez mezery) – přídavné jméno, čte se „dvacetiprocentní“.
  „**20%** sleva“, „**20%** zisk“.

Pre-scan nálezy v kategorii `procenta` jsou **warning, auto-safe = false** –
nejprve zjisti, ve které významové roli procento stojí, **až pak** případně oprav.

### Pomlčka (–) vs. spojovník (-) v rozsahu

- **Pomlčka bez mezer** – `1990–2000`, `s. 10–15`, `pondělí–pátek` (standard).
- **Pomlčka s mezerami** – větná pomlčka a rozsah, kde je jedna strana víceslovná: `1. 1. 2025 – 31. 12. 2025`, `Praha – Karlovy Vary` (ne `1990 – 2000`).
- **Spojovník** – `česko-slovenský`, `bude-li`, `tzv. e-mail`.

Pre-scan v kategorii `rozsah` nereportuj, pokud je už pomlčka `–`. Spojovník `-`
mezi čísly **vždy hlas**.

### „a“, „i“, „k“, „s“, „u“, „v“, „z“, „o“ – nezlomitelná mezera

- **Doporučení ÚJČ:** za jednopísmennou předložkou má být nezlomitelná
  mezera, aby se předložka nedostala na konec řádku.
- **NENÍ to chyba**, pokud místo NBSP je obyčejná mezera v plain textu –
  je to jen estetické doporučení.
- V `.docx` a na webu je to tip pro sazbu (🔵), ne chyba.

Pre-scan kategorie `nezlom_mezera` má severitu `info` – v reportu pro plain text
**nezmiňuj**, pokud uživatel nepožádá o přísný režim. V .docx je uveď jen
jako 🔵 tip – do sledovaných změn nové nezlomitelné mezery nedávej.

### Velká písmena u funkcí, titulů, hodností

- **Generálního ředitele**, **prezidenta republiky**, **soudce Nejvyššího
  soudu** – funkce malým písmenem.
- **pan Novák**, **paní Nováková** – uvnitř věty malým, i v oslovení (*Vážený pane Nováku*).

Hlas jen, pokud je psaní **prokazatelně nekonzistentní** v rámci jednoho dokumentu.

### „Vy“ / „vy“ v korespondenci

Obě varianty jsou správné. **Vy s velkým V** je uctivější (formální dopis,
nabídka klientovi). **vy s malým v** je dnes přípustné a častější
v běžné komunikaci. **Hlas pouze nekonzistenci** v jednom dokumentu.

### Shoda u několika jmen středního rodu

`Auta a jízdní kolo stály` je správně (IJP): samé střední rody, ale jeden
v jednotném čísle → *-y*. Na *-a* to neopravuj.

### Datum `01.01.2025`

Dvoumístný tvar bez mezer připouští ČSN 01 6910 v obchodní a úřední
korespondenci. V běžném textu navrhni `1. 1. 2025`, nikdy `01. 01. 2025`.

### Číslice nebo slovem

- **Slovem do 10**, **číslicí od 11** – doporučení, ne pravidlo.
- V technickém, právním a vědeckém textu se **číslice používají i pro
  jednociferné** hodnoty bez problému.

Pre-scan to nehlásí; manuálně to **nepřidávej** jako vlastní nález.

### Desetinná tečka vs. čárka

- V češtině **desetinná čárka**: `3,14`.
- **Ale** `3.14` může být:
  - **Verze softwaru** (Python 3.14), zachovat.
  - **Identifikátor** (například `MSC-3.14.2`), zachovat.
  - **Citace anglického zdroje** v rámci českého textu – zachovat
    v citaci, případně poznámkou.

Pre-scan kategorii `cisla` reportuje jako warning a `auto_safe = false`.
**Před opravou ověř kontext.**

---

## B) Technické zápisy – NEHLÁS

### Identifikátory a kódy

| Příklad | Co to je | Co NEHLÁSIT |
|---------|----------|-------------|
| `12.34.56` | verze softwaru, IP adresa | tečky bez mezer |
| `192.168.1.1` | IP adresa | tečky |
| `IČO 27074358` | identifikační číslo | osm číslic bez mezer |
| `2024-01-15` | ISO datum | spojovník, ne tečka |
| `+420 123 456 789` | telefonní číslo | mezery uvnitř – _správně_ |
| `xyz@firma.cz` | e-mail | tečku, znak `@` |
| `https://www.url.cz/cesta?q=x&p=y` | URL | tečky, otazník, &, lomítka |
| `ISBN 978-80-7259-123-4` | ISBN | spojovníky |
| `EAN 8595082612345` | čárový kód | dlouhé číslo bez oddělovače |
| `SPZ 1A2 3456` | registrační značka | mezery |

Pre-scan má **skip mask** na URL, e-maily a code bloky, ale **identifikátory v textu
nezachytí**. Manuálně neopravuj.

> **Co pre-scan už řeší sám (od verze s prioritní deduplikací).**
> Strukturní detektory (datum, tisíce, právní odkazy, HTML entity) si „nárokují\“
> svůj úsek textu a potlačí překryvné nálezy slabších detektorů. Pre-scan proto
> **už nehlásí**: `192.168` jako tisíce, telefon `800-123-456` jako rozsah,
> ISBN jako rozsah, `Python 3.14` / `1.2.3` jako desetinné číslo, ani `9.30 hodin`
> jako desetinné číslo. Tyto případy bys tedy v pre-scanu vidět neměl/a; pokud
> přesto vidíš, jde o nový vstup mimo pokrytí – pak platí pravidla výše.

### Zbytkové nejednoznačnosti – pre-scan je hlásí ZÁMĚRNĚ, ty je posuď

Některé zápisy regex z principu nerozliší a pre-scan je raději nahlásí jako
`warning` (nikdy je neopravuj automaticky – `auto_safe = false`). Rozhodni podle
kontextu:

| Nález | Kdy je to CHYBA (oprav) | Kdy NENÍ chyba (NEHLÁS) |
|-------|--------------------------|--------------------------|
| `21-19` jako `rozsah` | rozsah hodnot („strany 21–19\“ nedává smysl, ale „body 21–19\“ ano) | **sportovní skóre** („zápas skončil 21-19\“) – spojovník/dvojtečku ponech |
| `9.30` jako `cisla` | desetinná hodnota („koeficient 9.30\“) | **čas** („sraz v 9.30\“, „9.30 hod.\“) – ponech, nebo navrhni `9:30` |
| `3.2` vedle data | samostatná desetinná hodnota | součást verze/identifikátoru ve větě |

Když z kontextu nepoznáš, který případ nastal, **uveď nález jako 🔵 _info_
s dotazem na záměr**, ne jako chybu.

### Právní odkazy správně zapsané

`§ 123 odst. 3 zákona č. 262/2006 Sb.` – když je to **už správně**,
pre-scan to nehlásí. **Manuálně to také neopravuj.**

### Citace v cizím jazyce

Anglický, německý, francouzský text v rámci českého dokumentu se řídí
**vlastní typografií**:

- Anglické uvozovky `"text"` (ne české „...“).
- Anglická desetinná tečka `3.14`.
- Anglická interpunkce (čárky uvnitř závorek u atd.).

Pre-scan **nemá detekci jazyka** – pokud je krátká citace v EN/DE/FR,
manuálně **odfiltruj** nálezy v této oblasti.

### Verbatim citace z dokumentu

Pokud je text v dokumentu označen jako přímá citace ze zákona,
soudního rozhodnutí, smlouvy atd. – **neopravuj**, citace musí být
doslovná. I když je v originálu chyba, _sic_ se převezme.

---

## C) Záměrné nesklonné tvary

### Cizí jména v oslovení

`pane Smith` – podle IJP se skloňuje (*Smithe* i *Smithi*, *Browne*); nesklonný
tvar hlas jako 🟡, rozhoduje uživatel.
`pane Hugo`, `pane Lee`, `pane Verdi` – **správně**, 5. pád je stejný.

Pre-scan v kategorii `vokativ` je `auto_safe = false`. **Nikdy
neopravuj automaticky.** V reportu jen jako 🟡 warning s poznámkou
„_cizí jméno: česky X, pokud ho nechceš nechat nesklonné_“.

### Cizí slova v původním tvaru

- `manažer` i `manager` – obojí přípustné (úzus se mění).
- `e-mail` i `email` – obojí přípustné.
- `software` (rod mužský neživotný, často nesklonné).

Hlas jen **nekonzistenci** v jednom dokumentu.

### Fiktivní postavy, přezdívky

`Karkulko, kam jdeš?` – vokativ je správně.
`Honzo, podej mi to.` – vokativ od Honza.
**Ale** `Bro, hele to` – slangové oslovení v dialogu, nehlásit.

---

## D) Stylistika není pravopis

### Nadbytečně tučně / kurzívou / VERZÁLKAMI

`**Důležité!**`, `_kurzíva_`, `VŠE VERZÁLKAMI`.

To je **stylistická volba**, ne pravopisná chyba. Hlas nejvýš jako 🔵
info s poznámkou „typograficky doporučováno střídmě“.

### Sirotci a vdovy (jeden řádek)

V `.docx` osamocený řádek na konci stránky (vdova) nebo na začátku
nové (sirotek). **Není pravopisná chyba**, jen sazba. Hlas jen pokud
uživatel požádá o sazební kontrolu.

### Pasivum, dlouhá souvětí, nominální styl

`Bylo rozhodnuto, že...`, dlouhá souvětí s mnoha vsuvkami, výskyt
podstatných jmen místo sloves – to jsou **stylistické problémy**, ne
pravopisné. Hlas jen, pokud uživatel chce stylistickou kontrolu.

---

## E) Rozhodovací strom – mám to hlásit?

```
Je to nález z pre-scanu (regex)?
├─ ANO
│  ├─ Je to v skip masce (URL, e-mail, code blok)?
│  │  └─ Nehlas. (skript to automaticky odfiltruje, ale ručně to
│  │     ještě může vypadnout u nově přidaných detektorů — ověř)
│  ├─ Je to v technickém zápisu (verze, IP, ISBN, SPZ, telefon)?
│  │  └─ Nehlas.
│  ├─ Je to v cizí citaci?
│  │  └─ Nehlas.
│  ├─ Je to v rámci verbatim citace ze zákona/smlouvy?
│  │  └─ Nehlas.
│  ├─ Má kategorie `auto_safe = false` (vokativ, dvojitý zápor,
│  │  desetinná tečka, procenta, nespisovné)?
│  │  └─ Hlas jako 🟡 warning s poznámkou pro ruční ověření.
│  └─ Jinak → hlas s odpovídající severitou.
└─ NE (sémantický nález LLM)
   ├─ Je to jedna z povolených alternativ?
   │  └─ Nehlas, případně 🔵 info.
   ├─ Je to stylistika, ne pravopis/typografie?
   │  └─ Nehlas, případně 🔵 info.
   ├─ Je to dvojznačné (nezvládneš rozhodnout)?
   │  └─ Hlas jako 🟡 warning s otázkou pro uživatele.
   └─ Jinak → hlas s odpovídající severitou.
```

---

## F) Speciální případ – text uvnitř `code bloku`

Pre-scan **přeskakuje** vše uvnitř ` ``` ` ``` ` `` ` ` ``. Ale i LLM kontrola
musí ` ``` `respektovat: text v ukázkách kódu, ukázkách výstupu skriptu,
formulářových vzorech – **nikdy** se neopravuje.

Pokud uživatel chce zkontrolovat **i ukázku kódu** (vzácné, ale stane se
u dokumentace), musí to explicitně říct: „zkontroluj i code bloky“.

---

## G) Last but not least – když si nejsi jistý/á

**Ptej se uživatele.** Lepší jedna otázka navíc než nesprávně označený
nález nebo automaticky aplikovaná oprava, která rozbije zdrojový kód
nebo citaci.

Formulace dotazu:

> „V textu jsem našel/našla `<vzorek>`. Jde o (a) chybu k opravě,
> (b) záměrné cizí slovo / citaci / identifikátor, který nemám měnit,
> nebo (c) něco jiného?“
