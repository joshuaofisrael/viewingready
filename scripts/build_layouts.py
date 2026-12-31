#!/usr/bin/env python3
"""Generate room-layout lookup pages. Run from repo root: python3 layouts/_build_layouts.py"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "layouts"
TODAY = "2026-12-31"

SOURCES = {
    "nkba": {
        "label": "National Kitchen & Bath Association, Kitchen Planning Guidelines with Access Standards (Guideline 7 walkway; Guideline 8 traffic clearance at seating)",
        "url": "https://media.nkba.org/uploads/2022/05/Kitchen-Planning-Guidelines.pdf",
    },
    "ada": {
        "label": "U.S. Access Board, Guide to the ADA Accessibility Standards, Chapter 4 Accessible Routes (§403.5 clearances)",
        "url": "https://www.access-board.gov/ada/guides/chapter-4-accessible-routes/",
    },
    "living_spaces": {
        "label": "Living Spaces, How to Arrange Living Room Furniture (published 11 May 2026): knee clearance 14–18 in; at least 30 in walking space between pieces",
        "url": "https://www.livingspaces.com/inspiration/ideas-advice/guides/how-to-arrange-living-room-furniture",
    },
    "ikea_mattress": {
        "label": "IKEA US mattress size list: Twin 38×75 in; Twin XL 38×80 in; Full 54×75 in; Queen 60×80 in; King 76×80 in; California King 72×84 in",
        "url": "https://www.ikea.com/us/en/cat/mattresses-bm002/",
    },
}

# Shared clearance facts (only sourced numbers)
WALKWAY_NKBA_IN = 36
WALKWAY_ADA_IN = 36
DINING_NO_TRAFFIC_IN = 32
DINING_EDGE_PAST_IN = 36
DINING_WALK_PAST_IN = 44
SOFA_TABLE_MIN_IN = 14
SOFA_TABLE_MAX_IN = 18
PASSAGE_LS_IN = 30
MATTRESS = {
    "twin": (38, 75, "Twin"),
    "twin_xl": (38, 80, "Twin XL"),
    "full": (54, 75, "Full"),
    "queen": (60, 80, "Queen"),
    "king": (76, 80, "King"),
    "cal_king": (72, 84, "California King"),
}


def ft_in(feet: int) -> int:
    return feet * 12


HEADER = """<!DOCTYPE html>
<html lang="en-US">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="index, follow">
  <meta name="description" content="{desc}">
  <link rel="canonical" href="https://viewingready.com/layouts/{slug}">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Viewing Ready">
  <meta property="og:locale" content="en_US">
  <meta property="og:title" content="{title} | Viewing Ready">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="https://viewingready.com/layouts/{slug}">
  <meta property="og:image" content="https://viewingready.com/img/viewing-ready-social.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Viewing Ready: furniture packs for Tampa Bay rentals of 30 days or more. Quote only.">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title} | Viewing Ready">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="https://viewingready.com/img/viewing-ready-social.jpg">
  <title>{title} | Viewing Ready</title>
  <link rel="stylesheet" href="../css/site.css">
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"Organization","@id":"https://viewingready.com/#organization","name":"Viewing Ready","url":"https://viewingready.com/","logo":"https://viewingready.com/img/viewing-ready-wordmark.png","email":"joshofisrael@yahoo.com","description":"Viewing Ready furnishes empty Tampa Bay rentals for stays of 30 days or more: quote only furniture packs for small landlords and independent property managers.","areaServed":{{"@type":"Place","name":"Tampa Bay, Florida (about 25 miles from IKEA Tampa)"}},"address":{{"@type":"PostalAddress","addressLocality":"Tampa","addressRegion":"FL","addressCountry":"US"}},"contactPoint":{{"@type":"ContactPoint","contactType":"customer service","email":"joshofisrael@yahoo.com","telephone":"+1-248-762-5870","url":"https://viewingready.com/contact/"}}}}</script>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebSite","@id":"https://viewingready.com/#website","name":"Viewing Ready","url":"https://viewingready.com/","publisher":{{"@type":"Organization","@id":"https://viewingready.com/#organization"}},"inLanguage":"en-US"}}</script>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"Article","headline":"{headline}","description":"{desc}","datePublished":"{today}","dateModified":"{today}","author":{{"@type":"Organization","@id":"https://viewingready.com/#organization"}},"publisher":{{"@type":"Organization","@id":"https://viewingready.com/#organization","name":"Viewing Ready","logo":{{"@type":"ImageObject","url":"https://viewingready.com/img/viewing-ready-wordmark.png"}}}},"mainEntityOfPage":{{"@type":"WebPage","@id":"https://viewingready.com/layouts/{slug}"}},"url":"https://viewingready.com/layouts/{slug}","inLanguage":"en-US"}}</script>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"Home","item":"https://viewingready.com/"}},{{"@type":"ListItem","position":2,"name":"Room layouts","item":"https://viewingready.com/layouts/"}},{{"@type":"ListItem","position":3,"name":"{headline}","item":"https://viewingready.com/layouts/{slug}"}}]}}</script>
  <script type="application/ld+json">{faq_json}</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-M0887ND9Y7"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-M0887ND9Y7');
</script>
</head>
<body>
  <header class="site-header">
    <div class="wrap">
      <div class="header-inner">
        <a class="brand" href="../">
          <img src="../img/viewing-ready-wordmark.webp" width="960" height="225" alt="Viewing Ready. Empty to ready to let in 7 days.">
        </a>
        <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
      </div>
      <nav class="site-nav" id="site-nav">
        <ul><li><a href="../">Home</a></li><li><a href="../packages/">Packages</a></li><li><a href="./" aria-current="page">Layouts</a></li><li><a href="../how-it-works">How it works</a></li><li><a href="../styles">Styles</a></li><li><a href="../about">About</a></li><li><a href="../faqs">FAQs</a></li><li><a href="../quote">Quote</a></li><li><a href="../contact/">Contact</a></li><li><a class="btn" href="../quote">Request a quote</a></li></ul>
      </nav>
    </div>
  </header>
  <main>
