# Pravopis a gramatika – základní pravidla

## Obsah

- 1. i/y po obojetných souhláskách
- 2. mě / mně
- 3. Předpony s- / z- / vz-
- 4. Vyjmenovaná slova v právním textu – časté chyby
- 5. Přejatá slova
- 6. Mě/mně, vás/vás – psaní s velkým V
- 7. Velká písmena
- 8. Shoda přísudku s podmětem v minulém čase
- 9. Čárky
- 10. Kondicionál – by / bys / bychom / byste
- 11. Spisovné × nespisovné tvary
- 12. Dvojí zápor
- 13. Vokativ (5. pád) v oslovení
- 14. Bě / bje, vě / vje, pě, mě
- 15. Zdvojené souhlásky
- 16. Slovosled příklonek (se, si, jsem, by…)
- Reference

Reference pro **pravopisné a gramatické** chyby, které regex pre-scan
zachytí jen částečně (kondicionál, dvojitý zápor, nespisovné tvary).
Vše ostatní vyžaduje sémantickou kontrolu.

Seřazeno podle frekvence chyb v právních a obchodních textech.

---

## 1. i/y po obojetných souhláskách

**Pravidlo:** Po obojetných souhláskách (b, l, m, p, s, v, z, f)
píšeme **y** ve _vyjmenovaných slovech_ a slovech od nich odvozených;
jinde **i**.

| Pravopisná dvojice | Význam |
|-------|--------|
| `bít` (bít se) | tlouct |
| `být` (jsme) | existovat |
| `byly` (ženy byly) | minulý čas, jmen. rod žen. |
| `bily` (psy bily) | minulý čas, slovo „bít“ |
| `vir` (počítačový virus) | mikroorganismus |
| `výr` (sova) | pták |
| `mýt` (mytí) | čistit vodou |
| `mít` (vlastnit) | sloveso vlastnictví |
| `pýcha` | namyšlenost |
| `picha` | (neexistuje) |
| `slyšet` | vnímat sluchem |
| `slíšet` | (neexistuje) |

**Vyjmenovaná slova** (po B): _být, bydlit, obyvatel, byt, příbytek, nábytek, dobytek, kobyla, býk, babyka_ – a od nich odvozená.

**Po L:** _slyšet, mlýn, blýskat se, polykat, vzlykat, lysý, lýko, lýtko, lyže, pelyněk, plynout_.

**Po M:** _my, mýt, myslit, mýlit se, hmyz, myš, hlemýžď, mýtit, zamykat, smýkat, dmýchat, chmýří, nachomýtnout se, mykat_.

**Po P:** _pýcha, pytel, pysk, netopýr, slepýš, pýr, kopyto, klopýtat, třpytit se, zpytovat, pykat, pýřit se, pýchavka_.

**Po S:** _syn, sytý, sýr, syrový, sychravý, usychat, sýkora, sýček, sysel, syčet, sypat_.

**Po V:** _vy, vykat, vysoký, výt, výskat, zvykat, žvýkat, vydra, výheň, povyk, výr, vyžle_.

**Po Z:** _brzy, jazyk, nazývat (se), Ruzyně_.

**Po F:** žádná vyjmenovaná slova; vždy **i**.

---

## 2. mě / mně

**Pravidlo:** Záleží na pádu nebo kořeni slova.

**Zájmena „já“:**
- 2. p. (koho/čeho) **mne / mě** – _bez mne, bez mě_.
- 3. p. (komu/čemu) **mně, mi** – _ke mně, mi_.
- 4. p. (koho/co) **mne / mě** – _vidí mne, vidí mě_.
- 6. p. (o kom/čem) **mně, mě** (jen po předložce) – _o mně_.
- 7. p. (s kým/čím) **mnou** – _se mnou_.

**Trik:** dosaď „tebe / tobě“:
- _Vidím mě_ → _Vidím tebe_ → 4. pád → `mě`.
- _Mluví o mně_ → _Mluví o tobě_ → 6. pád → `mně`.
- _Dej to mně_ → _Dej to tobě_ → 3. pád → `mně`.

