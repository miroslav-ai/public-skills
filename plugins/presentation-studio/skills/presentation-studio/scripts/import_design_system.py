#!/usr/bin/env python3
"""Turn a Design System tokens.json into brand.css for the reveal.js deck (references/design-systems.md).

  import_design_system.py tokens.json [--deck deck/] [--out deck/brand/brand.css] [--theme light]
                          [--field-token NAME] [--fonts-dir DIR] [--name "System name"]

Reads the Design System artifact format (color.themes and color.tokens with per-theme values and {alias}
references, type.fonts / type.families / type.groups); missing parts are skipped. Writes:
- every colour token of the chosen theme as --ds-<name>, aliases resolved;
- a best guess at the deck's roles: --ground (surface/background), --ink (ink/text), --ink-2 (muted text),
  --ground-2, --field (field/brand/primary/accent, or --field-token), --field-ink (on-<field>), --chart-1… (chart-*);
- --font-head, --font-body and --font-mono from the families, the type scale as --ds-type-<style>-*;
- a comment block saying what was mapped and what Claude must still decide from the system's README.
Font files named in type.fonts that exist locally (beside tokens.json, or in --fonts-dir) are copied next to
brand.css; the talk.json lines to add are printed. Standard library only.
Exit code 0, or 2 when tokens.json can't be read.
"""
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

HEX = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")
ALIAS = re.compile(r"\{([\w.-]+)\}")
# Role guesses, most specific first; a name matches exactly, then as a prefix ("surface-1").
ROLES = {
    "--ground": ("ground", "background", "surface", "bg", "page", "canvas", "paper"),
    "--ink": ("ink", "text", "foreground", "fg", "on-surface", "on-background"),
    "--ink-2": ("ink-2", "ink-muted", "text-muted", "ink-secondary", "text-secondary", "muted"),
    "--ground-2": ("ground-2", "surface-alt", "surface-2", "background-alt", "bg-alt", "surface-muted", "surface-subtle"),
    "--field": ("field", "brand", "primary", "accent"),
}
NOT_A_ROLE = re.compile(r"(?:^on-|-(?:text|tint|light|hover|border|inverse|raised|ink|muted|subtle|deep)$)")
CHART = re.compile(r"^(?:chart|data|series)-(?!grid|axis|line|label|text|bg|background)")
HEAD_KEYS, BODY_KEYS, MONO_KEYS = ("display", "heading", "headings", "head", "title"), \
    ("body", "text", "sans", "base", "default", "serif"), ("mono", "code", "monospace")
FONT_EXT = {".woff2", ".woff", ".ttf", ".otf"}


def css_ident(name):
    return re.sub(r"[^\w-]+", "-", str(name)).strip("-").lower()


def themes_of(tokens):
    return [t.get("id") or t.get("name") for t in (tokens.get("color") or {}).get("themes") or [] if isinstance(t, dict)]


def pick_theme(tokens, wanted):
    ids = themes_of(tokens)
    if wanted:
        hit = next((i for i in ids if str(i).lower() == wanted.lower()), None)
        if hit is None and ids:
            raise ValueError(f"theme {wanted!r} not found; the system has: {', '.join(map(str, ids))}")
        return hit or wanted
    return "light" if "light" in ids else (ids[0] if ids else None)


def colour_values(tokens, theme):
    """{name: value} for the theme; a value missing for the theme falls back to the first one given."""
    out = {}
    for t in (tokens.get("color") or {}).get("tokens") or []:
        if not isinstance(t, dict) or not t.get("name"):
            continue
        v = t.get("value")
        if isinstance(v, dict):
            v = v.get(theme) if theme in v else next(iter(v.values()), None)
        if v is not None:
            out[str(t["name"])] = str(v)
    return out


def resolve(values):
    """Replace {name} references (also {color.name}); a cycle or an unknown name is left as written."""
    def one(name, seen):
        v = values.get(name)
        if v is None or name in seen:
            return None
        return ALIAS.sub(lambda m: one(m.group(1).removeprefix("color."), seen | {name}) or m.group(0), v)
    return {k: one(k, frozenset()) for k in values}


