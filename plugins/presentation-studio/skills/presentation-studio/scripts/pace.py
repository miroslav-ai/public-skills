#!/usr/bin/env python3
"""Coaching numbers from a run-through transcript: pace, fillers, pauses, time per slide, Q&A.

  pace.py talk.vtt|.srt|.json|.txt [--log rehearsal-log.json] [--deck deck/] [--lang cs]
          [--qa-start mm:ss] [--duration-min N] [--baseline-syl-per-s X] [--json pace.json] [--md pace.md]

Rubric criteria C1 (pace), C2 (fillers and pauses), C3 (time against the plan), C6 (Q&A); principles P20-P23.
- Whisper-style JSON: {"segments": [{"start", "end", "text", "speaker"?, "words": [{"word", "start", "end"}]?}]}.
- Speaker labels come from VTT voice tags (<v Name>), "NAME:" at the start of cues, or a segment's "speaker".
- The rehearsal log's t = 0 is taken as the transcript's t = 0: start the recording when the first slide shows.
- A .txt transcript has no timestamps, so it needs --duration-min and gives totals and fillers only.
Without --json or --md the report goes to stdout. Exit code 0, or 2 when the input can't be read.
"""
import argparse
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

# ---- Thresholds (references/research.md, "Speaking rate" and "Pauses, fillers and Q&A") ----
# Every number here is Derived (our own), so findings are warnings, except > 275 wpm (comprehension loss, B).
WINDOW_S, WINDOW_STEP_S = 60, 10            # rolling windows, as the bands are defined
EN_SLOW, EN_TARGET = 110, (130, 175)         # Derived: English wpm bands (C1)
EN_FAST, EN_DENSE_FAST, EN_ERROR = 195, 230, 275  # Derived: fast, fast when dense, comprehension loss (error)
SUSTAINED_S = 120                            # Derived: "fast" must last 2 min or more
DENSE_NUMBERS = 3                            # Derived: number tokens that make a 60-s window information-dense
CS_SYL_FLAG = 6.0                            # Derived, provisional: Czech newsreaders' median is 5.7 syl/s
BASELINE_OVER = 1.20                         # Derived: 20% above the speaker's own baseline
PAUSE_MIN_S = 0.25                           # Derived: articulation rate removes pauses of 250 ms or more
RUSH_PAUSE_S, RUSH_RUN_S = 0.7, 90           # Derived: 90 s or more with no pause of 0.7 s
LOST_THREAD_S = 3.0                          # Derived: mid-sentence silence
FILLED_NORMAL, FILLED_HIGH = 3, 6            # Derived: filled pauses per minute
MARKER_PER_MIN, MARKER_SHARE = 3, 0.01       # Derived: any one discourse marker
OPENING_S = 60                               # Derived: fillers in the first minute are always shown
ANSWER_LONG_S = 120                          # Derived: Q&A answers aim for 60-90 s; flag over 2 min
SLIDE_TOLERANCE = 0.20                       # Derived: ±20% of plan per slide and section (C3)
RUN_OVER_SHARE = 0.95                        # Derived: a run-through above 95% of the budget (P20)
NO_DISFLUENCY_MIN_WORDS = 150                # Derived: this many words and not one filled pause = suspect ASR

WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")
TOKEN = re.compile(r"[^\W_]+(?:['’][^\W_]+)*|[.!?…]+|[,;:–—]")
SENTENCE_END = ".!?…"

