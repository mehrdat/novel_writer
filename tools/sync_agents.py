#!/usr/bin/env python3
"""Generate agent files for every coder from the tool-agnostic role prompts in roles/.

    python3 tools/sync_agents.py            # write all adapters
    python3 tools/sync_agents.py --check    # exit 1 if adapters are out of date

Writes:
  .claude/agents/<name>.md        Claude Code subagents
  .opencode/agents/<name>.md      OpenCode agents (primary / subagent)
  .agents/skills/<name>/SKILL.md  Agent Skills: OpenAI Codex, OpenCode, and other skill-aware tools

Models: optional per-tool, per-tier mapping in studio.models.json, e.g.
  {"claude": {"strong": "opus", "weak": "haiku"},
   "opencode": {"strong": "anthropic/claude-opus-5-5", "weak": "ollama/qwen3:8b"}}
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROLES = ROOT / "roles"
HEADER = "<!-- GENERATED from roles/{name}.md by tools/sync_agents.py. Edit the role file, not this one. -->\n"
PREAMBLE = (
    "Shared rules: read `AGENTS.md` (the author owns the story; small-model rules) "
    "and the protocols this role names, before you start.\n\n"
)


def parse(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        sys.exit(f"{path}: missing front matter")
    head, body = text[4:].split("\n---\n", 1)
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    for key in ("name", "description"):
        if key not in meta:
            sys.exit(f"{path}: front matter needs '{key}'")
    return meta, body.lstrip("\n")


def front(fields):
    lines = ["---"] + [f"{k}: {v}" for k, v in fields.items() if v] + ["---", ""]
    return "\n".join(lines)


def render(meta, body, models):
    name, desc = meta["name"], meta["description"]
    tier = meta.get("tier", "strong")
    text = HEADER.format(name=name) + PREAMBLE + body
    out = {}
    out[f".claude/agents/{name}.md"] = front({
        "name": name, "description": desc,
        "model": models.get("claude", {}).get(tier),
    }) + text
    out[f".opencode/agents/{name}.md"] = front({
        "description": desc,
        "mode": meta.get("mode", "subagent"),
        "model": models.get("opencode", {}).get(tier),
    }) + text
    out[f".agents/skills/{name}/SKILL.md"] = front({"name": name, "description": desc}) + text
    return out


def main():
    check = "--check" in sys.argv
    cfg = ROOT / "studio.models.json"
    models = json.loads(cfg.read_text(encoding="utf-8")) if cfg.exists() else {}
    files = {}
    for path in sorted(ROLES.glob("*.md")):
        files.update(render(*parse(path), models))
    stale = []
    for rel, content in files.items():
        dest = ROOT / rel
        if dest.exists() and dest.read_text(encoding="utf-8") == content:
            continue
        stale.append(rel)
        if not check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
    # remove adapters whose role was deleted
    names = {p.stem for p in ROLES.glob("*.md")}
    for pattern in (".claude/agents/*.md", ".opencode/agents/*.md"):
        for p in ROOT.glob(pattern):
            if p.stem not in names:
                stale.append(str(p.relative_to(ROOT)))
                if not check:
                    p.unlink()
    for p in ROOT.glob(".agents/skills/*/SKILL.md"):
        if p.parent.name not in names:
            stale.append(str(p.relative_to(ROOT)))
            if not check:
                p.unlink()
                p.parent.rmdir()
    if check:
        if stale:
            print("out of date:\n  " + "\n  ".join(stale))
            sys.exit(1)
        print("adapters up to date")
    else:
        print(f"{len(names)} roles -> {len(files)} files ({len(stale)} changed)")


if __name__ == "__main__":
    main()