def hex6(value):
    """#rrggbb for a hex colour (alpha dropped), else None: the build reads only six-digit hex for the roles."""
    v = (value or "").strip()
    if not HEX.fullmatch(v):
        return None
    h = v[1:]
    h = "".join(c * 2 for c in h) if len(h) == 3 else h[:6]
    return "#" + h.lower()


def guess(names, candidates):
    for c in candidates:
        if c in names:
            return c
    for c in candidates:
        for n in names:
            if n.startswith(c + "-") and not NOT_A_ROLE.search(n):
                return n
    return None


def family_keys(families):
    keys = list(families)
    body = next((k for k in BODY_KEYS if k in families), keys[0] if keys else None)
    head = next((k for k in HEAD_KEYS if k in families), body)
    mono = next((k for k in MONO_KEYS if k in families), None)
    return head, body, mono


def import_system(tokens, deck, out, theme=None, field_token=None, fonts_dir=None, name=None, base=None):
    """Writes brand.css (and copies fonts). Returns (summary lines, talk.json additions)."""
    theme = pick_theme(tokens, theme)
    raw = colour_values(tokens, theme)
    values = resolve(raw)
    name = name or tokens.get("name") or (base and (base.parent.name if base.name == "project" else base.name)) \
        or "design system"
    lines, todo, roles = [], [], {}
    for role, cands in ROLES.items():
        key = field_token if role == "--field" and field_token else guess(values, cands)
        if role == "--field" and field_token and field_token not in values:
            raise ValueError(f"--field-token {field_token!r} isn't a colour token of this system")
        hx = hex6(values.get(key)) if key else None
        if key and hx:
            roles[role] = (key, hx)
        elif key:
            todo.append(f"{role}: token {key} is {values.get(key)!r}, not a hex colour; set it by hand")
    if "--field" in roles:
        on = f"on-{roles['--field'][0]}"
        if hex6(values.get(on)):
            roles["--field-ink"] = (on, hex6(values[on]))
    charts = [k for k in values if CHART.match(k) and hex6(values[k])][:6]
    for i, k in enumerate(charts, 1):
        roles[f"--chart-{i}"] = (k, hex6(values[k]))

    ty = tokens.get("type") or {}
    families = {str(k): str(v) for k, v in (ty.get("families") or {}).items()}
    head, body, mono = family_keys(families)
    fonts_css = {r: families[k] for r, k in (("--font-head", head), ("--font-body", body), ("--font-mono", mono)) if k}
    scale = []
    for g in ty.get("groups") or []:
        for s in (g.get("styles") or []) if isinstance(g, dict) else []:
            if not isinstance(s, dict) or not s.get("name"):
                continue
            n = css_ident(s["name"])
            for key, suffix in (("fontSize", "size"), ("lineHeight", "line-height"), ("fontWeight", "weight"),
                                ("letterSpacing", "letter-spacing")):
                if s.get(key) is not None:
                    scale.append((f"--ds-type-{n}-{suffix}", s[key]))

    out.parent.mkdir(parents=True, exist_ok=True)
    font_entries, missing_fonts = [], []
    search = [d for d in (base, Path(fonts_dir) if fonts_dir else None) if d]
    for f in ty.get("fonts") or []:
        if not isinstance(f, dict):
            continue
        rel = f.get("file") or f.get("path") or f.get("src") or ""
        src = next((d / rel for d in search if rel and (d / rel).is_file()), None)
        if src is None and fonts_dir and rel:  # a read that saved only the file
            src = next((p for p in [Path(fonts_dir) / Path(rel).name] if p.is_file()), None)
        if src is None or src.suffix.lower() not in FONT_EXT:
            missing_fonts.append(f"{f.get('family', '?')}: {rel or '(no file named)'}")
            continue
        dest = out.parent / "fonts" / src.name
        dest.parent.mkdir(exist_ok=True)
        if src.resolve() != dest.resolve():
            shutil.copy2(src, dest)
        entry = {"family": f.get("family") or src.stem, "path": Path(os.path.relpath(dest, deck)).as_posix()}
        entry.update({k: f[k] for k in ("weight", "style", "stretch", "unicode_range") if f.get(k)})
        font_entries.append(entry)

    unsafe = [k for k, v in values.items() if v is None or re.search(r"[{};]", v)]  # would break a :root parser
    todo += [f"token {k} has an unresolved reference ({raw.get(k)!r}): left out" for k in unsafe]
    if not roles:
        todo.append("no colour role could be mapped: set --ground, --ink and --field by hand from the README")
    if "--field" in roles and roles["--field"][1] == roles.get("--ink", (None, None))[1]:
        todo.append(f"--field ({roles['--field'][0]}) is the same colour as the ink: the system may have no field "
                    "colour; read the README on colour fields before using field slides")
    todo += [f"font not found locally, read it from the system and rerun with --fonts-dir: {m}" for m in missing_fonts]
    if fonts_css and not font_entries:
        todo.append("no font file embedded: unless the families are on the venue machine, the deck's voice changes there")
    decide = [
        "which slides take the field colour (title, seams, close, statements?), and which topic colour each uses",
        "logo: file, where it goes, on which grounds, clear space; put it on title and close only unless the README says",
        "imagery: photos, stock, AI images, icons, illustrations allowed or not",
        "type: casing, weights, italics, headline colour, eyebrows or page numbers the system asks for",
        "the type scale above is for screens: on the 1920 x 1080 canvas keep the size floors and use its ratios",
        "accessibility gates still win: check contrast of every role pair and chart colour (check_deck.py)",
    ]
    mapped = [f"{r} <- {k} {v}" for r, (k, v) in roles.items()] + [f"{r} <- {v}" for r, v in fonts_css.items()]
    comment = "\n".join(
        [f"/* Design system: {name} - theme {theme or '(none)'} - generated by import_design_system.py",
         "   Mapped:"] + [f"   - {m}" for m in mapped or ["(nothing)"]] +
        ["   Still to decide from the README:"] + [f"   - {t}" for t in todo + decide] + ["*/"])
    decl = [f"  --ds-{css_ident(k)}: {v};" for k, v in values.items() if k not in unsafe]
    decl += [f"  {r}: {v};" for r, (_, v) in roles.items()]
    decl += [f"  {r}: {v};" for r, v in fonts_css.items()]
    decl += [f"  {k}: {v};" for k, v in scale]
    out.write_text(comment + "\n:root {\n" + "\n".join(decl) + "\n}\n", encoding="utf-8")

    talk = {"design_system": name, "brand_css": Path(os.path.relpath(out, deck)).as_posix()}
    if font_entries:
        talk["fonts"] = font_entries
    summary = [f"Wrote {out}: {len(values)} colour tokens from theme {theme or '(none)'}, {len(roles)} roles, "
               f"{len(scale)} type-scale values, {len(font_entries)} font file(s)."] + \
              [f"  {m}" for m in mapped] + [f"  To decide: {t}" for t in todo]
    return summary, talk