# Filled pauses, matched against whole lower-case words.
FILLED = {
    "en": r"u+h*m+|u+h+|e+r+m*|h+m+|m{2,}",
    "cs": r"e{2,}|e+h*m+|e+h+|h+m+|m{2,}|a{3,}",
    "de": r"ä+h*m*|ö+h*m*|h+m+|m{2,}",
    "pl": r"y{2,}|e{2,}|e+m+|h+m+|m{2,}",
    "fr": r"e+u+h+|h+e+u+|h+u+m+|b+a+h+",
}
FILLED["sk"] = FILLED["cs"]
MARKERS = {  # discourse markers; multi-word entries match word sequences
    "en": ["you know", "i mean", "like", "basically", "actually", "so"],
    "cs": ["jako", "prostě", "vlastně", "takže", "no", "jakoby"],
    "sk": ["akože", "proste", "vlastne", "takže", "no", "teda"],
    "de": ["also", "halt", "eben", "quasi", "sozusagen", "genau"],
    "pl": ["po prostu", "w sumie", "jakby", "no", "wiesz", "znaczy"],
    "fr": ["en fait", "du coup", "genre", "bon", "ben", "voilà", "quoi"],
}
# Context rules for the adjusted count (the raw count takes every match):
# - en "like": not after a word that makes it a verb or a comparison (I like, looks like, things like).
# - en "so": only first in a sentence or before a comma, and never before that/much/many/far/long.
# - en "you know": not before that/what/how/why/if/whether, nor after do/did/if/as.
# - cs "jako": not after a comparison word (stejně, tak, takový, podobně, jak), nor before a conditional
#   (by, bych…), a preposition, a number or a capitalised word (jako v roce…, jako Praha). A plain noun after
#   it ("jako pes") can't be told apart without a tagger, so the adjusted count can still run high.
#   "jako" followed by punctuation always counts.
# - cs "takže": not after a comma (", takže" joins two clauses). cs "no": only first in a sentence or before a comma.
EN_LIKE_PREV = {"i", "you", "we", "they", "would", "i'd", "you'd", "we'd", "they'd", "do", "don't", "didn't",
                "does", "doesn't", "look", "looks", "looked", "looking", "feel", "feels", "felt", "seem", "seems",
                "sound", "sounds", "things", "something", "nothing", "anything"}
EN_KNOW_NEXT = {"that", "what", "how", "why", "where", "who", "when", "if", "whether", "about"}
CS_COMPARE_PREV = {"stejně", "tak", "takový", "taková", "takové", "takoví", "podobně", "stejný", "stejná",
                   "stejné", "totéž", "jak"}
CS_JAKO_NEXT = {"by", "bych", "bys", "bychom", "byste", "v", "ve", "na", "do", "z", "ze", "u", "k", "ke", "při",
                "pro", "o", "od", "za", "před", "po", "například"}
GREAT_QUESTION = re.compile(r"\W*(?:that'?s an? |what an? |such an? )?(?:great|good|excellent|fantastic) question"
                            r"|\W*(?:to je )?(?:skvělá|dobrá|výborná) otázka", re.I)


def norm_lang(code):
    return (code or "").lower().replace("_", "-").split("-")[0]


def count_syllables(text, lang="en"):
    """Vowel groups per word; Czech and Slovak add syllabic r/l (vlk, prst, Petr). Approximate by design."""
    lang = norm_lang(lang)
    return sum(_syllables(w, lang) for w in WORD.findall(text))


def _syllables(word, lang):
    w = "".join(c for c in unicodedata.normalize("NFD", word.lower()) if not unicodedata.combining(c))
    if w.isdigit():
        return len(w)  # shortcut: about one syllable per digit; spell key numbers out for better counts
    n = len(re.findall(r"[aeiouy]+", w))
    if lang == "en" and n > 1 and w.endswith("e") and not w.endswith(("le", "ee")):
        n -= 1  # silent final e: time, make
    if lang in ("cs", "sk"):
        n += len(re.findall(r"(?<=[^aeiouy])[rl](?=[^aeiouy]|$)", w))
    return max(n, 1)


def mmss(t):
    m, s = divmod(int(round(t)), 60)
    return f"{m}:{s:02d}"


def parse_time(s):
    parts = str(s).replace(",", ".").split(":")
    return sum(float(x) * 60 ** k for k, x in enumerate(reversed(parts)))


# ---- Reading transcripts ----

ARROW = re.compile(r"([\d:.,]+)\s*-->\s*([\d:.,]+)")
VOICE = re.compile(r"<v(?:\.[^\s>]*)?\s+([^>]+)>")
LABEL = re.compile(r"^\s*\[?([A-Z][\w .'-]{0,30}?)\]?:\s+")


