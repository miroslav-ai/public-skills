# Pokročilá gramatika

## Obsah

- 1. Shoda přísudku s podmětem v hierarchii rodů
- 2. Čárky u vsuvek a přístavků
- 3. Vazby pádů – sémantické chyby
- 4. „Svůj“ vs. „jeho/její“
- 5. Pasivum – kdy je vhodné, kdy ne
- 6. Anglické kalky v gramatice
- 7. Skloňování čísel a počitatelných jmen
- 8. Souslednost časů (přímá vs. nepřímá řeč)
- 9. Rezerva – nominalizace
- 10. Spojky vs. čárky – soustavné chyby
- 11. Stylistika právních textů – souvětí
- Reference

Doplnění k `pravopis-gramatika.md` – pokročilejší jevy, které **regex
pre-scan nezachytí** a vyžadují sémantickou kontrolu. Soustředí se na chyby
typické pro **právní a obchodní texty**.

---

## 1. Shoda přísudku s podmětem v hierarchii rodů

**Zopakování pravidla** (viz `pravopis-gramatika.md` #8): v minulém čase
se přísudek řídí rodem a životností podmětu.

### Hierarchie u několikanásobného podmětu

**Pravidlo:** Pokud je v podmětu **více členů s různým rodem/životností**,
rozhoduje pořadí:

1. aspoň jeden mužský životný → **-i**,
2. jinak aspoň jeden mužský neživotný nebo ženský → **-y**,
3. samé střední rody: všechny v množném čísle → **-a**, aspoň jeden v jednotném → **-y**.

**Aplikace:**

| Podmět | Přísudek (min. čas) |
|--------|---------------------|
| muži a ženy | _Muži a ženy přišl**i**._ (muž. živ. vítězí) |
| psi a kočky | _Psi a kočky přišl**i**._ (psi = muž. živ.) |
| stroje a hosté | _Stroje a hosté přišl**i**._ (hosté = muž. živ.) |
| stroje a auta | _Stroje a auta byl**y**._ (muž. neživ. + střední → muž. neživ. vítězí → -y) |
| budovy a parky | _Budovy a parky stál**y**._ (žen. + muž. neživ. → -y v každém případě) |
| auta a letadla | _Auta a letadla stál**a**._ (samé střední rody v mn. č.) |
| auta a kolo | _Auta a jízdní kolo stál**y**._ (střední rody, jeden v j. č. → -y; neopravuj na -a) |
| děti a rodiče | _Děti a rodiče přišl**i**._ (rodiče = muž. živ. vítězí) |

### Hraniční případy

**Podmět označující skupinu** (rozhoduje rod a číslo slova, ne význam):
- `Společnost rozhodla.` (jedn. č., rod žen.)
- `Vedení rozhodlo.` (jedn. č., rod stř.)
- `Lidé rozhodli.` (mn. č., muž. živ. – `-i`)

**Kolektivní podmět:**
- `Spousta lidí přišla.` (spousta = žen., podm. řídí přísudek) – _NE_ `přišli`.
- `Polovina účastníků odešla.` (polovina = žen.) – _NE_ `odešli`.
- `Dvě stě lidí přišlo.` (dvě stě = stř. + neutrální) – _ne_ `přišli`.

**Pravidlo:** Přísudek se řídí **gramatickým rodem podstatného jména
v podmětu** (spousta, polovina, sto), ne logickým významem (lidé).

### Mužský životný „mužský“ vs. mužský životný typu „host“

- `mužský životný` = osoba mužského rodu: _muž, host, advokát, soudce_.
- `mužský neživotný` = neživá věc mužského rodu: _stůl, dům, stroj, zákon_.

`host`, `kolega`, `předseda`, `soudce`, `rodiče`, `lidé` jsou mužské životné,
i když některé končí na -a nebo -e. `Děti` jsou v množném čísle ženské: _děti přišly_.

---

## 2. Čárky u vsuvek a přístavků

### Vsuvka (parentéza)

**Pravidlo:** Vsuvka se odděluje **z obou stran** čárkou, dvojicí pomlček
nebo závorkou.

| Bez vsuvky | S vsuvkou |
|-----------|-----------|
| _Včera jsem byl v Praze._ | _Včera, kolem páté, jsem byl v Praze._ |
| _Toto rozhodnutí je předběžné._ | _Toto rozhodnutí, jak vyplývá z odůvodnění, je předběžné._ |
| _Klient požaduje vyplacení._ | _Klient, který se na nás obrátil v lednu, požaduje vyplacení._ |

**Pozor:** Pokud vsuvka začíná u oslovení, čárka před ní:
- _Pane Nováku, dovolte mi, prosím, abych Vám sdělil ..._
  - `prosím` = vsuvka, kolem čárky.

### Přístavek

**Pravidlo:** Přístavek (apozice – doplňková informace ke jménu) se také
odděluje z obou stran.

| Příklad |
|---------|
| _Můj otec, **Jan Novák**, je advokát._ |
| _Praha, **hlavní město České republiky**, má 1,3 mil. obyvatel._ |
| _NOZ, **zákon č. 89/2012 Sb.**, platí od 1. 1. 2014._ |

**Pozor na rozdíl:**
- _Náš kolega **Jan Novák** přijde později._ – bez čárek: jméno určuje, o kterého kolegu jde (těsné spojení).
- _Náš ředitel, **Jan Novák**, přijde později._ – s čárkami: jméno jen doplňuje, ředitel je jediný.

Titul nebo funkce a jméno hned za ní je spojení těsné, bez čárky: _advokát Jan
Novák, jednatel Petr Malý_. Když obojí dává smysl, čárky neměň.

### Vsuvka uvnitř vsuvky

```
Klient (jak již bylo uvedeno, na základě naší smlouvy ze dne 1. 1. 2025)
požaduje plnění.
```

Vnitřní vsuvka (`na základě naší smlouvy ze dne 1. 1. 2025`) se odděluje
čárkami uvnitř závorky.

---

## 3. Vazby pádů – sémantické chyby

### „protežovat“ (vyžaduje 4. pád)

- ✓ _Soud protežuje **klienta**._
- ✗ _Soud protežuje **klientovi**._

### „pomoci“ (vyžaduje 3. pád)

- ✓ _Pomohl jsem **klientovi**._
- ✗ _Pomohl jsem **klienta**._

### „informovat“ (4. pád: koho o čem) × „sdělit“ (3. pád: komu co)

- ✓ _Informoval jsem **klienta** o stavu._
- ✓ _Sdělil jsem **klientovi** stav._
- ✗ _Informoval jsem **klientovi** o stavu._

### „věřit“ (3. pád)

- ✓ _Věřím **klientovi**._
- ✓ _Věřím **v** klienta._ (předložková vazba – 4. pád)
- ✗ _Věřím **klienta**._

### „využít“ (2. pád, ale i 4. pád)

- ✓ _Využil jsem **příležitosti**._ (2. pád, doporučováno)
- ✓ _Využil jsem **příležitost**._ (4. pád, přípustné)

### „diskutovat“ (předložková vazba)

- ✓ _Diskutovali jsme **o** smlouvě._
- ✓ _Diskutovali jsme **smlouvu**._ (4. pád – přípustné, ale méně časté)
- ✗ _Diskutovali jsme **o smlouvy**._

### „zúčastnit se“ (2. pád)

- ✓ _Zúčastnil jsem se **schůzky**._
- ✗ _Zúčastnil jsem se **schůzku**._

### „využívat“ → „využívání“ (substantivum vyžaduje 2. pád)

- ✓ _Využívání **služeb**._
- ✓ _Využívání **služby**._ (jedn. č.)
- ✗ _Využívání **službu**._

### „kvůli“ + „díky“ (3. pád)

- ✓ _Kvůli **chybě** klienta._ (negativní příčina)
- ✓ _Díky **chytrému přístupu**._ (pozitivní příčina)
- ✗ _Díky **chybu** klienta._
- ✗ _Díky **chybě** klienta._ – pozor: „díky chybě“ je sémanticky špatné
  (děkujeme za chybu?). Lepší: `Kvůli chybě klienta`.

---

## 4. „Svůj“ vs. „jeho/její“

**Pravidlo:** Zvratné přivlastňovací zájmeno `svůj` se používá, když se
vlastník = **podmět věty**. Pokud je vlastník odlišný, použij `jeho/její/jejich`.

| Chybně | Správně |
|--------|---------|
| _Jan přivedl jeho ženu na večeři._ | _Jan přivedl svou ženu na večeři._ |
| _Advokát přečetl jeho návrh klientovi._ | _Advokát přečetl svůj návrh klientovi._ (advokátův návrh) |
| _Klient si přečetl jeho smlouvu._ | _Klient si přečetl svou smlouvu._ (klientovu smlouvu) |
| _Soudce vrátil jeho rozsudek._ | _Soudce vrátil svůj rozsudek._ (soudce vlastní rozsudek) |

**Když je vlastník skutečně někdo jiný:**

- _Jan navštívil **jeho** dceru._ – kdyby šlo o dceru někoho jiného než Jana (např. kontextově diskutovaného přítele).
- _Jan navštívil **svou** dceru._ – Janovu vlastní dceru.

V právních textech je **„svůj“ velmi důležité** – chyba mění právní vztah.

---

## 5. Pasivum – kdy je vhodné, kdy ne

### Pasivum vhodné

- **Distancovaný výrok**: _Bylo rozhodnuto, že..._ (oficiálnost soudního rozhodnutí).
- **Anonymizovaný činitel**: _Smlouva byla uzavřena._ (kdo je vedlejší).
- **Procesní kroky**: _Návrh byl podán dne..._ (důležitý je akt, ne agent).

### Pasivum nevhodné

- **Marketingové texty**: viz `web-marketing.md` – aktivum prodává líp.
- **Návody / pokyny**: _Klikněte sem._, ne _Bylo by třeba zde kliknout._
- **Vyhýbání se odpovědnosti** v argumentaci: _Byla učiněna chyba._ – kdo
  ji učinil? Pasivum zde maskuje odpovědnost.

### Aktivum z pasiva – konverze

| Pasivum | Aktivum |
|---------|---------|
| _Smlouva bude připravena soudem._ | _Soud připraví smlouvu._ |
| _Klient byl informován._ | _Informoval jsem klienta._ |
| _Žaloba byla podána dne 1. 1. 2025._ | _Žalobce podal žalobu dne 1. 1. 2025._ |

**Doporučení:** V právním podání je pasivum **vhodné a tradiční**. V
informačních textech (e-mail klientovi, web, newsletter) **přednostně aktivum**.

---

## 6. Anglické kalky v gramatice

Časté chyby z anglických textových šablon:

### Pořádek slov ve větě

**Anglicky:** Subject-Verb-Object (SVO).
**Česky:** Volný slovosled, ale **téma–réma** (známé na začátku, nové na konci).

| Kalkování EN (špatně) | České přirozené pořadí |
|----------------------|------------------------|
| _Klient podal žalobu **dne 1. 1. 2025 k Okresnímu soudu v Praze 1**._ | _Dne 1. 1. 2025 podal klient k Okresnímu soudu v Praze 1 žalobu._ (Pokud je důležité datum.) |
| _Smlouva **je platná od 1. 1. 2025 do 31. 12. 2027**._ | _Smlouva je platná od 1. 1. 2025 do 31. 12. 2027._ (V CZ stejně, ale variabilní). |

### Pasivum jako primární forma

**Anglicky** je pasivum velmi běžné. **Česky** spíš výjimečné. Při překladu
z anglických šablon **převést na aktivum**, pokud to dává smysl.

### „This/That“ jako úvodní zájmeno

| Kalkování EN | Česky |
|--------------|-------|
| _**To** je důvod, proč...._ | _Proto..._ _nebo_ _Z tohoto důvodu..._ |
| _**This** is important._ → _**To** je důležité._ | _Je to důležité._ _nebo_ _Důležité je..._ |

V češtině se „to“ jako úvodní zájmeno **vynechává**, pokud není sémanticky
nutné.

### „Have to“ → „muset“

Časté kalkování:
- _Bude muset to udělat._ ← `He will have to do it.`
- ✓ _Bude to muset udělat._ (přirozenější česky)
- ✓ _Musí to udělat._ (pokud kontext umožní přítomný čas)

### „Make sure“ → „ujistit se“

- _Ujistěte se, že..._ ← OK, je to česky přirozené.
- _Buďte si jistí, že..._ ← rovněž OK.
- ✗ _Udělejte si jistotu, že..._ (kalkování).

### „As well as“ → „a také / a rovněž“

- ✓ _Klient požaduje **jak** zaplacení, **tak** i náhradu škody._
- ✓ _Klient požaduje zaplacení **a také** náhradu škody._
- ✗ _Klient požaduje zaplacení **stejně tak jako** náhradu škody._ (kalkování)

### „In order to“ → „aby“ / „za účelem“

- ✓ _Klient přišel, **aby** podal stížnost._
- ✓ _Klient přišel **za účelem** podání stížnosti._ (formálnější)
- ✗ _Klient přišel **v pořadí podat** stížnost._

---

## 7. Skloňování čísel a počitatelných jmen

### Číslo + podstatné jméno

| Číslo | Pád podst. jména |
|-------|------------------|
| 1 (jeden, jedna, jedno) | 1. pád (jednotné č.): _jeden klient_ |
| 2, 3, 4 (dva, tři, čtyři) | 1. pád (množné č.): _dva klienti, tři měsíce_ |
| 5+ (pět, šest, sto, tisíc) | 2. pád (množné č.): _pět klientů, sto let, tisíc dolarů_ |
| 0 (nula) | 2. pád: _nula klientů, nula procent_ |

**Pozor:**
- U `21`, `22–24` a dalších (`31`, `42`…) je správně **2. pád mn. č.**: _21 klientů, 22 klientů_ (čte se _jedenadvacet, dvaadvacet klientů_). Přípustné je i _22 klienti_ (_dvacet dva klienti_). Ani jedno nehlas.
- U desetinných čísel je 2. pád j. č.: _2,5 milionu, 1,3 procenta_.

### Sklonění čísla ve větě

- ✓ _Mluvíme o **pěti klientech**._ (6. pád)
- ✗ _Mluvíme o **pět klientech**._
- ✓ _Setkali jsme se **se dvěma klienty**._
- ✗ _Setkali jsme se **s dva klienti**._

---

## 8. Souslednost časů (přímá vs. nepřímá řeč)

**V češtině není povinná** (na rozdíl od angličtiny):

| Přímá řeč | Nepřímá řeč (CZ) |
|----------|------------------|
| _„Přijdu zítra.“_ | _Řekl, že přijde zítra._ (budoucí čas zůstává) |
| _„Včera jsem byl v Praze.“_ | _Řekl, že včera byl v Praze._ (minulý čas zůstává) |
| _„Budu tam zítra.“_ | _Řekl, že tam bude zítra._ (budoucí čas zůstává) |

**V angličtině** se by změnily časy (`said he would come`, `said he had been`).
V češtině **zůstávají** – kdo dnes říká, že přijde zítra, prostě „přijde“ zítra.

**V právním textu** se občas používá souslednost (z formálnosti):
- _Žalobce uvedl, že **toho času** žil v Praze._ (místo „v té době“)

To je stylistika, ne nutnost.

---

## 9. Rezerva – nominalizace

**Pravidlo:** Nadměrná nominalizace (převedení sloves na podstatná jména)
dělá text těžkopádný.

| Nominalizovaně | Přirozeně |
|----------------|-----------|
| _Provedení **kontroly** je nutné._ | _Je nutné provést kontrolu._ |
| _Po **uzavření** smlouvy bude **provedeno** plnění._ | _Po uzavření smlouvy budeme plnit._ |
| _**Sdělení informace** klientovi bylo **opomenuto**._ | _Klientovi jsme neoznámili informaci._ |

V právním textu **nominalizace tradiční**, ale ne všude. Pro klienty
(e-mail, newsletter) **slovesa**.

---

## 10. Spojky vs. čárky – soustavné chyby

### „že“ – vždy čárka

- ✓ _Vím, **že** to nepůjde._
- ✗ _Vím **že** to nepůjde._

### „aby“ / „kdyby“ / „protože“ / „když“ – vždy čárka

- ✓ _Půjdu, **až** budu hotov._
- ✓ _Půjdu, **protože** musím._
- ✓ _Půjdu, **když** to bude třeba._

### „neboť“ – vždy čárka

- ✓ _Půjdu, **neboť** musím._

### „avšak“, „nicméně“, „přesto“ – čárka před

- ✓ _Souhlasil, **avšak** nepodepsal._
- ✓ _Byl nemocný, **a proto** nepřišel. Přišli vyčerpaní, **a přesto** nadšení._
- ✓ _Bylo to drahé, **nicméně** se to vyplatilo._

### „jakož i“ – čárka před, za ním ne (IJP)

- ✓ _Klient, **jakož i** jeho zástupce, jsou přítomni._

### „buď ... nebo ...“, „ne ... ale ...“ – čárka před druhým členem

- ✓ _Buď to podepíše, **nebo** se vzdá nároku._
- ✓ _Není to dluh, **ale** závazek._

---

## 11. Stylistika právních textů – souvětí

### Riziko: dlouhá souvětí

Právní texty jsou tradičně **plné dlouhých souvětí**. To je v některých
kontextech vhodné (přesnost), v jiných problém (čitelnost).

**Pravidlo:** Pokud souvětí má **více než 3 vedlejší věty**, zvaž rozdělení.

```
✗ Klient, který se na nás obrátil dne 1. 1. 2025 ve věci sporu se svým
  bývalým zaměstnavatelem, jehož sídlo je v Praze, nás požádal o
  zastupování v této věci, na což jsme reagovali zasláním nabídky,
  kterou klient akceptoval e-mailem ze dne 15. 1. 2025.

✓ Klient se na nás obrátil dne 1. 1. 2025 ve věci sporu se svým bývalým
  zaměstnavatelem se sídlem v Praze. Požádal nás o zastupování. Zaslali
  jsme mu nabídku, kterou akceptoval e-mailem dne 15. 1. 2025.
```

### Riziko: zdvojené spojky

| Zdvojeně | Jednoduše |
|----------|-----------|
| _Aby a kdyby..._ | _Aby, případně kdyby..._ |
| _Protože a jelikož..._ | _Protože (a tím i jelikož) bude..._ – _redundantní, lepší jednoduše:_ _Protože bude..._ |

### Riziko: nezpůsobové „aby“

- ✓ _Klient požádal, **aby** soud rozhodl._ (účelové – správně.)
- ✗ _Klient se domnívá, **aby** soud rozhodl._ – _aby_ tu má být _že_.

---

## Reference

- **Pravidla českého pravopisu** (Academia).
- **Mluvnice češtiny** (3 svazky, Academia).
- **Internetová jazyková příručka ÚJČ** (prirucka.ujc.cas.cz).
- **Akademická příručka českého jazyka** (Academia, 2014).
- **Tipy & triky ÚJČ** – sekce o slovesných vazbách.
