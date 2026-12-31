# Soubor .docx – sledované změny

Načti, když je vstupem `.docx`. Skripty jsou ve složce skillu (viz SKILL.md, Před začátkem).

Výchozí výstup je **dokument se sledovanými změnami** (revize ve Wordu):
uživatel – typicky právník – každou opravu vidí a přijme nebo odmítne.
Čistou kopii (`--mode clean`) dělej, jen když o ni výslovně požádá; chce-li
obojí, spusť `apply` dvakrát.

1. **Text odstavců:**
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/docx_redline.py" extract smlouva.docx
   ```
   Každý řádek je `[document:12] (Styl) text`; zahrnuje tabulky, záhlaví,
   zápatí a poznámky pod čarou. Značky: `␣` nezlomitelná mezera,
   `▣` obrázek nebo značka poznámky, `⇥` tabulátor, `↵` zalomení řádku,
   `⟦…⟧` výsledek pole (křížový odkaz, datum, číslo stránky) nebo skrytý
   text. Značky smíš kopírovat do `find`; v `replace` je dovolená jen `␣`.
   Text v `⟦…⟧` se needituje – chyba v poli se opravuje v poli samém, uveď
   ji jen v reportu. Hlásí-li výpis, že dokument už obsahuje sledované
   změny, řekni to uživateli: takové odstavce skript nemění (je třeba je
   nejdřív přijmout, nebo odmítnout).
2. **Pre-scan:** `docx_redline.py scan smlouva.docx -o edits.json` (navíc hlídá
   tečku za nadpisem podle stylu). Vypíše očíslované položky k posouzení
   s kontextem a blok „Stopy AI“ (SKILL.md, oddíl 4).
3. **Sémantická kontrola** odstavec po odstavci (SKILL.md, oddíl 4); u smluv
   v `references/pravnicka-typografie.md` vyhledej (grep) pravidla pro to, co
   v dokumentu je (§, Sb., sp. zn., označení stran). Celá má přes 400 řádků.
   Nezlomitelné mezery z ní do sledovaných změn nepřidávej, jen je zmiň.
4. **Vlastní opravný seznam** (`moje.json`) jako v SKILL.md, oddíl 2 – položky z `"review"`
   se samy neaplikují; přijaté předej `apply` čísly: `--accept-review 1,3,4` (nebo `all`),
   číslováno od 1 napříč seznamy v pořadí, jak jsou zadány, v souboru shora; neznámé číslo
   = chyba a nic se neuloží. V `moje.json` místo `"line"` uváděj `"p"` z výpisu:
   `{"p": "document:10", "find": "rozhodnutí které", "replace": "rozhodnutí, které", "reason": "čárka před vedlejší větou"}`.
   Věci, o kterých má rozhodnout uživatel přímo v dokumentu, dej do
   `"comments"`: `{"p": "document:3", "find": "pane Smith", "text": "Cizí jméno ponecháno; česky též Smithe/Smithi."}`.
   Komentářů dávej málo – jen to, co by v chatu zapadlo. Komentáře se hledají
   v už opraveném textu. 🟡 položku dej do dokumentu jako sledovanou změnu,
   je-li doporučená varianta jasná (uživatel ji může odmítnout); jinak ji
   nech jen v reportu nebo v komentáři.
5. **Aplikuj:**
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/docx_redline.py" apply smlouva.docx edits.json moje.json \
       -o smlouva_opraveno.docx --changes
   ```
   Skript mění jen text a jako změnu označí jen to, co se opravdu liší: doplněná
   čárka je jen vložení, změněné slovo se škrtne a vloží celé.
   Každou položku před zápisem ověří; přeskočí ty,
   které zasahují do `⟦…⟧`, `▣`, tabulátoru či zalomení, jsou nejednoznačné
   nebo nenalezené (vyřeš je doplněním `"p"` / `"nth"` nebo kontextu).
   Vloženou interpunkci umístí mimo hypertextový odkaz či pole a dá jí
   formát okolního textu. Po zápisu ověří, že přijetím změn vznikne opravený
   text, odmítnutím původní a že počet obrázků, odkazů, polí, poznámek
   a tabulek se nezměnil; jinak soubor neuloží (vypíše proč). Formátování
   a polohu vůči poli tato kontrola neověřuje – u důležitých dokumentů se
   podívej na výsledek. Pro kontrolu textu spusť
   `docx_redline.py scan smlouva_opraveno.docx -o kontrola.json` a přečti
   `kontrola.json` (skenuje text po přijetí všech změn).
6. Předej soubor a v chatu dej souhrn, tabulku změn a body k rozhodnutí (SKILL.md, oddíl 6);
   jednou větou nabídni i čistou kopii bez revizí.

**Obchodní firma** (`ALFA s.r.o.`) se ve smlouvě často píše přesně podle
obchodního rejstříku – mezery v `s. r. o.` proto pre-scan dává jen
k posouzení; navrhni je jako 🟡, ne jako jistou chybu.

**Nezlomitelné mezery** do sledovaných změn nedávej – ani za jednopísmennými
předložkami, ani u §, dat a částek (byly by to desítky až stovky neviditelných
revizí); v opravách používej obyčejné mezery. Nezlomitelné mezery nabídni jako
samostatný sazební průchod do čisté kopie.
