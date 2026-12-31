#!/usr/bin/env python3
"""Render a built deck, or any HTML page, with a Chromium-based browser.

    python3 scripts/render.py deck/index.html --out renders/ [--pdf deck.pdf] [--check check-inpage.json]
    python3 scripts/render.py deck/index.html --out renders/ --contact-sheet sheet.png [--cols 4]
    python3 scripts/render.py deck/index.html --filmstrip film.png [--film-at 150,450,900] [--film-slides s03,s05]
    python3 scripts/render.py handout.html --pdf handout.pdf
    python3 scripts/render.py preview.html --out renders/        (one full-page PNG)

Deck: one PNG per slide (every build and interactive step shown: the end state, ?still) at the
canvas size, a tagged PDF with one page per slide (reveal's ?print-pdf layout), the in-page checks
(?check), a contact sheet (every slide render in one grid, captioned with its number and id) and a
filmstrip: frames of each slide's arrival and of its first build steps, every animation paused and
set to the same moment, so motion can be seen in one PNG. Other pages: a full-page PNG and/or a
tagged PDF using the page's own @page size.

The browser is found via CHROME_PATH, then the usual install paths of Chrome, Chromium, Edge
and Brave, then PATH. It runs headless with a temporary profile and is driven over the
DevTools protocol (some builds open a start page that the plain --screenshot / --print-to-pdf
switches never get past). Exit code 3: no browser. Python 3.9+, standard library only.
"""
import argparse
import base64
import glob
import html
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

NO_BROWSER = ("render.py: no Chromium-based browser found (set CHROME_PATH to Chrome, Chromium, Edge or Brave). "
              "Fallback: run check_deck.py for the static checks, then open the deck and press C on each slide.")


class RenderError(Exception):
    pass


def find_browser():
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).is_file():
        return env
    if env:
        print(f"render.py: CHROME_PATH not found: {env}; searching the usual places", file=sys.stderr)
    patterns = []
    if sys.platform == "darwin":
        for root in ("/Applications", str(Path.home() / "Applications")):
            patterns += [f"{root}/Google Chrome.app/Contents/MacOS/Google Chrome",
                         f"{root}/Chromium.app/Contents/MacOS/Chromium",
                         f"{root}/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                         f"{root}/Brave*.app/Contents/MacOS/Brave*"]  # Brave Browser, Brave Origin, Beta…
    elif os.name == "nt":
        for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            root = os.environ.get(var)
            if root:
                patterns += [rf"{root}\Google\Chrome\Application\chrome.exe",
                             rf"{root}\Chromium\Application\chrome.exe",
                             rf"{root}\Microsoft\Edge\Application\msedge.exe",
                             rf"{root}\BraveSoftware\*\Application\brave.exe"]
    else:
        patterns += ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/opt/google/chrome/chrome",
                     "/usr/bin/chromium", "/usr/bin/chromium-browser", "/snap/bin/chromium",
                     "/usr/bin/microsoft-edge", "/usr/bin/brave-browser", "/opt/brave.com/brave*/brave*"]
    for pattern in patterns:
        for hit in sorted(glob.glob(pattern)):
            if os.path.isfile(hit) and os.access(hit, os.X_OK):
                return hit
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
                 "microsoft-edge", "microsoft-edge-stable", "msedge", "brave-browser", "brave"):
        hit = shutil.which(name)
        if hit:
            return hit
    return None