def _cues(text):
    segs = []
    for block in re.split(r"\n\s*\n", text.replace("\r", "")):
        lines = block.strip().split("\n")
        for i, line in enumerate(lines):
            m = ARROW.search(line)
            if not m:
                continue
            body = " ".join(lines[i + 1:])
            v = VOICE.search(body)
            body = html.unescape(re.sub(r"<[^>]+>", "", body)).strip()
            seg = {"start": parse_time(m.group(1)), "end": parse_time(m.group(2)), "text": body,
                   "speaker": v.group(1).strip() if v else None, "words": None, "label": None}
            if not seg["speaker"]:
                lm = LABEL.match(body)
                if lm:
                    seg.update(speaker=lm.group(1).strip(), text=body[lm.end():], label=lm.group(0))
            segs.append(seg)
            break
    # A "Word:" prefix seen once is more likely text ("Step one: …") than a speaker label.
    seen = {}
    for s in segs:
        if s["label"]:
            seen[s["speaker"]] = seen.get(s["speaker"], 0) + 1
    for s in segs:
        if s.pop("label") and seen[s["speaker"]] < 2:
            s["text"], s["speaker"] = f"{s['speaker']}: {s['text']}", None
    return segs


def _json_segments(data):
    segs = data.get("segments") if isinstance(data, dict) else data
    if not isinstance(segs, list):
        raise ValueError("a JSON transcript needs a 'segments' list")
    out = []
    for s in segs:
        ws = s.get("words") or []
        timed = ws and all("start" in w and "end" in w for w in ws)  # WhisperX leaves some numbers untimed
        out.append({"start": float(s["start"]), "end": float(s["end"]), "text": s.get("text", ""),
                    "speaker": s.get("speaker"),
                    "words": [{"text": w.get("word", w.get("text", "")), "start": float(w["start"]),
                               "end": float(w["end"])} for w in ws] if timed else None})
    return out


def load_transcript(path, duration_min=None):
    p = Path(path)
    text = p.read_text(encoding="utf-8-sig")
    ext = p.suffix.lower()
    if ext in (".vtt", ".srt"):
        segs = _cues(text)
    elif ext == ".json":
        segs = _json_segments(json.loads(text))
    else:
        if not duration_min:
            raise ValueError("a .txt transcript has no timestamps: pass --duration-min")
        return [{"start": 0.0, "end": duration_min * 60, "text": text, "speaker": None, "words": None}], False
    if not segs:
        raise ValueError(f"no timed segments found in {p.name}")
    return sorted(segs, key=lambda s: s["start"]), True


def _words(segs):
    """Word list with times (spread evenly inside a segment unless word timestamps exist) and punctuation."""
    words = []
    for si, s in enumerate(segs):
        pieces = [(w["text"], w["start"], w["end"]) for w in s["words"]] if s["words"] else [(s["text"], s["start"], s["end"])]
        prev = None
        for text, t0, t1 in pieces:
            toks = TOKEN.findall(text)
            n = sum(1 for k in toks if WORD.fullmatch(k)) or 1
            j = 0
            for k in toks:
                if WORD.fullmatch(k):
                    w = {"w": k.lower(), "raw": k, "t": t0 + (t1 - t0) * j / n, "e": t0 + (t1 - t0) * (j + 1) / n,
                         "seg": si, "spk": s["speaker"], "before": prev["after"] if prev else ".", "after": ""}
                    words.append(w)
                    prev, j = w, j + 1
                elif prev:
                    prev["after"] += k
    return words


# ---- Fillers ----

def _keep(lang, m, words, i, k):
    """Adjusted-count context rules; see the comment above EN_LIKE_PREV."""
    w = words[i]
    prev = words[i - 1]["w"] if i else ""
    nxt = words[i + k] if i + k < len(words) else None
    nxt_w = nxt["w"] if nxt else ""
    first = any(c in SENTENCE_END for c in w["before"])
    comma_after = "," in words[i + k - 1]["after"]
    if lang == "en":
        if m == "like":
            return prev not in EN_LIKE_PREV
        if m == "so":
            return (first or comma_after) and nxt_w not in {"that", "much", "many", "far", "long"}
        if m == "you know":
            return nxt_w not in EN_KNOW_NEXT and prev not in {"do", "did", "don't", "didn't", "if", "as"}
    if lang == "cs":
        if m == "jako":
            if w["after"]:
                return True
            raw = nxt["raw"] if nxt else ""
            return not (prev in CS_COMPARE_PREV or nxt_w in CS_JAKO_NEXT or raw[:1].isdigit() or raw[:1].isupper())
        if m == "takže":
            return "," not in w["before"]
        if m == "no":
            return first or comma_after
    return True


