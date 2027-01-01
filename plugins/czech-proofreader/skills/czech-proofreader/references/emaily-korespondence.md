# E-maily a korespondence

## Obsah

- 1. Oslovení (vokativ)
- 2. Pozdrav na začátku – čárka
- 3. Struktura e-mailu / dopisu
- 4. Pozdrav na konci – bez tečky
- 5. Podpis
- 6. Adresa příjemce
- 7. Předmět / VĚC
- 8. Tělo zprávy – struktura odstavců
- 9. „Vy“ / „vy“, „Vás“ / „vás“
- 10. Tykání / vykání – přechod
- 11. Časté formulace
- 12. Časté chyby
- Reference

Reference pro **firemní korespondenci, e-maily, dopisy, právní podání**.
Soustředí se na oslovení, pozdravy, vokativ, podpis a strukturu zprávy.

---

## 1. Oslovení (vokativ)

**Pravidlo:** V oslovení používáme **5. pád** (vokativ), nikoli nominativ.

| Nominativ (špatně v oslovení) | Vokativ (správně) |
|-------------------------------|-------------------|
| `pan Novák` | `pane Nováku` |
| `pan ředitel` | `pane řediteli` |
| `pan doktor` | `pane doktore` |
| `pan inženýr` | `pane inženýre` |
| `paní Nováková` | `paní Nováková` (vokativ = nominativ u rodu žen.) |
| `kolega Novák` | `kolego Nováku` (skloňuje se i příjmení; *kolego Pokorný* má stejný tvar) |
| `paní ředitelka` | `paní ředitelko` |
| `slečna Svobodová` | `slečno Svobodová` |

**Cizí jména** – na souhlásku se skloňují (IJP), na samohlásku mají 5. pád stejný:

| Cizí jméno | Vokativ |
|-----------------------|---------|
| `pan Smith`, `pan Brown` | `pane Smithe` (i `Smithi`), `pane Browne` – nesklonné `pane Smith` hlas jako 🟡 |
| `pan Hugo` | `pane Hugo` |
| `pan Lee` | `pane Lee` |
| `pan Goethe` | `pane Goethe` |
| `pan Verdi` | `pane Verdi` |

**Pre-scan** kategorie `vokativ`:
- Severita: **warning**.
- `auto_safe = false` – riziko nesprávné opravy u cizích jmen.
- Vždy vyžaduje ruční ověření.

### Tituly v oslovení

| V dopise | Vokativ |
|----------|---------|
| `Vážený pane řediteli` | (pán + funkce v 5. pádu) |
| `Vážený pane doktore` | (pán + titul lékaře/akademika) |
| `Vážený pane magistře` | (titul se v oslovení vypisuje; `pane Mgr. Nováku` raději ne) |
| `Vážený pane advokáte` | (funkce v 5. pádu) |
| `Vážená paní soudkyně` | |
| `Vážený pane předsedo` | (od „předseda“ vokativ „předsedo“) |

**Doporučení:** Jednotně buď **funkce v 5. pádu** (`pane řediteli`) nebo
**jméno v 5. pádu** (`pane Nováku`), ne kombinace s tituly.

---

## 2. Pozdrav na začátku – čárka

**Pravidlo:** Za pozdravem následuje **čárka**, pak nová věta s malým
písmenem (oslovení **není samostatná věta**).

| Chybně | Správně |
|--------|---------|
| `Dobrý den. Pane Nováku` | `Dobrý den, pane Nováku,` |
| `Dobrý den pane Nováku` | `Dobrý den, pane Nováku,` |
| `Vážený pane Nováku` (bez čárky) | `Vážený pane Nováku,` |
| `Ahoj Honzo` (na řádce) | `Ahoj, Honzo,` _nebo_ `Ahoj Honzo,` (čárka před oslovením není povinná) |

**Pravidlo o čárce před oslovením:**
- _Vážený, pane Nováku_ ✗ – `Vážený` patří k oslovení, ne k zvolání.
- `Vážený pane Nováku,` ✓ – celý výraz je oslovení.
- `Dobrý den, pane Nováku,` ✓ – `Dobrý den` je samostatný pozdrav, čárka odděluje od následného oslovení.

**Pre-scan kategorie `osloveni`** zachytí `Dobrý den pane` (chybí čárka před oslovením).
`auto_safe = false` – může jít o nedokončenou větu.

---

## 3. Struktura e-mailu / dopisu

