# Quality loop — cheap, strict, and safe for small models

Idea: **free checks first, small LLM checks second, big reviews rarely, the author always.**
Each gate only sends forward what failed, so tokens are spent only where the text is weak.

```
            ┌──────────── fail: patch only flagged paragraphs (max 2 rounds) ───────────┐
            ▼                                                                            │
librarian → writer ──► G0 check.py (0 tokens) ──► G1 checker (pack + scene, yes/no) ─────┤
  (pack)    (scene)        mechanical               10 binary checks, JSON             │
                                                                                         ▼
                              pass ──► G2 author reads ──► scene LOCKED ──► librarian updates
                                                                           story-so-far + ledger
every 3–5 chapters: G3 critic(arc) on summaries + 2 sample scenes (strong model if available)
end of book:        G4 critic(final) → ranked rewrite list → author picks
```

## G0 — `tools/check/check.py` (free)
Length vs. target · long sentences · same word repeated close · banned phrases · names not in
glossary/variant spellings · open `[? ]` markers · dialogue share · "telling" verbs · paragraph length.
Fix G0 fails before any LLM sees the text.

## G1 — checker (small model is fine)
Input: the scene pack (≤1.5k tokens) + the scene. Never the whole chapter or bible.
Ten yes/no checks, each answered with evidence ≤15 words:
```
C1 scene goal from card happens          C6 every fact used is in pack facts or labeled [inv]
C2 L2 inner want/fear visible in a choice C7 names/places match the pack
C3 L3 world shown through a concrete thing C8 no narrator/character states the L4 belief aloud
C4 must-have item placed (if any)         C9 voice: matches style card (sentence length, register)
C5 ends with a question/turn for reader   C10 no contradiction with ledger
```
Output (exact):
```json
{"pass": false, "fails": [{"id":"C8","para":7,"quote":"…≤15 words…","fix":"show it by…"}]}
```

## Patch round
Writer receives ONLY: the fails + the flagged paragraphs (+ one paragraph before/after).
Returns only replacement paragraphs, numbered. Max **2 rounds**. Still failing → mark
`needs-strong` (stronger model or author decides). Never loop forever.

## Why this saves tokens (rough estimates, per 1,200-word scene)
| Approach | Input tokens | Output tokens | Notes |
|---|---|---|---|
| Old: full chapter + bible to an open critic, full rewrite | ~25,000 | ~6,000 | per chapter, often 2–3 passes |
| New: G0 free + G1 pack check | ~3,500 | ~200 | binary JSON |
| New: patch round (if needed) | ~1,500 | ~400 | only flagged paragraphs |
Expected saving: roughly 70–85% of review tokens. These are estimates; measure on your own runs.

## Why small models do well here
| Weak-model problem | Countermeasure |
|---|---|
| Loses track in long context | packs ≤1.5k tokens; one scene at a time |
| Vague, flattering critique | yes/no checks with quoted evidence |
| Rewrites everything, breaks good parts | patch mode: only flagged paragraphs |
| Drifts in style | style card + 1 sample paragraph in every pack |
| Invents facts | facts list in pack; `[? ]` instead of guessing |
| Forgets earlier events | `story-so-far.md` + `ledger.md` |
| Same idea every time | writer drafts 2 openings for key scenes; author or checker picks |

Suggested temperatures: writer 0.8 · checker 0.0 · listener 0.5 · plotter 0.9 for options, 0.3 for briefs.
