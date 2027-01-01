/**
 * Viewing Ready — Cloudflare Pages middleware
 * 1) www → apex 301
 * 2) Retired decor/furnishing URLs → 410 Gone (no soft-404 homepage redirects)
 * 3) A few related path normalizations → 301
 */

const GONE_HTML = `<!DOCTYPE html>
<html lang="en-US">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, follow">
  <title>Gone | Viewing Ready</title>
  <link rel="stylesheet" href="/css/site.css">
</head>
<body>
  <main class="gone-page wrap">
    <div>
      <h1>This page is gone</h1>
      <p>Viewing Ready is now a US fall foliage and wildflower viewing guide. The previous furnishing and décor page at this address has been permanently removed.</p>
      <p><a class="btn" href="/">Go to the homepage</a></p>
    </div>
  </main>
</body>
</html>`;

/** Paths (no trailing query) that are permanently retired. Include common variants. */
const GONE_EXACT = new Set([
  "/design",
  "/design/",
  "/design/living-room",
  "/design/bedroom",
  "/design/dining-kitchen",
  "/design/home-office",
  "/design/studio",
  "/design/colour-lighting",
  "/editorial",
  "/editorial/",
  "/how-it-works",
  "/how-it-works.html",
  "/styles",
  "/styles.html",
  "/quote",
  "/quote.html",
  "/packages",
  "/packages/",
  "/packages/studio",
  "/packages/studio.html",
  "/packages/1-bed",
  "/packages/1-bed.html",
  "/packages/2-bed",
  "/packages/2-bed.html",
  "/packages/3-bed",
  "/packages/3-bed.html",
  "/packages/premium",
  "/packages/premium.html",
  "/payments",
  "/payments.html",
  "/thank-you",
  "/thank-you.html",
  "/for-property-managers",
  "/for-property-managers.html",
  "/brandon-rental-furnishing",
  "/brandon-rental-furnishing.html",
  "/riverview-rental-furnishing",
  "/riverview-rental-furnishing.html",
  "/south-tampa-rental-furnishing",
  "/south-tampa-rental-furnishing.html",
  "/st-petersburg-rental-furnishing",
  "/st-petersburg-rental-furnishing.html",
  "/tampa-30-day-furnished",
  "/tampa-30-day-furnished.html",
  "/usf-new-tampa-rental-furnishing",
  "/usf-new-tampa-rental-furnishing.html",
  "/guides",
  "/guides/",
  "/guides/home-staging-uk",
  "/guides/room-by-room-staging-checklist",
  "/guides/prepare-house-for-viewings",
  "/guides/prepare-flat-for-viewings",
  "/guides/estate-agent-photography-prep",
  "/guides/empty-property-viewings",
  "/guides/small-space-decluttering-lighting",
  "/guides/kerb-appeal-viewings",
  "/guides/rental-furnishing-costs-uk",
  "/guides/furnished-vs-unfurnished-yield",
  "/guides/furniture-fire-safety-1988",
  "/guides/landlord-furnishing-rules-uk",
  "/guides/hmo-furnishing-uk",
  "/guides/living-room-rug-size",
  "/guides/measure-room-for-furniture",
  "/guides/layered-lighting-by-room",
  "/guides/paint-undertones-and-sheen",
  "/guides/small-bedroom-studio-layout",
  "/guides/renter-friendly-decorating",
  "/guides/budget-home-refresh-checklist",
  "/tools/rental-furnishing-budget-calculator",
  "/tools/pre-viewing-checklist",
  "/legal/cancellation",
  "/legal/cancellation.html",
  "/legal/complaints",
  "/legal/complaints.html",
  "/blog",
  "/blog/",
  "/resources",
  "/resources/",
  "/resources/florida-30-day-rental-sales-tax",
  "/resources/florida-30-day-rental-sales-tax.html",
  "/resources/tampa-midterm-furnished-checklist",
  "/resources/tampa-midterm-furnished-checklist.html",
  "/resources/tampa-midterm-vacancy-cost",
  "/resources/tampa-midterm-vacancy-cost.html",
  "/seo-log.md",
  "/_build.py",
  "/README.md",
  "/GO-LIVE-CHECKLIST.md",
  "/US-DRAFT-STATUS.md",
  "/package.json",
  // Legacy asset tree purged at the zone layer too; keep 410 if function sees them first
  "/img",
  "/img/",
]);

const GONE_PREFIXES = ["/blog/", "/guides/", "/design/", "/packages/", "/resources/", "/img/"];

/** Related renames / canonicalizations only (not soft 404s). */
const REDIRECTS_301 = new Map([
  ["/contact", "/contact/"],
  ["/contact.html", "/contact/"],
  ["/about.html", "/about"],
  ["/faqs.html", "/faqs"],
  ["/legal", "/legal/"],
  ["/legal/index.html", "/legal/"],
  ["/legal/privacy.html", "/legal/privacy"],
  ["/legal/terms.html", "/legal/terms"],
  ["/legal/cookies.html", "/legal/cookies"],
  ["/legal/disclaimer.html", "/legal/disclaimer"],
  ["/image-policy", "/image-policy/"],
  ["/tools", "/tools/"],
]);

function normalizePath(pathname) {
  if (!pathname) return "/";
  // decode once; ignore failures
  try {
    pathname = decodeURIComponent(pathname);
  } catch (_) {}
  if (pathname.length > 1 && pathname.endsWith("/")) {
    // keep directory-style paths with slash for exact set checks of dirs;
    // also test slashless form below
  }
  return pathname;
}

function isGone(pathname) {
  if (GONE_EXACT.has(pathname)) return true;
  // slashless directory variants
  if (pathname.endsWith("/") && GONE_EXACT.has(pathname.slice(0, -1))) return true;
  if (!pathname.endsWith("/") && GONE_EXACT.has(pathname + "/")) return true;
  for (const prefix of GONE_PREFIXES) {
    if (pathname === prefix.slice(0, -1) || pathname.startsWith(prefix)) return true;
  }
  // dated blog posts etc.
  if (/^\/blog\/.+/.test(pathname)) return true;
  return false;
}

export async function onRequest(context) {
  const url = new URL(context.request.url);

  if (url.hostname === "www.viewingready.com") {
    url.hostname = "viewingready.com";
    url.protocol = "https:";
    return new Response(null, {
      status: 301,
      headers: {
        Location: url.toString(),
        "Cache-Control": "public, max-age=3600",
      },
    });
  }

  const pathname = normalizePath(url.pathname);

  if (isGone(pathname)) {
    return new Response(GONE_HTML, {
      status: 410,
      headers: {
        "Content-Type": "text/html; charset=utf-8",
        "Cache-Control": "public, max-age=3600",
        "X-Robots-Tag": "noindex",
      },
    });
  }

  if (REDIRECTS_301.has(pathname)) {
    const dest = new URL(REDIRECTS_301.get(pathname), url.origin);
    dest.search = url.search;
    return new Response(null, {
      status: 301,
      headers: {
        Location: dest.toString(),
        "Cache-Control": "public, max-age=3600",
      },
    });
  }

  return context.next();
}
