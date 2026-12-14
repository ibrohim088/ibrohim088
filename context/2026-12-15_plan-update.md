# Plan update: site/idea/plan.md

## Goal
Rewrite `site/idea/plan.md` in Russian so that it follows the priorities in `upcoming.txt`, includes `netlify.toml` templates, and enforces the safe order: files and push first, then the Netlify link, then DNS.

## Changes to plan.md
- **Stages reordered:**
  - 1 = wiki on Netlify + `wiki.zibrohim.uz` CNAME;
  - 2 = migrate `ibrohim088/hackathon` into `site/hackathon/lumora/` (no `.git`, `node_modules`, `dist` or `.env`), with a local `npm ci` / `build` / `preview` check;
  - 3 = re-link the existing `hackathon-lumora` site, then the `hlumora` alias + CNAME, then make it primary, then archive the old repo;
  - 4 = landing (DNS untouched);
  - 5 = hackathon.zibrohim.uz list page.
- **New "БЕЗОПАСНЫЙ ПОРЯДОК" section:** files + `netlify.toml` + push → Netlify link and check `.netlify.app` → domain + CNAME + HTTPS. Every stage and the new-hackathon checklist follow this order.
- **New "ШАБЛОНЫ netlify.toml" section:**
  - **Static (wiki/landing):** `publish = "frontend/public"`, with `ignore` limited to `netlify.toml` and `frontend/public`, so draft edits don't trigger deploys.
  - **Vite (lumora):** `npm run build`, `dist`, `NODE_VERSION=22`, an SPA fallback redirect, and `ignore` limited to its own folder.
  - **hackathon index:** `ignore` limited to `netlify.toml` and `public`, so changes in `lumora/` don't trigger it, plus 301 redirects for the old paths to hlumora.
  - **`.gitignore` for lumora:** `node_modules/`, `dist/`, `.env*`.
- **First-deploy guard in `ignore`:** `[ "$CACHED_COMMIT_REF" != "$COMMIT_REF" ] && git diff --quiet ...`, so the first build is never skipped.
- **Additions to ВАЖНО:**
  - `netlify.toml` overrides the UI;
  - secrets go only in Netlify env vars;
  - keep deploy previews and branch deploys off to save credits.
- **Folder structure:** lumora is now the app root (package.json, netlify.toml), with `docs/` unpublished.

## Files touched
- `site/idea/plan.md` (rewritten)
- `context/2026-12-15_plan-update.md` (this file)
- Not touched: `site/wiki/`, `site/landing/`, external GitHub.

## Verification
- `tomllib` parsed all 3 TOML templates: OK.
- `ignore` exit codes:
  - refs equal (first deploy) → 1, so it builds;
  - changed path → 1, so it builds;
  - unchanged path → 0, so it skips.
- `git status`: the only change from me is `plan.md`. A root `.gitignore` appeared, but I did not create it.

## Open points
- Stage 2 copies a whole repo, which `.claude/rules/github-policy.md` and `github-fetch.py` forbid Claude from doing. The plan marks it as a manual step for the owner.
- The SPA fallback redirect assumes Vue Router history mode. Check the old repo for `public/_redirects`.
- The Netlify credit details ("~300 per month") come from the original plan and were not checked against current Netlify pricing.
- The Netlify site name for wiki is unknown (`<wiki-сайт>` placeholder).
