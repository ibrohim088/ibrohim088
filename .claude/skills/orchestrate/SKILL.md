---
name: orchestrate
description: Orchestrate multi-file tasks, features, or refactors by delegating to subagents and verifying their work before finishing.
---

Use this workflow whenever a task is larger than a trivial single-file edit.

## Steps
1. **Scope**: Identify the target directory (`site/landing`, `site/wiki`, `site/hackathon`, etc.) and read only the files needed to plan.
2. **Plan**: For multi-file or risky work, align on a short plan first (or suggest `/plan` and `/effort high`). Split the work into clear sub-tasks with checkable completion criteria.
3. **Delegate**: Launch subagents (`Agent` tool) with the right `model` (`haiku` for read-only search/checks, `sonnet` for coding, `opus` for complex design/review) and a tight brief:
   - Exact goal and owned files/directories
   - Explicit constraints (minimal diff, no unapproved GitHub imports)
   - Checkable completion criteria
4. **Verify**: Once subagents return:
   - Inspect `git status` and `git diff`
   - Run the project's build/test/lint commands
   - Reject and re-delegate with specific findings if any criterion fails (max 3 iterations)
5. **Report**: Summarize verified changes, subagent roles used, and actual command outputs.
