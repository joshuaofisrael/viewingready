"""Shared HTML helpers for Viewing Ready static pages."""

from __future__ import annotations

import html
import json
from typing import Any

SITE = "https://viewingready.com"
SITE_NAME = "Viewing Ready"
TAGLINE = "When and where to see peak color"
GA_NOTE = "Analytics load only after consent"


def esc(s: Any) -> str:
    return html.escape("" if s is None else str(s), quote=True)


def abs_url(path: str) -> str:
    if path.startswith("http"):
        return path
    if not path.startswith("/"):
        path = "/" + path
    return SITE + path


def json_ld(data: dict | list) -> str:
    return (
        '<script type="application/ld+json">'
        + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        + "</script>"
    )


def breadcrumbs(items: list[tuple[str, str]]) -> tuple[str, str]:
    """items: list of (name, path). Returns (nav_html, json_ld_script)."""
    lis = []
    ld_items = []
    for i, (name, path) in enumerate(items, start=1):
        url = abs_url(path)
        if i == len(items):
            lis.append(f"<li><span aria-current=\"page\">{esc(name)}</span></li>")
        else:
            lis.append(f"<li><a href=\"{esc(path)}\">{esc(name)}</a></li>")
        ld_items.append(
            {
                "@type": "ListItem",
                "position": i,
                "name": name,
                "item": url,
            }
        )
    nav = (
        '<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>'
        + "".join(lis)
        + "</ol></nav>"
    )
    ld = json_ld(
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": ld_items,
        }
    )
    return nav, ld


def head(
    *,
    title: str,
    description: str,
    path: str,
    depth: int = 0,
    og_type: str = "website",
    extra_head: str = "",
    jsonld: list[dict] | None = None,
) -> str:
    prefix = "../" * depth
    canon = abs_url(path)
    full_title = title if title.endswith(SITE_NAME) else f"{title} | {SITE_NAME}"
    blocks = [
        "<!DOCTYPE html>",
        '<html lang="en-US">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta name="robots" content="index, follow">',
        f'<meta name="description" content="{esc(description)}">',
        f'<link rel="canonical" href="{esc(canon)}">',
        f'<meta property="og:type" content="{esc(og_type)}">',
        f'<meta property="og:site_name" content="{esc(SITE_NAME)}">',
        '<meta property="og:locale" content="en_US">',
        f'<meta property="og:title" content="{esc(full_title)}">',
        f'<meta property="og:description" content="{esc(description)}">',
        f'<meta property="og:url" content="{esc(canon)}">',
        f'<meta property="og:image" content="{esc(abs_url("/media/svg/og-social.svg"))}">',
        f'<meta property="og:image:alt" content="{esc(SITE_NAME + ": " + TAGLINE)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc(full_title)}">',
        f'<meta name="twitter:description" content="{esc(description)}">',
        f'<meta property="twitter:image" content="{esc(abs_url("/media/svg/og-social.svg"))}">',
        f"<title>{esc(full_title)}</title>",
        f'<link rel="stylesheet" href="{prefix}css/site.css">',
    ]
    org = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": f"{SITE}/#organization",
        "name": SITE_NAME,
        "url": SITE + "/",
        "description": "Evergreen US guide to typical fall foliage and wildflower bloom viewing windows.",
        "email": "joshofisrael@yahoo.com",
    }
    website = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{SITE}/#website",
        "name": SITE_NAME,
        "url": SITE + "/",
        "description": TAGLINE,
        "publisher": {"@id": f"{SITE}/#organization"},
        "inLanguage": "en-US",
    }
    blocks.append(json_ld(org))
    blocks.append(json_ld(website))
    for block in jsonld or []:
        blocks.append(json_ld(block))
    if extra_head:
        blocks.append(extra_head)
    blocks.append("</head>")
    return "\n".join(blocks)