**Slova s kořenem -mně-:**
- `rozumět` → `rozuměl`, `rozumějí` (mě, krátký kořen).
- `zapomenout` → `zapomněl`, `zapomněla` (s **mně**).
- `pomněnka` (kytka – s **mně**).
- `domněnka` (s **mně**).

**Trik na kořen:** rozpojí to slovo, je tam pevné `m_n` (dvě souhlásky)?
Ano → **mně**. Není? Stačí jedno **m** + **ě**.

---

## 3. Předpony s- / z- / vz-

**Pravidlo:** Předpona mění význam slova.

| Předpona | Význam | Příklad |
|----------|--------|---------|
| `s-` | shora dolů, dohromady, ze schůdce | `sletět`, `sejít se`, `sjet`, `slézt` |
| `z-` | dokončení, změna stavu | `zapomenout`, `zlomit`, `změřit`, `zestárnout` |
| `vz-` | vzhůru, do výšky | `vzlétnout`, `vzít`, `vzdát` |

**Klasické dvojice s odlišným významem:**

| s | z |
|---|---|
| **správa** (péče, řízení) | **zpráva** (informace) |
| **slézt** (dolů) | **zlézt** (vyšplhat, dovršit) |
| **strávit** (čas) | **ztratit** (klíče) |
| **shlédnout** (shora dolů) | **zhlédnout** (vidět vůbec) |
| **schválit** (přijmout) | **(neexistuje)** |
| **(neexistuje)** | **zkusit** |

**Hraniční případy:** `sešít` (s- + šít, kus k sobě) vs. `zešít` (neexistuje).
`spotřebovat` (s- + potřebovat) vs. `zpotřebovat` (neexistuje, používá se „spotřebovat“).

---

## 4. Vyjmenovaná slova v právním textu – časté chyby

`bylo` × `bilo`:
- _Bylo rozhodnuto_ ✓ (sloveso „být“).
- _Bilo na poplach_ ✓ (sloveso „bít“).

`mýt` × `mít`:
- _Klient si přeje mít vyřešeno_ ✓.
- _(„mýt“ by mělo význam „čistit vodou“, v právu nesmyslné)_.

`být` × `bít`:
- _Je třeba být v souladu se zákonem_ ✓.

`vidlík` (neexistuje) × `vidlík` (neexistuje) – pozor na exotické tvary.

---

## 5. Přejatá slova

Cizí slova se v češtině často **počešťují**. ÚJČ zná oba tvary (původní
a počeštěný); většinou jsou **oba správné**, ale jeden je doporučovaný.

| Doporučováno (CZ) | Akceptováno | Pozn. |
|-------------------|-------------|-------|
| `manažer` | `manager` | doporučováno počeštěné |
| `marketing` | (jen tato forma) | nepočešťuje se |
| `byznys` | `business` | obě OK, jedno v textu |
| `e-mail` | `email` | obě OK; doporučováno se spojovníkem |
| `software` | (jen tato forma) | rod mužský neživotný |
| `kompjútr` | `computer` (CZ: počítač) | „kompjútr“ je expresivní, raději „počítač“ |
| `víkend` | `weekend` | doporučováno počeštěné |
| `vychytávka` | (jen tato forma) | české slovo |
| `lídr` | `leader` | doporučováno počeštěné |
| `tým` | `team` | doporučováno počeštěné |
| `manažerka` | (jen tato forma) | sufix `-ka` přebírá od „manažer“ |
| `prezident` | (jen tato forma) | proti rusko-anglické „president“ |
| `licence` | (jen tato forma) | ne „licenze“ |

**Pravidlo konzistence:** vyber **jeden tvar** a drž ho v celém dokumentu.

### Specifika právních latinismů

`per se`, `pro forma`, `ex post`, `ad hoc`, `ipso facto`, `de facto`, `de iure`
— **kurzívou** (typografická konvence), bez tečky za nimi pokud nejsou na
konci věty.