"""

FOOTER = """
  </main>
  <footer class="site-footer">
    <div class="wrap footer-grid">
      <div>
        <p class="stamp">Enquire with photos and room dimensions. We email a sample render and a private quote.</p>
        <p><strong>Viewing Ready</strong></p>
        <p><a href="../blog/">Blog</a> · <a href="../resources/">Resources</a> · <a href="./">Room layouts</a> · <a href="../tampa-30-day-furnished">30 plus day packs</a> · <a href="../for-property-managers">For PMs</a> · <a href="../contact/">Contact</a></p>
        <p>Tampa Bay, FL service area: about 25 miles from IKEA Tampa, 1103 N 22nd St. Not Miami. Not Orlando city short term rental.</p>
        <p>Email: <a href="mailto:joshofisrael@yahoo.com">joshofisrael@yahoo.com</a><br>WhatsApp: <a href="https://wa.me/12487625870">+1 (248) 762-5870</a> (WhatsApp only. Not a voice first line)</p>
        <div class="ownership"><p><a href="/legal/terms">Terms</a> · <a href="/legal/privacy">Privacy</a> · <a href="/legal/disclaimer">Disclaimer</a> · <a href="/contact/">Contact</a> · <a href="/editorial/">Editorial policy</a> · <a href="/image-policy/">Image policy</a></p></div>
      </div>
      <div>
        <p><strong>Packages</strong></p>
        <ul><li><a href="../packages/studio">Studio</a></li><li><a href="../packages/1-bed">1 bed</a></li><li><a href="../packages/2-bed">2 bed</a></li><li><a href="../packages/3-bed">3 bed</a></li><li><a href="../packages/premium">Premium</a></li></ul>
      </div>
      <div>
        <p><strong>Legal</strong></p>
        <ul><li><a href="../legal/terms">Terms</a></li><li><a href="../legal/cancellation">Cancellation &amp; returns</a></li><li><a href="../legal/privacy">Privacy</a></li><li><a href="../legal/disclaimer">Disclaimer</a></li><li><a href="../legal/cookies">Cookies</a></li><li><a href="../legal/complaints">Complaints</a></li></ul>
        <p><a href="../legal/cookies">Cookie notice</a></p>
      </div>
    </div>
    <div class="wrap footer-legal">
      <p>Pricing after survey. Direct pack purchase on this site is paused. Enquire for a private quote.</p>
      <p>The “7 days” line is a <strong>target</strong>, subject to survey, stock and access, not a guaranteed delivery date.</p>
      <p>Enquire by WhatsApp, email, or quote. Quote and contact forms do not charge a card. Cloudflare Web Analytics and Google Analytics count visits. No advertising cookies. No social pixels.</p>
    </div>
  </footer>
  <div class="cookie-banner" id="cookie-banner" role="dialog" aria-labelledby="cookie-title">
    <div class="wrap">
      <p id="cookie-title"><strong>Necessary cookies only.</strong> This site stores one preference on your device so we can hide this notice. There are no advertising or social cookies, and there is no “accept all” for marketing. Cloudflare Web Analytics (privacy oriented) and Google Analytics count visits. See the <a href="../legal/cookies">cookie notice</a>.</p>
      <button class="btn" type="button" id="cookie-ok">OK, necessary only</button>
    </div>
  </div>
  <script src="../js/site.js"></script>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "e0cf4575e48d4e3cbcd5c49ff82c1003"}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""


def faq_ld(faqs: list[tuple[str, str]]) -> str:
    import json

    entities = [
        {
            "@type": "Question",
            "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a},
        }
        for q, a in faqs
    ]
    return json.dumps(
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities},
        ensure_ascii=False,
    )


def sources_html(keys: list[str]) -> str:
    items = []
    for i, k in enumerate(keys, 1):
        s = SOURCES[k]
        items.append(
            f'<li id="src-{k}">{s["label"]}. <a href="{s["url"]}" rel="noopener noreferrer">{s["url"].split("/")[2]}</a></li>'
        )
    return (
        '<section class="sources" id="sources"><h2>Sources</h2><ol>'
        + "".join(items)
        + "</ol>"
        + "<p class=\"note\">Clearance figures above are from the named sources. They are planning references, not a survey of your room and not a building-code opinion for your address. Measure doors, radiators and swings on site.</p>"
        + "</section>"
    )