def header(depth: int = 0, current: str = "") -> str:
    prefix = "../" * depth

    def link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if current == key else ""
        return f'<li><a href="{prefix}{href}"{cur}>{esc(label)}</a></li>'

    links = [
        link("", "Home", "home"),
        link("fall-foliage/", "Fall foliage", "foliage"),
        link("wildflowers/", "Wildflowers", "wildflowers"),
        link("tools/", "Tools", "tools"),
        link("explainers/", "Explainers", "explainers"),
        link("about", "About", "about"),
        link("contact/", "Contact", "contact"),
    ]
    return f"""
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap">
      <div class="header-inner">
        <a class="brand" href="{prefix}">
          <span class="brand-mark">Viewing Ready</span>
          <span class="brand-tag">{esc(TAGLINE)}</span>
        </a>
        <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
      </div>
      <nav class="site-nav" id="site-nav" aria-label="Primary">
        <ul>
          {''.join(links)}
        </ul>
      </nav>
    </div>
  </header>
  <main id="main">
"""


def footer(depth: int = 0) -> str:
    prefix = "../" * depth
    return f"""
  </main>
  <footer class="site-footer">
    <div class="wrap footer-grid">
      <div>
        <h2>Viewing Ready</h2>
        <p>{esc(TAGLINE)}. Typical seasonal windows for US fall color and wildflower blooms. Conditions vary year to year; check official park or state updates.</p>
      </div>
      <div>
        <h2>Explore</h2>
        <ul>
          <li><a href="{prefix}fall-foliage/">Fall foliage</a></li>
          <li><a href="{prefix}wildflowers/">Wildflowers</a></li>
          <li><a href="{prefix}tools/peak-color-estimator/">Peak color estimator</a></li>
          <li><a href="{prefix}tools/bloom-finder/">Bloom season finder</a></li>
          <li><a href="{prefix}explainers/">Explainers</a></li>
        </ul>
      </div>
      <div>
        <h2>Site</h2>
        <ul>
          <li><a href="{prefix}about">About</a></li>
          <li><a href="{prefix}faqs">FAQs</a></li>
          <li><a href="{prefix}contact/">Contact &amp; corrections</a></li>
          <li><a href="{prefix}image-policy/">Image policy</a></li>
          <li><a href="{prefix}legal/privacy">Privacy</a></li>
          <li><a href="{prefix}legal/terms">Terms</a></li>
          <li><a href="{prefix}legal/cookies">Cookies</a></li>
        </ul>
      </div>
    </div>
  </footer>
  <div id="consent-banner" class="consent-banner" role="dialog" aria-labelledby="consent-title" hidden>
    <div class="consent-inner">
      <div>
        <h2 id="consent-title" class="visually-hidden">Analytics consent</h2>
        <p>We use optional analytics (Google Analytics 4 and Cloudflare Web Analytics) only if you accept. Nothing loads until you choose. This is not a Google-certified consent platform. See <a href="{prefix}legal/cookies">cookies</a> and <a href="{prefix}legal/privacy">privacy</a>.</p>
      </div>
      <div class="consent-actions">
        <button type="button" class="btn" id="consent-accept">Accept</button>
        <button type="button" class="btn btn-ghost" id="consent-reject">Reject</button>
      </div>
    </div>
  </div>
  <script src="{prefix}js/site.js" defer></script>
</body>
</html>
"""


def page(
    *,
    title: str,
    description: str,
    path: str,
    depth: int,
    current: str,
    body: str,
    og_type: str = "website",
    jsonld: list[dict] | None = None,
    extra_head: str = "",
) -> str:
    return (
        head(
            title=title,
            description=description,
            path=path,
            depth=depth,
            og_type=og_type,
            extra_head=extra_head,
            jsonld=jsonld,
        )
        + header(depth=depth, current=current)
        + body
        + footer(depth=depth)
    )


TYPICAL_DISCLAIMER = (
    '<p class="note">Timing shown here is a <strong>typical</strong> range based on '
    "public seasonal patterns. Conditions vary year to year with weather and elevation; "
    "check official park or state updates before you travel.</p>"
)

SAFETY_BOILER = (
    "Use marked pull-offs rather than stopping in traffic lanes, stay on established trails, "
    "dress for quick weather changes at elevation, and never trespass on private land. "
    "Do not pick or trample wildflowers — collection is illegal in many parks."
)
