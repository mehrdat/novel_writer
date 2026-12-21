# Context protocol — cards and packs

Small models write well when they see little but the right little.

## Cards (`01-bible/cards/<type>/<id>.md`), ≤120 words each
```
---
id: father
type: character
---
Name: Ali Karimi (60). Orchard owner, Kerman.
Want: keep the land. Fear: looking weak before his son. Secret: the debt.
Voice: short sentences, proverbs, never says "sorry".
Arc: silence → one act of love the son finds too late.
```
Types: `character` · `place` · `fact` (with truth label) · `motif` · `style` (the style card).

## Scene card (`03-plot/scenes/sNN.md`)
```
---
id: s07
chapter: 3
words: 1200
pov: son
cards: father, son, orchard, fact-drought-1999, motif-pomegranate
must: must-have#2
---
Goal: the son finds the sale contract.
Turn: he decides not to ask.
Layers: (see protocols/layers.md)
Last line's job: the reader wants to know why the father sold.
```

## Pack (`05-packs/sNN.md`) — built by `tools/pack.py`, zero tokens
Order: scene card → style card (+1 sample paragraph) → cards listed → must-have items →
`story-so-far.md` → last 150 words of the previous scene. Budget ≈1,500 tokens; the script warns if over.

## Memory between sessions
- `STATE.md` — phase, last done, next step, open questions (≤15 lines).
- `story-so-far.md` — ≤200 words, rewritten by librarian after each locked scene.
- `ledger.md` — one line per continuity fact: `s07 · father · has a limp (left leg)`.
