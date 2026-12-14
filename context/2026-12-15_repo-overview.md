# Repo overview (excluding site/wiki, site/landing)

## Goal
Read-only exploration of the repo, excluding `site/wiki/`, `site/landing/` and `.git/`. Summarize the file tree, the purpose of each folder and key file, and the current plans from `site/idea/`.

## File tree
```
ibrohim088/                        branch: site, HEAD 63a80ee
├── CLAUDE.md                      untracked
├── .claude/                       untracked
│   ├── settings.json              allow/deny rules + PreToolUse hook
│   ├── hooks/guard-github.py      (+ __pycache__/*.pyc)
│   ├── rules/context-log.md, github-policy.md, orchestrator.md
│   └── skills/github-fetch/, orchestrate/, save-context/, verify/  (SKILL.md each)
├── context/README.md              untracked; this file is the first log
├── scripts/github-fetch.py        untracked (+ __pycache__/*.pyc)
└── site/
    ├── idea/plan.md               untracked
    ├── idea/upcoming.txt          tracked, uncommitted edits
    ├── hackathon/lumora/          EMPTY
    ├── landing/                   (excluded)
    └── wiki/                      (excluded)
```
Only `site/idea/upcoming.txt` (plus wiki/landing files) is tracked by git. There is no `.gitignore`.

## Purpose of folders and key files
- **CLAUDE.md**: workspace layout and operating rules: orchestrate and verify, model routing, context logging, GitHub policy.
- **.claude/settings.json**:
  - allows `github-fetch.py inspect/read` and `git status/diff/log`;
  - denies `git clone *` and `gh repo clone *`;
  - runs the PreToolUse hook `python .claude/hooks/guard-github.py` (relative path) on Bash and WebFetch.
- **.claude/hooks/guard-github.py**:
  - denies WebFetch to GitHub hosts;
  - denies `git clone`, `gh repo clone`, `gh api` and `degit`;
  - denies curl/wget-style downloads from GitHub;
  - asks before `github-fetch.py fetch --approved`.
- **.claude/rules/**:
  - github-policy.md: the inspect → read → fetch plan → `--approved` workflow;
  - orchestrator.md: how to delegate, verify, and route models and effort;
  - context-log.md: save every task summary to `context/`.
- **.claude/skills/**: the github-fetch, orchestrate, save-context and verify workflows as skills.
- **scripts/github-fetch.py**:
  - `inspect` lists a repo tree; `read` prints one file;
  - `fetch` handles a single file and only writes with `--approved` (512 KB cap unless `--force`, logs to `.claude/github-imports.log`);
  - protects `.git`, `.claude` and itself as destinations;
  - reads `GITHUB_TOKEN`/`GH_TOKEN` from the environment.
- **context/**: session summaries, named `YYYY-MM-DD_<topic>.md`.
- **site/idea/**: deployment plan and to-do notes, in Russian.
- **site/hackathon/lumora/**: an empty placeholder for the Boramizmi AI code (Vue 3 + Vite, Node 22), which still lives in the separate `hackathon` repo.

## Plans and next steps (site/idea)
**Goal:** a `git push` to branch `site` makes Netlify redeploy the right site. Each domain is a Netlify site with its own base directory and `netlify.toml`. DNS is at ahost.uz, with a manual CNAME per subdomain.

**State as of 14.12.2026:**
- zibrohim.uz works (manual upload);
- wiki.zibrohim.uz has no DNS record;
- hackathon.zibrohim.uz serves Boramizmi AI (Netlify site hackathon-lumora, from the old repo);
- hlumora.zibrohim.uz does not exist.

**plan.md steps:**
1. Landing and wiki: put the Netlify build into `frontend/public` and add `netlify.toml`. Link the repo with a base directory, turn off deploy previews and branch deploys, and add a CNAME for wiki.
2. hlumora: CNAME to `hackathon-lumora.netlify.app` and make it the primary domain.
3. hackathon.zibrohim.uz: a list page at `site/hackathon/public/index.html`.
4. Later: move the Boramizmi AI code into `site/hackathon/lumora/` and archive (don't delete) the old repo.

**Rules:**
- no manual uploads after switching to git push;
- batch pushes, since each Netlify deploy costs about 300 credits;
- never merge `main` into `site`.

**upcoming.txt** (14.12.2026 to early 2027):
1. Connect the wiki on branch `site` to Netlify.
2. Move the code from the `hackathon` repo into `site/hackathon/`.
3. Create hlumora.zibrohim.uz and connect it to `site/hackathon/lumora`.

## Issues found
1. **Guard hook bypass**: `.claude/hooks/guard-github.py:64-74`. Any Bash command containing `github-fetch.py` returns allow before the clone and curl checks run. The hook also allows commands when its input fails to parse (lines 37-40).
2. **No `.gitignore`**: `__pycache__/*.pyc` and `.claude/github-imports.log` would be committed by a plain `git add`.
3. **Guardrails not committed**: `CLAUDE.md`, `.claude/`, `scripts/`, `context/` and `plan.md` are untracked.
4. **Paths depend on the starting folder**: the hook command in `settings.json` and the boundary in `github-fetch.py:165` (`Path.cwd()`) are relative to the folder Claude Code starts in.
5. **Plan is ahead of the repo**: no `netlify.toml`, no hackathon list page, and `lumora/` is empty.
6. **Secrets**: none found in scope. Git history and wiki/landing were not scanned.

## Files touched
- `context/2026-12-15_repo-overview.md` (this file). Everything else was read-only.

## Verification
- Two Haiku Explore subagents scanned the repo read-only, with no GitHub access.
- I re-checked these points directly:
  - `ls -A site/hackathon/lumora | wc -l` returned 0;
  - `.gitignore` is missing;
  - `git ls-files` shows only `site/idea/upcoming.txt` in scope;
  - `settings.json` contents match the description above;
  - `guard-github.py:64-74` (early return) and `github-fetch.py:165` (`Path.cwd()`) read as described;
  - `context/README.md` contents match.

## Next steps
- Fix the hook bypass and add a `.gitignore`, if the user approves.
- Commit the guardrail files to `site`, if the user approves.
- Work through upcoming.txt items 1–3.