def living_svg(w_ft: int, d_ft: int, slug: str) -> str:
    """Schematic: room outline + sofa/coffee/walkway annotations using sourced clearances."""
    # scale: 1 ft = 40 px
    s = 40
    W, D = w_ft * s, d_ft * s
    pad = 48
    vb_w, vb_h = W + pad * 2, D + pad * 2 + 36
    # Place sofa along long wall; coffee table with 16" gap (mid of 14-18 Living Spaces)
    sofa_w = min(W - 2 * s, int(7.5 * s))  # example footprint label, not a cited SKU
    sofa_d = int(3 * s)
    gap = int(16 / 12 * s)  # 16 in
    table_w = int(sofa_w * 0.66)
    table_d = int(2 * s)
    walk = int(WALKWAY_NKBA_IN / 12 * s)
    sx = pad + (W - sofa_w) // 2
    sy = pad + 12
    tx = pad + (W - table_w) // 2
    ty = sy + sofa_d + gap
    return f"""<figure class="layout-diagram">
  <svg viewBox="0 0 {vb_w} {vb_h}" role="img" aria-labelledby="t-{slug} d-{slug}">
    <title id="t-{slug}">Plan of a {w_ft} by {d_ft} foot living room with sofa, coffee table and walkway clearances</title>
    <desc id="d-{slug}">Room outline {w_ft} by {d_ft} feet. Sofa along one wall. Coffee table set 14 to 18 inches from the sofa front, the Living Spaces knee-clearance range. A 36-inch walkway band marked beside the seating, matching NKBA Guideline 7 and the ADA accessible-route continuous clear width.</desc>
    <rect x="{pad}" y="{pad}" width="{W}" height="{D}" fill="#f7f3ea" stroke="#1B2429" stroke-width="2"/>
    <text x="{pad + W // 2}" y="{pad - 12}" text-anchor="middle" fill="#5C6B63" font-family="Inter, sans-serif" font-size="14">{w_ft}&apos; × {d_ft}&apos; living room</text>
    <rect x="{sx}" y="{sy}" width="{sofa_w}" height="{sofa_d}" fill="#d9d2c4" stroke="#1B2429" stroke-width="1.5"/>
    <text x="{sx + sofa_w // 2}" y="{sy + sofa_d // 2 + 5}" text-anchor="middle" fill="#1B2429" font-family="Inter, sans-serif" font-size="13">Sofa (example footprint)</text>
    <rect x="{tx}" y="{ty}" width="{table_w}" height="{table_d}" fill="#ebe6dc" stroke="#1B2429" stroke-width="1.5"/>
    <text x="{tx + table_w // 2}" y="{ty + table_d // 2 + 5}" text-anchor="middle" fill="#1B2429" font-family="Inter, sans-serif" font-size="12">Coffee table</text>
    <line x1="{sx + sofa_w + 8}" y1="{sy + sofa_d}" x2="{sx + sofa_w + 8}" y2="{ty}" stroke="#9C4034" stroke-width="2"/>
    <text x="{sx + sofa_w + 14}" y="{(sy + sofa_d + ty) // 2 + 4}" fill="#9C4034" font-family="Inter, sans-serif" font-size="12">14–18&quot;</text>
    <rect x="{pad + W - walk}" y="{pad + D - walk - 8}" width="{walk}" height="{walk}" fill="none" stroke="#5C6B63" stroke-width="2" stroke-dasharray="6 4"/>
    <text x="{pad + W - walk // 2}" y="{pad + D - walk // 2 - 4}" text-anchor="middle" fill="#5C6B63" font-family="Inter, sans-serif" font-size="11">36&quot; walk</text>
  </svg>
  <figcaption class="source-line"><a href="/image-policy/">Source</a></figcaption>
</figure>"""


def bedroom_svg(w_ft: int, d_ft: int, slug: str, mattress_key: str) -> str:
    mw, md, label = MATTRESS[mattress_key]
    s = 40
    W, D = w_ft * s, d_ft * s
    pad = 48
    bed_w = int(mw / 12 * s)
    bed_d = int(md / 12 * s)
    # Prefer bed with head on shorter wall if it fits better for circulation
    orient_w, orient_d = bed_w, bed_d
    if orient_w > W - 8 or orient_d > D - 8:
        orient_w, orient_d = bed_d, bed_w  # rotate
    bx = pad + (W - orient_w) // 2
    by = pad + 16
    side_clear = (W - orient_w) // 2
    foot_clear = D - orient_d - 16
    vb_w, vb_h = W + pad * 2, D + pad * 2 + 36
    return f"""<figure class="layout-diagram">
  <svg viewBox="0 0 {vb_w} {vb_h}" role="img" aria-labelledby="t-{slug} d-{slug}">
    <title id="t-{slug}">Plan of a {w_ft} by {d_ft} foot bedroom with a {label} mattress footprint</title>
    <desc id="d-{slug}">Room outline {w_ft} by {d_ft} feet. Mattress footprint uses IKEA US published {label} size {mw} by {md} inches. Side and foot gaps are the leftover floor after placing that footprint; they are arithmetic, not a separate clearance standard.</desc>
    <rect x="{pad}" y="{pad}" width="{W}" height="{D}" fill="#f7f3ea" stroke="#1B2429" stroke-width="2"/>
    <text x="{pad + W // 2}" y="{pad - 12}" text-anchor="middle" fill="#5C6B63" font-family="Inter, sans-serif" font-size="14">{w_ft}&apos; × {d_ft}&apos; bedroom</text>
    <rect x="{bx}" y="{by}" width="{orient_w}" height="{orient_d}" fill="#d9d2c4" stroke="#1B2429" stroke-width="1.5"/>
    <text x="{bx + orient_w // 2}" y="{by + orient_d // 2 + 5}" text-anchor="middle" fill="#1B2429" font-family="Inter, sans-serif" font-size="13">{label} {mw}&quot;×{md}&quot;</text>
    <text x="{pad + 8}" y="{by + orient_d // 2}" fill="#9C4034" font-family="Inter, sans-serif" font-size="11">{side_clear * 12 // s}&quot; side*</text>
    <text x="{pad + W // 2}" y="{by + orient_d + 28}" text-anchor="middle" fill="#9C4034" font-family="Inter, sans-serif" font-size="11">~{max(foot_clear * 12 // s, 0)}&quot; at foot*</text>
  </svg>
  <figcaption class="source-line"><a href="/image-policy/">Source</a> · *Leftover floor after the IKEA US mattress footprint, not a cited clearance rule.</figcaption>
</figure>"""


