# External GitHub Policy

All external GitHub access must go through `python scripts/github-fetch.py`.
Direct `git clone`, `gh repo clone`, `curl`/`wget`/`WebFetch` against GitHub are blocked by `.claude/hooks/guard-github.py`.

## Allowed Workflow
1. **Inspect structure (read-only)**:
   `python scripts/github-fetch.py inspect <owner/repo> [--ref branch] [--path subdir]`
2. **Read a specific file (read-only)**:
   `python scripts/github-fetch.py read <owner/repo> <file_path> [--ref branch] [--lines 1-120]`
3. **Propose an import (dry-run plan)**:
   `python scripts/github-fetch.py fetch <owner/repo> <file_path> --dest <relative/path>`
4. **Execute import only after user confirmation**:
   Show the `[PLAN]` output (repo, license, file, size, destination) to the user. Run with `--approved` only after the user explicitly agrees.

Whole-repository and directory pulls are disabled by design; import only the specific files needed.
