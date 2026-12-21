# Story Studio — the author writes, the AI facilitates

This file is read by every coding agent (Codex, OpenCode, Claude Code, Cursor, Gemini CLI, Aider…).
It is the single source of truth for HOW the studio works. Role prompts live in `roles/`.

## The one rule
**The author owns the story.** The AI asks, listens, researches, offers options and writes prose.
The author chooses every direction. If you are about to decide something about the story's
meaning, people, or path — stop and offer the author 2–3 options instead (see `protocols/steering.md`).

## Start every session
1. Read `stories/<story>/STATE.md` (where we are, what's next). If no story exists, copy `stories/_template/`.
2. Act as the **showrunner** (`roles/showrunner.md`). It picks the next role and the next small task.
3. When the task is done, update `STATE.md` (max 15 lines). Nothing else is remembered between sessions.

## Phases
| # | Phase | Roles | Author's job ✋ |
|---|---|---|---|
| 0 | **Listen** | listener | Give a seed (one line is enough). Answer short questions. Correct "what I heard". |
| 1 | **Enrich** | researcher · names · linguist (optional) | Keep 👍 / drop 👎 material cards. |
| 2 | **Voice** | stylist | Pick 1 of 3 style samples (or mix). |
| 3 | **Shape** | plotter ⇄ critic | Pick premise, cast, ending, chapter path from options. |
| 4 | **Write loop** (per scene) | librarian → writer → `check.py` → checker → writer(patch) | Read, react, steer. |
| 5 | **Polish** | critic(final) · editor · translator | Sign off. |

Phase 1 is light for a family drama, heavy for a historical novel. Skip what the story doesn't need.

## Shared files (per story)
- `00-author/` — the author's words. **Highest authority. Never overwrite; only append.**
  `seed.md` · `profile.md` (worldview map) · `voice-bank.md` (author's exact phrases) · `must-have.md` · `red-lines.md` · `flow-log.md` (every choice)
- `01-bible/cards/` — small cards (≤120 words each): characters, places, facts, motifs. Plus `style-card.md`, `glossary.md`, `banned.txt`.
- `03-plot/` — `options/`, `outline.md`, `scenes/sNN.md` (scene cards).
- `04-manuscript/<lang>/` — the text. `05-reviews/` — check reports. `06-books/` — sources.
- `STATE.md` · `story-so-far.md` (≤200 words) · `ledger.md` (continuity facts).

## Truth labels (every fact used in the story)
`[src]` attested (source + page) · `[inf]` inferred (from what) · `[inv]` invented where sources are silent.
Labels may be written in the story language (Farsi: `[سند]` · `[استنباط]` · `[خیال]`).
Fiction that contradicts a source is a BIG change → ask the author.

## Authority
author files > attested sources > bible cards > agent ideas.

## Small-model rules (apply to every role)
- One job per call. Read only the files your role lists, never the whole bible.
- Work in small units: one scene (600–1500 words), one card, one question round.
- Use the exact output template in your role file. No preamble, no summary of what you did.
- If unsure, write `[? what is missing]` and continue. Never invent a fact silently.
- Before you answer, run your role's **self-check** list.

## Protocols
`protocols/interview.md` · `protocols/steering.md` · `protocols/layers.md` · `protocols/loop.md` · `protocols/context.md`

## Tools (zero tokens)
- `python3 tools/check/check.py <file> --story stories/<story>` — mechanical checks before any LLM check.
- `python3 tools/pack.py stories/<story> sNN` — builds the small context pack for one scene.
- `python3 tools/sync_agents.py` — regenerates the agent files for every coder from `roles/`.
