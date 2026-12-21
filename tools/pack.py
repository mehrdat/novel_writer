#!/usr/bin/env python3
"""Build the small context pack for one scene (zero LLM tokens).

    python3 tools/pack.py stories/<story> s07 [--budget 1500]

Reads 03-plot/scenes/<id>.md, collects the cards it lists, and writes 05-packs/<id>.md:
scene card -> style card -> cards -> must-have items -> story-so-far -> tail of previous scene.
"""
import argparse
import re
import sys
from pathlib import Path


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, m.group(2)


def approx_tokens(text):
    # ~0.75 words per token for English; Farsi tokenizes heavier, so count words * 1.6 as a safe middle.
    return int(len(text.split()) * 1.6)


def find_card(cards_dir, cid):
    hits = list(cards_dir.rglob(f"{cid}.md"))
    return hits[0] if hits else None


def previous_tail(story, scene_id, words=150):
    num = int(re.sub(r"\D", "", scene_id) or 0)
    prev = f"s{num - 1:02d}"
    pat = re.compile(rf"<!--\s*{prev}\s*-->(.*?)(?=<!--\s*s\d+\s*-->|\Z)", re.S)
    for f in sorted((story / "04-manuscript").rglob("ch*.md")):
        m = pat.search(f.read_text(encoding="utf-8"))
        if m:
            return " ".join(m.group(1).split()[-words:])
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("scene")
    ap.add_argument("--budget", type=int, default=1500)
    a = ap.parse_args()
    story = Path(a.story)
    card_path = story / "03-plot/scenes" / f"{a.scene}.md"
    if not card_path.exists():
        sys.exit(f"no scene card: {card_path}")
    scene_text = card_path.read_text(encoding="utf-8")
    meta, _ = front_matter(scene_text)
    cards_dir = story / "01-bible/cards"
    parts, missing = [("SCENE CARD", scene_text)], []

    style = find_card(cards_dir, "style-card")
    if style:
        parts.append(("STYLE", style.read_text(encoding="utf-8")))
    else:
        missing.append("style-card")

    for cid in [c.strip() for c in meta.get("cards", "").split(",") if c.strip()]:
        p = find_card(cards_dir, cid)
        if p:
            parts.append((f"CARD {cid}", front_matter(p.read_text(encoding="utf-8"))[1]))
        else:
            missing.append(cid)

    must = story / "00-author/must-have.md"
    wanted = [m.strip() for m in meta.get("must", "").split(",") if m.strip()]
    if wanted and must.exists():
        lines = must.read_text(encoding="utf-8").splitlines()
        for w in wanted:
            tag = w.split("#")[-1]
            hit = [l for l in lines if l.strip().startswith(f"{tag}.") or f"#{tag}" in l]
            parts.append((f"MUST {w}", "\n".join(hit) or f"[? must-have {w} not found]"))

    sofar = story / "story-so-far.md"
    if sofar.exists():
        parts.append(("STORY SO FAR", sofar.read_text(encoding="utf-8")))
    tail = previous_tail(story, a.scene)
    if tail:
        parts.append(("PREVIOUS SCENE ENDS", tail))

    pack = "\n\n".join(f"## {t}\n{b.strip()}" for t, b in parts) + "\n"
    out = story / "05-packs" / f"{a.scene}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(pack, encoding="utf-8")
    tokens = approx_tokens(pack)
    print(f"pack: {out}  ~{tokens} tokens (budget {a.budget})")
    if missing:
        print("missing cards: " + ", ".join(missing))
    if tokens > a.budget:
        print("WARNING: over budget - shorten cards or list fewer of them")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