def main(argv=None):
    ap = argparse.ArgumentParser(description="Design System tokens.json -> brand.css for the reveal.js deck.")
    ap.add_argument("tokens")
    ap.add_argument("--deck", default="deck", help="the deck folder talk.json lives in (default: deck)")
    ap.add_argument("--out", help="brand.css to write (default: <deck>/brand/brand.css)")
    ap.add_argument("--theme", help="theme id or name (default: light, else the first)")
    ap.add_argument("--field-token", help="the colour token to use as --field")
    ap.add_argument("--fonts-dir", help="where the system's font files were saved, if not beside tokens.json")
    ap.add_argument("--name", help="the design system's name (default: its name in tokens.json)")
    a = ap.parse_args(argv)
    path, deck = Path(a.tokens), Path(a.deck)
    try:
        tokens = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(tokens, dict):
            raise ValueError("not a JSON object")
        summary, talk = import_system(tokens, deck, Path(a.out) if a.out else deck / "brand" / "brand.css", a.theme,
                                      a.field_token, a.fonts_dir, a.name, path.resolve().parent)
    except (OSError, ValueError) as e:
        print(f"import_design_system: {e}", file=sys.stderr)
        return 2
    print("\n".join(summary))
    print("Add to talk.json:\n" + json.dumps(talk, ensure_ascii=False, indent=2)[1:-1].strip("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