def find_fillers(words, lang):
    rx = re.compile(FILLED.get(lang, r"h+m+|m{2,}"))
    markers = sorted(MARKERS.get(lang, []), key=lambda m: -len(m.split()))
    hits, i = [], 0
    while i < len(words):
        w = words[i]
        if rx.fullmatch(w["w"]):
            hits.append({"i": i, "t": w["t"], "type": "filled", "label": w["w"], "kept": True})
            i += 1
            continue
        for m in markers:
            parts = m.split()
            if [x["w"] for x in words[i:i + len(parts)]] == parts:
                hits.append({"i": i, "t": w["t"], "type": "marker", "label": m,
                             "kept": _keep(lang, m, words, i, len(parts))})
                i += len(parts)
                break
        else:
            i += 1
    return hits


# ---- Analysis ----

def _windows(words, start, end, lang):
    spans = [(start, end)] if end - start < WINDOW_S else [
        (start + k * WINDOW_STEP_S, start + k * WINDOW_STEP_S + WINDOW_S)
        for k in range(int((end - start - WINDOW_S) // WINDOW_STEP_S) + 1)]
    out = []
    for a, b in spans:
        ws = [w for w in words if a <= w["t"] < b]
        dur = max(b - a, 1e-9)
        out.append({"start": a, "end": b, "words": len(ws), "wpm": round(len(ws) / dur * 60, 1),
                    "syl_per_s": round(sum(_syllables(w["w"], lang) for w in ws) / dur, 2),
                    "numbers": sum(any(c.isdigit() for c in w["raw"]) for w in ws)})
    return out


def _runs(wins, pred, key):
    """Merge overlapping windows that meet pred into runs: [{start, end, peak}]."""
    out = []
    for w in wins:
        if not pred(w):
            continue
        if out and w["start"] <= out[-1]["end"]:
            out[-1]["end"], out[-1]["peak"] = w["end"], max(out[-1]["peak"], w[key])
        else:
            out.append({"start": w["start"], "end": w["end"], "peak": w[key]})
    return out


def analyse(segs, timed, lang="en", qa_start=None, log=None, deck=None, baseline=None):
    lang = norm_lang(lang) or "en"
    words = _words(segs)
    findings = []

    def add(crit, sev, rule, msg, at=None):
        findings.append({"criterion": crit, "severity": sev, "rule": rule, "message": msg, "at_s": at})

    end = max(s["end"] for s in segs)
    start = words[0]["t"] if words and timed else 0.0
    talk_end = min(qa_start, end) if qa_start is not None else end
    talk = [w for w in words if w["t"] < talk_end]
    word_timed = any(s["words"] for s in segs)
    minutes = max(talk_end - start, 1e-9) / 60
    res = {"lang": lang, "timed": timed, "word_timing": word_timed, "start_s": round(start, 2),
           "talk_end_s": round(talk_end, 2), "end_s": round(end, 2), "words": len(talk),
           "overall_wpm": round(len(talk) / minutes, 1),
           "syl_per_s": round(sum(_syllables(w["w"], lang) for w in talk) / (minutes * 60), 2)}

    # Pauses: gaps between consecutive words (zero inside a segment without word timestamps).
    gaps = [{"at": w["e"], "dur": round(n["t"] - w["e"], 2), "after": w["after"], "word": w["raw"]}
            for w, n in zip(talk, talk[1:]) if n["t"] - w["e"] > 0.01]
    if timed and talk and talk_end - talk[-1]["e"] > 0:
        gaps.append({"at": talk[-1]["e"], "dur": round(talk_end - talk[-1]["e"], 2), "after": ".", "word": talk[-1]["raw"]})
    if timed:
        speaking = max(talk_end - start - sum(g["dur"] for g in gaps if g["dur"] >= PAUSE_MIN_S), 1e-9)
        res["articulation_wpm"] = round(len(talk) / speaking * 60, 1)
        res["articulation_syl_per_s"] = round(res["syl_per_s"] * (talk_end - start) / speaking, 2)
        res["articulation_basis"] = "word timestamps" if word_timed else "segment gaps only; pauses inside cues not seen"
        wins = _windows(talk, start, talk_end, lang)
        res["windows"] = wins
    else:
        wins = []
        add("C1", "info", "untimed", "The transcript has no timestamps: only totals and fillers are measured.")

    # C1 pace
    if lang == "en":
        r = res["overall_wpm"]
        if r > EN_ERROR:
            add("C1", "error", "rate-overall", f"Overall {r:.0f} wpm: above {EN_ERROR}, listeners lose comprehension.")
        elif r > EN_FAST or r < EN_SLOW:
            add("C1", "warning", "rate-overall", f"Overall {r:.0f} wpm, outside {EN_SLOW}-{EN_FAST} (target {EN_TARGET[0]}-{EN_TARGET[1]}).")
        elif not EN_TARGET[0] <= r <= EN_TARGET[1]:
            add("C1", "info", "rate-overall", f"Overall {r:.0f} wpm, near but outside the {EN_TARGET[0]}-{EN_TARGET[1]} target.")
        for run in _runs(wins, lambda w: w["wpm"] > EN_FAST, "wpm"):
            if run["end"] - run["start"] >= SUSTAINED_S:
                add("C1", "warning", "fast-sustained", f"Over {EN_FAST} wpm for {mmss(run['end'] - run['start'])} from "
                    f"{mmss(run['start'])} (peak {run['peak']:.0f}).", run["start"])
        for run in _runs(wins, lambda w: w["wpm"] > EN_DENSE_FAST and w["numbers"] >= DENSE_NUMBERS, "wpm"):
            add("C1", "warning", "fast-dense", f"{run['peak']:.0f} wpm in a passage full of numbers at {mmss(run['start'])}: "
                f"aim for about 170 there.", run["start"])
        for run in _runs(wins, lambda w: w["wpm"] > EN_ERROR, "wpm"):
            add("C1", "error", "too-fast", f"{run['peak']:.0f} wpm at {mmss(run['start'])}-{mmss(run['end'])}.", run["start"])
    else:
        limit, why = None, ""
        if baseline:
            limit, why = baseline * BASELINE_OVER, f"20% above your baseline of {baseline} syl/s"
            if res["syl_per_s"] > limit:
                add("C1", "warning", "rate-baseline", f"Overall {res['syl_per_s']} syl/s, {why}.")
        elif lang == "cs":
            limit, why = CS_SYL_FLAG, f"over {CS_SYL_FLAG} syl/s (provisional Czech flag; newsreaders' median 5.7)"
        else:
            add("C1", "info", "rate-no-band", f"No rate band for '{lang}': English wpm bands don't transfer. "
                "Pass --baseline-syl-per-s from a relaxed run to compare against your own pace.")
        if limit:
            for run in _runs(wins, lambda w: w["syl_per_s"] > limit, "syl_per_s"):
                if run["end"] - run["start"] >= SUSTAINED_S:
                    add("C1", "warning", "fast-sustained", f"{mmss(run['end'] - run['start'])} from {mmss(run['start'])} "
                        f"{why} (peak {run['peak']}).", run["start"])

    # C2 fillers
    hits = find_fillers(words, lang)
    talk_hits = [h for h in hits if h["t"] < talk_end]
    filled = [h for h in talk_hits if h["type"] == "filled"]
    by_marker = {}
    for h in talk_hits:
        if h["type"] == "marker":
            d = by_marker.setdefault(h["label"], {"raw": 0, "adjusted": 0})
            d["raw"] += 1
            d["adjusted"] += h["kept"]
    forms = {}
    for h in filled:
        forms[h["label"]] = forms.get(h["label"], 0) + 1
    res["fillers"] = {"filled": len(filled), "filled_per_min": round(len(filled) / minutes, 2), "filled_forms": forms,
                      "markers": {m: dict(d, per_min=round(d["adjusted"] / minutes, 2)) for m, d in by_marker.items()},
                      "list_language": lang if lang in FILLED else None}
    if lang not in FILLED:
        add("C2", "info", "fillers-no-list", f"No filler list for '{lang}': only hm/mm are counted.")
    fpm = res["fillers"]["filled_per_min"]
    if fpm > FILLED_HIGH:
        add("C2", "warning", "filled-rate", f"{fpm} filled pauses a minute: likely distracting. Aim for fewer, never zero.")
    elif fpm > FILLED_NORMAL:
        add("C2", "info", "filled-rate", f"{fpm} filled pauses a minute: worth looking at the clusters.")
    for m, d in by_marker.items():
        rate = d["adjusted"] / minutes
        if rate > MARKER_PER_MIN or (talk and d["adjusted"] / len(talk) > MARKER_SHARE):
            add("C2", "warning", "marker-rate", f"“{m}” {d['adjusted']} times ({rate:.1f}/min, raw {d['raw']}).")
    opening = [h for h in talk_hits if h["kept"] and h["t"] < start + OPENING_S]
    if opening and timed:
        add("C2", "warning", "opening-fillers", "Fillers in the first minute: " +
            ", ".join(f"{h['label']} at {mmss(h['t'])}" for h in opening) + ".", opening[0]["t"])
    if lang in FILLED and len(talk) >= NO_DISFLUENCY_MIN_WORDS and not filled:
        add("C2", "warning", "no-disfluencies", "Not one filled pause: the speech-to-text engine probably removed them, "
            "so filler counts are invalid. Use a verbatim setting or a human transcript.")

    # C2 pauses
    if timed:
        res["pauses"] = {"longest": sorted(gaps, key=lambda g: -g["dur"])[:5]}
        for g in gaps:
            if g["dur"] > LOST_THREAD_S and not any(c in SENTENCE_END for c in g["after"]):
                add("C2", "warning", "mid-sentence-silence", f"{g['dur']:.1f} s silence mid-sentence after “{g['word']}” "
                    f"at {mmss(g['at'])}.", g["at"])
        if word_timed:
            edges = [start] + [x for g in gaps if g["dur"] >= RUSH_PAUSE_S for x in (g["at"], g["at"] + g["dur"])] + [talk_end]
            for a, b in zip(edges[::2], edges[1::2]):
                if b - a >= RUSH_RUN_S:
                    add("C2", "warning", "no-pause", f"{mmss(b - a)} without a pause of {RUSH_PAUSE_S} s from {mmss(a)}.", a)
        else:
            res["pauses"]["note"] = "Stretches without a pause need word timestamps (whisper JSON with words)."

    # C3 time against the plan
    if log is not None or deck is not None:
        res["slides"] = _slide_times(log, deck, start, talk_end, add)

    # C6 Q&A
    if qa_start is not None:
        res["qa"] = _qa(segs, words, hits, qa_start, end, add)
    res["findings"] = findings
    return res


def _slide_times(log, deck, start, talk_end, add):
    talk, slides = deck if deck else ({}, [])
    out = {"rows": []}
    ev = sorted((e for e in (log or {}).get("events", []) if e.get("t") is not None and e["t"] < talk_end),
                key=lambda e: e["t"])
    actual, order = {}, []
    for e, n in zip(ev, ev[1:] + [None]):
        actual[e["id"]] = actual.get(e["id"], 0) + (n["t"] if n else talk_end) - e["t"]
        if e["id"] not in order:
            order.append(e["id"])
    planned = [s for s in slides if s["kind"] not in ("backup", "qa")]  # qa: up during questions, not planned
    known = {s["id"] for s in planned}
    drift, sections = 0.0, {}
    for s in planned + [{"id": i, "timing": None, "section": None, "skip": False} for i in order if i not in known]:
        plan, act = s["timing"], actual.get(s["id"], 0.0) if ev else None
        row = {"id": s["id"], "planned_s": plan, "actual_s": None if act is None else round(act, 1), "flag": None}
        if act is not None and plan:
            drift += act - plan
            row["drift_s"] = round(drift, 1)
            if act == 0:
                row["flag"] = "skipped" if s["skip"] else "not shown"
            elif abs(act / plan - 1) > SLIDE_TOLERANCE:
                row["flag"] = "over" if act > plan else "under"
            if s["section"]:
                sec = sections.setdefault(s["section"], [0.0, 0.0])
                sec[0], sec[1] = sec[0] + plan, sec[1] + act
        out["rows"].append(row)
    for name, (plan, act) in sections.items():
        if abs(act / plan - 1) > SLIDE_TOLERANCE:
            add("C3", "warning", "section-time", f"Section “{name}”: {mmss(act)} against {mmss(plan)} planned "
                f"({act / plan - 1:+.0%}).")
    flagged = [r for r in out["rows"] if r["flag"] in ("over", "under")]
    if flagged:
        add("C3", "info", "slide-time", "Slides off plan by more than 20%: " +
            ", ".join(f"{r['id']} {r['flag']} ({mmss(r['actual_s'])} vs {mmss(r['planned_s'])})" for r in flagged) + ".")
    if ev and planned:
        out["final_drift_s"] = round(drift, 1)
    slot, qa = talk.get("slot_min"), talk.get("qa_min") or 0
    if slot:
        dur, budget = talk_end - start, (slot - qa) * 60
        speaking = dur - sum(actual.get(s["id"], 0) for s in slides if s["kind"] == "qa")
        out.update(duration_s=round(dur, 1), budget_s=budget)
        if dur > slot * 60:
            add("C3", "error", "over-slot", f"The talk ran {mmss(dur)}, over the {slot}-min slot.")
        elif speaking > budget * RUN_OVER_SHARE:
            add("C3", "warning", "over-budget", f"The talk ran {mmss(speaking)}" + (" without the Q&A slide" if speaking < dur
                else "") + f", {speaking / budget:.0%} of the {mmss(budget)} speaking budget (slot {slot} − Q&A {qa} min).")
    return out


def _qa(segs, words, hits, qa_start, end, add):
    out = {"start_s": qa_start, "total_s": round(max(end - qa_start, 0), 1)}
    if qa_start >= end:
        add("C6", "info", "qa-missing", "--qa-start is after the end of the transcript.")
        return out
    if not any(s["speaker"] for s in segs):
        add("C6", "info", "qa-no-speakers", f"Q&A lasted {mmss(out['total_s'])}. Answers can't be timed without speaker labels.")
        return out
    count = {}
    for w in words:
        if w["spk"] and w["t"] < qa_start:
            count[w["spk"]] = count.get(w["spk"], 0) + 1
    main = max(count, key=count.get) if count else max(
        {s["speaker"] for s in segs if s["speaker"]}, key=lambda k: sum(len(s["text"]) for s in segs if s["speaker"] == k))
    turns = []
    for s in (s for s in segs if s["start"] >= qa_start - 0.5):
        if turns and turns[-1]["speaker"] == s["speaker"]:
            turns[-1]["end"] = s["end"]
            turns[-1]["text"] += " " + s["text"]
        else:
            turns.append({"speaker": s["speaker"], "start": s["start"], "end": s["end"], "text": s["text"]})
    hit_at = {h["i"]: h for h in hits if h["kept"]}
    answers = []
    for t in (t for t in turns if t["speaker"] == main):
        dur = t["end"] - t["start"]
        first = next((i for i, w in enumerate(words) if w["t"] >= t["start"] - 0.01 and w["spk"] == main), None)
        a = {"start_s": t["start"], "duration_s": round(dur, 1), "opens_with_filler": first in hit_at,
             "great_question": bool(GREAT_QUESTION.match(t["text"]))}
        answers.append(a)
        if dur > ANSWER_LONG_S:
            add("C6", "warning", "answer-long", f"Answer at {mmss(t['start'])} took {mmss(dur)}: aim for 60-90 s.", t["start"])
        if a["opens_with_filler"]:
            add("C6", "warning", "answer-filler", f"Answer at {mmss(t['start'])} opens with “{hit_at[first]['label']}”.", t["start"])
        if a["great_question"]:
            add("C6", "warning", "great-question", f"Answer at {mmss(t['start'])} opens with “great question”: "
                "restate the question and answer it instead.", t["start"])
    out.update(speaker=main, answers=answers)
    return out


# ---- Output ----

def to_md(res, source):
    L = [f"# Run-through: {source}", "",
         f"Language {res['lang']} · talk {mmss(res['start_s'])}-{mmss(res['talk_end_s'])} · {res['words']} words"]
    if "qa" in res:
        L[-1] += f" · Q&A from {mmss(res['qa']['start_s'])} ({mmss(res['qa']['total_s'])})"
    L += ["", "## Pace"]
    if res["lang"] == "en":
        line = f"Overall {res['overall_wpm']:.0f} wpm"
        if "articulation_wpm" in res:
            line += f" · articulation {res['articulation_wpm']:.0f} wpm ({res['articulation_basis']})"
    else:
        line = f"Overall {res['syl_per_s']} syllables/s"
        if "articulation_syl_per_s" in res:
            line += f" · articulation {res['articulation_syl_per_s']} syl/s ({res['articulation_basis']})"
        line += f" · {res['overall_wpm']:.0f} wpm for reference only (English bands don't apply)"
    L.append(line)
    if res.get("windows"):
        key = "wpm" if res["lang"] == "en" else "syl_per_s"
        hi, lo = max(res["windows"], key=lambda w: w[key]), min(res["windows"], key=lambda w: w[key])
        L.append(f"Fastest minute from {mmss(hi['start'])}: {hi[key]} · slowest from {mmss(lo['start'])}: {lo[key]} ({key})")
    f = res["fillers"]
    L += ["", "## Fillers", f"Filled pauses: {f['filled']} ({f['filled_per_min']}/min)" +
          (" · " + ", ".join(f"{k} ×{v}" for k, v in sorted(f["filled_forms"].items(), key=lambda x: -x[1])) if f["filled_forms"] else "")]
    for m, d in sorted(f["markers"].items(), key=lambda x: -x[1]["adjusted"]):
        L.append(f"- “{m}”: {d['adjusted']} adjusted, {d['raw']} raw ({d['per_min']}/min)")
    if "pauses" in res:
        L += ["", "## Pauses", "Longest: " + (", ".join(f"{g['dur']} s at {mmss(g['at'])}" for g in res["pauses"]["longest"]) or "none")]
        if res["pauses"].get("note"):
            L.append(res["pauses"]["note"])
    if res.get("slides", {}).get("rows"):
        L += ["", "## Time per slide", "| Slide | Plan | Actual | Drift | Flag |", "|---|---|---|---|---|"]
        for r in res["slides"]["rows"]:
            L.append(f"| {r['id']} | {mmss(r['planned_s']) if r['planned_s'] else '—'} | "
                     f"{mmss(r['actual_s']) if r['actual_s'] is not None else '—'} | "
                     f"{'%+.0f s' % r['drift_s'] if 'drift_s' in r else '—'} | {r['flag'] or ''} |")
    if res.get("qa", {}).get("answers"):
        L += ["", "## Q&A answers"] + [f"- {mmss(a['start_s'])}: {mmss(a['duration_s'])}" +
                                       (" · opens with a filler" if a["opens_with_filler"] else "") +
                                       (" · “great question”" if a["great_question"] else "") for a in res["qa"]["answers"]]
    L += ["", "## Findings"] + ([f"- **{x['severity']}** {x['criterion']} `{x['rule']}`: {x['message']}"
                                 for x in res["findings"]] or ["None."])
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pace, fillers, pauses and timing from a run-through transcript.")
    ap.add_argument("transcript")
    ap.add_argument("--log", help="rehearsal-log.json from the deck's L key")
    ap.add_argument("--deck", help="deck folder (talk.json + slides.html) for planned timing and the slot")
    ap.add_argument("--lang", help="language code; default from the deck, else en")
    ap.add_argument("--qa-start", help="when Q&A starts, mm:ss")
    ap.add_argument("--duration-min", type=float, help="talk length for a .txt transcript")
    ap.add_argument("--baseline-syl-per-s", type=float, help="the speaker's own relaxed rate")
    ap.add_argument("--json")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    try:
        segs, timed = load_transcript(a.transcript, a.duration_min)
        log = json.loads(Path(a.log).read_text(encoding="utf-8")) if a.log else None
        deck = None
        if a.deck:
            from check_deck import load_deck  # imported here: check_deck imports this module
            talk, slides, _ = load_deck(a.deck)
            deck = (talk, slides)
        qa = parse_time(a.qa_start) if a.qa_start else None
    except (OSError, ValueError, KeyError) as e:
        print(f"pace: can't read input: {e}", file=sys.stderr)
        return 2
    lang = a.lang or (deck[0].get("lang") if deck else None) or "en"
    res = analyse(segs, timed, lang, qa, log, deck, a.baseline_syl_per_s)
    res["source"] = Path(a.transcript).name
    if a.json:
        Path(a.json).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    if a.md:
        Path(a.md).write_text(to_md(res, res["source"]), encoding="utf-8")
    if not a.json and not a.md:
        sys.stdout.write(to_md(res, res["source"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