def dining_svg(w_ft: int, d_ft: int, slug: str) -> str:
    s = 40
    W, D = w_ft * s, d_ft * s
    pad = 48
    # Table roughly centered; clearance rings from NKBA
    table_w, table_d = int(5 * s), int(3 * s)
    tx = pad + (W - table_w) // 2
    ty = pad + (D - table_d) // 2
    ring = int(DINING_NO_TRAFFIC_IN / 12 * s)
    vb_w, vb_h = W + pad * 2, D + pad * 2 + 36
    return f"""<figure class="layout-diagram">
  <svg viewBox="0 0 {vb_w} {vb_h}" role="img" aria-labelledby="t-{slug} d-{slug}">
    <title id="t-{slug}">Plan of a {w_ft} by {d_ft} foot dining room with table and seating clearances</title>
    <desc id="d-{slug}">Room outline {w_ft} by {d_ft} feet. Example table footprint in the centre. A 32-inch band from the table edge marks NKBA Guideline 8 clearance when no traffic passes behind a seated diner. Larger rooms can use 36 inches to edge past or 44 inches to walk past.</desc>
    <rect x="{pad}" y="{pad}" width="{W}" height="{D}" fill="#f7f3ea" stroke="#1B2429" stroke-width="2"/>
    <text x="{pad + W // 2}" y="{pad - 12}" text-anchor="middle" fill="#5C6B63" font-family="Inter, sans-serif" font-size="14">{w_ft}&apos; × {d_ft}&apos; dining room</text>
    <rect x="{tx - ring}" y="{ty - ring}" width="{table_w + 2 * ring}" height="{table_d + 2 * ring}" fill="none" stroke="#5C6B63" stroke-width="1.5" stroke-dasharray="5 4"/>
    <rect x="{tx}" y="{ty}" width="{table_w}" height="{table_d}" fill="#d9d2c4" stroke="#1B2429" stroke-width="1.5"/>
    <text x="{tx + table_w // 2}" y="{ty + table_d // 2 + 5}" text-anchor="middle" fill="#1B2429" font-family="Inter, sans-serif" font-size="13">Table (example)</text>
    <text x="{pad + W // 2}" y="{ty - ring // 2}" text-anchor="middle" fill="#9C4034" font-family="Inter, sans-serif" font-size="12">32&quot; no-traffic band</text>
  </svg>
  <figcaption class="source-line"><a href="/image-policy/">Source</a></figcaption>
</figure>"""


def page_shell(slug, title, headline, desc, body, faqs):
    head = HEADER.format(
        slug=slug,
        title=title,
        headline=headline,
        desc=desc,
        today=TODAY,
        faq_json=faq_ld(faqs),
    )
    return head + body + FOOTER


def living_page(w: int, d: int) -> tuple[str, str, str]:
    slug = f"living-room-{w}x{d}"
    title = f"Living room layout {w}x{d}"
    headline = f"Living room layout {w}×{d}"
    desc = (
        f"Living room layout for a {w}×{d} ft room: clearance table, walkway and sofa-to-table spacing from named sources, plus a plan diagram."
    )
    area = w * d
    long_side, short_side = max(w, d), min(w, d)
    # Remaining after 36" walkway along one long side (arithmetic)
    usable_width_after_walk = ft_in(short_side) - WALKWAY_NKBA_IN
    faqs = [
        (
            f"What clearances matter in a {w}×{d} living room?",
            f"Use a walkway of at least {WALKWAY_NKBA_IN} inches (NKBA Guideline 7; ADA accessible-route continuous clear width is also {WALKWAY_ADA_IN} inches where that standard applies). Keep {SOFA_TABLE_MIN_IN} to {SOFA_TABLE_MAX_IN} inches between sofa and coffee table (Living Spaces). Keep at least {PASSAGE_LS_IN} inches between pieces for passage (Living Spaces).",
        ),
        (
            f"Will a seating group fit in {w}×{d}?",
            f"After reserving a {WALKWAY_NKBA_IN}-inch walkway on the shorter side ({short_side} ft = {ft_in(short_side)} in), about {usable_width_after_walk} inches remain for seating depth plus the sofa-to-table gap. Confirm each piece on its retailer sheet; this page does not invent sofa widths.",
        ),
        (
            "Is this a Viewing Ready quote?",
            "No. This is a consumer layout lookup. For Tampa Bay rentals of 30 days or more inside about 25 miles of IKEA Tampa, send photos and dimensions through the quote form for a private sample layout.",
        ),
    ]
    related = []
    for ww, dd in [(12, 14), (12, 16), (14, 16), (15, 18), (10, 12)]:
        if (ww, dd) != (w, d):
            related.append(f'<li><a href="living-room-{ww}x{dd}">Living room layout {ww}×{dd}</a></li>')
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="kicker">Room layout lookup</p>
    <h1>{headline}</h1>
    <p class="lede">A structured clearance check for a {w}&nbsp;×&nbsp;{d}&nbsp;ft living room ({area}&nbsp;sq&nbsp;ft). Numbers come from named planning sources. The diagram is schematic.</p>
    <p class="meta-line caption">Updated {TODAY} · General layout reference, not a survey of your room · <a href="../editorial/">Editorial policy</a></p>
  </div>
</section>
<div class="wrap photo-wrap">
  <figure class="photo">
    <img src="../img/photos/living-contemporary.webp" srcset="../img/photos/living-contemporary-480w.webp 480w, ../img/photos/living-contemporary-800w.webp 800w, ../img/photos/living-contemporary.webp 1280w" sizes="(max-width: 700px) 100vw, 50vw" width="1280" height="720" alt="Furnished living room with sofa, coffee table and media unit" loading="lazy" decoding="async">
    <figcaption class="source-line"><a href="/image-policy/">Source</a></figcaption>
  </figure>
