# viewingready.com

Current live source of https://viewingready.com (Cloudflare Pages project `viewing-ready`), snapshotted 21 Dec 2026.

- Static site files are at the repo root (plain HTML/CSS/JS, no build step needed to deploy).
- `functions/_middleware.js` is the Pages Function that 301-redirects www.viewingready.com to the apex domain.
- Deploy from the repo root (so `functions/` is picked up):
  `npx wrangler pages deploy . --project-name viewing-ready --branch main`
- `_redirects` holds the redirect rules (for example /payments -> /packages/).
- Note: on the box, the editable source is /workspace/business/website (built by _build.py and deployed by /workspace/business/deploy_viewing_ready.py). This repo holds the deployed public output.
