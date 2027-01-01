# Web a marketing – typografie a copywriting

## Obsah

- 1. Nadpisy bez tečky
- 2. Konzistentní stylizace nadpisů (title case vs. sentence case)
- 3. HTML entity
- 4. Pomlčky v HTML
- 5. CTA tlačítka (Call to Action)
- 6. Marketingové texty – copywriting
- 7. Sociální sítě (LinkedIn, Twitter/X, Instagram, Facebook)
- 8. Newslettery / e-mailové kampaně
- 9. SEO a microcopy
- 10. Časté chyby na webu
- 11. Mobilní zobrazení
- 12. Konzistence napříč kanály
- Reference

Reference pro **web, blog, sociální sítě, marketingové texty, newslettery,
CTA tlačítka, landing pages**. Soustředí se na úzus, který se liší od
tištěné typografie (HTML entity, krátké formáty, microcopy).

---

## 1. Nadpisy bez tečky

**Pravidlo:** Za nadpisem **se nepíše tečka** (viz `pravidla.md` #19).
V marketingových textech platí o to víc – tečka v nadpisu vypadá amatérsky.

| Chybně | Správně |
|--------|---------|
| `# Jak na to.` | `# Jak na to` |
| `## 5 tipů pro lepší smlouvy.` | `## 5 tipů pro lepší smlouvy` |
| `### Děkujeme za Vaši důvěru.` | `### Děkujeme za Vaši důvěru` |

**Otazník a vykřičník** zůstávají, jsou součástí výpovědi:

```
# Co dělat, když nepřišel klient?
## Konec roku se blíží!
```

---

## 2. Konzistentní stylizace nadpisů (title case vs. sentence case)

**Sentence case** (česká norma, doporučováno):
- _Pět tipů pro lepší smlouvy_
- _Nový občanský zákoník v praxi_

**Title Case** (anglická norma – používá se v anglických textech, **ne**
v českých):
- _Five Tips for Better Contracts_ (EN)
- _Pět Tipů Pro Lepší Smlouvy_ ✗ (CZ – nepatří!)

V českém textu jsou všechna slova v nadpisu kromě prvního a vlastních jmen
**malými písmeny**.

---

## 3. HTML entity

**Pravidlo:** HTML entity píšeme **bez mezery** uvnitř, **se středníkem**
na konci.

| Chybně | Správně | Význam |
|--------|---------|--------|
| `&nbsp ;` | `&nbsp;` | nezlomitelná mezera |
| `&amp ;` | `&amp;` | & |
| `&ndash ;` | `&ndash;` | – (en dash) |
| `&mdash ;` | `&mdash;` | – (em dash) |
| `&hellip ;` | `&hellip;` | … (výpustek) |
| `&bdquo ;` | `&bdquo;` | „ (CZ otevírací uvozovka) |
| `&ldquo ;` | `&ldquo;` | “ (CZ zavírací uvozovka) |
| `&laquo ;` | `&laquo;` | « (FR otevírací uvozovka) |
| `&raquo ;` | `&raquo;` | » (FR zavírací uvozovka) |
| `&lt ;` | `&lt;` | < |
| `&gt ;` | `&gt;` | > |
| `&quot ;` | `&quot;` | " (rovná uvozovka) |
| `&copy ;` | `&copy;` | © |
| `&reg ;` | `&reg;` | ® |
| `&trade ;` | `&trade;` | ™ |
| `&euro ;` | `&euro;` | € |

**Pre-scan kategorie `html_entita`** – auto-safe, oprav.

---

## 4. Pomlčky v HTML

V HTML zdroji se pomlčky často píší jako entity místo přímých Unicode znaků:

| Znak | HTML entita | Číselná entita | Použití |
|------|-------------|----------------|---------|
| `–` (en dash) | `&ndash;` | `&#8211;` | rozsahy: `1990&ndash;2000` |
| `—` (em dash) | `&mdash;` | `&#8212;` | větné pomlčky v EN |
| `−` (minus) | `&minus;` | `&#8722;` | matematika |
| `‒` (figure dash) | – | `&#8210;` | tabulky, vzácné |

V moderním HTML5 + UTF-8 lze používat **přímo Unicode znaky** (`–`, `—`),
což je čitelnější ve zdroji. Pravidlo konzistence: vybrat jednu formu (entity
NEBO Unicode) a držet ji.

---

## 5. CTA tlačítka (Call to Action)

**Pravidla pro popisky tlačítek:**

| Špatně | Lépe |
|--------|------|
| `Klikněte zde.` | `Klikněte zde` (bez tečky) |
| `KLIKNĚTE ZDE` (verzálky) | `Klikněte zde` (sentence case) |
| `Klikni Zde` (Title Case) | `Klikněte zde` |
| `Submit` (anglicky) | `Odeslat` (česky) |
| `Dozvědět se více →` (s šipkou) | `Dozvědět se více` – šipka v ikoně, ne textu |

**Doporučená délka:** 1–4 slova, do 25 znaků.

**Začínat sloveso v rozkazovacím způsobu** nebo infinitivem:

- ✓ `Stáhnout zdarma`
- ✓ `Sjednat schůzku`
- ✓ `Objednat konzultaci`
- ✓ `Přečíst více`
- ✗ `Klikni sem` (příliš obecné)
- ✗ `Vstup do administrace zde` (příliš dlouhé)

---

## 6. Marketingové texty – copywriting

### Krátká věta = silná věta

Marketingové texty mají **krátké věty** (10–15 slov). Souvětí jsou pro
analýzy a smlouvy, ne pro web.

```
✗ Naše advokátní kancelář, jejíž zkušení právníci se specializují
  na různé oblasti práva, Vám poskytne profesionální právní poradenství.

✓ Specializujeme se na korporátní právo. Smlouvu připravíme do tří dnů
  a vysvětlíme ji bez latiny.
```

Pozor na řadu tří krátkých hesel („Pracujeme rychle. Mluvíme srozumitelně.
Jsme tu pro vás.“) – čtenáři ji připisují AI (`references/ai-stopy.md`).
Krátká věta má nést konkrétní informaci.

### Aktivní hlas

| Pasivně | Aktivně |
|---------|---------|
| `Smlouva bude připravena.` | `Připravíme smlouvu.` |
| `Bude Vám poskytnuta sleva.` | `Dostanete slevu.` |
| `Bude posouzeno vedením.` | `Vedení to posoudí.` |

Pasivum je pro **právní podání**, kde je distance žádoucí; pro web je
aktivum přímější a uvěřitelnější.

### „My“ / „Vy“ / „klient“

| Forma | Tón |
|-------|-----|
| `Pomáháme klientům s [...]` | distancovaná, odborná |
| `Pomáháme Vám s [...]` | osobní, přímá (doporučováno) |
| `Klient získá [...]` | velmi distancovaná, právnická |

Pro web a marketing **„My“ / „Vy“** budí důvěru a vztah. Pro smlouvy a
podání **„klient“** je formálně bezpečnější.

---

## 7. Sociální sítě (LinkedIn, Twitter/X, Instagram, Facebook)

### LinkedIn

- Délka: 1300–2000 znaků dlouhých příspěvků funguje nejlépe.
- První věta = **háček**, čte se v náhledu.
- Odstavce krátké (1–3 řádky).
- Závěr s otázkou jen konkrétní k tématu; obecné „A co vy?“ působí jako z AI
  (`references/ai-stopy.md`).
- Hashtagy 3–5 (ne 20+).

```
Před rokem jsme přijali nového klienta s problémem, který nikdo neuměl vyřešit.

Šlo o [...].

Naším řešením bylo [...].

Výsledek: úspora 2 mil. Kč ročně.

Co byste v té situaci udělali vy?

#právo #korporátní #české
```

### Twitter / X

- **280 znaků** v jednom tweetu (vlákno pro delší obsahy).
- **Zkratky bez ztráty významu**: `vč.` (včetně), `apod.`, `tj.`.
- Bez hashtagů, nebo max 1–2.
- Konverzační tón, ne formální.

### Instagram

- Vizuál > text. Popisek je doplněk.
- Hashtagy do 30, většinou 10–15.
- Emoji vhodně použité – ne v právním obsahu, ano v kulturních/eventových postech.

### Facebook

- Pro AK v ČR: středně formální.
- Posty 100–300 znaků fungují nejlépe.
- Bez hashtagů (Facebook je dnes ignoruje).

---

## 8. Newslettery / e-mailové kampaně

### Předmět e-mailu

**Pravidla:**
- 30–50 znaků (mobilní náhled = ~30 znaků).
- Žádné `VERZÁLKY`, `RE:`, `FW:` přidané uměle (filtry je rovnou pošlou do spamu).
- Žádné spamové fráze: `ZDARMA`, `LEVNĚ`, `PROČTI TO TEĎ`.
- Konkrétní hodnota: `5 změn v zákoníku práce 2025` lépe než `Newsletter č. 12`.

**Příklady:**

| ✗ Špatně | ✓ Lépe |
|----------|--------|
| `Newsletter AK Novák č. 12` | `5 změn v ZP, které začnou platit 1. 1. 2025` |
| `DŮLEŽITÉ ZPRÁVY` | `Nová interpretace § 250 OSŘ` |
| `Tip od AK` | `Jak se vyhnout chybě v plné moci` |

### Preheader

Krátký text za předmětem (50–100 znaků). Často přehlížený, ale důležitý –
tvoří **druhou polovinu** nákupu otevření.

### Tělo newsletteru

- 2–3 odstavce + jedno CTA.
- Obrázky pomocníky, ne náhradou textu (e-mailové klienty často blokují obrázky).
- Patička s odhlášením – povinná podle zákona č. 480/2004 Sb..

---

## 9. SEO a microcopy

### Title (HTML `<title>`)

- 50–60 znaků (nad to Google ořezává).
- Hlavní klíčové slovo na začátku.
- Vlastní jméno firmy na konci.

```
✓ Občanské právo Praha | AK Novák & partneři
✗ AK Novák & partneři - vítejte na naší stránce, nabízíme právní služby
```

### Meta description

- 150–160 znaků.
- Hodnota pro uživatele + výzva k akci.
- Klíčová slova vhodně, ne křečovitě.

```
✓ Specializujeme se na občanské právo v Praze. 15 let zkušeností,
  300+ úspěšných případů. Sjednejte si nezávaznou konzultaci.

✗ Občanské právo Praha. AK Novák. Občanské právo Praha. Právník Praha.
```

### URL slugy

- Krátké, popisné, **bez diakritiky** (převést na ASCII).
- Pomlčky jako oddělovače (`-`, ne `_`).

```
✓ /sluzby/obcanske-pravo
✗ /sluzby/občanské_právo
✗ /služby/Obcanske-Pravo
```

### Alt texty obrázků

- Popis obsahu, ne dekorativní.
- 80–125 znaků.

```
✓ alt="Advokát Mgr. Jan Novák v kanceláři AK Novák & partneři"
✗ alt="image1.jpg"
```

Čistě ozdobný obrázek má mít prázdný `alt=""`.

---

## 10. Časté chyby na webu

### Stahování diakritiky

Pokud někdo zkopíruje text z dokumentu do CMS a diakritika se rozbije:

- `na?e sluby` ← `naše služby`
- `obanské právo` ← `občanské právo`

**Pre-scan to nezachytí** (není to běžná typografická chyba). Vyžaduje
vizuální kontrolu nebo automatický check kódování.

### Smíšené uvozovky v jedné stránce

Web má víc redaktorů → smíšené uvozovky:
- Jedna stránka: `"text"`, `„text“`, `'text'`, `‚text‘` všechny v jednom HTML.

**Sjednoť na „…“** (české), případně `<q lang="cs">...</q>` HTML elementem.

### Pomlčky jako oddělovače v breadcrumbs

```
Domů > Služby > Občanské právo
```

`>` je angloamerický úzus; v česky orientovaných webech může být i `/` nebo `›`.

### Pomlčka v menu

| Špatně | Lépe |
|--------|------|
| `Domů - Služby - Kontakt` | `Domů – Služby – Kontakt` _nebo_ `Domů · Služby · Kontakt` _nebo_ ikony |

---

## 11. Mobilní zobrazení

Marketingové texty se čtou ze 70 % na mobilu:

- **Krátká vstupní věta** (10–12 slov, vejde se na obrazovku).
- **Krátké odstavce** (3–4 řádky max na mobilu).
- **Velký kontrast** mezi textem a pozadím (WCAG AA: 4.5:1 pro běžný text).
- **Tlačítka min. 44×44 px** (Apple HIG, Google Material).

---

## 12. Konzistence napříč kanály

| Element | Web | Newsletter | Sociální sítě | Tištěná inzerce |
|---------|-----|------------|---------------|-----------------|
| Tón | osobní, „Vy“ | osobní, „Vy“ | konverzační, „my“ | formální, „klient“ |
| Pomlčky | – (en) | – (en) | – (en) | – (en) |
| Uvozovky | „...“ | „...“ | „...“ | „...“ |
| Datum | `15. 3. 2025` | `15. 3. 2025` | `15. 3.` | `15. března 2025` |

**Pravidlo:** Jedna firma → jedna „voice“ napříč kanály. Sjednoť styl v
**brand book**u a drž ho.

---

## Reference

- **ČSN 01 6910:2014** – typografie obecně.
- **Sazba pro web** (Jindřich Karásek, online resources) – webový úzus.
- **WCAG 2.1 AA** – přístupnost (kontrast, alt texty).
- **Zákon č. 480/2004 Sb.** – obchodní sdělení a odhlášení z newsletteru.
- **Etický kodex advokátů ČAK** – omezení reklamy na právní služby.
