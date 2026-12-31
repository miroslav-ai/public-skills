#!/usr/bin/env python3
"""An inline <svg> QR code for a Claude Slides deck (references/slides-artifact.md), made locally.

  qr_svg.py URL [--px 400] [--ink #111111] [--ground #ffffff] [--out qr.svg]

Uses the bundled qrcode-generator (assets/deck/vendor/qrcode.js, error correction M, as the reveal deck does) through
node when node is installed, else the segno package if it is installed. Never an online generator: some track scans.
The code keeps its 4-module quiet zone on its own ground, so it scans on a field slide too; each module is a whole
number of px, so no hairlines show between rows. Prints the <svg> (or writes --out).
Exit code 0; 2 when the URL can't be encoded; 3 when neither node nor segno is here (ask the speaker for a QR image).
"""
import argparse
import json
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

QRJS = Path(__file__).resolve().parent.parent / "assets" / "deck" / "vendor" / "qrcode.js"
QUIET = 4  # modules of quiet zone, as ISO/IEC 18004 asks
NODE_JS = """const qrcode = require(process.argv[1]);
qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8'];
const q = qrcode(0, 'M'); q.addData(process.argv[2]); q.make();
const n = q.getModuleCount(), rows = [];
for (let r = 0; r < n; r++) { let s = ''; for (let c = 0; c < n; c++) s += q.isDark(r, c) ? '1' : '0'; rows.push(s); }
process.stdout.write(JSON.stringify(rows));"""


class NoGenerator(Exception):
    pass


def matrix(url):
    """The QR modules as rows of '0'/'1' (dark = '1')."""
    if shutil.which("node") and QRJS.is_file():
        p = subprocess.run(["node", "-e", NODE_JS, str(QRJS), url], capture_output=True, text=True, timeout=60)
        if p.returncode:
            raise ValueError(p.stderr.strip().splitlines()[-1] if p.stderr.strip() else "qrcode.js failed")
        return json.loads(p.stdout)
    try:
        import segno
    except ImportError:
        raise NoGenerator from None
    q = segno.make(url, error="m", micro=False, boost_error=False)
    return ["".join("1" if v else "0" for v in row) for row in q.matrix]


def to_svg(rows, url, px=400, ink="#111111", ground="#ffffff"):
    """A Slides-safe <svg>: width/height equal the viewBox, aria-label, no <text>, no script, one path."""
    n = len(rows) + 2 * QUIET
    m = max(1, px // n)  # whole px per module
    size = m * n
    d = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            if row[x] == "1":
                start = x
                while x < len(row) and row[x] == "1":
                    x += 1
                d.append(f"M{(start + QUIET) * m} {(y + QUIET) * m}h{(x - start) * m}v{m}h-{(x - start) * m}z")
            else:
                x += 1
    label = escape(f"QR code: {url}", quote=True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" '
            f'role="img" aria-label="{label}"><rect width="{size}" height="{size}" fill="{ground}"/>'
            f'<path fill="{ink}" d="{"".join(d)}"/></svg>')


def main(argv=None):
    ap = argparse.ArgumentParser(description="Inline SVG QR code for a Claude Slides deck.")
    ap.add_argument("url")
    ap.add_argument("--px", type=int, default=400, help="target size in canvas px (rounded down to whole modules)")
    ap.add_argument("--ink", default="#111111")
    ap.add_argument("--ground", default="#ffffff")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    try:
        svg = to_svg(matrix(a.url), a.url, a.px, a.ink, a.ground)
    except NoGenerator:
        print("qr_svg: neither node nor the segno package is here, so no QR was made. Ask the speaker for a QR image "
              "made with a local tool (never an online generator), or for permission to install segno from PyPI.",
              file=sys.stderr)
        return 3
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        print(f"qr_svg: can't encode the URL: {e}", file=sys.stderr)
        return 2
    if a.out:
        Path(a.out).write_text(svg, encoding="utf-8")
        print(f"Wrote {a.out}: {len(svg) / 1000:.1f} KB (Slides allows 52 KB per <svg>)")
    else:
        sys.stdout.write(svg + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