</div>
<section class="section">
  <div class="wrap measure">
    <p class="answer-first"><strong>In short:</strong> In {w}×{d}, plan a {WALKWAY_NKBA_IN}&nbsp;in main walkway, keep the sofa {SOFA_TABLE_MIN_IN}–{SOFA_TABLE_MAX_IN}&nbsp;in from the coffee table, and leave at least {PASSAGE_LS_IN}&nbsp;in between pieces you walk between. Sources are listed at the bottom.</p>
    <h2>Clearance lookup</h2>
    <div class="table-wrap"><table>
      <caption>Clearances applied on this page</caption>
      <thead><tr><th>Gap</th><th>Figure</th><th>Source</th></tr></thead>
      <tbody>
        <tr><td>Main walkway</td><td class="num">{WALKWAY_NKBA_IN} in (914 mm) minimum</td><td><a href="#src-nkba">NKBA Guideline 7</a></td></tr>
        <tr><td>Accessible-route continuous clear width</td><td class="num">{WALKWAY_ADA_IN} in minimum (can reduce to 32 in for ≤24 in at doorways)</td><td><a href="#src-ada">ADA Access Board §403.5</a> (where that standard applies)</td></tr>
        <tr><td>Sofa to coffee table</td><td class="num">{SOFA_TABLE_MIN_IN}–{SOFA_TABLE_MAX_IN} in</td><td><a href="#src-living_spaces">Living Spaces</a> (design practice)</td></tr>
        <tr><td>Walking space between furniture pieces</td><td class="num">At least {PASSAGE_LS_IN} in</td><td><a href="#src-living_spaces">Living Spaces</a> (design practice)</td></tr>
      </tbody>
    </table></div>
    <h2>What the {w}×{d} envelope leaves you</h2>
    <p>The room is {ft_in(w)}&nbsp;×&nbsp;{ft_in(d)}&nbsp;in. If you reserve a {WALKWAY_NKBA_IN}&nbsp;in walkway along the {short_side}&nbsp;ft side, {usable_width_after_walk}&nbsp;in remain for seating depth and the sofa-to-table gap. That is arithmetic from the room size and the walkway figure, not a claim about a specific sofa model.</p>
    <p>Living Spaces also asks for at least {PASSAGE_LS_IN}&nbsp;in between pieces. In a {short_side}&nbsp;ft depth, stacking sofa depth + {SOFA_TABLE_MIN_IN}–{SOFA_TABLE_MAX_IN}&nbsp;in table gap + table depth + a {PASSAGE_LS_IN}&nbsp;in path will fail if the sofa is deep. Prefer a shallower sofa, or put the walkway beside the seating group rather than through it.</p>
    {living_svg(w, d, slug)}
    <h2>Layout questions this size answers</h2>
    <ul>
      <li>Can the main path stay at {WALKWAY_NKBA_IN}&nbsp;in without cutting through the sofa-to-table gap?</li>
      <li>Does the coffee table sit fully in the {SOFA_TABLE_MIN_IN}–{SOFA_TABLE_MAX_IN}&nbsp;in reach band?</li>
      <li>Are doors and radiator covers clear of the seating footprint?</li>
    </ul>
    <h2>If you need a Tampa pack quote</h2>
    <p>Viewing Ready still furnishes empty Tampa Bay rentals for stays of 30 days or more inside about 25 miles of IKEA Tampa. These layout pages do not replace a survey. Send photos and room dimensions on the <a href="../quote">quote</a> form for a private sample layout.</p>
    <h2>Related sizes</h2>
    <ul>{''.join(related)}</ul>
    <p><a href="./">All room layout lookups</a></p>
    {sources_html(["nkba", "ada", "living_spaces"])}
  </div>
