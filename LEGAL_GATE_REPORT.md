# Legal gate report — viewingready.com (2027-01)

Branch: `legal-gate-2027-01`  
Audience named in launch prompt: UK  
Repo checked: `joshuaofisrael/viewingready` (default branch `main`)  
Live checked: `https://viewingready.com/`  
This report does **not** claim zero risk or legal compliance.

## Overlapping open PRs

| PR | Title | Overlap note |
|---|---|---|
| [#2](https://github.com/joshuaofisrael/viewingready/pull/2) | Add room-layout lookups by type and size (sourced clearances) | Pending. Leaves GA4/Cloudflare beacon/cookie banner unchanged. Likely merge conflicts on shared HTML chrome if both land. |
| [#1](https://github.com/joshuaofisrael/viewingready/pull/1) | Reposition Viewing Ready as a home decoration and design advice site | Open. Live site content matches this UK decoration reposition more closely than `main`. Leaves GA4/consent ungated. Consent fix here is repo-side on Tampa furniture-pack `main` and **must be ported** to the live/UK tree before deploy. |

## Live vs repo

Live Cloudflare Pages content is **ahead of / different from** `main`: UK home-decoration positioning, different privacy/cookies/terms copy, still loads GA4 + Cloudflare beacon before any consent, banner still says “Necessary cookies only” / “OK, necessary only”. Repo-side consent gating on this branch does not change live until a reviewed deploy of the ported fix.

## Issue table

| domain | exact URL | observed issue | priority | current evidence | fix made | test results | unresolved requirement / owner |
|---|---|---|---|---|---|---|---|
| viewingready.com | https://viewingready.com/ (live) and all HTML pages in repo | Privacy/cookie UI said “necessary only” while GA4 (`G-M0887ND9Y7`) loaded and could set cookies; no equal Reject; no withdrawal control; tracking before consent | P0 | Live and repo: inline `googletagmanager.com/gtag/js?id=G-M0887ND9Y7`; banner “Necessary cookies only” / `#cookie-ok`; privacy text admitted GA4 may set cookies | Removed ungated gtag + Cloudflare beacon from HTML; `js/site.js` loads them only after Accept; equal Accept/Reject; Cookie settings withdrawal; GPC treated as Reject; Consent Mode defaults denied; GA `page_location` cleaned via `history.replaceState` to origin+path before gtag load; privacy + cookies pages updated to match; IDs retained | Local branch Playwright (US + EEA-like locale/timezone): 0 tracking reqs before interaction, after Reject, after withdraw+Reject, and with GPC; tracking only after Accept. Live baseline still ungated (expected). Real geo-IP cannot be simulated. | Port the same gating into the live UK decoration codebase before any deploy (Joshua / engineer). Counsel review of UK PECR/UK GDPR residual risk. |
| viewingready.com | https://viewingready.com/legal/privacy · `/legal/cookies` | Policy contradicted “necessary only” marketing while describing GA4 cookies | P0 | Live privacy: “Necessary cookies only” banner + “GA4 … may set first-party cookies”. Repo cookies page previously “Necessary only” while loading GA4 | Repo privacy/cookies updated 1 Jan 2027 to describe prior opt-in, equal Accept/Reject, withdrawal, GPC, no requests before Accept | Link check on changed legal pages: 0 missing internal links | Live policy still old until ported (Joshua). |
| viewingready.com | sitewide footer / contact / terms | UK consumer/operator identity | P1 | Terms name Joshua Israel Ventures LLC, Sunbiz L26000261819, email + WhatsApp. Live terms also name the LLC. Contact page previously omitted LLC name in body | Added operator line on `contact/index.html` pointing to Terms | Legal-pages check: terms/privacy/cookies/disclaimer/cancellation/complaints present with LLC + contact on legal docs | No UK geographic business address beyond Florida registered-agent detail — counsel whether CR2013 trader-info needs more for UK audience (counsel). Email mailbox monitoring not verified (Joshua). |
| viewingready.com | packages / homepage pricing lines | Service/pricing claims | monitor / no finding on public prices | Copy uses “Pricing after survey”, “quote only”, “7 days … not a guaranteed delivery date”. Blog mentions Hillsborough **county** `$200` registration / `$50` missed-inspection fee with source links — not Viewing Ready prices | No destructive change; left accurate caveats in place | Grep found no public Viewing Ready pack prices; “guaranteed delivery” only in negation | Live UK site claims advice-only / no product sales — confirm before deploy that paid checkout stays off (Joshua). |
| viewingready.com | `/img/photos/*`, `/img/pack-*.png`, `/img/schemes/*` | Furniture/room imagery licence proof | P1 | Captions say sample render/illustrative; image policy lacked clear AI label; no licence receipts in repo | Image policy now states sample renders / AI-generated illustrations; `license-manifest.csv` inventories assets with **proof_found=none found** | Manifest row count 51 image files | Commercial reuse rights not evidenced in-repo — do not treat captions as permission; Joshua to supply licences or replace assets; counsel if needed |
| viewingready.com | brand marks `img/viewing-ready-wordmark.*`, `img/viewing-ready-social.jpg` | Brand asset provenance | monitor | Claimed original graphics; no source design files in repo | Listed in manifest with claimed original + proof none found | — | Keep source files/work-for-hire record offline (Joshua) |
| viewingready.com | accessibility home + privacy + quote | WCAG 2.2 AA automated gaps | P1 | axe-core initially flagged footer package link target-size (24px) | Added `.site-footer ul a` min-height/padding | axe-core on `/`, `/legal/privacy.html`, `/quote.html`: **0 violations** after fix (incomplete items may remain). Automation ≠ conformance | Manual keyboard/screen reader pass still needed (qualified a11y review) |
| viewingready.com | AdSense / ads | Personalized ads / certified CMP | no finding (ads not present) | Repo/live: no `adsbygoogle` / `pagead2` observed in consent network capture; privacy says no AdSense currently | Kept IDs/beacon tokens intact; no ads introduced | Consent capture showed no ad network requests on local branch | If AdSense enabled later for EEA/UK/CH: Google-certified CMP required (Joshua) — listed unresolved |
| viewingready.com | Cloudflare Web Analytics beacon `e0cf4575e48d4e3cbcd5c49ff82c1003` | Nonessential third-party script before consent | P0 | Loaded on every page unconditionally | Gated behind Accept with GA4; token preserved | Local: beacon absent before Accept / after Reject; present after Accept | Confirm Cloudflare dashboard setting won’t inject an ungated beacon at the edge after deploy (Joshua / Cloudflare config — do not change from this PR) |

## Tests actually run

1. **Static serve:** `python3 -m http.server 8765` on branch files.  
2. **Consent (Playwright Chromium):** US (`en-US`, `America/New_York`) and EEA-like (`de-DE`, `Europe/Berlin`) against local branch and live. GPC via `navigator.globalPrivacyControl=true` + `Sec-GPC: 1`. Real geo-IP not simulated.  
3. **Query/PII strip:** local Accept on `/?email=test@example.com&utm_source=x` → GA `dl` was `http://127.0.0.1/` (no query).  
4. **axe-core:** home, privacy, quote — 0 violations after footer target-size CSS.  
5. **Legal pages check:** repo legal set + live legal URLs fetched; LLC named on legal docs; live still ungated.  
6. **Link check:** `index.html`, `legal/privacy.html`, `legal/cookies.html`, `quote.html`, `image-policy/index.html` — 0 missing internal targets.  
7. **License manifest:** `license-manifest.csv` written for image assets.

## Unresolved (owners)

- **Joshua / engineer:** Port consent gating + policy text to the live UK decoration codebase (and reconcile with PR #1 / #2). Do not deploy from this PR without that port.  
- **Joshua:** Confirm Cloudflare will not re-inject an ungated Web Analytics beacon at the edge.  
- **Joshua:** Supply image licence proof or replace unverified furniture/room assets.  
- **Counsel:** UK consumer information completeness (address), PECR/UK GDPR residual risk, trademark/DBA clearance for “Viewing Ready”.  
- **Joshua:** Google-certified CMP before any personalized EEA/UK/CH ads.  
- **Qualified a11y review:** Manual WCAG 2.2 AA beyond axe.