```
[Datum]                                          [Místo, datum]

[Adresát]
[Firma]
[Adresa]

VĚC: [Krátká věcná informace]

Vážený pane řediteli,                            [oslovení]

[Tělo zprávy — odstavce, jasná struktura,
 první odstavec je často "Děkuji za...", "Obracím se na Vás..."]

[Pokud více odstavců, oddělit prázdnou řádkou.]

S pozdravem                                       [pozdrav na konci]

[Jméno]
[Funkce]
[Kontakt — telefon, e-mail]

Přílohy:                                         [pokud jsou]
1. ...
2. ...
```

---

## 4. Pozdrav na konci – bez tečky

**Pravidlo:** Za pozdravem **se nepíše tečka**.

| Chybně | Správně |
|--------|---------|
| `S pozdravem.` | `S pozdravem` |
| `S úctou.` | `S úctou` |
| `Na shledanou.` | `Na shledanou` (na konci e-mailu místo „S pozdravem“) |

Ani čárka: *S pozdravem* a na dalším řádku jméno.

**Časté pozdravy:**

| Pozdrav | Úroveň formálnosti |
|---------|--------------------|
| `S pozdravem` | nejformálnější – dopis |
| `S přátelským pozdravem` | mírně osobnější |
| `Se srdečným pozdravem` | osobnější, ale stále formální |
| `S úctou` | velmi formální (klientovi, soudu) |
| `Hezký den` | neformální e-mail |
| `Hezký zbytek dne` | neformální e-mail |
| `Děkuji a přeji hezký den` | méně formální |
| `Zdraví` | neformální |
| `Pa` / `Čau` | velmi neformální |

---

## 5. Podpis

```
S pozdravem

Mgr. Jan Novák
advokát, AK Novák & partneři
Václavské náměstí 1, 110 00 Praha 1
+420 224 123 456
jan.novak@aknovak.cz
www.aknovak.cz
```

**Pravidla:**
- Jméno na samostatné řádce.
- Funkce, případně instituce na další řádce (bez tečky na konci).
- Kontaktní údaje pod sebe.
- Webová stránka jako poslední, typicky bez `https://`.

**V právní korespondenci:** přidat ev. č. advokáta v ČAK pod jméno:

```
Mgr. Jan Novák
advokát zapsaný v ČAK pod ev. č. 12345
```

---

## 6. Adresa příjemce

```
Krajský soud v Praze
Náměstí Hrdinů 1300/11
140 00 Praha 4

K rukám: JUDr. Jana Nováková, předsedkyně senátu

Žalobce: AgiLawyer s. r. o.
       proti
Žalovaná: Druhá Strana s. r. o.
```

**Pravidla:**
- PSČ + mezera + město: `140 00 Praha 4` (NBSP).
- `K rukám:` – slušnostní vyjádření, někdy také `vyřizuje:`.
- Strany v podání **funkčně + jménem** (žalobce: ..., žalovaná: ...).

---

## 7. Předmět / VĚC

**Pravidlo:** Krátká věcná informace, **bez tečky** na konci, často
**verzálkami**:

| Příklad |
|---------|
| `VĚC: Nabídka na poskytování právních služeb` |
| `VĚC: Žaloba na zaplacení částky 100 000 Kč` |
| `VĚC: Odvolání proti rozsudku Okresního soudu v Praze 1 ze dne 1. 1. 2024` |
| `Předmět: Dotaz na dostupnost konzultace` (e-mail, méně formální) |

V e-mailu se `VĚC:` typicky neuvádí (jen předmět e-mailu v hlavičce).

---

## 8. Tělo zprávy – struktura odstavců

**Pravidlo:** Krátké odstavce. Mezi odstavci **prázdná řádka**, ne odsazení.

```
Vážený pane řediteli,

dovoluji si Vás oslovit ve věci, kterou jsme spolu naposledy řešili
na schůzce dne 1. 1. 2025.

Po prostudování dokumentace jsem dospěl k závěru, že [...].

V příloze Vám zasílám návrh dohody, který jsme spolu připravili.

Děkuji za Váš čas a budu se těšit na další jednání.

S pozdravem

Mgr. Jan Novák
```

**Pravidla:**
- Po oslovení **čárka**, pak **prázdná řádka**, pak **malé písmeno** na začátku těla.
- Mezi odstavci **prázdná řádka**.
- Pozdrav na konci na samostatné řádce, bez tečky.
- Podpis pod pozdravem, oddělený prázdnou řádkou.

---

## 9. „Vy“ / „vy“, „Vás“ / „vás“

**Pravidlo:** V dopisech a oficiální korespondenci je úzus psát s **velkým V**
jako projev úcty.

