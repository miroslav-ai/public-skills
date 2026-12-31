# Stopy AI – co čtenáři připisují strojově psanému textu

Nejsou to chyby. Je to seznam rysů, podle kterých čtenáři usuzují, že text
napsal jazykový model. Hlásí se **zvlášť** od korektury a do opraveného textu
se dostanou, jen když o to uživatel požádá.

## Obsah

- Co z výzkumu plyne pro report
- Co hlásí pre-scan
- Co pre-scan nevidí – posuď při čtení
- Falešné poplachy
- Jak to podat ve výstupu
- Zdroje

## Co z výzkumu plyne pro report

- Netrénovaní čeští čtenáři poznají text z AI jen zhruba v 55 % případů. Nejvíc se
  mýlí, když jsou si nejjistější, a čtivější text pokládají za lidský [MI].
  Proto **nikdy nepiš „tohle napsala AI“**. Piš „tyto obraty čtenáři
  připisují AI“.
- Jediná stopa nic nedokazuje, ani ta silná. Ukazuje nanejvýš, že na textu AI
  pracovala. Rozhoduje souhrn [W, CI, DG].
- Strojově psaná čeština je podle měření obecnější, abstraktnější a méně
  oslovuje čtenáře [SB]. Rady proto směřuj ke konkrétnosti: jména, čísla,
  data, příklady.
- Učitelé češtiny jako cizího jazyka poznávají AI podle toho, že text nemá chyby [HR].
  Korektura je odstraňuje, takže tahle stopa tu nehraje roli.

## Co hlásí pre-scan

`regex_scan.py` i `docx_redline.py scan` vypíšou pod chybami blok **„Stopy AI“**
(stopy stejného druhu na jednom řádku s počtem). Do opravného seznamu se nedostane;
`--no-ai` ho vypne. Jediná výjimka: dlouhá pomlčka s mezerami je zároveň
položka k posouzení `pomlcka` (typografie), takže ji jde přijmout číslem.

| Stopa | Příklad | Síla | Návrh |
|---|---|---|---|
| zbytek z chatu | „Zde je upravená verze“, „Jasně! Tady máte…“, „Doufám, že vám tento článek pomohl“, „[Vaše jméno]“ | 🤖 silná | smazat |
| „ponořme se“ | „Pojďme se ponořit do…“ | 🤖 silná | „Podívejme se na…“, nebo rovnou k věci |
| tučné značky `**` | `**text**` v e-mailu nebo ve Wordu | 🤖 silná | skutečné tučné písmo, nebo nic (v .md se nehlásí) |
| dlouhá pomlčka | „Byl to okamžik — ale…“ | slabá, mimo verdikt | „ – “ (ČSN 01 6910); je i mezi položkami k posouzení |
| úvod o dnešní době | „V dnešní rychle se měnící době“, „Ve světě, kde…“ | slabá | začít rovnou věcí |
| nafouknutá důležitost | „hraje klíčovou roli“, „je nedílnou součástí“, „Klíčem k úspěchu je“ | slabá | říct, co přesně dělá |
| poučka | „Je důležité si uvědomit“, „stojí za zmínku“ | slabá | rovnou uvést fakt |
| ustálené obraty | „ať už jde o“, „a co se týče“ | slabá | „ať jde o“, „pokud jde o“ |
| „ať už jste…, nebo…“ | „Ať už jste malá firma, nebo korporace…“ | slabá | oslovit jednu skupinu konkrétně |
| ohlášení obsahu | „Pojďme se podívat“, „V tomto článku se podíváme“ | slabá | rovnou k věci |
| nabídka z chatu | „Pokud chcete, mohu…“, „Doufám, že vám to pomůže“ | slabá | smazat, pokud to není osobní dopis |
| závěrečné shrnutí | „Závěrem lze říci“, „Shrnuto a podtrženo“ | slabá | skončit novou myšlenkou |
| marketingová fráze | „odemknout potenciál“, „posunout na další úroveň“, „bezešvý“, „podtrhuje závazek“ | slabá | konkrétní přínos |
| anglický kalk | „adresovat problém“, „na denní bázi“, „vyjádřit zájem o“, „Chápeme, jak frustrující…“ | slabá | „řešit“, „denně“, říct to po česku |
| neurčitý zdroj | „Odborníci se shodují“, „Studie ukazují“ (bez citace) | slabá | jmenovat zdroj |
| „nejde jen o…, ale…“ | „Nejde jen o nástroje, ale o myšlení.“, „Není to změna. Je to revoluce.“ | slabá | říct kladné tvrzení přímo |
| trojice jednoslovných vět | „Rychle. Jednoduše. Efektivně.“ | slabá | dvě položky nebo jedna konkrétní |
| otázka a hned odpověď | „Výsledek? Vyšší produktivita.“ | slabá | jedna věta |
| výzva ke čtenáři | „A co vy?“ | slabá | smazat |
| stejná spojka na začátku odstavců | „Navíc,“ „Kromě toho,“ „Dále,“ (od 3×) | slabá | střídat, nebo vynechat |
| formát | seznam s tučnými štítky (od 3×), emoji jako odrážky, Velká Písmena V Nadpisu | jen výpis | prostý seznam, bez emoji, velké jen první písmeno |

