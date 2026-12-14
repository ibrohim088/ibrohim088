# Next-session handoff (written 2026-12-15)

## Goal
Pick up the deployment plan at Stage 1: wiki → `wiki.zibrohim.uz` via git push to branch `site`.

## Key findings and decisions so far
- The plan is `site/idea/plan.md`, in Russian.
  - **Stage order:** 1 wiki → 2 move lumora code → 3 hlumora → 4 landing → 5 hackathon list page.
  - **Safe order for every site:** files + `netlify.toml` + push → Netlify link and check `.netlify.app` → domain + CNAME in ahost + HTTPS.
- **Static `netlify.toml` template:** `publish = "frontend/public"`, with an `ignore` rule limited to `netlify.toml` and `frontend/public` and a guard so the first deploy is never skipped.
- **Stage 2 is manual:** the owner copies the old `hackathon` repo. Claude's GitHub policy forbids whole-repo pulls.
- **Known open issue:** `.claude/hooks/guard-github.py:64-74`. Any command containing `github-fetch.py` skips the clone and curl checks. Not fixed yet.
- **Background:** `context/2026-12-15_repo-overview.md`, `context/2026-12-15_plan-update.md`.

## Files touched (this session)
- `site/idea/plan.md`
- `context/2026-12-15_repo-overview.md`, `context/2026-12-15_plan-update.md`, `context/next-session.md` (this file is not committed yet)

## Verification (as of 2026-12-15)
- HEAD is `df332d8` "chore(claude): add orchestrator rules, github fetch guard, context log, and deployment plan".
- `git ls-files` shows `.gitignore`, `CLAUDE.md`, `.claude/` (rules, hooks, skills, settings), `scripts/github-fetch.py`, `context/` and `site/idea/` all tracked.
- `git status -sb` shows `site...origin/site` with nothing ahead or behind. This compares against the local copy of origin; there was no fresh `git fetch`.

## Next steps (start here tomorrow)
1. **Check that the guardrail and plan files are committed and pushed to `site`:** `.gitignore`, `CLAUDE.md`, `.claude/`, `scripts/`, `context/` and `site/idea/`.
   - Run `git fetch origin`, then `git status -sb` (expect no ahead/behind) and `git ls-files .gitignore CLAUDE.md .claude scripts context site/idea`.
   - Commit `context/next-session.md` too, if it should be tracked.
2. **Start Stage 1 from `site/idea/plan.md`:**
   - Inspect `site/wiki/frontend/public/`. Confirm `index.html` is at its root. If it isn't, or the folder is out of date, download the latest version from Netlify (`Deploys -> Download`).
   - Add `site/wiki/netlify.toml` using the static template from `site/idea/plan.md` (section "ШАБЛОНЫ netlify.toml").
   - Commit and push to `site`. Then link the site in Netlify: repo `ibrohim088`, branch `site`, Base directory `site/wiki`, deploy previews and branch deploys off. Check `<wiki-site>.netlify.app`.
   - Only after that, add the `wiki.zibrohim.uz` domain in Netlify, add the CNAME `wiki -> <wiki-site>.netlify.app` in ahost, and wait for HTTPS.