</section>
"""
    return slug, title, page_shell(slug, title, headline, desc, body, faqs)


def bedroom_page(w: int, d: int) -> tuple[str, str, str]:
    slug = f"bedroom-furniture-layout-{w}x{d}"
    title = f"Bedroom furniture layout {w}x{d}"
    headline = f"Bedroom furniture layout {w}×{d}"
    desc = (
        f"Bedroom furniture layout for a {w}×{d} ft room: IKEA US mattress footprints, leftover side and foot clearances, walkway references, and a plan diagram."
    )
    Wi, Di = ft_in(w), ft_in(d)
    # Which mattresses fit with at least some leftover on both axes (pure geometry vs IKEA sizes)
    fits = []
    for key, (mw, md, label) in MATTRESS.items():
        # either orientation
        ok = (mw <= Wi and md <= Di) or (md <= Wi and mw <= Di)
        if ok:
            # leftover if oriented with width along room width
            if mw <= Wi and md <= Di:
                side = (Wi - mw) // 2
                foot = Di - md
            else:
                side = (Wi - md) // 2
                foot = Di - mw
            fits.append((key, label, mw, md, side, foot))
    # Prefer queen for diagram if it fits, else largest that fits
    prefer = "queen" if any(f[0] == "queen" for f in fits) else (fits[-1][0] if fits else "twin")
    fit_rows = "".join(
        f'<tr><td>{label}</td><td class="num">{mw}×{md} in</td><td class="num">~{side} in each side*</td><td class="num">~{foot} in at foot*</td></tr>'
        for _, label, mw, md, side, foot in fits
    )
    faqs = [
        (
            f"What mattress sizes fit a {w}×{d} bedroom?",
            "Use the IKEA US published mattress sizes on this page. A size fits only if both dimensions fit the room in at least one orientation. Leftover side and foot figures are arithmetic after placing that footprint.",
        ),
        (
            "What walkway number should I keep in a bedroom?",
            f"NKBA Guideline 7 recommends walkways of at least {WALKWAY_NKBA_IN} inches. The ADA accessible-route continuous clear width is also {WALKWAY_ADA_IN} inches where that standard applies. Bedroom side-of-bed gaps beyond the mattress footprint are not a separate NKBA table on this page.",
        ),
        (
            "Is this a Viewing Ready quote?",
            "No. This is a consumer layout lookup. Tampa Bay owners furnishing for 30-plus-day stays can still request a private pack quote with photos and dimensions.",
        ),
    ]
    related = []
    for ww, dd in [(10, 10), (10, 12), (11, 12), (12, 12), (12, 14), (13, 16)]:
        if (ww, dd) != (w, d):
            related.append(
                f'<li><a href="bedroom-furniture-layout-{ww}x{dd}">Bedroom furniture layout {ww}×{dd}</a></li>'
            )
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="kicker">Room layout lookup</p>
    <h1>{headline}</h1>
    <p class="lede">Mattress footprints for a {w}&nbsp;×&nbsp;{d}&nbsp;ft bedroom, using IKEA US published sizes, plus walkway references from NKBA and the ADA Access Board guide.</p>
    <p class="meta-line caption">Updated {TODAY} · General layout reference, not a survey of your room · <a href="../editorial/">Editorial policy</a></p>
  </div>
</section>
<div class="wrap photo-wrap">
  <figure class="photo">
    <img src="../img/photos/bedroom-main.webp" srcset="../img/photos/bedroom-main-480w.webp 480w, ../img/photos/bedroom-main-800w.webp 800w, ../img/photos/bedroom-main.webp 1152w" sizes="(max-width: 700px) 100vw, 50vw" width="1152" height="864" alt="Furnished bedroom with bed, nightstands and dresser" loading="lazy" decoding="async">
    <figcaption class="source-line"><a href="/image-policy/">Source</a></figcaption>
  </figure>
</div>
<section class="section">
  <div class="wrap measure">
    <p class="answer-first"><strong>In short:</strong> The room is {Wi}&nbsp;×&nbsp;{Di}&nbsp;in. Place an IKEA US mattress size that fits, then read the leftover side and foot gaps. Keep a {WALKWAY_NKBA_IN}&nbsp;in path where people walk to the door or wardrobe.</p>
    <h2>Mattress footprint lookup</h2>
    <div class="table-wrap"><table>
      <caption>IKEA US mattress sizes that fit {w}×{d} geometrically, with leftover floor after centering on the width</caption>
      <thead><tr><th>Size</th><th>Mattress</th><th>Approx. each side*</th><th>Approx. at foot*</th></tr></thead>
      <tbody>{fit_rows if fit_rows else '<tr><td colspan="4">No listed IKEA US mattress footprint fits this room without overhang.</td></tr>'}</tbody>
    </table></div>
    <p class="note">*Leftover inches are room size minus mattress size (arithmetic). They are not a cited “minimum bedside clearance” standard. Frames, headboards and nightstands add depth beyond the mattress list.</p>
    <h2>Walkway references</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Gap</th><th>Figure</th><th>Source</th></tr></thead>
      <tbody>
        <tr><td>Walkway</td><td class="num">{WALKWAY_NKBA_IN} in minimum</td><td><a href="#src-nkba">NKBA Guideline 7</a></td></tr>
        <tr><td>Accessible-route continuous clear width</td><td class="num">{WALKWAY_ADA_IN} in minimum</td><td><a href="#src-ada">ADA Access Board §403.5</a></td></tr>
      </tbody>
    </table></div>
    {bedroom_svg(w, d, slug, prefer)}
    <h2>Layout questions this size answers</h2>
    <ul>
      <li>Which IKEA US mattress footprints fit without overhang?</li>
      <li>After the mattress, how many inches remain toward the walls?</li>
      <li>Can a {WALKWAY_NKBA_IN}&nbsp;in path still reach the door once nightstands and a dresser are in?</li>
    </ul>
    <h2>If you need a Tampa pack quote</h2>
    <p>Viewing Ready specifies bedroom packs for Tampa Bay rentals of 30 days or more inside about 25 miles of IKEA Tampa. Use this page to check sizes before you enquire, then send photos and dimensions on the <a href="../quote">quote</a> form.</p>
    <h2>Related sizes</h2>
    <ul>{''.join(related)}</ul>
    <p><a href="./">All room layout lookups</a></p>
    {sources_html(["ikea_mattress", "nkba", "ada"])}
  </div>
</section>
"""
    return slug, title, page_shell(slug, title, headline, desc, body, faqs)


