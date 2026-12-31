# public-skills

Claude plugins from AgiLawyer, free to install. Generated from the provider's source repo; don't edit
here, changes are overwritten on the next release.

- **czech-proofreader**: Korektura českého textu – pravopis, gramatika a typografie podle PČP, IJP a ČSN 01 6910 i obraty jako z AI; u .docx sledované změny. Použij, když uživatel dá konkrétní český text (v chatu nebo v souboru) a chce ho zkontrolovat: „zkontroluj“, „korektura“, „oprav chyby“, „pravopis“, „čárky“, „nezní to jako AI?“, „proofread this Czech text“. Korekturu .docx dělej tímto skillem, ne skillem docx. Nepoužívej pro obecné dotazy na češtinu bez textu, jiný jazyk, fact-checking ani přepis stylu.
- **product-shots**: Turns real app screenshots into framed, annotated marketing images with sensitive data covered: crop, solid redaction boxes, numbered callouts with a legend, an optional window bar, at 2x. Use for "make a product shot", "hero image from this screenshot", "annotate this screenshot", "hide client data in a screenshot", "screenshot na web", "začerni údaje na screenshotu". Not for taking the screenshot itself, diagrams or illustrations. Works on PNG or JPEG files; never logs in.
- **presentation-studio**: Prepares a talk and its slides from any topic, from a keynote or lecture to a pitch, board update or workshop, in Claude Slides, PowerPoint, Google Slides or an HTML deck. Use for "make me slides", "pitch deck", "help me prepare a talk", "review my slides", "coach my rehearsal", "prezentace", "přednáška", "připrav mi slajdy". Writes the storyline, deck, speaker notes, Q&A prep and handout. Not for small edits to an existing .pptx (the pptx skill), posters or video.
- **decompose-a-function**: Decides which parts of a job, team or process go to AI and which stay human, then builds the top ones as skills, scheduled tasks, connector workflows or scripts. Use for "what could AI take over in my work", "what should stay human", automations for a client, an AI workshop; Czech „co z mé práce automatizovat“, „co může převzít AI“, „AI workshop pro kancelář“. Not for refactoring code, tracker tickets, pricing a build, an already specified skill (skill-creator) or slides (presentation-studio).

## Claude app (claude.ai or desktop)

1. Open Customize > Plugins > Add > Add marketplace > Add from a repository.
2. Paste `https://github.com/miroslav-ai/public-skills`.
3. Add the plugins you want.

## Claude Code

```
/plugin marketplace add miroslav-ai/public-skills
/plugin install <plugin>@public-skills
```
