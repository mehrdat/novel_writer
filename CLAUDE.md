# Story Studio — reusable multi-agent novel workflow

Agents live in `.claude/agents/`. They are story-agnostic. Each story lives in `stories/<story>/`.
Start every session with the `showrunner` agent.

## Phases (linear)
1. Research — historian (one per region, parallel) · culture · names · linguist → fact-checker
   ✋ Author approves the facts map + names
2. Craft — craft-analyst "world" + "persian" (parallel) → 3 style samples
   ✋ Author picks the prose style → showrunner writes style-guide.md
3. Plot — plotter ⇄ critic(story) + critic(reader) loop
   ✋ Author approves cast + outline
4. Chapter loop, for each chapter:
   linguist footnotes → writer → editor → fact-checker → critic(reader)
   ✋ Author reads (first 3 fully, then 5-line summary + flags)
   chapter LOCKED → translator-en → editor-en (runs in parallel with the next Farsi chapter)
5. Final — critic(final) on whole book → writer + editor rewrite → ✋ author sign-off (FA, then EN)

🚩 Any BIG change stops for the author (see showrunner).

## Truth labels (every fact)
[سند] attested (book + page) · [استنباط] inferred · [خیال] invented where sources are silent

## Languages
Research may be in any language; keep original quotes. Every bible entry has a Farsi AND English summary.
Manuscript: Farsi first (`04-manuscript/fa/`), English edition second (`04-manuscript/en/`).

## Authority
00-author files > attested sources > bible > agent ideas.