def dining_page(w: int, d: int) -> tuple[str, str, str]:
    slug = f"dining-room-layout-{w}x{d}"
    title = f"Dining room layout {w}x{d}"
    headline = f"Dining room layout {w}×{d}"
    desc = (
        f"Dining room layout for a {w}×{d} ft room: NKBA seating clearances (32 / 36 / 44 in), walkway figures, and a plan diagram."
    )
    Wi, Di = ft_in(w), ft_in(d)
    # Max table footprint if 32" clearance all around (no traffic)
    max_table_w = Wi - 2 * DINING_NO_TRAFFIC_IN
    max_table_d = Di - 2 * DINING_NO_TRAFFIC_IN
    max_table_w_walk = Wi - 2 * DINING_WALK_PAST_IN
    max_table_d_walk = Di - 2 * DINING_WALK_PAST_IN
    faqs = [
        (
            f"How much space behind dining chairs in a {w}×{d} room?",
            f"NKBA Guideline 8: {DINING_NO_TRAFFIC_IN} inches from table edge to obstruction when no traffic passes behind; {DINING_EDGE_PAST_IN} inches to edge past; {DINING_WALK_PAST_IN} inches to walk past.",
        ),
        (
            "What size table can fit with those clearances?",
            f"With a {DINING_NO_TRAFFIC_IN}-inch band on every side, the table footprint must stay within about {max(max_table_w, 0)}×{max(max_table_d, 0)} inches in this room. With a {DINING_WALK_PAST_IN}-inch walk-past band, the footprint shrinks to about {max(max_table_w_walk, 0)}×{max(max_table_d_walk, 0)} inches. Confirm the real table on its retailer sheet.",
        ),
        (
            "Is this a Viewing Ready quote?",
            "No. This is a consumer layout lookup. Tampa Bay owners can still request a private furniture-pack quote with photos and dimensions.",
        ),
    ]
    related = []
    for ww, dd in [(10, 10), (10, 12), (12, 12), (12, 14), (14, 16)]:
        if (ww, dd) != (w, d):
            related.append(f'<li><a href="dining-room-layout-{ww}x{dd}">Dining room layout {ww}×{dd}</a></li>')
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="kicker">Room layout lookup</p>
    <h1>{headline}</h1>
    <p class="lede">NKBA seating clearances applied to a {w}&nbsp;×&nbsp;{d}&nbsp;ft dining room, with the maximum table footprint those clearances leave.</p>
    <p class="meta-line caption">Updated {TODAY} · General layout reference, not a survey of your room · <a href="../editorial/">Editorial policy</a></p>
  </div>
</section>
<div class="wrap photo-wrap">
  <figure class="photo">
    <img src="../img/photos/dining.webp" srcset="../img/photos/dining-480w.webp 480w, ../img/photos/dining-800w.webp 800w, ../img/photos/dining.webp 1152w" sizes="(max-width: 700px) 100vw, 50vw" width="1152" height="864" alt="Furnished dining area with table and chairs" loading="lazy" decoding="async">
    <figcaption class="source-line"><a href="/image-policy/">Source</a></figcaption>
  </figure>
</div>
<section class="section">
  <div class="wrap measure">
    <p class="answer-first"><strong>In short:</strong> From the table edge, keep {DINING_NO_TRAFFIC_IN}&nbsp;in with no traffic behind seats, {DINING_EDGE_PAST_IN}&nbsp;in to edge past, or {DINING_WALK_PAST_IN}&nbsp;in to walk past (NKBA Guideline 8). The room is {Wi}&nbsp;×&nbsp;{Di}&nbsp;in.</p>
    <h2>Clearance lookup</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Situation</th><th>Clearance from table/counter edge</th><th>Source</th></tr></thead>
      <tbody>
        <tr><td>No traffic behind seated diner</td><td class="num">{DINING_NO_TRAFFIC_IN} in (813 mm)</td><td><a href="#src-nkba">NKBA Guideline 8</a></td></tr>
        <tr><td>Traffic edges past behind diner</td><td class="num">At least {DINING_EDGE_PAST_IN} in (914 mm)</td><td><a href="#src-nkba">NKBA Guideline 8a</a></td></tr>
        <tr><td>Traffic walks past behind diner</td><td class="num">At least {DINING_WALK_PAST_IN} in (1118 mm)</td><td><a href="#src-nkba">NKBA Guideline 8b</a></td></tr>
        <tr><td>General walkway</td><td class="num">{WALKWAY_NKBA_IN} in minimum</td><td><a href="#src-nkba">NKBA Guideline 7</a></td></tr>
      </tbody>
    </table></div>
    <h2>Maximum table footprint in {w}×{d}</h2>
    <p>Subtract the chosen clearance from both sides of each room dimension:</p>
    <ul>
      <li>With {DINING_NO_TRAFFIC_IN}&nbsp;in all around: about <strong>{max(max_table_w, 0)}&nbsp;×&nbsp;{max(max_table_d, 0)}&nbsp;in</strong> left for the table footprint.</li>
      <li>With {DINING_WALK_PAST_IN}&nbsp;in all around: about <strong>{max(max_table_w_walk, 0)}&nbsp;×&nbsp;{max(max_table_d_walk, 0)}&nbsp;in</strong> left.</li>
    </ul>
    <p>Negative or near-zero results mean this room cannot hold that clearance band on every side; use a smaller table, fewer chairs, or accept a no-traffic layout on the tight walls only.</p>
    {dining_svg(w, d, slug)}
    <h2>If you need a Tampa pack quote</h2>
    <p>Viewing Ready includes dining pieces in Tampa Bay furniture packs for 30-plus-day stays inside about 25 miles of IKEA Tampa. Send photos and dimensions on the <a href="../quote">quote</a> form when you want a private sample layout.</p>
    <h2>Related sizes</h2>
    <ul>{''.join(related)}</ul>
    <p><a href="./">All room layout lookups</a></p>
    {sources_html(["nkba", "ada"])}
  </div>
