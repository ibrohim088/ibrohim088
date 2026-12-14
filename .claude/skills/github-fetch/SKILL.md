---
name: github-fetch
description: Inspect, read, or import specific files from external GitHub repositories using scripts/github-fetch.py with user approval.
---

Use `python scripts/github-fetch.py` whenever external GitHub code, examples, or files are needed.

## Workflow
1. **Inspect** the repo tree without writing anything:
   ```bash
   python scripts/github-fetch.py inspect <owner/repo> [--path subdir]
   ```
2. **Read** only the relevant file(s) in memory:
   ```bash
   python scripts/github-fetch.py read <owner/repo> <file_path> [--lines 1-120]
   ```
3. **Plan** the import if a file is actually needed in the workspace:
   ```bash
   python scripts/github-fetch.py fetch <owner/repo> <file_path> --dest <relative/dest>
   ```
4. **Confirm**: Present the `[PLAN]` output (source URL, license, size, destination) to the user and wait for explicit approval.
5. **Fetch**: Only after user confirmation, re-run with `--approved`.
