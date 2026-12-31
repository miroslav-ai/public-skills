#!/usr/bin/env python3
"""Preview a Claude Slides deck from its local project folder: one PNG per slide, a contact sheet and a filmstrip.

    python3 scripts/preview_slides.py <root> --out preview/ [--contact-sheet sheet.png] [--cols 4]
    python3 scripts/preview_slides.py <root> --out preview-clicked/ --after-click
    python3 scripts/preview_slides.py <root> --filmstrip film.png [--film-at 150,450,900] [--film-slides s03,s05]

<root> is the folder that holds project/ (or project/ itself, or its deck.json). The script lays out every
slide (deck.json order, project/slides/<id>.html) on the deck's canvas under project/deck.css in one page,
<out>/slides-preview.html (or a temporary one), and renders it with render.py: the stills show each slide as it
lands, motion finished and no click taken; --after-click shows every click step taken (fragments .visible), so
text that changes colour on a click can be looked at. The filmstrip plays each arrival and the first click steps,
CSS animations and SMIL drawings alike.

It approximates the Slides viewer: line breaks and spacing can differ a little, and the viewer on claude.ai is the
final judge. <x-embed>s show their HTML before their script runs (what the PDF shows). Uploaded files (/_blob/<id>)
show only when --blobs names a folder holding them as <id>.<ext> (what Artifact read with path = the asset id
saves). Not measured here: overflow, text size and contrast (talk.js's in-page checks need the reveal.js engine);
look for them in the PNGs. Exit code 3: no browser. Python 3.9+, standard library only.
"""
import argparse
import html
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_deck  # noqa: E402
import render  # noqa: E402

# The viewer's own base, as far as the deck needs it: the canvas, flowing children, notes hidden.
BASE_CSS = """html, body { margin: 0; padding: 0; background: #fff; }
body { font-size: 32px; }
body > section { position: relative; box-sizing: border-box; width: %dpx; height: %dpx; overflow: hidden; }
body > section :is(h1, h2, h3, h4, p, ul, ol, figure, blockquote) { margin: 0; }
body > section > aside:last-child { display: none; }
iframe.x-embed { border: 0; background: transparent; }
"""

# Just enough of reveal's API for render.py's stills and filmstrip. Every slide stays laid out in one column (so CSS
# counters such as page numbers count as in the viewer); "showing" one moves it to the top of the viewport and
# restarts its CSS animations and SMIL clock. Fragments are grouped by data-fragment-index, then the rest in order.
SHIM = """(() => {
  const still = /[?&]still\\b/.test(location.search), AFTER = %s;
  const S = Array.from(document.querySelectorAll('body > section'));
  let cur = 0, f = -1;
  const steps = (s) => { const g = new Map(), rest = [];
    s.querySelectorAll('.fragment').forEach((e) => { const k = e.getAttribute('data-fragment-index');
      if (k === null) rest.push([e]); else g.set(+k, (g.get(+k) || []).concat(e)); });
    return Array.from(g.keys()).sort((a, b) => a - b).map((k) => g.get(k)).concat(rest); };
  const settle = () => { document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) { a.cancel(); } });
    S[cur].querySelectorAll('svg').forEach((v) => v.setCurrentTime(1e4)); };
  function show(k) {
    const st = steps(S[cur]); f = Math.min(k, st.length - 1);
    st.forEach((g, n) => g.forEach((e) => { e.classList.toggle('visible', n <= f); e.classList.toggle('current-fragment', n === f); }));
    if (still) settle();
  }
  window.Reveal = { isReady: () => true, getSlides: () => S, getIndices: () => ({ h: cur, f }),
    slide(i, h, k) { cur = i; document.body.style.transform = 'translateY(' + -S[i].offsetTop + 'px)';
      S[i].getAnimations({ subtree: true }).forEach((a) => { if (a.animationName) { a.cancel(); a.play(); } });
      S[i].querySelectorAll('svg').forEach((v) => v.setCurrentTime(0)); show(still && !AFTER ? -1 : k == null ? -1 : k); },
    nextFragment() {   // finished arrival animations drop out (their plain rule is the end state), so the filmstrip seeks only the step's own
      S[cur].getAnimations({ subtree: true }).forEach((a) => { if (a.animationName && a.playState === 'finished') a.cancel(); });
      show(f + 1); } };
  S.forEach((s) => steps(s).forEach((g, n) => g.forEach((e) => e.setAttribute('data-fragment-index', n))));   // as reveal renumbers
  window.talkReady = false;
  Reveal.slide(0, 0, -1);
  Promise.all([document.fonts.ready].concat(Array.from(document.images).map((i) => i.decode().catch(() => null))))
    .then(() => { window.talkReady = true; });
})();"""


def blob_file(blobs, blob_id):
    hits = sorted(Path(blobs).glob(f"{blob_id}.*")) if blobs else []
    return hits[0].resolve().as_uri() if hits else None


def slide_html(text, blobs):
    """One slide file as the page shows it: embeds as sandboxed frames without scripts, other scripts dropped,
    uploaded files pointed at --blobs."""
    def embed(m):
        style = re.search(r"""\bstyle\s*=\s*(["'])(.*?)\1""", m.group(1), re.S)
        return (f'<iframe class="x-embed" sandbox="" style="{html.escape(style.group(2)) if style else ""}" '
                f'srcdoc="{html.escape(m.group(2), quote=True)}"></iframe>')
    text = re.sub(r"<x-embed\b([^>]*)>(.*?)</x-embed>", embed, text, flags=re.S | re.I)
    text = re.sub(r"<script\b.*?</script>", "", text, flags=re.S | re.I)
    return re.sub(r"/?_blob/([0-9a-zA-Z]+)", lambda m: blob_file(blobs, m.group(1)) or m.group(0), text)