**Verdikt** „text může působit strojově“ padne, když platí aspoň jedno:
v textu je zbytek z chatu, jsou v něm **3 a více druhů** formulací, nebo má
text aspoň 150 slov a slabých obratů je víc než jeden na 100 slov. Formátování
(kromě `**` mimo Markdown) a dlouhá pomlčka se nepočítají: dlouhou pomlčku
pravidla připouštějí a v novinách je běžná. Citace v „…“ i v "…" se přeskakují,
stejně jako dialog v beletrii (řádek začínající pomlčkou).

Změřeno (1.4.0): verdikt dostane 12 z 16 AI textů, podle kterých se ladilo,
ale 0 ze 4 psaných až potom, a žádný z 18 lidských ukázek ani ze 143
skutečných textů (zpravodajství, publicistika, encyklopedie, Neruda, nález ÚS).
Tichý text z AI bez frází (věcný e-mail, odpověď zákazníkovi) scanner nepozná,
ten posuzuješ čtením.

## Co pre-scan nevidí – posuď při čtení

- **Stejnorodost:** odstavce stejně dlouhé, každý končí shrnující větou,
  nikde jméno, číslo ani datum.
- **Trojice všude:** výčty pořád po třech („rychle, levně a spolehlivě“).
  Jednotlivě normální, nápadné je to až v opakování.
- **Alibistická vyváženost:** „na jednu stranu… na druhou stranu“ bez
  závěru, „obecně platí“, žádný postoj.
- **Hladké přechody:** každý odstavec navazuje spojkou, ale text nikam nevede.
- **Nadšené přívlastky bez obsahu:** „inovativní“, „komplexní“, „klíčový“
  ve větách, které nic konkrétního neříkají.

Jednotlivá slova jako „klíčový“, „efektivní“, „komplexní“, „v neposlední řadě“
nebo „robustní“ samostatně **nehlas**. V úřední, právní i technické češtině
jsou běžná.

## Falešné poplachy

- **Právní a úřední text** je z podstaty formulaický. Obrat „nedílnou součástí
  smlouvy“ je standard, scanner ho vynechává. „Závěrem“ v podání i „je třeba
  zdůraznit“ v rozhodnutí jsou v pořádku. Hranaté závorky ve vzoru smlouvy
  („[Jméno]“) jsou místa k vyplnění, ne zbytek z chatu.
- **Odborný text:** „výzkumy ukazují“ s citací (Novák 2019) je v pořádku.
- **Školní a novinová klišé** („v dnešní uspěchané době“) jsou starší než AI;
  hlas je jako slabou stopu, ne jako důkaz.
- **Citace, přímá řeč, cizí text:** nehodnoť.
- **Markdown dokumentace** (README, poznámky) má tučné štítky a nadpisy
  běžně. Formátování v ní je jen výpis a do verdiktu se nepočítá.
- **Beletrie:** dlouhá pomlčka na začátku řádku v dialogu je v pořádku
  (scanner ji nehlásí). Některá nakladatelství ji používají i uvnitř věty.

## Jak to podat ve výstupu

Oddíl „Stopy AI“ zařaď pod nálezy, ale před body k rozhodnutí. Obsahuje:
1. jednu větu s verdiktem („text tím strojově nepůsobí“ / „může působit
   strojově, hlavně kvůli…“),
2. tabulku *Kde · Obrat · Návrh*, u silných stop a nejvýš 8 dalších,
3. nabídku: „Mám tyto obraty v textu upravit?“

Ptá-li se uživatel, jestli text napsala AI: říct se to nedá (čtenáři se mýlí
skoro v polovině případů); vyjmenuj rysy, které tak mohou působit.

Když uživatel souhlasí, zapracuj návrhy vlastním opravným seznamem (`moje.json`)
stejně jako ostatní opravy a v reportu je uveď zvlášť. Dlouhou pomlčku nahraď
„ – “, ne spojovníkem „ - “, jak to dělají některé „humanizéry“. Ten zápis je
podle ČSN 01 6910 chybný. Při úpravě nenahrazuj jedno klišé jiným (místo
„hraje klíčovou roli“ ne „je zásadní“, ale co přesně dělá) a citace nech beze změny.

## Zdroje

- [W] Wikipedia: Signs of AI writing – en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- [AK] AI-Koditex, měřené nadužívání obratů v češtině – arxiv.org/abs/2509.22996
- [SB] Stylistické posuny češtiny z LLM – arxiv.org/abs/2509.10179
- [MI] Čtenáři rozpoznají AI text v 55–65 % (PLOS ONE 2025) – arxiv.org/abs/2505.01877
- [HR] Hradilová & Kij, Bohemistyka 26(2) 2026, doi 10.14746/bo.2026.2.6
- [KA] Kasík, Seznam Zprávy (2026) – záporný paralelismus, trojice
- [LU] Živě.cz – dlouhá pomlčka jako znak AI
- [CI] ciad.cz, [DG] detekcegpt.cz, [KO] pavelkovarik.cz/nepis-jako-robot –
  praktické seznamy, bez dat
