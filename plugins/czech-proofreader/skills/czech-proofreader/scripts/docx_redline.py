#!/usr/bin/env python3
"""
docx_redline.py — proofread a .docx: list its paragraphs, pre-scan them, and
apply edit lists as tracked changes (or as clean edits), with comments.

    python3 docx_redline.py extract smlouva.docx
    python3 docx_redline.py scan smlouva.docx --text [-o edits.json] [--min-severity warning]
    python3 docx_redline.py apply smlouva.docx --scan --accept-review 1,3 - \\
        -o smlouva_opraveno.docx [--changes] [--mode tracked|clean] [--author NAME] < moje.json

--scan runs the pre-scan again as the first edit list and prints what is left in the result;
edit lists may also be files (edits.json moje.json).

Paragraphs are numbered per part: document:N, header1:N, footer1:N,
footnotes:N, endnotes:N (tables included). In the text "␣" is a non-breaking
space, "⇥" a tab, "↵" a line break, "▣" an image or a note mark, and
"⟦…⟧" a field result or hidden text — none of those can be edited, and only
"␣" may appear in a replacement.

Edit items: {"p", "find", "replace", "reason"} plus optional "offset" (from
scan) or "nth". Comments: {"p", "find", "text"}, looked up in the corrected
text, main document only. Paragraphs that already contain tracked changes
are never edited. "review" items from scan are applied only when accepted
with --accept-review all or --accept-review 1,3,4 (numbered from 1 across the
edit lists in the order given, then in file order; an unknown number stops
with an error and nothing is written).

Each edit is marked only where it really differs (words, spaces and
punctuation compared as whole tokens): an added comma is a bare insertion,
a changed word is deleted and inserted whole.

Before writing, apply checks that accepting all changes gives the corrected
text, rejecting them gives the original, and that the number of images,
links, fields, notes and tables is unchanged; otherwise nothing is saved.

Requires lxml (installed with python-docx).
"""

from __future__ import annotations

import argparse
import copy
import datetime
import difflib
import json
import os
import re
import sys
import zipfile
from collections import Counter

try:
    from lxml import etree
except ImportError:
    print("lxml required: pip install python-docx (or pip install lxml)", file=sys.stderr)
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import apply_fixes  # type: ignore
import regex_scan   # type: ignore

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = "{%s}" % W_NS
NS = {"w": W_NS}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
MC_FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
PART_RE = re.compile(r"^word/(document|header\d+|footer\d+|footnotes|endnotes)\.xml$")
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
COMMENTS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments"
COMMENTS_CT = "application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"

NBSP = " "
NBSP_MARK = "␣"
MARKERS = set("⇥↵▣⟦⟧‑")
OBJECTS = {W + t for t in ("drawing", "pict", "object", "footnoteReference", "endnoteReference", "sym")}
SKIP = {W + t for t in ("pPr", "rPr", "sdtPr", "sdtEndPr")}
# Characters regex_scan sees instead of the display markers (same length, so offsets hold).
PARSER = etree.XMLParser(remove_blank_text=False, resolve_entities=False)
SCAN_MAP = str.maketrans({NBSP_MARK: NBSP, "⇥": "\t", "↵": "\n", "▣": "￼", "⟦": "￼",
                          "⟧": "￼", "‑": "￼"})


class Skip(Exception):
    pass


class Ch:
    """One display character: k is "text" (editable), "field" or "marker"."""
    __slots__ = ("d", "k", "r", "t", "i", "link", "elem")

    def __init__(self, d, k, r=None, t=None, i=None, link=None, elem=None):
        self.d, self.k, self.r, self.t, self.i, self.link, self.elem = d, k, r, t, i, link, elem


def _on(el, tag):
    """True if a w:rPr toggle such as w:vanish is switched on."""
    x = el.find(W + tag) if el is not None else None
    return x is not None and x.get(W + "val", "true") not in ("0", "false", "off")


