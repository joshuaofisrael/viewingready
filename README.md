# viewingready.com

Evergreen US **fall foliage and wildflower viewing guide** (rebranded 1 Jan 2027).  
Tagline: *When and where to see peak color.*

## Deploy

Static site at the repo root for **Cloudflare Pages** project `viewing-ready`.

```bash
npx wrangler pages deploy . --project-name viewing-ready --branch main
```

- `functions/_middleware.js` — www→apex 301; **410 Gone** for retired décor/furnishing URLs; a few related path 301s.
- `_redirects` — related canonicalizations only (not soft-404 homepage redirects).
- **Do not put assets under `/img/`** — the Cloudflare zone redirects every `/img/*` URL to `/image-removed` to purge old unlicensed images. New media lives under `/media/`.

## Regenerate pages

```bash
python3 scripts/build.py
```

Content sources: `scripts/data_states_*.py`, `data_wildflowers.py`, `data_hubs.py`.

## Legal / quality notes

- Timing is always **typical**; not live forecasts.
- No edible/medical plant claims; no ads in this launch.
- Analytics (GA4 + Cloudflare beacon) load **only after** Accept on the consent banner.
- Image rights: `license-manifest.csv` + `/image-policy/`.
