#!/usr/bin/env python3
"""G0 mechanical checks for a scene or chapter (zero LLM tokens). Works for Farsi, English and
most languages written with spaces.

    python3 tools/check/check.py <file.md> [--story stories/<story>] [--scene s07] [--json]

Settings (all optional) come from <story>/01-bible/check.json, e.g.
  {"max_sentence_words": 30, "long_sentence_share": 0.15, "max_paragraph_words": 120,
   "repeat_window": 40, "min_dialogue_share": 0.0, "max_tell_per_1000": 4,
   "tell_words": ["احساس کرد", "فهمید که", "felt", "realized"]}
Lists: <story>/01-bible/banned.txt (one phrase per line),
       <story>/01-bible/glossary.md (table: first column = right spelling, "variants to avoid" column).
Exit code 0 = pass, 1 = fail.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULTS = {
    "max_sentence_words": 32,
    "long_sentence_share": 0.15,
    "max_paragraph_words": 140,
    "repeat_window": 40,
    "min_repeat_len": 4,
    "min_dialogue_share": 0.0,
    "max_tell_per_1000": 4,
    "length_tolerance": 0.15,
    "tell_words": [
        "احساس کرد", "احساس می‌کرد", "فهمید که", "متوجه شد", "به نظرش رسید",
        "felt", "realized", "noticed that", "seemed to", "could tell",
    ],
}
SENT_END = re.compile(r"(?<=[.!?؟…])\s+|\n{2,}")
WORD = re.compile(r"[^\W\d_]+(?:[\u200c'][^\W\d_]+)*", re.U)
DIALOGUE = re.compile(r'[«"“]|^\s*[—–-] ', re.M)
OPEN_MARK = re.compile(r"\[\?[^\]]*\]|\[؟[^\]]*\]|TODO|>>\s*author:", re.I)


def load_words(name):
    p = HERE / name
    return set(p.read_text(encoding="utf-8").split()) if p.exists() else set()


def extract_scene(text, scene):
    pat = re.compile(rf"<!--\s*{scene}\s*-->(.*?)(?=<!--\s*s\d+\s*-->|\Z)", re.S)
    m = pat.search(text)
    return m.group(1) if m else None


def scene_target(story, scene):
    if not (story and scene):
        return None
    card = story / "03-plot/scenes" / f"{scene}.md"
    if card.exists():
        m = re.search(r"^words:\s*(\d+)", card.read_text(encoding="utf-8"), re.M)
        if m:
            return int(m.group(1))
    return None


def glossary_variants(story):
    g = story / "01-bible/glossary.md" if story else None
    out = {}
    if not (g and g.exists()):
        return out
    rows = [r for r in g.read_text(encoding="utf-8").splitlines() if r.strip().startswith("|")]
    if len(rows) < 2:
        return out
    head = [c.strip().lower() for c in rows[0].strip("|").split("|")]
    col = next((i for i, h in enumerate(head) if "avoid" in h), None)
    if col is None:
        return out
    for r in rows[2:]:
        cells = [c.strip() for c in r.strip("|").split("|")]
        if len(cells) > col:
            for v in re.split(r"[,،/]", cells[col]):
                if v.strip():
                    out[v.strip()] = cells[0]
    return out


def glossary_names(story):
    g = story / "01-bible/glossary.md" if story else None
    if not (g and g.exists()):
        return set()
    rows = [r for r in g.read_text(encoding="utf-8").splitlines() if r.strip().startswith("|")]
    return {r.strip("|").split("|")[0].strip() for r in rows[2:]}


def run(text, cfg, story=None, scene=None):
    fails, info = [], {}
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    body = re.sub(r"^#.*$", "", body, flags=re.M)
    paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    words = WORD.findall(body)
    n = len(words)
    info["words"] = n

    target = scene_target(story, scene)
    if target:
        tol = cfg["length_tolerance"]
        info["target"] = target
        if not (target * (1 - tol) <= n <= target * (1 + tol)):
            fails.append(("length", f"{n} words; target {target} ±{int(tol * 100)}%"))

    sents = [s for s in SENT_END.split(body) if WORD.search(s)]
    lens = [len(WORD.findall(s)) for s in sents]
    long_ = [i for i, l in enumerate(lens) if l > cfg["max_sentence_words"]]
    info["avg_sentence"] = round(sum(lens) / len(lens), 1) if lens else 0
    if lens and len(long_) / len(lens) > cfg["long_sentence_share"]:
        ex = " ".join(sents[long_[0]].split()[:10])
        fails.append(("long-sentences", f"{len(long_)}/{len(lens)} over {cfg['max_sentence_words']} words; e.g. «{ex}…»"))

    for i, p in enumerate(paras, 1):
        if len(WORD.findall(p)) > cfg["max_paragraph_words"]:
            fails.append(("long-paragraph", f"¶{i}: {len(WORD.findall(p))} words"))

    stop = load_words("stop-fa.txt") | load_words("stop-en.txt")
    # a word "clusters" when it appears 3+ times inside one window (names from the glossary excluded)
    names = {w.lower() for w in glossary_names(story)}
    pos = defaultdict(list)
    for i, w in enumerate(x.lower() for x in words):
        if len(w) >= cfg["min_repeat_len"] and w not in stop and w not in names:
            pos[w].append(i)
    win = cfg["repeat_window"]
    clusters = sorted(w for w, ps in pos.items()
                      if any(ps[k + 2] - ps[k] <= win for k in range(len(ps) - 2)))
    if len(clusters) > max(2, n // 500):
        info["warn_near_repeats"] = "، ".join(clusters[:12])  # warning only: the editor decides

    story_dir = story
    banned = []
    if story_dir and (story_dir / "01-bible/banned.txt").exists():
        banned = [b.strip() for b in (story_dir / "01-bible/banned.txt").read_text(encoding="utf-8").splitlines()
                  if b.strip() and not b.startswith("#")]
    for b in banned:
        if b in body:
            fails.append(("banned", f"«{b}» ×{body.count(b)}"))

    for wrong, right in glossary_variants(story_dir).items():
        if re.search(rf"(?<!\w){re.escape(wrong)}(?!\w)", body):
            fails.append(("name-spelling", f"«{wrong}» → «{right}»"))

    opens = OPEN_MARK.findall(text)
    if opens:
        fails.append(("open-markers", f"{len(opens)} open: " + " | ".join(opens[:5])))

    dlg = sum(1 for p in paras if DIALOGUE.search(p))
    info["dialogue_share"] = round(dlg / len(paras), 2) if paras else 0
    if paras and info["dialogue_share"] < cfg["min_dialogue_share"]:
        fails.append(("dialogue", f"dialogue in {dlg}/{len(paras)} paragraphs"))

    tells = defaultdict(int)
    for t in cfg["tell_words"]:
        c = len(re.findall(rf"(?<!\w){re.escape(t)}(?!\w)", body, re.I))
        if c:
            tells[t] = c
    per_k = sum(tells.values()) * 1000 / max(n, 1)
    if per_k > cfg["max_tell_per_1000"]:
        fails.append(("telling", f"{sum(tells.values())} telling verbs ({per_k:.1f}/1000): " +
                      ", ".join(f"{k}×{v}" for k, v in tells.items())))
    return fails, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--story")
    ap.add_argument("--scene")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    story = Path(a.story) if a.story else None
    cfg = dict(DEFAULTS)
    if story and (story / "01-bible/check.json").exists():
        cfg.update(json.loads((story / "01-bible/check.json").read_text(encoding="utf-8")))
    text = Path(a.file).read_text(encoding="utf-8")
    if a.scene:
        part = extract_scene(text, a.scene)
        if part is None:
            sys.exit(f"scene marker <!-- {a.scene} --> not found in {a.file}")
        text = part
    fails, info = run(text, cfg, story, a.scene)
    if a.json:
        print(json.dumps({"gate": "G0", "pass": not fails, "info": info,
                          "fails": [{"id": k, "detail": d} for k, d in fails]}, ensure_ascii=False))
    else:
        print(f"G0 {'PASS' if not fails else 'FAIL'}  " + "  ".join(f"{k}={v}" for k, v in info.items()))
        for k, d in fails:
            print(f"  ✗ {k}: {d}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