`v.r.` (vlastní rukou) – bez kurzívy, je to česká zkratka.

---

## 6. Mě/mně, vás/vás – psaní s velkým V

V právní korespondenci je úzus psát **Vy / Vás / Vám / Vaše** s velkým
**V** jako projev úcty. V méně formální komunikaci stačí malé **vy**.

**Pravidlo:** vyberte jednu formu pro celý dokument.

| Formální (smlouva, dopis klientovi) | Polooficiální (e-mail) | Neformální |
|-------------------------------------|------------------------|-----------|
| `Vážený pane Nováku, dovoluji si Vás informovat...` | `Dobrý den, pane Nováku, posílám Vám...` | `Ahoj Honzo, posílám ti...` |

---

## 7. Velká písmena

**Pravidlo:** Velké písmeno píšeme na začátku věty, ve vlastních jménech,
v některých zkratkách a u oficiálních názvů.

**Vlastní jména:**
- Osoby: `Jan Novák`.
- Místa: `Praha`, `Karlův most`, `Václavské náměstí`.
- Národy: `Češi`, `Evropané`, `Slované`.
- Organizace: `Ústavní soud`, `Ministerstvo spravedlnosti`, `Česká spořitelna`.

**Funkce malým písmenem:**
- `prezident republiky`, `předseda vlády`, `soudce`, `advokát`.
- Pokud je funkce součástí jména: `prezident Pavel`, `předseda Fiala`.

**Adjektiva odvozená od vlastních jmen:**
- `evropský` (od Evropa) – **malé** e.
- `pražský` – **malé** p.
- Ale: `Pražský hrad` (vlastní jméno) – **velké** P.

**Měsíce, dny v týdnu:** malými písmeny – `leden`, `pondělí`.

**Roční doby:** malými – `jaro`, `léto`, `podzim`, `zima`.

---

## 8. Shoda přísudku s podmětem v minulém čase

**Pravidlo:** Koncovka přísudku v minulém čase závisí na **rodu a životnosti**
podmětu.

| Rod / životnost | Koncovka | Příklad |
|-----------------|----------|---------|
| mužský životný | -i | _Muži šl**i**_ |
| mužský neživotný | -y | _Stroje stál**y**_ |
| ženský | -y | _Ženy šl**y**_ |
| střední | -a | _Města stál**a**_ |
| pomnožné mužské neživ. (typu housle) | -y | _Housle byl**y**_ |
| pomnožné mužské živ. (typu hosté) | -i | _Hosté přišl**i**_ |

**Několikanásobný podmět:**
- Pokud je v něm **alespoň jeden mužský životný** podmět → koncovka **-i** (mužský životný vítězí).
  - _Kočky a psi šl**i**_ (psi jsou muž. živ. – vítězí).
- Jinak postupuje hierarchie: **muž. živ. > muž. neživ. > žen. > stř.**

**Specifika:**
- Když je podmět **„děti“**, přísudek je v rodě **středním**: _děti šl**y**_
  (nebo také _děti šl**a**_? – _ne_, **vždy -y**, „děti“ je pomn. střední).
- _Předsednictvo, vedení, ministerstvo_ (rod střední) – _Vedení rozhodl**o**_.

---

## 9. Čárky

### Před vedlejší větou

Vždy:
- _Vím, **že** to nepůjde._ ✓
- _Půjdu, **až** to dokončím._ ✓
- _Řekl, **aby** přišel._ ✓

### V souvětí slučovacím (a, i, ani, nebo, či)

**Bez čárky** v slučovacím poměru:
- _Pracuje a studuje._ ✓ (žádná čárka před „a“).

**S čárkou** v jiném poměru:
- _Pracuje, **a proto** je unavený._ ✓ (důsledkový).
- _Pracuje, **i když** je unavený._ ✓ (přípustkový).
- _Pracuje, **ale** je unavený._ ✓ (odporovací – vždy s čárkou).
- _Pracuje, **nebo** odpočívá?_ ✓ (vylučovací, otázka – s čárkou).

