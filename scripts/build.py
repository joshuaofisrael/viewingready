#!/usr/bin/env python3
"""Generate the Viewing Ready static site into the repo root."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from data_hubs import (  # noqa: E402
    EXPLAINERS,
    FOLIAGE_REGIONS,
    FOLIAGE_SPECIES,
    MONTH_CALENDAR_FOLIAGE,
    MONTH_CALENDAR_WILDFLOWER,
)
from data_states_a import STATES_A  # noqa: E402
from data_states_b import STATES_B  # noqa: E402
from data_wildflowers import WILDFLOWER_EVENTS as _WF_EVENTS  # noqa: E402
from data_wildflowers import WILDFLOWER_SPECIES as _WF_SPECIES  # noqa: E402
from data_wildflowers import WILDFLOWER_STATES as _WF_STATES  # noqa: E402
from html_lib import (  # noqa: E402
    SAFETY_BOILER,
    SITE,
    TYPICAL_DISCLAIMER,
    abs_url,
    breadcrumbs,
    esc,
    page,
)

STATES = {**STATES_A, **STATES_B}
assert len(STATES) == 50, len(STATES)

# Workers may store these as lists or dicts — normalize to dicts keyed by code/slug.
if isinstance(_WF_STATES, dict):
    WILDFLOWER_STATES = _WF_STATES
else:
    WILDFLOWER_STATES = {row["code"]: row for row in _WF_STATES}
if isinstance(_WF_EVENTS, dict):
    WILDFLOWER_EVENTS = _WF_EVENTS
else:
    WILDFLOWER_EVENTS = {row["slug"]: row for row in _WF_EVENTS}
if isinstance(_WF_SPECIES, dict):
    WILDFLOWER_SPECIES = _WF_SPECIES
else:
    WILDFLOWER_SPECIES = {row["slug"]: row for row in _WF_SPECIES}

MONTH_NAMES = [
    "",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]


def write(path: str, content: str) -> None:
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")
    print("wrote", path)


def sources_html(sources: list[dict]) -> str:
    lis = "".join(
        f'<li><a href="{esc(s["url"])}" rel="noopener noreferrer">{esc(s["name"])}</a></li>'
        for s in sources
    )
    return f'<div class="sources"><h2>Sources</h2><p>Facts restated in our own words; follow links for agency detail.</p><ul>{lis}</ul></div>'


def state_links(codes: list[str], prefix: str) -> str:
    items = []
    for code in sorted(codes, key=lambda c: STATES[c]["name"]):
        st = STATES[code]
        items.append(
            f'<li><a class="tile" href="{prefix}{esc(st["slug"])}"><strong>{esc(st["name"])}</strong><span>Typical peak windows &amp; drives</span></a></li>'
        )
    return '<ul class="grid-states">' + "".join(items) + "</ul>"


def build_home() -> None:
    month_tiles = []
    for m in range(1, 13):
        info = MONTH_CALENDAR_FOLIAGE[m]
        month_tiles.append(
            f'<li class="tile"><strong>{MONTH_NAMES[m]}</strong><span>{esc(info["summary"])}</span></li>'
        )
    region_tiles = []
    for slug, reg in FOLIAGE_REGIONS.items():
        region_tiles.append(
            f'<li><a class="tile" href="fall-foliage/regions/{esc(slug)}"><strong>{esc(reg["title"])}</strong><span>{esc(reg["peak_overview"])}</span></a></li>'
        )
    body = f"""
    <section class="hero">
      <div class="hero-visual" aria-hidden="true">
        <img src="media/svg/hero-foliage.svg" alt="" width="1600" height="900">
      </div>
      <div class="wrap hero-copy">
        <p class="brand-mark motion-fade" style="font-size:clamp(2.8rem,8vw,5rem);margin:0">Viewing Ready</p>
        <h1 class="visually-hidden">Viewing Ready</h1>
        <p class="lede motion-fade motion-delay">When and where to see peak color — typical US fall foliage and wildflower bloom windows, state by state.</p>
        <div class="btn-row motion-fade motion-delay-2">
          <a class="btn" href="fall-foliage/">Explore fall foliage</a>
          <a class="btn btn-ghost" href="wildflowers/">Wildflower seasons</a>
          <a class="btn btn-ghost" href="tools/peak-color-estimator/">Peak color estimator</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="wrap">
        <h2>Typically peaking by month</h2>
        <p class="section-lede">A quick scan of what usually colors up when. These are typical patterns, not forecasts.</p>
        {TYPICAL_DISCLAIMER}
        <ul class="month-grid">{''.join(month_tiles)}</ul>
        <p style="margin-top:1rem"><a href="fall-foliage/calendar/">Full foliage calendar</a> · <a href="wildflowers/calendar/">Wildflower calendar</a></p>
      </div>
    </section>
    <section class="section">
      <div class="wrap">
        <h2>Browse by region</h2>
        <p class="section-lede">Jump into a regional hub, then drill into state pages with parks, byways, and elevation notes.</p>
        <ul class="grid-links">{''.join(region_tiles)}</ul>
        <p style="margin-top:1rem"><a href="fall-foliage/states/">All 50 state foliage guides</a></p>
      </div>
    </section>
    <section class="section">
      <div class="wrap two-col">
        <div class="prose">
          <h2>Wildflowers worth planning for</h2>
          <p>From Texas bluebonnets to Rainier meadows and California spring pulses — start with marquee events or browse states with meaningful bloom seasons.</p>
          <p><a class="btn" href="wildflowers/">Wildflower guides</a></p>
        </div>
        <div class="prose">
          <h2>Plan with transparent tools</h2>
          <p>Client-side estimators only — no scraped live reports. Outputs are rough typical estimates.</p>
          <p><a href="tools/peak-color-estimator/">Peak color estimator</a><br><a href="tools/bloom-finder/">Bloom season finder</a></p>
        </div>
      </div>
    </section>
    """
    write(
        "index.html",
        page(
            title="When and where to see peak color",
            description="Viewing Ready is an evergreen US guide to typical fall foliage and wildflower bloom windows — by state, region, and month.",
            path="/",
            depth=0,
            current="home",
            body=body,
            jsonld=[
                {
                    "@context": "https://schema.org",
                    "@type": "WebPage",
                    "name": "Viewing Ready",
                    "url": SITE + "/",
                    "description": "When and where to see peak color",
                }
            ],
        ),
    )


def build_state_page(st: dict) -> None:
    bc_nav, bc_ld = breadcrumbs(
        [
            ("Home", "/"),
            ("Fall foliage", "/fall-foliage/"),
            (st["name"], f"/fall-foliage/states/{st['slug']}"),
        ]
    )
    windows = "".join(
        f"<li><strong>{esc(w['region_label'])}</strong> ({esc(w['elev_note'])}): typically {esc(w['typical_start'])} – {esc(w['typical_end'])}</li>"
        for w in st["peak_windows"]
    )
    parks = "".join(
        f"<li><strong>{esc(p['name'])}</strong> — {esc(p['why_go'])}</li>" for p in st["parks"]
    )
    drives = "".join(
        f"<li><strong>{esc(d['name'])}</strong> — {esc(d['note'])}</li>" for d in st["drives"]
    )
    species = ", ".join(esc(s) for s in st["species"])
    tips = "".join(f"<li>{esc(t)}</li>" for t in st["tips"])
    safety = "".join(f"<li>{esc(t)}</li>" for t in st["safety"])
    region = FOLIAGE_REGIONS.get(st["region"])
    region_link = (
        f'<p>Region hub: <a href="../regions/{esc(st["region"])}">{esc(region["title"])}</a></p>'
        if region
        else ""
    )
    wf = WILDFLOWER_STATES.get(st["code"])
    wf_link = (
        (
            '<p>Also see: <a href="../../wildflowers/states/'
            + esc(wf["slug"])
            + '">'
            + esc(st["name"])
            + " wildflowers</a></p>"
        )
        if wf
        else ""
    )
    body = f"""
    <section class="page-hero"><div class="wrap">{bc_nav}
      <h1>{esc(st["name"])} fall foliage</h1>
      <p class="lede">{esc(st["prose"]["intro"])}</p>
      {TYPICAL_DISCLAIMER}
    </div></section>
    <section class="section"><div class="wrap two-col">
      <div class="prose">
        <h2>Typical peak windows by area</h2>
        <p>{esc(st["prose"]["regions_detail"])}</p>
        <ul>{windows}</ul>
        <h2>Scenic drives and parks</h2>
        <p>{esc(st["prose"]["drives_detail"])}</p>
        <h3>Parks and public lands</h3>
        <ul>{parks}</ul>
        <h3>Drives and byways</h3>
        <ul>{drives}</ul>
        <h2>Tips for a good day out</h2>
        <p>{esc(st["prose"]["tips_detail"])}</p>
        <ul>{tips}</ul>
        <h2>Safety notes</h2>
        <ul>{safety}</ul>
        <p>{esc(SAFETY_BOILER)}</p>
        <p>Common color trees include {species}. See also our <a href="../species/">species color guides</a>.</p>
        {region_link}{wf_link}
        {sources_html(st["sources"])}
      </div>
      <aside class="side-panel">
        <h2>Quick facts</h2>
        <ul>
          <li>Approx. center latitude: {st["lat_center"]}°N</li>
          <li>Viewing elevations (typical): {st["elev_range_ft"][0]:,}–{st["elev_range_ft"][1]:,} ft</li>
          <li><a href="../../tools/peak-color-estimator/?state={esc(st["code"])}">Estimate a window</a></li>
        </ul>
        <figure class="illustrate">
          <img src="../../media/svg/leaf-motif.svg" width="120" height="140" alt="Decorative maple leaf illustration">
          <figcaption>Original SVG illustration · Viewing Ready</figcaption>
        </figure>
      </aside>
    </div></section>
    """
    write(
        f"fall-foliage/states/{st['slug']}.html",
        page(
            title=f"{st['name']} fall foliage guide",
            description=f"Typical {st['name']} fall foliage peak windows by region and elevation, with scenic drives, parks, and safety tips.",
            path=f"/fall-foliage/states/{st['slug']}",
            depth=2,
            current="foliage",
            body=body,
            og_type="article",
            jsonld=[
                {
                    "@context": "https://schema.org",
                    "@type": "Article",
                    "headline": f"{st['name']} fall foliage guide",
                    "about": {"@type": "Place", "name": st["name"]},
                    "author": {"@type": "Organization", "name": "Viewing Ready"},
                    "url": abs_url(f"/fall-foliage/states/{st['slug']}"),
                },
                json.loads(bc_ld.split(">", 1)[1].rsplit("<", 1)[0])
                if False
                else {
                    "@context": "https://schema.org",
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                        {
                            "@type": "ListItem",
                            "position": 2,
                            "name": "Fall foliage",
                            "item": SITE + "/fall-foliage/",
                        },
                        {
                            "@type": "ListItem",
                            "position": 3,
                            "name": st["name"],
                            "item": abs_url(f"/fall-foliage/states/{st['slug']}"),
                        },
                    ],
                },
            ],
            extra_head=bc_ld,
        ),
    )


def build_foliage_hubs() -> None:
    bc_nav, bc_ld = breadcrumbs([("Home", "/"), ("Fall foliage", "/fall-foliage/")])
    body = f"""
    <section class="page-hero"><div class="wrap">{bc_nav}
      <h1>Fall foliage guides</h1>
      <p class="lede">Typical peak windows across all 50 states, regional hubs, a month-by-month calendar, and tree species color notes.</p>
      {TYPICAL_DISCLAIMER}
    </div></section>
    <section class="section"><div class="wrap">
      <h2>Regions</h2>
      <ul class="grid-links">
        {''.join(f'<li><a class="tile" href="regions/{esc(s)}"><strong>{esc(r["title"])}</strong><span>{esc(r["peak_overview"])}</span></a></li>' for s,r in FOLIAGE_REGIONS.items())}
      </ul>
      <h2 style="margin-top:2rem">Tools &amp; calendars</h2>
      <ul class="grid-links">
        <li><a class="tile" href="calendar/"><strong>Month-by-month calendar</strong><span>What typically peaks when</span></a></li>
        <li><a class="tile" href="species/"><strong>Tree species color guides</strong><span>Maple, aspen, oak, and more</span></a></li>
        <li><a class="tile" href="states/"><strong>All 50 states</strong><span>Parks, byways, elevations</span></a></li>
        <li><a class="tile" href="../tools/peak-color-estimator/"><strong>Peak color estimator</strong><span>Heuristic by state, elevation, latitude</span></a></li>
      </ul>
    </div></section>
    """
    write(
        "fall-foliage/index.html",
        page(
            title="Fall foliage guides",
            description="US fall foliage guides: 50 states, regional hubs, calendars, and species color notes with typical peak windows.",
            path="/fall-foliage/",
            depth=1,
            current="foliage",
            body=body,
            extra_head=bc_ld,
        ),
    )

    # states index
    bc2, ld2 = breadcrumbs(
        [("Home", "/"), ("Fall foliage", "/fall-foliage/"), ("States", "/fall-foliage/states/")]
    )
    body = f"""
    <section class="page-hero"><div class="wrap">{bc2}
      <h1>Fall foliage by state</h1>
      <p class="lede">Every state with typical peak windows, scenic drives, and public-land anchors.</p>
    </div></section>
    <section class="section"><div class="wrap">{state_links(list(STATES.keys()), "")}</div></section>
    """
    write(
        "fall-foliage/states/index.html",
        page(
            title="Fall foliage by state",
            description="Browse fall foliage guides for all 50 US states.",
            path="/fall-foliage/states/",
            depth=2,
            current="foliage",
            body=body,
            extra_head=ld2,
        ),
    )

    # calendar
    bc3, ld3 = breadcrumbs(
        [
            ("Home", "/"),
            ("Fall foliage", "/fall-foliage/"),
            ("Calendar", "/fall-foliage/calendar/"),
        ]
    )
    tiles = "".join(
        f'<li class="tile"><strong>{MONTH_NAMES[m]}</strong><span>{esc(MONTH_CALENDAR_FOLIAGE[m]["summary"])} {esc(MONTH_CALENDAR_FOLIAGE[m]["hints"])}</span></li>'
        for m in range(1, 13)
    )
    body = f"""
    <section class="page-hero"><div class="wrap">{bc3}
      <h1>Fall foliage month-by-month</h1>
      <p class="lede">A typical national rhythm — refine with state and region pages.</p>
      {TYPICAL_DISCLAIMER}
    </div></section>
    <section class="section"><div class="wrap"><ul class="month-grid">{tiles}</ul></div></section>
    """
    write(
        "fall-foliage/calendar/index.html",
        page(
            title="Fall foliage calendar",
            description="Month-by-month typical US fall foliage peak calendar.",
            path="/fall-foliage/calendar/",
            depth=2,
            current="foliage",
            body=body,
            extra_head=ld3,
        ),
    )

    for slug, reg in FOLIAGE_REGIONS.items():
        bc, ld = breadcrumbs(
            [
                ("Home", "/"),
                ("Fall foliage", "/fall-foliage/"),
                (reg["title"], f"/fall-foliage/regions/{slug}"),
            ]
        )
        prose = "".join(f"<p>{esc(p)}</p>" for p in reg["prose"])
        drives = "".join(f"<li>{esc(d)}</li>" for d in reg["signature_drives"])
        body = f"""
        <section class="page-hero"><div class="wrap">{bc}
          <h1>{esc(reg["title"])}</h1>
          <p class="lede">{esc(reg["peak_overview"])}</p>
          {TYPICAL_DISCLAIMER}
        </div></section>
        <section class="section"><div class="wrap prose">
          {prose}
          <h2>Signature drives</h2><ul>{drives}</ul>
          <h2>States in this hub</h2>
        </div>
        <div class="wrap">{state_links(reg["states"], "../states/")}</div>
        <div class="wrap" style="margin-top:1.5rem">{sources_html(reg["sources"])}</div>
        </section>
        """
        write(
            f"fall-foliage/regions/{slug}.html",
            page(
                title=reg["title"],
                description=reg["peak_overview"],
                path=f"/fall-foliage/regions/{slug}",
                depth=2,
                current="foliage",
                body=body,
                og_type="article",
                extra_head=ld,
            ),
        )

    # species index + pages
    bc, ld = breadcrumbs(
        [("Home", "/"), ("Fall foliage", "/fall-foliage/"), ("Species", "/fall-foliage/species/")]
    )
    tiles = "".join(
        f'<li><a class="tile" href="{esc(s)}"><strong>{esc(sp["title"])}</strong><span>{esc(sp["colors"])}</span></a></li>'
        for s, sp in FOLIAGE_SPECIES.items()
    )
    write(
        "fall-foliage/species/index.html",
        page(
            title="Tree species color guides",
            description="Fall color notes for maple, aspen, oak, birch, and other common US foliage trees.",
            path="/fall-foliage/species/",
            depth=2,
            current="foliage",
            body=f'<section class="page-hero"><div class="wrap">{bc}<h1>Tree species color guides</h1><p class="lede">How common trees typically paint the season.</p></div></section><section class="section"><div class="wrap"><ul class="grid-links">{tiles}</ul></div></section>',
            extra_head=ld,
        ),
    )
    for slug, sp in FOLIAGE_SPECIES.items():
        bc, ld = breadcrumbs(
            [
                ("Home", "/"),
                ("Fall foliage", "/fall-foliage/"),
                ("Species", "/fall-foliage/species/"),
                (sp["title"], f"/fall-foliage/species/{slug}"),
            ]
        )
        prose = "".join(f"<p>{esc(p)}</p>" for p in sp["prose"])
        body = f"""
        <section class="page-hero"><div class="wrap">{bc}
          <h1>{esc(sp["title"])}</h1>
          <p class="lede">{esc(sp["colors"])}. {esc(sp["range_notes"])}</p>
        </div></section>
        <section class="section"><div class="wrap prose">
          {prose}
          <h2>Viewing tips</h2><p>{esc(sp["viewing_tips"])}</p>
          {TYPICAL_DISCLAIMER}
          {sources_html(sp["sources"])}
        </div></section>
        """
        write(
            f"fall-foliage/species/{slug}.html",
            page(
                title=f"{sp['title']} fall color",
                description=f"Fall color guide to {sp['title']}: typical colors, range notes, and viewing tips.",
                path=f"/fall-foliage/species/{slug}",
                depth=2,
                current="foliage",
                body=body,
                og_type="article",
                extra_head=ld,
            ),
        )


def build_wildflowers() -> None:
    bc, ld = breadcrumbs([("Home", "/"), ("Wildflowers", "/wildflowers/")])
    events = "".join(
        f'<li><a class="tile" href="events/{esc(e["slug"])}"><strong>{esc(e["title"])}</strong><span>{esc(e["typical_window"])}</span></a></li>'
        for e in WILDFLOWER_EVENTS.values()
    )
    states = "".join(
        f'<li><a class="tile" href="states/{esc(s["slug"])}"><strong>{esc(s["name"])}</strong><span>Typical months: {esc(", ".join(MONTH_NAMES[m] for m in s["typical_months"]))}</span></a></li>'
        for s in sorted(WILDFLOWER_STATES.values(), key=lambda x: x["name"])
    )
    species = "".join(
        f'<li><a class="tile" href="species/{esc(s["slug"])}"><strong>{esc(s["common_name"])}</strong><span>{esc(s["when"])}</span></a></li>'
        for s in WILDFLOWER_SPECIES.values()
    )
    body = f"""
    <section class="page-hero"><div class="wrap">{bc}
      <h1>Wildflower viewing guides</h1>
      <p class="lede">Meaningful seasons, marquee bloom events, and species ID notes — typical windows only.</p>
      {TYPICAL_DISCLAIMER}
      <figure class="illustrate" style="max-width:8rem">
        <img src="../media/svg/bloom-motif.svg" width="160" height="160" alt="Decorative wildflower illustration">
        <figcaption>Original SVG · Viewing Ready</figcaption>
      </figure>
    </div></section>
    <section class="section"><div class="wrap">
      <h2>Marquee events</h2>
      <ul class="grid-links">{events}</ul>
      <h2 style="margin-top:2rem">States with meaningful seasons</h2>
      <ul class="grid-links">{states}</ul>
      <h2 style="margin-top:2rem">Species ID guides</h2>
      <ul class="grid-links">{species}</ul>
      <p style="margin-top:1.5rem"><a href="calendar/">Wildflower month calendar</a> · <a href="../tools/bloom-finder/">Bloom season finder</a></p>
    </div></section>
    """
    write(
        "wildflowers/index.html",
        page(
            title="Wildflower viewing guides",
            description="US wildflower viewing guides: state seasons, marquee events, species ID, and a typical bloom calendar.",
            path="/wildflowers/",
            depth=1,
            current="wildflowers",
            body=body,
            extra_head=ld,
        ),
    )

    # calendar
    bc, ld = breadcrumbs(
        [
            ("Home", "/"),
            ("Wildflowers", "/wildflowers/"),
            ("Calendar", "/wildflowers/calendar/"),
        ]
    )
    tiles = "".join(
        f'<li class="tile"><strong>{MONTH_NAMES[m]}</strong><span>{esc(MONTH_CALENDAR_WILDFLOWER[m]["summary"])} {esc(MONTH_CALENDAR_WILDFLOWER[m]["hints"])}</span></li>'
        for m in range(1, 13)
    )
    write(
        "wildflowers/calendar/index.html",
        page(
            title="Wildflower bloom calendar",
            description="Month-by-month typical US wildflower bloom calendar.",
            path="/wildflowers/calendar/",
            depth=2,
            current="wildflowers",
            body=f'<section class="page-hero"><div class="wrap">{bc}<h1>Wildflower month-by-month</h1>{TYPICAL_DISCLAIMER}</div></section><section class="section"><div class="wrap"><ul class="month-grid">{tiles}</ul></div></section>',
            extra_head=ld,
        ),
    )

    for code, st in WILDFLOWER_STATES.items():
        bc, ld = breadcrumbs(
            [
                ("Home", "/"),
                ("Wildflowers", "/wildflowers/"),
                (st["name"], f"/wildflowers/states/{st['slug']}"),
            ]
        )
        highs = "".join(f"<li>{esc(h)}</li>" for h in st["highlights"])
        species = ", ".join(esc(s) for s in st["species"])
        months = ", ".join(MONTH_NAMES[m] for m in st["typical_months"])
        foliage = STATES.get(code)
        foliage_link = (
            (
                '<p>Fall color: <a href="../../fall-foliage/states/'
                + esc(foliage["slug"])
                + '">'
                + esc(st["name"])
                + " foliage guide</a></p>"
            )
            if foliage
            else ""
        )
        body = f"""
        <section class="page-hero"><div class="wrap">{bc}
          <h1>{esc(st["name"])} wildflowers</h1>
          <p class="lede">{esc(st["prose"]["intro"])}</p>
          {TYPICAL_DISCLAIMER}
        </div></section>
        <section class="section"><div class="wrap prose">
          <h2>Where and when</h2>
          <p>{esc(st["prose"]["where_when"])}</p>
          <p><strong>Typical months:</strong> {esc(months)}</p>
          <h3>Highlights</h3><ul>{highs}</ul>
          <h2>Species notes</h2>
          <p>{esc(st["prose"]["species_notes"])}</p>
          <p>Often seen: {species}.</p>
          <h2>Safety</h2>
          <p>{esc(st["safety"])}</p>
          <p>{esc(SAFETY_BOILER)}</p>
          {foliage_link}
          {sources_html(st["sources"])}
        </div></section>
        """
        write(
            f"wildflowers/states/{st['slug']}.html",
            page(
                title=f"{st['name']} wildflower season",
                description=f"Typical {st['name']} wildflower viewing windows, places, and safety notes.",
                path=f"/wildflowers/states/{st['slug']}",
                depth=2,
                current="wildflowers",
                body=body,
                og_type="article",
                extra_head=ld,
            ),
        )

    for slug, ev in WILDFLOWER_EVENTS.items():
        bc, ld = breadcrumbs(
            [
                ("Home", "/"),
                ("Wildflowers", "/wildflowers/"),
                (ev["title"], f"/wildflowers/events/{slug}"),
            ]
        )
        places = "".join(f"<li>{esc(p)}</li>" for p in ev["places"])
        body = f"""
        <section class="page-hero"><div class="wrap">{bc}
          <h1>{esc(ev["title"])}</h1>
          <p class="lede">{esc(ev["prose"]["intro"])}</p>
          {TYPICAL_DISCLAIMER}
        </div></section>
        <section class="section"><div class="wrap prose">
          <h2>Typical timing</h2><p>{esc(ev["prose"]["timing"])}</p>
          <p><strong>Typical window:</strong> {esc(ev["typical_window"])}</p>
          <h2>Places</h2><ul>{places}</ul>
          <h2>Visiting well</h2><p>{esc(ev["prose"]["visiting"])}</p>
          <p>{esc(ev["safety"])}</p>
          {sources_html(ev["sources"])}
        </div></section>
        """
        write(
            f"wildflowers/events/{slug}.html",
            page(
                title=ev["title"],
                description=f"{ev['title']}: typical viewing window, places, and responsible visiting tips.",
                path=f"/wildflowers/events/{slug}",
                depth=2,
                current="wildflowers",
                body=body,
                og_type="article",
                extra_head=ld,
            ),
        )

    for slug, sp in WILDFLOWER_SPECIES.items():
        bc, ld = breadcrumbs(
            [
                ("Home", "/"),
                ("Wildflowers", "/wildflowers/"),
                (sp["common_name"], f"/wildflowers/species/{slug}"),
            ]
        )
        tips = "".join(f"<li>{esc(t)}</li>" for t in sp["id_tips"])
        body = f"""
        <section class="page-hero"><div class="wrap">{bc}
          <h1>{esc(sp["common_name"])}</h1>
          <p class="lede">{esc(sp["scientific_hint"])}. {esc(sp["when"])}.</p>
        </div></section>
        <section class="section"><div class="wrap prose">
          <p>{esc(sp["prose"])}</p>
          <h2>Where</h2><p>{esc(sp["where"])}</p>
          <h2>ID tips</h2><ul>{tips}</ul>
          <h2>Caution</h2><p>{esc(sp["lookalikes_caution"])}</p>
          <p>No medical or edible plant claims. Do not pick or trample wildflowers.</p>
          {sources_html(sp["sources"])}
        </div></section>
        """
        write(
            f"wildflowers/species/{slug}.html",
            page(
                title=f"{sp['common_name']} ID guide",
                description=f"Viewing ID notes for {sp['common_name']} — where, when, and how to spot them. No foraging advice.",
                path=f"/wildflowers/species/{slug}",
                depth=2,
                current="wildflowers",
                body=body,
                og_type="article",
                extra_head=ld,
            ),
        )


def build_explainers() -> None:
    bc, ld = breadcrumbs([("Home", "/"), ("Explainers", "/explainers/")])
    tiles = "".join(
        f'<li><a class="tile" href="{esc(e["slug"])}"><strong>{esc(e["title"])}</strong><span>Evergreen background</span></a></li>'
        for e in EXPLAINERS.values()
    )
    write(
        "explainers/index.html",
        page(
            title="Explainers",
            description="Evergreen explainers: why leaves change, superbloom causes, weather and peak timing, photography tips.",
            path="/explainers/",
            depth=1,
            current="explainers",
            body=f'<section class="page-hero"><div class="wrap">{bc}<h1>Explainers</h1><p class="lede">Background that stays useful every season.</p></div></section><section class="section"><div class="wrap"><ul class="grid-links">{tiles}</ul></div></section>',
            extra_head=ld,
        ),
    )
    for slug, ex in EXPLAINERS.items():
        bc, ld = breadcrumbs(
            [("Home", "/"), ("Explainers", "/explainers/"), (ex["title"], f"/explainers/{slug}")]
        )
        sections = []
        for h2, paras in ex["sections"]:
            sections.append(f"<h2>{esc(h2)}</h2>" + "".join(f"<p>{esc(p)}</p>" for p in paras))
        body = f"""
        <section class="page-hero"><div class="wrap">{bc}<h1>{esc(ex["title"])}</h1></div></section>
        <section class="section"><div class="wrap prose">{''.join(sections)}{sources_html(ex["sources"])}</div></section>
        """
        write(
            f"explainers/{slug}.html",
            page(
                title=ex["title"],
                description=f"{ex['title']} — evergreen Viewing Ready explainer.",
                path=f"/explainers/{slug}",
                depth=1,
                current="explainers",
                body=body,
                og_type="article",
                extra_head=ld,
            ),
        )


def build_tools() -> None:
    options = []
    for code in sorted(STATES.keys(), key=lambda c: STATES[c]["name"]):
        st = STATES[code]
        options.append(
            f'<option value="{esc(code)}" data-lat="{st["lat_center"]}" data-base-start="{st["base_start_doy"]}" data-base-end="{st["base_end_doy"]}">{esc(st["name"])}</option>'
        )
    bloom_data = []
    for st in WILDFLOWER_STATES.values():
        bloom_data.append(
            {
                "state": st["code"],
                "months": st["typical_months"],
                "title": f"{st['name']} wildflower season",
                "url": f"/wildflowers/states/{st['slug']}",
                "blurb": f"Typical months include {', '.join(MONTH_NAMES[m] for m in st['typical_months'][:4])}.",
            }
        )
    for ev in WILDFLOWER_EVENTS.values():
        # map window months roughly from title knowledge via first state months if available
        months = []
        for code in ev["states"]:
            if code in WILDFLOWER_STATES:
                months = WILDFLOWER_STATES[code]["typical_months"]
                break
        if not months:
            months = [3, 4, 5, 6, 7]
        for code in ev["states"]:
            bloom_data.append(
                {
                    "state": code,
                    "months": months,
                    "title": ev["title"],
                    "url": f"/wildflowers/events/{ev['slug']}",
                    "blurb": ev["typical_window"],
                }
            )

    bc, ld = breadcrumbs([("Home", "/"), ("Tools", "/tools/")])
    write(
        "tools/index.html",
        page(
            title="Planning tools",
            description="Client-side peak color estimator and bloom season finder. Rough typical estimates, not forecasts.",
            path="/tools/",
            depth=1,
            current="tools",
            body=f"""
            <section class="page-hero"><div class="wrap">{bc}
              <h1>Planning tools</h1>
              <p class="lede">Transparent heuristics that run in your browser. No third-party data scraping.</p>
            </div></section>
            <section class="section"><div class="wrap"><ul class="grid-links">
              <li><a class="tile" href="peak-color-estimator/"><strong>Peak color estimator</strong><span>By state, elevation, latitude</span></a></li>
              <li><a class="tile" href="bloom-finder/"><strong>Bloom season finder</strong><span>By month and state</span></a></li>
            </ul></div></section>
            """,
            extra_head=ld,
        ),
    )

    bc, ld = breadcrumbs(
        [
            ("Home", "/"),
            ("Tools", "/tools/"),
            ("Peak color estimator", "/tools/peak-color-estimator/"),
        ]
    )
    write(
        "tools/peak-color-estimator/index.html",
        page(
            title="Peak color estimator",
            description="Rough typical fall foliage peak window estimator by state, elevation, and latitude. Not a forecast.",
            path="/tools/peak-color-estimator/",
            depth=2,
            current="tools",
            body=f"""
            <section class="page-hero"><div class="wrap">{bc}
              <h1>Peak color estimator</h1>
              <p class="lede">A transparent published heuristic — rough typical estimates, not live forecasts.</p>
              {TYPICAL_DISCLAIMER}
            </div></section>
            <section class="section"><div class="wrap">
              <form id="peak-estimator-form" class="tool-form">
                <label for="peak-state">State
                  <select id="peak-state" required>{''.join(options)}</select>
                </label>
                <label for="peak-elevation">Elevation (feet)
                  <input id="peak-elevation" type="number" min="0" max="14000" value="1500" required>
                </label>
                <label for="peak-latitude">Latitude (°N)
                  <input id="peak-latitude" type="number" min="24" max="72" step="0.1" value="40" required>
                </label>
                <button class="btn" type="submit">Estimate typical window</button>
              </form>
              <div id="peak-result" class="tool-result" hidden></div>
              <div class="prose" style="margin-top:1.5rem">
                <h2>Method</h2>
                <p>Each state has a baseline day-of-year window derived from its typical regional timing. The tool shifts that window earlier by about <strong>1.1 days per degree of latitude north of the state center</strong> and about <strong>1 day per 250 feet of elevation above 500 ft</strong>. Results are capped to a minimum span and labeled as rough typical estimates.</p>
                <p>This is not a weather model and does not scrape other foliage report sites.</p>
              </div>
            </div></section>
            """,
            extra_head=ld,
        ),
    )

    state_opts = "".join(
        f'<option value="{esc(c)}">{esc(STATES[c]["name"])}</option>'
        for c in sorted(STATES.keys(), key=lambda c: STATES[c]["name"])
    )
    month_opts = "".join(
        f'<option value="{m}">{MONTH_NAMES[m]}</option>' for m in range(1, 13)
    )
    bc, ld = breadcrumbs(
        [("Home", "/"), ("Tools", "/tools/"), ("Bloom season finder", "/tools/bloom-finder/")]
    )
    write(
        "tools/bloom-finder/index.html",
        page(
            title="Bloom season finder",
            description="Find typical wildflower seasons by month and state. Rough estimates, not forecasts.",
            path="/tools/bloom-finder/",
            depth=2,
            current="tools",
            body=f"""
            <section class="page-hero"><div class="wrap">{bc}
              <h1>Bloom season finder</h1>
              <p class="lede">Match a month and state to typical wildflower guides in our library.</p>
              {TYPICAL_DISCLAIMER}
            </div></section>
            <section class="section"><div class="wrap">
              <form id="bloom-finder-form" class="tool-form">
                <label for="bloom-month">Month
                  <select id="bloom-month" required>{month_opts}</select>
                </label>
                <label for="bloom-state">State
                  <select id="bloom-state" required>{state_opts}</select>
                </label>
                <button class="btn" type="submit">Find typical blooms</button>
              </form>
              <script type="application/json" id="bloom-data">{json.dumps(bloom_data)}</script>
              <div id="bloom-result" class="tool-result" hidden></div>
            </div></section>
            """,
            extra_head=ld,
        ),
    )


def build_legal_and_misc() -> None:
    # FAQs
    write(
        "faqs.html",
        page(
            title="FAQs",
            description="Frequently asked questions about Viewing Ready foliage and wildflower guides.",
            path="/faqs",
            depth=0,
            current="",
            body="""
            <section class="page-hero"><div class="wrap prose">
              <h1>FAQs</h1>
              <h2>Are your peak dates a forecast?</h2>
              <p>No. They are typical ranges based on public seasonal patterns. Conditions vary year to year; check official park or state updates.</p>
              <h2>Do you republish live foliage reports?</h2>
              <p>No. We do not copy live reports or forecasts from other sites. Our tools use a transparent on-page heuristic only.</p>
              <h2>Can I eat or forage plants listed here?</h2>
              <p>We provide no edible or medical plant advice. Do not pick wildflowers; collection is illegal in many parks.</p>
              <h2>How do analytics work?</h2>
              <p>GA4 and Cloudflare Web Analytics load only if you accept the consent banner. Rejecting loads nothing. This is not a Google-certified CMP.</p>
              <h2>How do I request a correction or takedown?</h2>
              <p>Use the <a href="contact/">contact form</a> and choose Correction or Takedown request.</p>
            </div></section>
            """,
        ),
    )

    # image policy
    write(
        "image-policy/index.html",
        page(
            title="Image policy",
            description="Viewing Ready image policy: original illustrations and verified public-domain images only.",
            path="/image-policy/",
            depth=1,
            current="",
            body="""
            <section class="page-hero"><div class="wrap prose">
              <h1>Image policy</h1>
              <p>We use original SVG/CSS illustrations, or verified public-domain images (for example NPS/USFS/USFWS works by federal employees marked public domain) with a credit line. Every image is listed in <a href="../license-manifest.csv">license-manifest.csv</a> with source URL, author, and license.</p>
              <p>If we are unsure of rights, we do not use the image. Old furnishing photos were removed. Note: the Cloudflare zone redirects legacy <code>/img/*</code> URLs to <code>/image-removed</code>; new assets live under <code>/media/</code>.</p>
              <p>Concerns? Use the <a href="../contact/">corrections and takedown</a> form.</p>
            </div></section>
            """,
        ),
    )

    write(
        "image-removed.html",
        page(
            title="Image removed",
            description="This image path has been removed.",
            path="/image-removed",
            depth=0,
            current="",
            body="""
            <section class="gone-page wrap">
              <div>
                <h1>Image removed</h1>
                <p>This legacy image URL is no longer available. Viewing Ready now hosts media under <code>/media/</code> only.</p>
                <p><a class="btn" href="/">Homepage</a></p>
              </div>
            </section>
            """,
        ),
    )

    legal_pages = {
        "index": (
            "Legal",
            "Legal information for Viewing Ready.",
            """
            <h1>Legal</h1>
            <ul>
              <li><a href="terms">Terms of use</a></li>
              <li><a href="privacy">Privacy policy</a></li>
              <li><a href="cookies">Cookies &amp; analytics</a></li>
              <li><a href="disclaimer">Disclaimer</a></li>
            </ul>
            """,
        ),
        "terms": (
            "Terms of use",
            "Terms of use for Viewing Ready.",
            """
            <h1>Terms of use</h1>
            <p>Viewing Ready is an informational website published by Joshua Israel Ventures LLC. Content is for general planning education about typical seasonal viewing windows. It is not a travel agency, outfitter, or real-time alert service.</p>
            <p>You may not scrape, republish, or mirror substantial portions of the site without permission. Trademarks and brand elements remain ours.</p>
            <p>Contact: <a href="mailto:joshofisrael@yahoo.com">joshofisrael@yahoo.com</a>.</p>
            """,
        ),
        "privacy": (
            "Privacy policy",
            "Privacy policy for Viewing Ready.",
            """
            <h1>Privacy policy</h1>
            <p>We collect information you submit through forms (name, email, message) to respond to you via FormSubmit and email. We do not sell personal information.</p>
            <p>Optional analytics (Google Analytics 4 and Cloudflare Web Analytics) load <strong>only after you accept</strong> the consent banner. If you reject, those scripts do not load. We do not claim Google-certified CMP status.</p>
            <p>Server logs may be processed by Cloudflare as part of hosting. See also our <a href="cookies">cookies notice</a>.</p>
            <p>Questions: <a href="mailto:joshofisrael@yahoo.com">joshofisrael@yahoo.com</a>.</p>
            """,
        ),
        "cookies": (
            "Cookies & analytics",
            "Cookie and analytics notice for Viewing Ready.",
            """
            <h1>Cookies &amp; analytics</h1>
            <p>Essential site function may use localStorage to remember your analytics choice (<code>vr-analytics-consent</code>).</p>
            <p>If you Accept, we load Google Analytics 4 (measurement ID G-M0887ND9Y7) and Cloudflare Web Analytics. If you Reject, we load neither. Nothing fires before consent.</p>
            <p>This banner is a simple consent gate, not a Google-certified consent management platform.</p>
            """,
        ),
        "disclaimer": (
            "Disclaimer",
            "Disclaimer for Viewing Ready seasonal information.",
            """
            <h1>Disclaimer</h1>
            <p>Timing information is typical and approximate. Nature does not guarantee peak color or bloom intensity. Roads close, weather changes, and parks issue their own alerts — always check official sources before traveling.</p>
            <p>We do not provide medical, foraging, or edible-plant advice. We do not encourage trespass or illegal plant collection.</p>
            <p>Links to agencies are for credit and further reading; we are not affiliated unless stated.</p>
            """,
        ),
    }
    for slug, (title, desc, inner) in legal_pages.items():
        path = f"/legal/{'' if slug == 'index' else slug}"
        if slug == "index":
            path = "/legal/"
        file_path = "legal/index.html" if slug == "index" else f"legal/{slug}.html"
        write(
            file_path,
            page(
                title=title,
                description=desc,
                path=path if path.endswith("/") or slug == "index" else path,
                depth=1,
                current="",
                body=f'<section class="section"><div class="wrap prose">{inner}</div></section>',
            ),
        )

    write(
        "404.html",
        page(
            title="Page not found",
            description="Page not found.",
            path="/404",
            depth=0,
            current="",
            body="""
            <section class="gone-page wrap"><div>
              <h1>Page not found</h1>
              <p>That URL is not in the Viewing Ready guide.</p>
              <p><a class="btn" href="/">Homepage</a> · <a href="/fall-foliage/">Fall foliage</a> · <a href="/wildflowers/">Wildflowers</a></p>
            </div></section>
            """,
        ),
    )


def build_sitemap_robots_redirects_manifest() -> None:
    urls = [
        "/",
        "/about",
        "/faqs",
        "/contact/",
        "/fall-foliage/",
        "/fall-foliage/states/",
        "/fall-foliage/calendar/",
        "/fall-foliage/species/",
        "/wildflowers/",
        "/wildflowers/calendar/",
        "/tools/",
        "/tools/peak-color-estimator/",
        "/tools/bloom-finder/",
        "/explainers/",
        "/legal/",
        "/legal/terms",
        "/legal/privacy",
        "/legal/cookies",
        "/legal/disclaimer",
        "/image-policy/",
    ]
    for st in STATES.values():
        urls.append(f"/fall-foliage/states/{st['slug']}")
    for slug in FOLIAGE_REGIONS:
        urls.append(f"/fall-foliage/regions/{slug}")
    for slug in FOLIAGE_SPECIES:
        urls.append(f"/fall-foliage/species/{slug}")
    for st in WILDFLOWER_STATES.values():
        urls.append(f"/wildflowers/states/{st['slug']}")
    for slug in WILDFLOWER_EVENTS:
        urls.append(f"/wildflowers/events/{slug}")
    for slug in WILDFLOWER_SPECIES:
        urls.append(f"/wildflowers/species/{slug}")
    for slug in EXPLAINERS:
        urls.append(f"/explainers/{slug}")

    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        xml.append(f"  <url><loc>{SITE}{u}</loc></url>")
    xml.append("</urlset>")
    write("sitemap.xml", "\n".join(xml) + "\n")

    write(
        "robots.txt",
        """User-agent: *
Allow: /

Sitemap: https://viewingready.com/sitemap.xml
""",
    )

    # _redirects: only related 301s; 410s handled in Pages Function
    write(
        "_redirects",
        """# Related canonicalizations only (410 Gone for retired décor URLs is in functions/_middleware.js)
/contact /contact/ 301
/contact.html /contact/ 301
/about.html /about 301
/faqs.html /faqs 301
/legal /legal/ 301
/tools /tools/ 301
/image-policy /image-policy/ 301
""",
    )

    write(
        "license-manifest.csv",
        """path,source_url,author,license,notes
/media/svg/hero-foliage.svg,original,Viewing Ready / Joshua Israel Ventures LLC,All rights reserved (site original),Original SVG illustration
/media/svg/leaf-motif.svg,original,Viewing Ready / Joshua Israel Ventures LLC,All rights reserved (site original),Original SVG illustration
/media/svg/bloom-motif.svg,original,Viewing Ready / Joshua Israel Ventures LLC,All rights reserved (site original),Original SVG illustration
/media/svg/og-social.svg,original,Viewing Ready / Joshua Israel Ventures LLC,All rights reserved (site original),Original SVG social card
""",
    )

    write(
        "llms.txt",
        """# Viewing Ready
> Evergreen US guide to typical fall foliage and wildflower bloom viewing windows.

- Home: https://viewingready.com/
- Fall foliage: https://viewingready.com/fall-foliage/
- Wildflowers: https://viewingready.com/wildflowers/
- Tools: https://viewingready.com/tools/
- Timing is typical only; not live forecasts.
- No edible or medical plant advice.
""",
    )


def main() -> None:
    build_home()
    for st in STATES.values():
        build_state_page(st)
    build_foliage_hubs()
    build_wildflowers()
    build_explainers()
    build_tools()
    build_legal_and_misc()
    build_sitemap_robots_redirects_manifest()
    print("STATE_COUNT", len(STATES))
    print("WILDFLOWER_STATE_COUNT", len(WILDFLOWER_STATES))
    print("EVENT_COUNT", len(WILDFLOWER_EVENTS))


if __name__ == "__main__":
    main()