class WebSocket:
    """Minimal RFC 6455 client: text frames only, enough for the DevTools protocol."""

    def __init__(self, url):
        u = urllib.parse.urlparse(url)
        self.sock = socket.create_connection((u.hostname, u.port), timeout=180)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((f"GET {u.path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\n"
                           f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        self.buf = bytearray()
        while b"\r\n\r\n" not in self.buf:
            self._fill()
        end = self.buf.index(b"\r\n\r\n")
        status = bytes(self.buf[:end]).split(b"\r\n")[0]
        del self.buf[:end + 4]
        if b" 101 " not in status:
            raise RenderError(f"DevTools refused the connection: {status.decode(errors='replace')}")

    def _fill(self):
        chunk = self.sock.recv(1 << 20)
        if not chunk:
            raise RenderError("the browser closed the connection")
        self.buf.extend(chunk)

    def _read(self, n):
        while len(self.buf) < n:
            self._fill()
        data = bytes(self.buf[:n])
        del self.buf[:n]
        return data

    def send(self, text):
        payload, mask = text.encode(), os.urandom(4)
        n = len(payload)
        head = bytes([0x81]) + (bytes([0x80 | n]) if n < 126 else
                                bytes([0x80 | 126]) + struct.pack(">H", n) if n < 65536 else
                                bytes([0x80 | 127]) + struct.pack(">Q", n))
        self.sock.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def recv(self):
        parts = []
        while True:
            b0, b1 = self._read(2)
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            data = self._read(n)  # server frames are not masked
            op = b0 & 0x0F
            if op == 8:
                raise RenderError("the browser closed the connection")
            if op in (9, 10):  # ping / pong
                continue
            parts.append(data)
            if b0 & 0x80:
                return b"".join(parts).decode("utf-8")


class Browser:
    def __init__(self, exe, width, height):
        self.profile = tempfile.mkdtemp(prefix="render-profile-")
        self.proc = subprocess.Popen(
            [exe, "--headless=new", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
             "--hide-scrollbars", "--mute-audio", "--force-device-scale-factor=1", "--remote-debugging-port=0",
             "--export-tagged-pdf", "--generate-pdf-document-outline",
             # CPU raster: GPU raster shifts antialiasing of large type by a level from run to run
             "--disable-gpu-rasterization",
             f"--user-data-dir={self.profile}", f"--window-size={width},{height}", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            port = self._port()
            # Our own tab: the first one may be busy with the browser's start page.
            req = urllib.request.Request(f"http://127.0.0.1:{port}/json/new?about:blank", method="PUT")
            with urllib.request.urlopen(req, timeout=15) as r:
                target = json.load(r)
            self.ws = WebSocket(target["webSocketDebuggerUrl"])
            self.seq, self.events = 0, []
            self.call("Page.enable")
            self.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)
            # Reduced motion: talk.js then turns transitions off, so every capture is a settled slide.
            self.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
        except Exception:
            self.close()
            raise

    def _port(self):
        path, deadline = Path(self.profile) / "DevToolsActivePort", time.time() + 30
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise RenderError("the browser exited at start")
            try:
                return int(path.read_text().split()[0])
            except (OSError, ValueError, IndexError):
                time.sleep(0.1)
        raise RenderError("the browser did not start within 30 s")

    def call(self, method, **params):
        self.seq += 1
        my = self.seq
        self.ws.send(json.dumps({"id": my, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == my:
                if "error" in msg:
                    raise RenderError(f"{method}: {msg['error'].get('message')}")
                return msg.get("result", {})
            if "method" in msg:
                self.events.append(msg["method"])

    def js(self, expr):
        r = self.call("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            d = r["exceptionDetails"]
            raise RenderError(f"page script error: {d.get('exception', {}).get('description') or d.get('text')}")
        return r.get("result", {}).get("value")

    def wait(self, cond, seconds=30):
        return self.js(f"""new Promise((done) => {{ const t0 = Date.now();
            (function poll() {{ let ok = false; try {{ ok = !!({cond}); }} catch (e) {{}}
              if (ok) done(true); else if (Date.now() - t0 > {seconds * 1000}) done(false); else setTimeout(poll, 50); }})(); }})""")

    def goto(self, url, seconds=60):
        self.events.clear()
        self.call("Page.navigate", url=url)
        deadline = time.time() + seconds
        while "Page.loadEventFired" not in self.events:
            if time.time() > deadline:
                raise RenderError(f"timed out loading {url}")
            msg = json.loads(self.ws.recv())
            if "method" in msg:
                self.events.append(msg["method"])
        self.js("document.fonts.ready.then(() => true)")

    def pdf(self, path):
        opts = dict(printBackground=True, preferCSSPageSize=True, displayHeaderFooter=False)
        try:
            data = self.call("Page.printToPDF", generateTaggedPDF=True, generateDocumentOutline=True, **opts)["data"]
        except RenderError:  # older browsers without the tagged-PDF options
            data = self.call("Page.printToPDF", **opts)["data"]
        raw = base64.b64decode(data)
        Path(path).write_bytes(raw)
        return len(re.findall(rb"/Type\s*/Page\b", raw))

    def png(self, path, full_page=False):
        params = {"format": "png"}
        if full_page:
            size = self.call("Page.getLayoutMetrics")["cssContentSize"]
            params.update(captureBeyondViewport=True, clip={"x": 0, "y": 0, "width": size["width"], "height": size["height"], "scale": 1})
        Path(path).write_bytes(base64.b64decode(self.call("Page.captureScreenshot", **params)["data"]))

    def close(self):
        if getattr(self, "ws", None):
            self.ws.sock.close()
        try:
            self.proc.terminate()
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()
        shutil.rmtree(self.profile, ignore_errors=True)


def deck_config(text):
    """The TALK config build_deck.py writes into a deck, or None for other pages."""
    m = re.search(r"<script>window\.TALK = (\{.*?\});</script>", text, re.S)
    return json.loads(m.group(1)) if m else None


SETTLE = "new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))"


def filmstrip(b, url, talk, path, times, only=None, steps=3):
    """A row per arrival and per build step (up to `steps` a slide), a frame per time in ms after it."""
    b.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "no-preference"}])
    b.goto(url)
    if not b.wait("window.Reveal && Reveal.isReady() && window.talkReady"):
        raise RenderError("the deck did not start")
    w, h = talk["canvas"]
    rows = []
    for i, sid in enumerate(talk.get("slides") or []):
        if only and sid not in only:
            continue
        # Arrive the way the speaker does: from the slide before, with its builds shown and its motion finished.
        b.js(f"Reveal.slide({i - 1 if i else 1}, 0, 99); document.getAnimations().forEach((a) => {{ try {{ a.finish(); }} catch (e) {{ a.cancel(); }} }}); {SETTLE}")
        n = b.js(f"new Set(Array.from(Reveal.getSlides()[{i}].querySelectorAll('.fragment')).map((f) => f.dataset.fragmentIndex)).size")
        for k, go in enumerate([f"Reveal.slide({i}, 0, -1)"] + ["Reveal.nextFragment()"] * min(steps, n)):
            b.js(f"{go}; {SETTLE}")
            shots = []
            for t in times:
                b.js(f"document.getAnimations().forEach((a) => {{ a.pause(); a.currentTime = {t}; }}); "
                     f"document.querySelectorAll('svg').forEach((s) => {{ s.pauseAnimations(); s.setCurrentTime({t / 1000}); }}); {SETTLE}")
                shots.append(b.call("Page.captureScreenshot", format="png", clip={"x": 0, "y": 0, "width": w, "height": h, "scale": 0.25})["data"])
            b.js("document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) { a.cancel(); } })")
            rows.append((sid + (f" · build step {k}" if k else " · arrival"), shots))
    cells = "".join(f"<h2>{label}</h2><div>" + "".join(f'<figure><img src="data:image/png;base64,{s}" alt=""><figcaption>{t} ms</figcaption></figure>'
                                                       for t, s in zip(times, shots)) + "</div>" for label, shots in rows)
    page = Path(tempfile.mkdtemp(prefix="filmstrip-")) / "filmstrip.html"
    page.write_text("<!doctype html><meta charset='utf-8'><style>body { margin: 0; padding: 16px; background: #e9e9ec; font: 14px/1.3 system-ui, sans-serif; } "
                    f"div {{ display: flex; gap: 8px; }} figure {{ margin: 0; }} img {{ display: block; width: {w // 4}px; box-shadow: 0 1px 3px #0004; }} "
                    f"h2 {{ font-size: 15px; margin: 14px 0 6px; }}</style>{cells}", encoding="utf-8")
    try:
        b.goto(page.as_uri())
        b.png(path, full_page=True)
    finally:
        shutil.rmtree(page.parent, ignore_errors=True)
        b.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
    print(f"Wrote {path}: {len(rows)} rows × {len(times)} frames ({', '.join(f'{t} ms' for t in times)})")


def contact_sheet(b, pngs, path, cols=4):
    """All slide renders in one grid, each captioned with its file name (number and id), to judge the deck whole."""
    cells = "".join(f'<figure><img src="{Path(p).resolve().as_uri()}" alt=""><figcaption>{html.escape(Path(p).stem)}</figcaption></figure>'
                    for p in pngs)
    page = Path(tempfile.mkdtemp(prefix="sheet-")) / "sheet.html"
    page.write_text("<!doctype html><meta charset='utf-8'><style>body { margin: 0; padding: 16px; background: #e9e9ec; "
                    "font: 18px/1.3 system-ui, sans-serif; } main { display: grid; gap: 16px 12px; "
                    f"grid-template-columns: repeat({cols}, 1fr); }} figure {{ margin: 0; }} "
                    "img { display: block; width: 100%; box-shadow: 0 1px 3px #0004; } figcaption { margin-top: 4px; }</style>"
                    f"<main>{cells}</main>", encoding="utf-8")
    try:
        b.goto(page.as_uri())
        b.png(path, full_page=True)
    finally:
        shutil.rmtree(page.parent, ignore_errors=True)
    print(f"Wrote {path}: {len(pngs)} slides in {cols} columns")


def render(src, out=None, pdf=None, check=None, film=None, film_at=(150, 450, 900), film_slides=None, sheet=None, cols=4):
    src = Path(src).resolve()
    if not src.is_file():
        raise RenderError(f"not found: {src}")
    talk = deck_config(src.read_text(encoding="utf-8", errors="replace"))
    if (check or film or sheet) and not talk:
        raise RenderError("--check, --filmstrip and --contact-sheet need a deck built by build_deck.py")
    exe = find_browser()
    if not exe:
        print(NO_BROWSER, file=sys.stderr)
        sys.exit(3)
    url = src.as_uri()
    width, height = talk["canvas"] if talk else (1440, 900)
    b = Browser(exe, width, height)
    try:
        if talk:
            # talk.js sets talkReady once the faces are loaded and statements fitted (older decks lack it)
            ready = "window.Reveal && Reveal.isReady() && window.talkReady !== false"
            if out:
                Path(out).mkdir(parents=True, exist_ok=True)
                b.goto(url + "?still")  # end states: no motion, every interactive step shown
                b.wait(ready)
                pngs = []
                for i, sid in enumerate(talk.get("slides") or []):
                    # Fragment index 99 shows every build of the slide.
                    b.js(f"Reveal.slide({i}, 0, 99); new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))")
                    pngs.append(Path(out) / f"{i + 1:02d}-{sid or 'slide'}.png")
                    b.png(pngs[-1])
                print(f"Rendered {len(pngs)} slides to {out}")
                if sheet:
                    contact_sheet(b, pngs, sheet, cols)
            if pdf:
                b.goto(url + "?print-pdf")
                n = len(talk.get("slides") or [])
                if not b.wait(f"document.querySelectorAll('.reveal .slides .pdf-page').length >= {n} && window.talkReady !== false", 60):
                    raise RenderError("reveal's print layout did not finish")
                b.js("new Promise((r) => setTimeout(() => r(true), 300))")
                print(f"Wrote {pdf}: {b.pdf(pdf)} pages for {n} slides")
            if check:
                b.goto(url + "?check")
                if not b.wait("(document.getElementById('talk-check-results') || {}).textContent", 120):
                    raise RenderError("the in-page checks did not finish")
                result = json.loads(b.js("document.getElementById('talk-check-results').textContent"))
                Path(check).write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
                issues = sum(len(s["overflow"]) + len(s["small_text"]) + len(s["low_contrast"]) + s["missing_alt"] for s in result["slides"])
                design = len(((result.get("design") or {}).get("deck") or {}).get("findings") or [])
                print(f"Wrote {check}: {len(result['slides'])} slides checked, {issues} findings, {design} design findings")
            if film:
                filmstrip(b, url, talk, film, film_at, film_slides)
        else:
            b.goto(url)
            b.js("new Promise((r) => setTimeout(() => r(true), 1500))")  # let scripts and iframes settle
            if out:
                Path(out).mkdir(parents=True, exist_ok=True)
                target = Path(out) / f"{src.stem}.png"
                b.png(target, full_page=True)
                print(f"Wrote {target}")
            if pdf:
                print(f"Wrote {pdf}: {b.pdf(pdf)} pages")
    finally:
        b.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Render a deck (PNGs, PDF, in-page checks) or an HTML page (PNG, PDF).")
    ap.add_argument("html", help="deck/index.html, handout.html, preview.html, …")
    ap.add_argument("--out", help="folder for PNGs (deck: one per slide; other pages: one full-page PNG)")
    ap.add_argument("--pdf", help="write a tagged PDF here")
    ap.add_argument("--check", help="deck only: write the in-page check JSON here")
    ap.add_argument("--filmstrip", metavar="PNG", help="deck only: frames of each slide's arrival and first build steps")
    ap.add_argument("--film-at", default="150,450,900", metavar="MS,MS", help="filmstrip frame times after arrival (default 150,450,900)")
    ap.add_argument("--film-slides", metavar="ID,ID", help="filmstrip only these slide ids (default: all)")
    ap.add_argument("--contact-sheet", metavar="PNG", help="deck only, with --out: every slide render in one grid")
    ap.add_argument("--cols", type=int, default=4, help="contact sheet columns (default 4)")
    a = ap.parse_args(argv)
    if not (a.out or a.pdf or a.check or a.filmstrip):
        ap.error("nothing to do: give --out, --pdf, --check and/or --filmstrip")
    if a.contact_sheet and not a.out:
        ap.error("--contact-sheet needs --out: it lays out the slide renders")
    try:
        times = [int(t) for t in a.film_at.split(",") if t.strip()]
    except ValueError:
        ap.error("--film-at takes milliseconds, e.g. 150,450,900")
    try:
        render(a.html, a.out, a.pdf, a.check, a.filmstrip, times, [x.strip() for x in (a.film_slides or "").split(",") if x.strip()],
               a.contact_sheet, max(1, a.cols))
    except (RenderError, OSError) as e:
        print(f"render.py: error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