def para_chars(p, view="accept"):
    """Display characters of a paragraph as Word shows it after accepting
    (view="accept") or rejecting (view="reject") all tracked changes."""
    out = []
    fields = []  # stack of [state, shown]: state "instr" | "result"

    def in_result():
        return any(f[0] == "result" for f in fields)

    def run(r, link):
        hidden = _on(r.find(W + "rPr"), "vanish")
        if hidden:
            out.append(Ch("⟦", "marker", r, link=link, elem=r))
        for c in r:
            tag = c.tag
            if tag == W + "fldChar":
                kind = c.get(W + "fldCharType")
                if kind == "begin":
                    fields.append(["instr", False])
                elif kind == "separate" and fields:
                    fields[-1][0] = "result"
                    if not any(f[1] for f in fields[:-1]):
                        fields[-1][1] = True
                        out.append(Ch("⟦", "marker", r, link=link, elem=r))
                elif kind == "end" and fields:
                    if fields.pop()[1]:
                        out.append(Ch("⟧", "marker", r, link=link, elem=r))
                continue
            if fields and not in_result():
                continue  # field instructions are not displayed
            if tag in (W + "t", W + "delText"):
                kind = "field" if (in_result() or hidden) else "text"
                for i, ch in enumerate(c.text or ""):
                    out.append(Ch(NBSP_MARK if ch == NBSP else ch, kind, r, c, i, link))
            elif tag in (W + "tab", W + "ptab"):
                out.append(Ch("⇥", "marker", r, link=link, elem=r))
            elif tag in (W + "br", W + "cr"):
                out.append(Ch("↵", "marker", r, link=link, elem=r))
            elif tag in OBJECTS:
                out.append(Ch("▣", "marker", r, link=link, elem=r))
            elif tag == W + "noBreakHyphen":
                out.append(Ch("‑", "marker", r, link=link, elem=r))
        if hidden:
            out.append(Ch("⟧", "marker", r, link=link, elem=r))

    def walk(node, link):
        for c in node:
            tag = c.tag
            if tag == W + "r":
                run(c, link)
            elif tag == W + "hyperlink":
                walk(c, c)
            elif tag in (W + "ins", W + "moveTo"):
                if view == "accept":
                    walk(c, link)
            elif tag in (W + "del", W + "moveFrom"):
                if view == "reject":
                    walk(c, link)
            elif tag == W + "fldSimple":
                out.append(Ch("⟦", "marker", link=link, elem=c))
                fields.append(["result", True])
                walk(c, link)
                fields.pop()
                out.append(Ch("⟧", "marker", link=link, elem=c))
            elif tag in SKIP or tag == MC_FALLBACK or not isinstance(tag, str):
                continue
            elif len(c):
                walk(c, link)  # smartTag, sdt/sdtContent, customXml, AlternateContent

    walk(p, None)
    return out


def display(chars):
    return "".join(c.d for c in chars)


def has_revisions(p):
    return next(p.iter(W + "ins", W + "del", W + "moveFrom", W + "moveTo"), None) is not None


def paragraphs(root):
    return [p for p in root.iter(W + "p")
            if not any(a.tag == MC_FALLBACK for a in p.iterancestors())]


# ──────────────────────────────────────────────────────────────────────────
# Package
# ──────────────────────────────────────────────────────────────────────────

def _part_order(name):
    kind = re.match(r"[a-z]+", name).group(0)
    num = int(re.sub(r"\D", "", name) or 0)
    return (["document", "header", "footer", "footnotes", "endnotes"].index(kind), num)