### Vsuvky a přístavky

**Z obou stran čárkou** – vsuvka, přístavek:
- _Můj otec, **Jan Novák**, je advokát._ ✓ (přístavek).
- _Včera, **kolem páté**, jsem byl v Praze._ ✓ (vsuvka).
- _Toto rozhodnutí, **jak vyplývá z odůvodnění**, je předběžné._ ✓.

### Před spojkou „že“, „aby“, „kdyby“, „protože“, „když“

Vždy čárka.

| Chybně | Správně |
|--------|---------|
| `Vím že to nepůjde.` | `Vím, že to nepůjde.` |
| `Půjdu až přijdeš.` | `Půjdu, až přijdeš.` |

---

## 10. Kondicionál – by / bys / bychom / byste

**Pravidlo:** Spisovný kondicionál:

| Osoba | Sloveso pomocné | Příklad |
|-------|-----------------|---------|
| 1. j. | **bych** | _Já bych šel._ |
| 2. j. | **bys** | _Ty bys šel._ |
| 3. j. | **by** | _On by šel._ |
| 1. mn. | **bychom** | _My bychom šli._ |
| 2. mn. | **byste** | _Vy byste šli._ |
| 3. mn. | **by** | _Oni by šli._ |

**Nespisovné** (vždy oprav):
- `bysme` → `bychom` (1. mn.).
- `by jsme` → `bychom` (totéž).
- `byjste` / `by jste` / `bysme` → `byste`.
- `aby jsme` → `abychom`.
- `kdyby jsme` → `kdybychom`.
- `aby jste` / `abyjste` → `abyste`.
- `kdyby jste` → `kdybyste`.

Pre-scan kategorie `kondicional` je **error**, **auto_safe = true** –
oprava jen mechanická.

---

## 11. Spisovné × nespisovné tvary

| Nespisovné (CZ) | Spisovné |
|-----------------|----------|
| `já sem` | `já jsem` |
| `ty seš` | `ty jsi` |
| `my sme` | `my jsme` |
| `vy ste` | `vy jste` |
| `dyž`, `dyc' ' `, `cos` | `když`, `co's' '` (kratší tvar) |
| `řek (řekl)` | `řekl` |
| `tady`, `tu' ' ` | _obě OK, „tady“ je hovorové, „tu“ knižní_ |
| `pak` | _OK, neformální „potom“_ |

V dialogu / přímé řeči **mohou** být nespisovné tvary záměrně – pre-scan
to hlásí jako 🟡 warning, **auto_safe = false**.

---

## 12. Dvojí zápor

**Pravidlo:** V češtině se zápor opakuje (na rozdíl od angličtiny):
**záporné sloveso** + **záporný výraz**.