| Formální (smlouva, dopis klientovi, soudu) | Vy / Vás / Vám / Vaše |
|---------------------------------------------|-----------------------|
| Polooficiální (e-mail kolegovi v jiné firmě) | Vy _nebo_ vy (vyberte jednu formu) |
| Neformální (kolegovi v týmu, kamarádovi) | vy / ty |

**Pravidlo konzistence:** v jednom dokumentu **vyber jednu formu**.

**Vyhnout se:** míchání `Vy` a `vy` ve stejné zprávě. To je nejčastější
chyba v korespondenci.

---

## 10. Tykání / vykání – přechod

V e-mailovém kontextu se občas přechází z vykání na tykání. Stejně jako
ústně i písemně **přechod inicuje starší / nadřízený / starší v profesi**.

**Akceptační fráze:**

> _„Vážený pane Nováku, dovoluji si přejít na tykání. – Jan.“_

Příjemce odpovídá:

> _„Děkuji, Honzo, s radostí. Vše dobré, Petr.“_

Po přijetí se v další korespondenci **tyká důsledně** (jméno bez příjmení,
nikoli „Honzo Nováku“ – to už je nadbytečné).

---

## 11. Časté formulace

### Otevírací

| Fráze | Použití |
|-------|---------|
| `Vážený pane řediteli,` | obecné formální oslovení |
| `Vážená paní soudkyně,` | soudkyně |
| `Vážení obchodní partneři,` | hromadná zpráva |
| `Dobrý den, pane Nováku,` | e-mail, neformálnější |
| `Milý Honzo,` | tykání, osobní vztah |

### Návaznost

| Fráze |
|-------|
| `Děkuji za Váš e-mail ze dne 1. 1. 2025.` |
| `Dovoluji si Vás oslovit ve věci [...].` |
| `Reaguji na Vaši zprávu / dopis ze dne [...].` |
| `Navazuji na náš telefonický rozhovor / schůzku z [...].` |
| `Obracím se na Vás s žádostí o [...].` |
| `Rád/a bych Vás informoval/a o [...].` |

### Žádost / dotaz

| Fráze |
|-------|
| `Dovoluji si Vás požádat o [...].` |
| `Byl/a bych Vám vděčný/á za [...].` |
| `Prosím o sdělení [...].` |
| `Zdvořile žádám o [...].` |
| `Mohu se s Vámi domluvit na [...]?` |

### Závěr

| Fráze |
|-------|
| `Děkuji za Váš čas / pozornost / vstřícnost.` |
| `Těším se na Vaši odpověď.` |
| `Budu se těšit na další spolupráci / jednání.` |
| `V případě dotazů jsem Vám k dispozici.` |

---

## 12. Časté chyby

### Diakritika

V e-mailech (zejména přes mobilní zařízení) může chybět. **V právní
korespondenci je diakritika povinná** – bez ní je text nečitelný a působí
neprofesionálně.

| Bez diakritiky (chyba) | S diakritikou |
|-----------------------|---------------|
| `Vazeny pane Novaku` | `Vážený pane Nováku` |
| `Dekuji za Vasi zpravu` | `Děkuji za Vaši zprávu` |
| `S pozdravem` | (stejné – diakritika není) |

### Anglický kalk v české zprávě

- `Hi Honza` (ne anglicky v české zprávě) → `Ahoj Honzo` _nebo_ `Dobrý den, pane Nováku`.
- `Best regards` → `S pozdravem`.
- `Looking forward to hearing from you` → `Těším se na Vaši odpověď`.

### Špatný oddělovač u částek

- `1000Kč` → `1 000 Kč` (mezera v tisících i před Kč).
- `1,000Kč` → `1 000 Kč`.

### Datum v anglickém pořadí

- `2024-01-15` (ISO, OK v technické komunikaci) vs. `15. 1. 2024` (CZ formální).
- `January 15, 2024` ✗ – nepoužívat v české zprávě.

### Předmět e-mailu bez verzálek

Hlavičkový styl `VĚC:` je vhodný pro **dopisy**, ne pro e-maily. V e-mailu
stačí krátký, popisný předmět:

- ✓ `Návrh smlouvy o dílo`
- ✓ `Žádost o termín konzultace`
- ✗ `VĚC: Žádost o termín konzultace`

---

## Reference

- **ČSN 01 6910:2014** – sekce o korespondenci.
- **Internetová jazyková příručka ÚJČ** (prirucka.ujc.cas.cz) – sekce
  „Korespondence“.
- **Etický kodex advokátů ČAK** – pro právní korespondenci.
