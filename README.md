# Story Studio · استودیوی داستان

**The author writes the story. The AI listens, asks, researches, offers paths and writes the prose.**
**داستان را نویسنده می‌نویسد؛ هوش مصنوعی می‌پرسد، گوش می‌دهد، مسیر پیشنهاد می‌کند و نثر را می‌نویسد.**

Works with **Claude Code, OpenAI Codex, OpenCode**, and any tool that reads `AGENTS.md` — even a plain chat window.
Built so that **small / cheap models still give acceptable results**. Any genre, any language.

## How it flows
```mermaid
flowchart LR
  S[Author: one-line seed] --> L[listener<br/>≤3 sharp questions]
  L --> H[What I heard<br/>said vs guess]
  H -->|author corrects| P[(profile.md<br/>voice-bank.md)]
  P --> R[researcher<br/>material cards 👍/👎]
  R --> P
  P --> ST[stylist<br/>3 samples]
  ST -->|author picks| PL[plotter<br/>A / B / C options]
  PL -->|author picks| SC[scene cards<br/>5 layers]
  SC --> W[write loop]
```

## The write loop (cheap first, expensive rarely)
```mermaid
flowchart LR
  LB[librarian<br/>pack ≤1.5k tok] --> W[writer<br/>1 scene]
  W --> G0{check.py<br/>0 tokens}
  G0 -->|fail| W
  G0 -->|pass| G1{checker<br/>10 yes/no}
  G1 -->|fail: patch ¶ only<br/>max 2 rounds| W
  G1 -->|pass| A[✋ author]
  A -->|steer| W
  A -->|lock| LB2[librarian<br/>story-so-far + ledger]
```
Every 3–5 chapters: `critic` (arc). End: `critic` (final) → author picks fixes.

## Roles (13)
| Role | Job | Model tier |
|---|---|---|
| showrunner | picks next small task, makes option cards, keeps STATE.md | strong |
| **listener** | interviews the author, builds the worldview profile | strong |
| researcher | true stories, facts, daily life → material cards | strong |
| names | real, fitting names | weak OK |
| linguist | period/dialect phrases, footnotes (optional) | strong |
| stylist | 3 voice samples → style card + banned list | strong |
| plotter | option cards at every fork → outline, scene cards | strong |
| librarian | packs context, updates memory | weak OK |
| writer | one scene; patch mode for fixes | strong (weak OK with packs) |
| **checker** | the token-cheap quality gate | weak OK |
| editor | line polish, any language | strong |
| critic | arc / reader / final review, success compass | strong |
| translator | locked chapters to another language | strong |

## Use it with your coder
| Tool | Reads | Agents from |
|---|---|---|
| Claude Code | `CLAUDE.md` → `AGENTS.md` | `.claude/agents/` |
| OpenAI Codex | `AGENTS.md` | `.agents/skills/` |
| OpenCode | `AGENTS.md` | `.opencode/agents/` + `.agents/skills/` |
| Cursor, Gemini CLI, Aider, others | `AGENTS.md` | ask it to "act as roles/<role>.md" |
| Plain chat (ChatGPT, local model) | paste `AGENTS.md` + one `roles/<role>.md` | you run the steps by hand |

Edit only `roles/`. Then run `python3 tools/sync_agents.py` to regenerate all three adapter folders.
Optional `studio.models.json` maps tiers to models per tool (see `tools/sync_agents.py`).

## Zero-token tools
```bash
python3 tools/check/check.py stories/<story>/04-manuscript/fa/ch03.md --story stories/<story> --scene s07
python3 tools/pack.py stories/<story> s07
python3 tools/sync_agents.py --check
```

## New story
Copy `stories/_template/` to `stories/<name>/`, write one line in `00-author/seed.md`, start with the showrunner.

Protocols: [interview](protocols/interview.md) · [steering](protocols/steering.md) · [layers](protocols/layers.md) · [loop](protocols/loop.md) · [context](protocols/context.md)
First book made with the earlier version: `stories/babylon-539/` («هفده روز»).