| Chybně (kalka z angličtiny) | Správně |
|----------------------------|---------|
| `Je žádný problém.` | `Není žádný problém.` |
| `Mám nic.` | `Nemám nic.` |
| `Vidím nikoho.` | `Nevidím nikoho.` |
| `Slyším nic.` | `Neslyším nic.` |
| `Někdo má žádné peníze.` | `Někdo nemá žádné peníze._ |

**Pre-scan** v kategorii `dvojity_zapor` je **warning**, **auto_safe = false**
— heuristika je nepřesná (ustálené obraty), vyžaduje sémantickou kontrolu.

---

## 13. Vokativ (5. pád) v oslovení

**Pravidlo:** Při oslovení používáme **5. pád** (vokativ).

| Nominativ (chybně v oslovení) | Vokativ (správně) |
|-------------------------------|-------------------|
| `pan Novák` | `pane Nováku` |
| `paní Nováková` | `paní Nováková` (vokativ stejný jako nominativ – ALE u „paní“ v dnešní řeči se občas překrývá) |
| `kolega Pokorný` | `kolego Pokorný` |
| `pan ředitel` | `pane řediteli` |
| `pan advokát` | `pane advokáte` |

**Cizí jména:** často **nesklonná** v češtině:
- `Smith` → vokativ `Smith` (nikoli „Smithe“).
- `Hugo` → vokativ `Hugo` (nikoli „Hugu“).
- `Lee` → vokativ `Lee`.

Pre-scan kategorie `vokativ` je **warning**, **auto_safe = false**. Vždy
ručně ověř, zda jméno je české (sklonné) nebo cizí (nesklonné).

---

## 14. Bě / bje, vě / vje, pě, mě

**Pravidlo:** Píšeme **bě, vě, pě, mě** (jedno písmeno), pokud je to **kořen
slova nebo jeho odvozenina**. Píšeme **bje, vje, pje** (dvě písmena), pokud
je `b/v/p` součástí předpony **ob-, v-, p-**, oddělené od `j` (etymologicky
hranice slova).

| bě (kořen) | bje (předpona + jev) |
|------------|----------------------|
| `oběd` | `objem`, `objet` |
| `obejít` | `objev` |
| | `objekt` |
| `běh` | `vběhnout` |

**Vě / vje:**

| vě (kořen) | vje (předpona + jev) |
|------------|----------------------|
| `věda` | `vjezd` |
| `věc` | `vjem` |
| `věřit` | `vjelo` |

**Mě / mně:** _viz #2_.

---

## 15. Zdvojené souhlásky

**Pravidlo:** Píšeme dvě stejné souhlásky tam, kde je v kořenu nebo na
hranici předpony/přípony.

| Slovo | Vysvětlení |
|-------|-----------|
| `oddat` | `od-` + `dát` |
| `denní` | `den-` + `-ní` (s vloženým -n-) |
| `roční` | `rok-` + `-ní` |
| `bezzubý` | `bez-` + `zubý` |
| `rozzlobit` | `roz-` + `zlobit` |
| `přizpůsobit` | `při-` + `způsobit` |
| `mladší` | jen jedno `š` (komparativ) |
| `nejjasnější` | `nej-` + `jasnější` (zde nezdvojené, jen samostatné prefixy) |

**Pozor na chybu:** `mladí`, ne `mladdí`. `tichý`, ne `tichchý`. `vyšší`,
ne `vyšsí`. Většinou jde o **zvukové** zdvojení, ne psané.

---

## 16. Slovosled příklonek (se, si, jsem, by…)

**Pravidlo (IJP, Wackernagelova poloha):** příklonky stojí na **druhém
místě** ve větě nebo v klauzi, tedy za prvním větným členem, spojkou nebo
vztažným slovem. Patří sem *se, si*, tvary *jsem, jsi, jsme, jste*,
*bych, bys, by, bychom, byste* a krátká zájmena *mi, ti, mu, ho, jí*.

| ✗ Chybně | ✓ Správně |
|---|---|
| že termín plnění se posouvá | že se termín plnění posouvá |
| Myslím, že to jsem udělal správně | Myslím, že jsem to udělal správně |
| Kdyby on by věděl | Kdyby to věděl |
| Rád bych vám se omluvil | Rád bych se vám omluvil |

**Pořadí více příklonek:** *jsem/jsi/jsme/jste* nebo *bych/bys…* → *se/si* →
*mi/ti/mu* → *ho/je* (*Dal jsem si ho*, *Omluvil bych se mu*).

**Výjimky:** po přestávce (vsuvka, oslovení, dlouhý první člen oddělený
čárkou) může příklonka stát až za ní: *Pane Nováku, omlouvám se*. Přímou
řeč a citace neopravuj. Ve smlouvách je druhá pozice někdy daleko od
začátku (*Zhotovitel na základě této smlouvy se zavazuje…*): formálně
*Zhotovitel se na základě této smlouvy zavazuje*, ale hlas to jen jako 🟡.

---

## Reference

- **Pravidla českého pravopisu** (Academia, poslední vydání).
- **Internetová jazyková příručka ÚJČ AV ČR** (prirucka.ujc.cas.cz).
- **Slovník spisovného jazyka českého** (online: ssjc.ujc.cas.cz).
- **Akademická příručka českého jazyka** (Academia, 2014).
