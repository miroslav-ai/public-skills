# Soubor .docx – podrobnosti

Postup (`scan --text`, pak `apply --scan`) je v SKILL.md, oddíl 3. Tady je, co tam není.

**Čistá kopie.** Uživatel, typicky právník, každou změnu vidí a přijme nebo odmítne.
Čistou kopii (`--mode clean`) dělej, jen když o ni požádá; chce-li obojí, spusť `apply`
dvakrát s jiným `-o`.

**Výpis odstavců.** Každý řádek je `[document:12] (Styl) text`; zahrnuje tabulky
(`document`), záhlaví, zápatí a poznámky (`header1`, `footer1`, `footnotes`, `endnotes`).
Značky: `␣` nezlomitelná mezera, `▣` obrázek nebo značka poznámky, `⇥` tabulátor,
`↵` zalomení řádku, `⟦…⟧` výsledek pole (křížový odkaz, datum, číslo stránky) nebo skrytý
text. Značky smíš kopírovat do `find`; v `replace` je dovolená jen `␣`. Text v `⟦…⟧`
se needituje: chybu v něm uveď jen v odpovědi.

**Dokument už obsahuje sledované změny.** Výpis na to upozorní a takové odstavce skript
nemění. Řekni uživateli, že je má nejdřív přijmout, nebo odmítnout.

**Přeskočené položky** (zásah do `⟦…⟧`, `▣`, tabulátoru či zalomení, nejednoznačné nebo
nenalezené místo) vyřeš doplněním `"p"`, `"nth"` nebo okolních slov.

**Komentáře.** O čem má uživatel rozhodnout přímo v dokumentu, dej do komentáře. Seznam
má pak podobu `{"edits": […], "comments": [{"p": "document:3", "find": "pane Smith",
"text": "Cizí jméno ponecháno; česky též Smithe/Smithi."}]}`. Hledají se v už opraveném
textu, jen v hlavním textu dokumentu. Dávej jich málo. Nejistou opravu s jasnou
doporučenou variantou dej rovnou jako sledovanou změnu, uživatel ji může odmítnout.

**Co skript kontroluje.** Před uložením ověří text po přijetí i po odmítnutí změn a počet
obrázků, odkazů, polí, poznámek a tabulek. Formátování a polohu vůči poli neověřuje:
u důležitého dokumentu se na výsledek podívej.

**Seznamy v souborech.** `scan -o edits.json` uloží výsledek pre-scanu; `apply` bere
i soubory (`apply smlouva.docx edits.json moje.json -o …`). Čísla v `--accept-review` jdou od 1
napříč seznamy v zadaném pořadí; neznámé číslo je chyba a nic se neuloží. `--changes`
vypíše tabulku provedených změn.

**Obchodní firma** (`ALFA s.r.o.`) se ve smlouvě často píše přesně podle
obchodního rejstříku – mezery v `s. r. o.` proto pre-scan dává jen
k posouzení; navrhni je jako 🟡, ne jako jistou chybu.

**Nezlomitelné mezery** do sledovaných změn nedávej – ani za jednopísmennými
předložkami, ani u §, dat a částek (byly by to desítky až stovky neviditelných
revizí); v opravách používej obyčejné mezery. Nezlomitelné mezery nabídni jako
samostatný sazební průchod do čisté kopie.