</section>
"""
    return slug, title, page_shell(slug, title, headline, desc, body, faqs)


def index_page(entries: list[tuple[str, str, str]]) -> str:
    """entries: (slug, title, group)"""
    groups = {"Living rooms": [], "Bedrooms": [], "Dining rooms": []}
    for slug, title, group in entries:
        groups[group].append(f'<li><a href="{slug}">{title}</a></li>')
    blocks = []
    for g, items in groups.items():
        blocks.append(f"<h2>{g}</h2><ul class=\"layout-index\">{''.join(items)}</ul>")
    desc = "Room layout lookups by type and size: living rooms, bedrooms and dining rooms with sourced clearances and plan diagrams."
    head = HEADER.format(
        slug="",
        title="Room layout lookups",
        headline="Room layout lookups",
        desc=desc,
        today=TODAY,
        faq_json=faq_ld(
            [
                (
                    "What are these pages?",
                    "One structured lookup page per room type and size, with clearance figures from named sources and a schematic plan diagram.",
                ),
                (
                    "Do you invent clearance numbers?",
                    "No. Walkway and dining figures come from NKBA and the ADA Access Board guide. Sofa-to-table spacing comes from Living Spaces’ published arrangement guide. Mattress sizes come from IKEA US.",
                ),
            ]
        ),
    ).replace("/layouts/", "/layouts/").replace(
        'href="https://viewingready.com/layouts/"',
        'href="https://viewingready.com/layouts/"',
    )
    # Fix canonical for index
    head = head.replace(
        'href="https://viewingready.com/layouts/"',
        'href="https://viewingready.com/layouts/"',
        1,
    )
    head = head.replace(
        '<link rel="canonical" href="https://viewingready.com/layouts/">',
        '<link rel="canonical" href="https://viewingready.com/layouts/">',
    )
    # The HEADER uses slug in canonical as /layouts/{slug} — for index use empty which becomes trailing path; fix:
    head = head.replace(
        "https://viewingready.com/layouts/",
        "https://viewingready.com/layouts/",
    )
    # Explicit fix for empty slug producing /layouts/
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="kicker">Consumer layout lookups</p>
    <h1>Room layout lookups by size</h1>
    <p class="lede">Narrow pages for common room sizes. Each one lists sourced clearances, shows what fits, and includes a plan diagram. Viewing Ready’s Tampa Bay furniture packs stay available for 30-plus-day rentals.</p>
    <p class="meta-line caption">Updated {TODAY} · <a href="../editorial/">Editorial policy</a></p>
  </div>
</section>
<section class="section">
  <div class="wrap measure">
    <p>Pick the room that matches your tape measure. Figures are from NKBA, the U.S. Access Board ADA guide, Living Spaces’ arrangement guide, and IKEA US mattress sizes. We do not invent clearances.</p>
    {''.join(blocks)}
    <h2>Still furnishing a Tampa rental?</h2>
    <p>These lookups are for anyone planning a room. If you own or manage a Tampa Bay rental for stays of 30 days or more inside about 25 miles of IKEA Tampa, use the <a href="../packages/">packages</a> pages and the <a href="../quote">quote</a> form when you want a private sample layout.</p>
    {sources_html(["nkba", "ada", "living_spaces", "ikea_mattress"])}
  </div>
</section>
"""
    # Rebuild header properly for index
    head = HEADER.format(
        slug="",  # will produce .../layouts/ which is wrong for file layouts/index.html canonical
        title="Room layout lookups",
        headline="Room layout lookups",
        desc=desc,
        today=TODAY,
        faq_json=faq_ld(
            [
                (
                    "What are these pages?",
                    "One structured lookup page per room type and size, with clearance figures from named sources and a schematic plan diagram.",
                ),
                (
                    "Do you invent clearance numbers?",
                    "No. Walkway and dining figures come from NKBA and the ADA Access Board guide. Sofa-to-table spacing comes from Living Spaces’ published arrangement guide. Mattress sizes come from IKEA US.",
                ),
            ]
        ),
    )
    head = head.replace(
        '<link rel="canonical" href="https://viewingready.com/layouts/">',
        '<link rel="canonical" href="https://viewingready.com/layouts/">',
    )
    # HEADER with slug="" gives canonical .../layouts/  - good actually: "https://viewingready.com/layouts/" + "" = "https://viewingready.com/layouts/"
    # Wait: f".../layouts/{slug}" with slug="" => ".../layouts/" ✓
    # But og:url and others similarly OK.
    # Breadcrumb item 3 with empty slug points to /layouts/ which duplicates item 2 - fix breadcrumb for index by simpler head.
    head = head.replace(
        ',{"@type":"ListItem","position":3,"name":"Room layout lookups","item":"https://viewingready.com/layouts/"}',
        "",
    )
    head = head.replace('aria-current="page">Layouts</a>', 'aria-current="page">Layouts</a>')
    return head + body + FOOTER


def main():
    OUT.mkdir(exist_ok=True)
    pages = []
    entries = []

    for w, d in [(10, 12), (12, 14), (12, 16), (14, 16), (15, 18)]:
        slug, title, html = living_page(w, d)
        (OUT / f"{slug}.html").write_text(html, encoding="utf-8")
        pages.append(slug)
        entries.append((slug, title, "Living rooms"))

    for w, d in [(10, 10), (10, 12), (11, 12), (12, 12), (12, 14), (13, 16)]:
        slug, title, html = bedroom_page(w, d)
        (OUT / f"{slug}.html").write_text(html, encoding="utf-8")
        pages.append(slug)
        entries.append((slug, title, "Bedrooms"))

    for w, d in [(10, 10), (10, 12), (12, 12), (12, 14), (14, 16)]:
        slug, title, html = dining_page(w, d)
        (OUT / f"{slug}.html").write_text(html, encoding="utf-8")
        pages.append(slug)
        entries.append((slug, title, "Dining rooms"))

    (OUT / "index.html").write_text(index_page(entries), encoding="utf-8")
    print(f"Wrote {len(pages)} layout pages + index")
    for s in pages:
        print(s)


if __name__ == "__main__":
    main()