def build_page(root, talk_path=None, after_click=False, blobs=None):
    """(page HTML, talk config for render.py, notes) for the project under root."""
    proj = check_deck.slides_project(Path(root))
    if proj is None:
        raise render.RenderError(f"no project/deck.json under {root}")
    talk, slides, meta = check_deck.load_slides(proj, talk_path)
    w, h = talk.get("canvas") or [1920, 1080]
    deck = json.loads((proj / "deck.json").read_text(encoding="utf-8"))
    links, faces, notes = [], [], []
    for face in (deck.get("faces") or {}).values():
        if not isinstance(face, dict) or not face.get("family"):
            continue
        if face.get("href"):
            links.append(f'<link rel="stylesheet" href="{html.escape(face["href"])}">')
        elif face.get("src"):
            src = face["src"]
            if "_blob/" in src:
                src = blob_file(blobs, src.rsplit("/", 1)[-1]) or src
                if "_blob/" in src:
                    notes.append(f"face {face['family']} is an uploaded file ({face['src']}): pass --blobs to show it")
            faces.append(f"@font-face {{ font-family: {json.dumps(face['family'])}; src: url({json.dumps(src)});"
                         f" font-weight: {face.get('weight', '100 900')}; font-style: {face.get('style', 'normal')}; }}")
    body = "\n".join(slide_html(meta["raw"][s["id"]], blobs) for s in slides)
    unresolved = len(re.findall(r"""src=["']/?_blob/""", body))
    if unresolved:
        notes.append(f"{unresolved} uploaded file(s) (/_blob/…) aren't local and show empty: pass --blobs")
    if meta["missing"]:
        notes.append("no <section> in: " + ", ".join(meta["missing"]))
    config = {"canvas": [w, h], "slides": [s["id"] for s in slides]}
    page = (f'<!doctype html>\n<html lang="{html.escape(str(talk.get("lang") or "en"))}">\n<head>\n<meta charset="utf-8">\n'
            f'<base href="{proj.parent.resolve().as_uri()}/">\n'  # project/… paths in slides and deck.css resolve
            f'<title>{html.escape(str(talk.get("title") or "Slides"))}: preview</title>\n' + "\n".join(links) +
            f"\n<style>\n{BASE_CSS % (w, h)}{chr(10).join(faces)}\n</style>\n<style>\n" +
            "\n".join(meta["styles"]) + f"\n</style>\n</head>\n<body>\n{body}\n"
            # one line: render.py reads it back with a regex
            f"<script>window.TALK = {json.dumps(config).replace('</', '<' + chr(92) + '/')};</script>\n"
            f"<script>{SHIM % ('true' if after_click else 'false')}</script>\n</body>\n</html>\n")
    return page, config, notes


def main(argv=None):
    ap = argparse.ArgumentParser(description="Preview a Claude Slides project: PNGs, contact sheet, filmstrip.")
    ap.add_argument("root", help="the folder holding project/ (or project/, or project/deck.json)")
    ap.add_argument("--out", help="folder for one PNG per slide (and slides-preview.html)")
    ap.add_argument("--after-click", action="store_true", help="stills with every click step taken")
    ap.add_argument("--contact-sheet", metavar="PNG", help="with --out: every slide in one grid")
    ap.add_argument("--cols", type=int, default=4, help="contact sheet columns (default 4)")
    ap.add_argument("--filmstrip", metavar="PNG", help="frames of each slide's arrival and first click steps")
    ap.add_argument("--film-at", default="150,450,900", metavar="MS,MS", help="filmstrip frame times (default 150,450,900)")
    ap.add_argument("--film-slides", metavar="ID,ID", help="filmstrip only these slide ids (default: all)")
    ap.add_argument("--talk", help="talk.json (default: beside project/)")
    ap.add_argument("--blobs", help="folder of uploaded files saved as <id>.<ext>")
    a = ap.parse_args(argv)
    if not (a.out or a.filmstrip):
        ap.error("nothing to do: give --out and/or --filmstrip")
    if a.contact_sheet and not a.out:
        ap.error("--contact-sheet needs --out: it lays out the slide renders")
    try:
        times = [int(t) for t in a.film_at.split(",") if t.strip()]
    except ValueError:
        ap.error("--film-at takes milliseconds, e.g. 150,450,900")
    temp = None if a.out else Path(tempfile.mkdtemp(prefix="slides-preview-"))
    try:
        page, config, notes = build_page(a.root, a.talk, a.after_click, a.blobs)
        folder = temp or Path(a.out)
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / "slides-preview.html"
        target.write_text(page, encoding="utf-8")
        for n in notes:
            print(f"preview_slides.py: {n}", file=sys.stderr)
        render.render(target, a.out, film=a.filmstrip, film_at=times,
                      film_slides=[x.strip() for x in (a.film_slides or "").split(",") if x.strip()],
                      sheet=a.contact_sheet, cols=max(1, a.cols))
    except (render.RenderError, OSError, ValueError) as e:
        print(f"preview_slides.py: error: {e}", file=sys.stderr)
        return 1
    finally:
        if temp:
            shutil.rmtree(temp, ignore_errors=True)
    print(f"Preview of {len(config['slides'])} slides ({'after every click' if a.after_click else 'before any click'}); "
          "an approximation: the Slides viewer is the final judge.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
