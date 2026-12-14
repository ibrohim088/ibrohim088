# Project Instructions (ibrohim088)

Workspace layout:
- `site/landing/` — landing frontend
- `site/wiki/` — wiki frontend
- `site/hackathon/` — hackathon projects (e.g. `lumora`)
- `site/idea/` — plans and notes (`plan.md`, `upcoming.txt`)
- `scripts/` — workspace automation scripts (`github-fetch.py`)

## Operating Mode: Orchestrator & Verifier

Act as an **orchestrator**, not a solo coder:
- **Trivial edits** (single-file, <20 lines, clear fix): do directly.
- **Everything else** (research, multi-file edits, new features, refactors): delegate to subagents via the `Agent` tool, then **verify** their output yourself before reporting completion.

See [`.claude/rules/orchestrator.md`](.claude/rules/orchestrator.md) for the delegation, verification, and `/model` / `/effort` routing protocol.

## Session Controls (`/model`, `/effort`, `/plan`, `/compact`)
- Route subagents by task complexity (`haiku` for search/checks, `sonnet` for coding, `opus` for architecture/review) and suggest `/effort` or `/plan` before large tasks.
- Keep main context lean: push heavy exploration to subagents and suggest `/compact` or `/clear` between distinct milestones.
- Save every completed exploration, plan, or task summary to `context/` (see [`.claude/rules/context-log.md`](.claude/rules/context-log.md)).

## External GitHub Code Policy

Use `python scripts/github-fetch.py` for any external GitHub inspection or file import. Never clone or download external repositories directly.

See [`.claude/rules/github-policy.md`](.claude/rules/github-policy.md) for the exact workflow.
