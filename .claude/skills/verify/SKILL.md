---
name: verify
description: Verify local or subagent changes via git diff, file inspection, and project checks before reporting a task complete.
---

Run this verification checklist before claiming any task is done:

1. **Diff check**: Run `git status` and `git diff` to confirm only intended files were modified and no stray files or external repo dumps exist.
2. **Logic check**: Read every modified function or config file to confirm edge cases and requirements are met.
3. **Execution check**: Run the relevant build, test, lint, or script `--help` check for the touched area and observe exit code 0.
4. **Report**: State only verified file paths, symbols, and observed command results.
