// Viewing Ready host canonicalisation (added 2026-10-06).
// Search Console property, canonicals and sitemap all use https://viewingready.com.
// The www custom domain served duplicate 200 pages; 301 it to the apex, keeping path and query.
// Done as a Pages Function because the Cloudflare zone redirect rules need zone write access.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (url.hostname === "www.viewingready.com") {
    url.hostname = "viewingready.com";
    url.protocol = "https:";
    return new Response(null, { status: 301, headers: { Location: url.toString(), "Cache-Control": "public, max-age=3600" } });
  }
  return context.next();
}