class Doc:
    def __init__(self, path):
        with zipfile.ZipFile(path) as z:
            self.infos = z.infolist()
            self.raw = {i.filename: z.read(i.filename) for i in self.infos}
        parser = PARSER
        self.parts = {}
        for name in self.raw:
            m = PART_RE.match(name)
            if m:
                self.parts[m.group(1)] = etree.fromstring(self.raw[name], parser)
        if "document" not in self.parts:
            raise ValueError(f"{path}: není to dokument Wordu (chybí word/document.xml)")
        self.order = sorted(self.parts, key=_part_order)
        self.styles, self.default_style = {}, "Normal"
        if "word/styles.xml" in self.raw:
            st = etree.fromstring(self.raw["word/styles.xml"], parser)
            for s in st.iter(W + "style"):
                name = s.find(W + "name")
                label = name.get(W + "val") if name is not None else s.get(W + "styleId")
                self.styles[s.get(W + "styleId")] = label
                if s.get(W + "type") == "paragraph" and s.get(W + "default") in ("1", "true"):
                    self.default_style = label

    def paras(self):
        for part in self.order:
            for n, p in enumerate(paragraphs(self.parts[part]), 1):
                yield f"{part}:{n}", p

    def style(self, p):
        ps = p.find(f"{W}pPr/{W}pStyle")
        return self.styles.get(ps.get(W + "val"), ps.get(W + "val")) if ps is not None else self.default_style

    def is_heading(self, p):
        ps = p.find(f"{W}pPr/{W}pStyle")
        names = [self.style(p), ps.get(W + "val") if ps is not None else ""]
        return (p.find(f"{W}pPr/{W}outlineLvl") is not None
                or any(re.match(r"(heading|nadpis|title|název)", n or "", re.I) for n in names))

    def counts(self):
        c = Counter()
        for root in self.parts.values():
            c["obrázky"] += sum(1 for _ in root.iter(W + "drawing", W + "pict", W + "object"))
            c["odkazy"] += sum(1 for _ in root.iter(W + "hyperlink"))
            c["pole"] += len(root.xpath(".//w:fldChar[@w:fldCharType='begin']", namespaces=NS))
            c["pole"] += sum(1 for _ in root.iter(W + "fldSimple"))
            c["poznámky"] += sum(1 for _ in root.iter(W + "footnoteReference", W + "endnoteReference"))
            c["tabulky"] += sum(1 for _ in root.iter(W + "tbl"))
        return c

    def save(self, path, extra=None):
        out = {}
        for part, root in self.parts.items():
            out[f"word/{part}.xml"] = etree.tostring(root, xml_declaration=True, encoding="UTF-8",
                                                     standalone=True)
        out.update(extra or {})
        tmp = path + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            names = [i.filename for i in self.infos]
            for name in names + [n for n in out if n not in self.raw]:
                z.writestr(name, out.get(name, self.raw.get(name)))
        os.replace(tmp, path)


# ──────────────────────────────────────────────────────────────────────────
# Editing runs
# ──────────────────────────────────────────────────────────────────────────

def _preserve(t):
    t.set(XML_SPACE, "preserve")


def _run_like(fmt):
    r = etree.Element(W + "r")
    rpr = fmt.find(W + "rPr") if fmt is not None else None
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    return r


def _text_run(fmt, text):
    r = _run_like(fmt)
    t = etree.SubElement(r, W + "t")
    t.text = text.replace(NBSP_MARK, NBSP)
    _preserve(t)
    return r


def split_run(run, child, idx):
    """Make a run boundary before character idx of child (a w:t)."""
    kids = [c for c in run if c.tag != W + "rPr"]
    k = kids.index(child)
    text = child.text or ""
    if 0 < idx < len(text):
        right = etree.Element(W + "t")
        right.text, child.text = text[idx:], text[:idx]
        _preserve(child)
        _preserve(right)
        moving = [right] + kids[k + 1:]
    else:
        moving = kids[k:] if idx == 0 else kids[k + 1:]
    if not moving or moving[0] is kids[0]:
        return
    new = _run_like(run)
    for m in moving:
        new.append(m)
    run.addnext(new)


def cut(p, pos):
    """Ensure a run boundary at display position pos."""
    chars = para_chars(p)
    if pos < len(chars) and chars[pos].k == "text":
        c = chars[pos]
        split_run(c.r, c.t, c.i)
    elif pos > 0 and chars[pos - 1].k == "text":
        c = chars[pos - 1]
        split_run(c.r, c.t, c.i + 1)


def _runs(chars, a, b):
    runs = []
    for c in chars[a:b]:
        if not runs or runs[-1] is not c.r:
            runs.append(c.r)
    return runs


def _plain_fmt(chars, a):
    """Format for text placed outside a link or field: the nearest plain text run."""
    for x in list(range(a - 1, -1, -1)) + list(range(a, len(chars))):
        if chars[x].k == "text" and chars[x].link is None:
            return chars[x].r
    return None


