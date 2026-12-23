# viewingready.com

Static source for https://viewingready.com (Cloudflare Pages project `viewing-ready`).

Viewing Ready is an independent UK guide to home staging, preparing a house or flat for viewings, rental furnishing budgets, and landlord furniture rules. The site is operated by Joshua Israel Ventures LLC.

- Static site files are at the repo root (plain HTML/CSS/JS, no build step needed to deploy).
- `functions/_middleware.js` 301-redirects www.viewingready.com to the apex domain. Leave it unchanged.
- `_redirects` keeps old indexed Tampa URLs from returning 404 by sending them to the closest UK guide or tool.
- Deploy from the repo root so `functions/` is picked up:
  `npx wrangler pages deploy . --project-name viewing-ready --branch main`