class Ctx:
    def __init__(self, doc, author, mode):
        self.author, self.mode = author, mode
        self.date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        ids = [0]
        for root in list(doc.parts.values()):
            for el in root.iter():
                v = el.get(W + "id") if isinstance(el.tag, str) else None
                if v and v.lstrip("-").isdigit():
                    ids.append(int(v))
        self.comments_root = None
        if "word/comments.xml" in doc.raw:
            self.comments_root = etree.fromstring(doc.raw["word/comments.xml"], PARSER)
            ids += [int(c.get(W + "id")) for c in self.comments_root.iter(W + "comment")
                    if (c.get(W + "id") or "").isdigit()]
        self.next = max(ids) + 1
        self.new_comments = 0

    def nid(self):
        self.next += 1
        return str(self.next - 1)

    def mark(self, kind):
        el = etree.Element(W + kind)
        el.set(W + "id", self.nid())
        el.set(W + "author", self.author)
        el.set(W + "date", self.date)
        return el


TOKEN_RE = re.compile(r"\w+|\W")


def change_pieces(old, new):
    """The parts of old that really change: [(i, j, ins)], old[i:j] becomes ins.

    Compares words, spaces and punctuation marks as whole tokens, so an added
    comma is a bare insertion and a changed word is replaced whole, never
    split into single letters.
    """
    ta, tb = TOKEN_RE.findall(old), TOKEN_RE.findall(new)
    at = [0]
    for t in ta:
        at.append(at[-1] + len(t))
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
    return [(at[i1], at[i2], "".join(tb[j1:j2]))
            for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"]


def apply_op(p, a, b, new, ctx):
    """Replace display text [a, b) of paragraph p with new, marking only what differs."""
    chars = para_chars(p)
    if any(c.k != "text" for c in chars[a:b]):
        raise Skip("zasahuje do pole, skrytého textu nebo značky (⟦…⟧ ▣ ⇥ ↵)")
    if MARKERS & set(new):
        raise Skip("v náhradě smí být ze značek jen ␣")
    # right to left, so the positions of the pieces still to do stay valid
    for i, j, ins in reversed(change_pieces(display(chars[a:b]), new)):
        _replace(p, a + i, a + j, ins, ctx)


def _replace(p, a, b, new, ctx):
    """Replace display text [a, b) (all plain text) with new."""
    chars = para_chars(p)
    tracked = ctx.mode == "tracked"
    if b > a:
        cut(p, a)
        cut(p, b)
        runs = _runs(para_chars(p), a, b)
        last = runs[-1]
        if new:
            nr = _text_run(runs[0], new)
            if tracked:
                ins = ctx.mark("ins")
                ins.append(nr)
                nr = ins
        for r in runs:
            if tracked:
                d = ctx.mark("del")
                r.addprevious(d)
                d.append(r)
                for t in r.findall(W + "t"):
                    t.tag = W + "delText"
                    _preserve(t)
                last = d
        if new:
            last.addnext(nr)
        if not tracked:
            for r in runs:
                r.getparent().remove(r)
        return
    # pure insertion at a
    if a > 0 and chars[a - 1].k == "field" or (a > 0 and chars[a - 1].d == "⟦" and a < len(chars)
                                                and chars[a].k == "field"):
        raise Skip("vložení uvnitř pole")
    cut(p, a)
    chars = para_chars(p)
    before = chars[a - 1] if a > 0 else None
    after = chars[a] if a < len(chars) else None
    if before is not None and before.k == "text":
        if before.link is not None and (after is None or after.link is not before.link):
            where, anchor, fmt = "after", before.link, _plain_fmt(chars, a)  # keep it outside the link
        else:
            where, anchor, fmt = "after", before.r, before.r
    elif after is not None and after.k == "text":
        if after.link is not None and (before is None or before.link is not after.link):
            where, anchor, fmt = "before", after.link, _plain_fmt(chars, a)
        else:
            where, anchor, fmt = "before", after.r, after.r
    elif before is not None and before.d == "⟧":
        where, anchor, fmt = "after", before.elem, _plain_fmt(chars, a)
    else:
        raise Skip("nelze umístit vložení (mezi značkami)")
    nr = _text_run(fmt, new)
    if tracked:
        ins = ctx.mark("ins")
        ins.append(nr)
        nr = ins
    (anchor.addnext if where == "after" else anchor.addprevious)(nr)


def _outer(run):
    parent = run.getparent()
    return parent if parent.tag in (W + "ins", W + "del") else run


def add_comment(p, a, b, text, ctx):
    chars = para_chars(p)
    if chars[a].k != "text" or chars[b - 1].k != "text":
        raise Skip("komentář musí začínat a končit na běžném textu")
    cut(p, a)
    cut(p, b)
    chars = para_chars(p)
    cid = ctx.nid()
    start = etree.Element(W + "commentRangeStart")
    start.set(W + "id", cid)
    _outer(chars[a].r).addprevious(start)
    end = etree.Element(W + "commentRangeEnd")
    end.set(W + "id", cid)
    _outer(chars[b - 1].r).addnext(end)
    ref = etree.Element(W + "r")
    etree.SubElement(ref, W + "commentReference").set(W + "id", cid)
    end.addnext(ref)
    if ctx.comments_root is None:
        ctx.comments_root = etree.Element(W + "comments", nsmap={"w": W_NS})
    com = etree.SubElement(ctx.comments_root, W + "comment")
    for k, v in (("id", cid), ("author", ctx.author), ("date", ctx.date),
                 ("initials", ctx.author[:1].upper() or "K")):
        com.set(W + k, v)
    cp = etree.SubElement(com, W + "p")
    t = etree.SubElement(etree.SubElement(cp, W + "r"), W + "t")
    t.text = text
    _preserve(t)
    ctx.new_comments += 1


def comments_package_parts(doc, ctx):
    """comments.xml plus, for a new one, its relationship and content type."""
    extra = {"word/comments.xml": etree.tostring(ctx.comments_root, xml_declaration=True,
                                                 encoding="UTF-8", standalone=True)}
    if "word/comments.xml" in doc.raw:
        return extra
    rels_name = "word/_rels/document.xml.rels"
    rels = etree.fromstring(doc.raw[rels_name], PARSER)
    if not any(r.get("Type") == COMMENTS_REL for r in rels):
        taken = {r.get("Id") for r in rels}
        n = 1
        while f"rIdKorektura{n}" in taken:
            n += 1
        rel = etree.SubElement(rels, "{%s}Relationship" % REL_NS)
        rel.set("Id", f"rIdKorektura{n}")
        rel.set("Type", COMMENTS_REL)
        rel.set("Target", "comments.xml")
        extra[rels_name] = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
    ct = etree.fromstring(doc.raw["[Content_Types].xml"], PARSER)
    if not any(o.get("PartName") == "/word/comments.xml" for o in ct):
        o = etree.SubElement(ct, "{%s}Override" % CT_NS)
        o.set("PartName", "/word/comments.xml")
        o.set("ContentType", COMMENTS_CT)
        extra["[Content_Types].xml"] = etree.tostring(ct, xml_declaration=True, encoding="UTF-8",
                                                      standalone=True)
    return extra


# ──────────────────────────────────────────────────────────────────────────
# Commands
# ──────────────────────────────────────────────────────────────────────────

def print_paras(doc):
    lines, revised = [], []
    for pid, p in doc.paras():
        text = display(para_chars(p))
        if not text.strip():
            continue
        flag = ""
        if has_revisions(p):
            revised.append(pid)
            flag = " [SLEDOVANÉ ZMĚNY]"
        lines.append(f"[{pid}] ({doc.style(p)}){flag} {text}")
    if revised:
        n = len(revised)
        print(f"POZOR: dokument už obsahuje sledované změny {'ve' if str(n)[0] in '234' else 'v'} {n} "
              f"{apply_fixes.cz_plural(n, 'odstavci', 'odstavcích', 'odstavcích')} "
              f"({', '.join(revised[:10])}{'…' if len(revised) > 10 else ''}). Text níže je po jejich "
              "přijetí; tyto odstavce skript nemění — nejdřív je přijmi, nebo odmítni.\n")
    print("\n".join(lines))


def cmd_extract(args):
    print_paras(Doc(args.docx))
    return 0


def scan_doc(doc, min_severity="warning"):
    """(edit list, unknown words, {pid: text}) of the document with its changes accepted."""
    result, unknown, texts = {"edits": [], "review": []}, [], {}
    for pid, p in doc.paras():
        chars = para_chars(p)
        text = display(chars)
        if not text.strip():
            continue
        texts[pid] = text
        found = []
        for f in regex_scan.scan(text.translate(SCAN_MAP), min_severity=min_severity):
            if f.length and all(chars[x].k == "text" for x in range(f.offset, f.offset + f.length)):
                d = f.to_dict()
                # no new non-breaking spaces as tracked changes (SKILL.md): plain spaces instead
                new_space = NBSP_MARK if NBSP in d["found"] else " "
                d["found"] = d["found"].replace(NBSP, NBSP_MARK)
                d["suggested"] = d["suggested"].replace(NBSP, new_space)
                if d["suggested"] != d["found"]:
                    found.append(d)
        el = apply_fixes.editlist_from_findings(found, where={"p": pid})
        editable = "".join(c if chars[x].k == "text" else "￼" for x, c in enumerate(text.translate(SCAN_MAP)))
        unknown += apply_fixes.add_spelling(el, editable, lambda o: {"p": pid})
        end = len(text.rstrip())
        if (doc.is_heading(p) and end and text[end - 1] == "." and not text[:end].endswith("..")
                and chars[end - 1].k == "text"):
            el["review"].append({"p": pid, "find": ".", "replace": "", "offset": end - 1,
                                 "reason": "Za nadpisem se tečka nepíše", "category": "nadpis",
                                 "severity": "warning"})
        result["edits"] += el["edits"]
        result["review"] += el["review"]
    return result, unknown, texts


def cmd_scan(args):
    doc = Doc(args.docx)
    result, unknown, texts = scan_doc(doc, args.min_severity)
    if args.text:
        print_paras(doc)
        print()
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    sys.stdout.write(apply_fixes.render_scan(result, unknown, lambda it: texts[it["p"]]))
    if not args.no_ai:
        sys.stdout.write(regex_scan.render_ai(*regex_scan.scan_ai("\n\n".join(texts.values()).translate(SCAN_MAP))))
    return 0


def cmd_apply(args):
    doc = Doc(args.docx)
    try:
        edits, comments = apply_fixes.load_edit_files(args.edits, args.accept_review,
                                                      scan_doc(doc, args.min_severity)[0] if args.scan else None)
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 2
    paras = list(doc.paras())
    by_id = dict(paras)
    text = {pid: display(para_chars(p)) for pid, p in paras}
    original_reject = {pid: display(para_chars(p, "reject")) for pid, p in paras}
    before_counts = doc.counts()
    skipped = []

    # Assign each item to a paragraph.
    per_para = {}
    for item in edits:
        pid = item.get("p")
        if pid is None:
            hits = [(q, h) for q, _ in paras for h in apply_fixes.find_hits(text[q], item["find"])]
            hit, err = apply_fixes.pick_hit(hits, item)
            if err:
                skipped.append((item, err))
                continue
            pid, item = hit[0], dict(item, offset=hit[1])
        elif pid not in by_id:
            skipped.append((item, f'neznámý odstavec "{pid}" (viz extract)'))
            continue
        if has_revisions(by_id[pid]):
            skipped.append((item, "odstavec už obsahuje sledované změny"))
            continue
        per_para.setdefault(pid, []).append(item)

    ctx = Ctx(doc, args.author, args.mode)
    expected = dict(text)
    done = []
    for pid, items in per_para.items():
        ops, skip = apply_fixes.plan_edits(text[pid], items, nbsp_as_mark=True)
        skipped += skip
        kept = []
        for op in sorted(ops, key=lambda o: -o["a"]):
            try:
                apply_op(by_id[pid], op["a"], op["b"], op["new"], ctx)
                kept.append(op)
            except Skip as e:
                skipped.append((op["item"], str(e)))
        expected[pid] = apply_fixes.apply_ops(text[pid], kept)
        done += [(pid, op) for op in sorted(kept, key=lambda o: o["a"])]

    if comments and args.mode == "clean":
        sys.stderr.write("Čistá kopie: komentáře vynechány (patří do verze se sledovanými změnami).\n")
        comments = []
    for item in comments:
        pid = item.get("p")
        candidates = [pid] if pid else [q for q, _ in paras if q.startswith("document:")]
        if pid and pid not in by_id:
            skipped.append((item, f'neznámý odstavec "{pid}"'))
            continue
        if pid and not pid.startswith("document:"):
            skipped.append((item, "komentář jde vložit jen do hlavního textu (document:N)"))
            continue
        hits = [(q, h) for q in candidates for h in apply_fixes.find_hits(expected[q], item["find"])]
        hit, err = apply_fixes.pick_hit(hits, item)
        if err:
            skipped.append((item, "komentář: " + err))
            continue
        try:
            add_comment(by_id[hit[0]], hit[1], hit[1] + len(item["find"]), item["text"], ctx)
        except Skip as e:
            skipped.append((item, "komentář: " + str(e)))

    # Verify before writing anything.
    problems = []
    for pid, p in paras:
        if display(para_chars(p)) != expected[pid]:
            problems.append(f"{pid}: text po přijetí změn neodpovídá opravenému textu")
        if args.mode == "tracked" and display(para_chars(p, "reject")) != original_reject[pid]:
            problems.append(f"{pid}: text po odmítnutí změn neodpovídá originálu")
    after_counts = doc.counts()
    for key in sorted(set(before_counts) | set(after_counts)):
        if before_counts[key] != after_counts[key]:
            problems.append(f"změnil se počet: {key} {before_counts[key]} → {after_counts[key]}")
    if problems:
        print("Soubor NEULOŽEN — kontrola integrity selhala:", file=sys.stderr)
        for pr in problems[:20]:
            print("  - " + pr, file=sys.stderr)
        return 1

    extra = comments_package_parts(doc, ctx) if ctx.new_comments else None
    doc.save(args.output, extra)
    if args.changes:
        order = {pid: n for n, (pid, _) in enumerate(paras)}
        rows = [(pid, text[pid][op["start"]:op["end"]], op["repl"], op["item"].get("reason"))
                for pid, op in sorted(done, key=lambda d: (order[d[0]], d[1]["a"]))]
        sys.stdout.write(apply_fixes.changes_table(rows, "Odstavec"))
    n, nc, plural = len(done), ctx.new_comments, apply_fixes.cz_plural
    kind = (plural(n, "sledovaná změna", "sledované změny", "sledovaných změn") if args.mode == "tracked"
            else plural(n, "oprava", "opravy", "oprav") + " (čistá kopie)")
    print(f"Uloženo {args.output}: {n} {kind}, {nc} {plural(nc, 'komentář', 'komentáře', 'komentářů')}; "
          "kontrola integrity v pořádku.")
    apply_fixes.print_skipped(skipped, lambda item: f"[{item['p']}] " if item.get("p") else "")
    if args.scan:
        result, unknown, texts = scan_doc(Doc(args.output), args.min_severity)
        print("\nZbývá v opraveném dokumentu:\n" + apply_fixes.render_scan(
            result, unknown, lambda it: texts[it["p"]]), end="")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Korektura .docx: extract / scan / apply.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract", help="vypiš odstavce se značkami")
    e.add_argument("docx")
    s = sub.add_parser("scan", help="pre-scan → opravný seznam (text po přijetí změn)")
    s.add_argument("docx")
    s.add_argument("-o", "--output", help="zapiš i opravný seznam JSON")
    s.add_argument("--text", action="store_true", help="nejdřív vypiš odstavce jako extract")
    s.add_argument("--no-ai", action="store_true", help="bez výpisu stop AI")
    a = sub.add_parser("apply", help="aplikuj opravné seznamy")
    a.add_argument("docx")
    a.add_argument("edits", nargs="*", help="opravné seznamy (JSON), - je standardní vstup")
    a.add_argument("--scan", action="store_true",
                   help="použij i pre-scan (jako první seznam) a vypiš, co v dokumentu zbývá")
    a.add_argument("-o", "--output", required=True)
    for p in (s, a):
        p.add_argument("--min-severity", choices=["info", "warning", "error"], default="warning")
    a.add_argument("--mode", choices=["tracked", "clean"], default="tracked")
    a.add_argument("--author", default="Korektura")
    a.add_argument("--changes", action="store_true", help="vypiš tabulku provedených oprav")
    a.add_argument("--accept-review", metavar="SPEC",
                   help='aplikuj i položky "review" podle čísla: "all" nebo "1,3,4" '
                        "(číslováno napříč seznamy v zadaném pořadí, v souboru shora)")
    args = ap.parse_args(argv)
    if args.cmd == "apply" and os.path.abspath(args.output) == os.path.abspath(args.docx):
        ap.error("výstup musí být jiný soubor než vstup (originál se nemění)")
    return {"extract": cmd_extract, "scan": cmd_scan, "apply": cmd_apply}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
