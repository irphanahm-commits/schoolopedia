#!/usr/bin/env python3
"""Zero-dependency Static Site Generator for schoolopedia.com.

Generates:
- Canonical hierarchical HTML pages (Top 100 main page, Countries, Regions, Cities, Schools, Networks)
- Editorial utility pages (Methodology, Submit a School, AI Access, About, Contact, Privacy, Terms, 404)
- Machine-readable GEO/AEO outputs (/llms.txt, /llms-full.txt, /robots.txt, /sitemap.xml)
- Read-only static JSON API (/api/v1/*.json + openapi.json)
- CDN security headers (_headers) and redirects (_redirects)
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import quote as url_q

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.db import list_approved_schools
from data.countries import COUNTRIES, REGIONS
from data.i18n import LANGUAGES, UI_STRINGS, country_default_lang
from data.methodology import EDITION, HOMEPAGE_FAQS, PILLARS, TIERS, TOTAL_POINTS
from data.articles import ARTICLE_CATEGORIES, FEATURED_ARTICLES, INSTITUTION_KINDS
from data.networks import NETWORKS
from data.notable_alumni import NOTABLE_ALUMNI
from data.school_contacts import VERIFIED_CONTACTS
from data.school_images import VERIFIED_SCHOOL_IMAGES
from data.school_media import VERIFIED_SCHOOL_MEDIA
from data.curriculum_prep import get_curriculum_and_prep
from data.school_guides import (
    get_admissions_guide,
    get_comprehensive_faqs,
    get_fee_schedule,
    get_nearby_ecosystem,
    get_three_checklists,
)
from data.ranking_engine import (
    compute_effective_score,
    compute_freshness_delta,
    next_monthly_rerank_iso,
)
from data.schools_africa_oceania import SCHOOLS_AFRICA_OCEANIA
from data.schools_americas import SCHOOLS_AMERICAS
from data.schools_asia import SCHOOLS_ASIA
from data.schools_europe import SCHOOLS_EUROPE
from data.schools_wave4_africa_oceania import SCHOOLS_WAVE4_AFRICA_OCEANIA
from data.schools_wave4_americas import SCHOOLS_WAVE4_AMERICAS
from data.schools_wave4_asia import SCHOOLS_WAVE4_ASIA
from data.schools_wave4_europe import SCHOOLS_WAVE4_EUROPE
from data.schools_wave5_americas_africa_oceania import SCHOOLS_WAVE5_AMERICAS_AFRICA_OCEANIA
from data.schools_wave5_asia_existing import SCHOOLS_WAVE5_ASIA_EXISTING
from data.schools_wave5_europe_russia import SCHOOLS_WAVE5_EUROPE_RUSSIA
from data.schools_wave5_new_asia import SCHOOLS_WAVE5_NEW_ASIA
from data.schools_wave6_india_cities import SCHOOLS_WAVE6_INDIA_CITIES
from data.top100_cities import TOP_100_CITY_MAP, TOP_100_POPULOUS_CITIES

SITE_URL = "https://schoolopedia.com"
BUILD_DATE = "2026-12-27"
DYNAMIC_RANKINGS_PATH = ROOT / "data" / "dynamic_rankings.json"
DYNAMIC_META: dict[str, Any] = {}
DIST = ROOT / "dist"
ASSETS = ROOT / "assets"

PILLAR_MAX = {p["key"]: p["max_points"] for p in PILLARS}

CURRICULA_HUBS = [
    {"slug": "ib", "name": "International Baccalaureate (IB)", "match": ["IB"], "description": "Leading IB Diploma and full IB Continuum schools worldwide recognized for inquiry-based interdisciplinary rigor and global university mobility."},
    {"slug": "a-level", "name": "Cambridge / UK A-Level", "match": ["A-Level"], "description": "Top British and international sixth-form colleges and secondary schools offering GCE and Cambridge International A-Level qualifications."},
    {"slug": "igcse", "name": "Cambridge IGCSE", "match": ["IGCSE", "GCSE"], "description": "Globally accredited secondary schools delivering IGCSE and GCSE preparation across Europe, Asia, the Middle East, Africa, and the Americas."},
    {"slug": "ap", "name": "Advanced Placement (AP)", "match": ["AP"], "description": "Prominent American and international college-preparatory academies offering AP coursework and university-level seminars."},
    {"slug": "cbse", "name": "CBSE Curriculum", "match": ["CBSE"], "description": "Flagship Central Board of Secondary Education (CBSE) institutions across India, the UAE, Qatar, and Singapore, including Delhi Public School campuses."},
    {"slug": "french-bac", "name": "French Baccalauréat", "match": ["French Bac"], "description": "Historic Parisian lycées and AEFE international bilingual schools delivering the French Baccalauréat and BFI international tracks."},
]


def minify_css(src: str) -> str:
    """Safely strip CSS comments and redundant whitespace while keeping calc()/media expressions valid."""
    no_comments = re.sub(r"/\*[\s\S]*?\*/", "", src)
    collapsed = re.sub(r"\s+", " ", no_comments)
    collapsed = re.sub(r"\s*([{};:,])\s*", r"\1", collapsed)
    return collapsed.replace(";}", "}").strip()


def minify_js(src: str) -> str:
    """Strip full-line comments and excess blank lines safely without mutating URLs or regexes."""
    out: list[str] = []
    in_block = False
    for line in src.splitlines():
        s = line.strip()
        if not s:
            continue
        if in_block:
            if "*/" in s:
                in_block = False
            continue
        if s.startswith("/*") and "*/" not in s:
            in_block = True
            continue
        if s.startswith("/*") and s.endswith("*/"):
            continue
        if s.startswith("//"):
            continue
        out.append(s)
    return "\n".join(out)


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def clip_words(text: Any, limit: int = 155) -> str:
    s = " ".join(str(text or "").split())
    if len(s) <= limit:
        return s
    cut = s[:limit].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return f"{cut}…"


def json_ld_tag(payload: dict[str, Any]) -> str:
    """Serialize JSON-LD safely, escaping '<' to prevent </script> breakout XSS."""
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    safe = raw.replace("<", "\\u003c")
    return f'<script type="application/ld+json">{safe}</script>'


def minify_html(content: str) -> str:
    """Safely and linearly (O(n)) strip redundant inter-tag & indentation whitespace outside pre/script/textarea."""
    parts = re.split(r"(<(?:pre|script|textarea|style)\b[^>]*>[\s\S]*?</(?:pre|script|textarea|style)>)", content, flags=re.I)
    for i in range(0, len(parts), 2):
        s = parts[i]
        s = re.sub(r"<!--[^-][\s\S]*?-->", "", s)
        s = re.sub(r">\s+<", "><", s)
        s = re.sub(r"\s{2,}", " ", s)
        parts[i] = s
    return "".join(parts).strip()


def write_page(rel_path: str, content: str) -> None:
    if rel_path.endswith(".html"):
        content = minify_html(content)
    target = DIST / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def tier_for(score: int) -> dict[str, Any]:
    for t in TIERS:
        if t["min_score"] <= score <= t["max_score"]:
            return t
    return {"key": "regional", "label": "Global Index Listed", "min_score": 0, "max_score": 77, "description": "Leading country-level institution indexed in Schoolopedia."}


def tier_badge_html(score: int) -> str:
    t = tier_for(score)
    if t["key"] == "pinnacle":
        cls = "badge-pinnacle"
    elif t["key"] == "leader":
        cls = "badge-leader"
    else:
        cls = "badge-distinction"
    return f'<span class="badge {cls}">{esc(t["label"])}</span>'


REGIONAL_CAMPUS_IMAGES: dict[str, list[str]] = {
    "europe": ["/assets/images/europe-heritage.webp", "/assets/images/methodology-library.webp"],
    "asia": ["/assets/images/asia-modern.webp", "/assets/images/network-campus.webp", "/assets/images/hero-campus.webp"],
    "north-america": ["/assets/images/americas-brick.webp", "/assets/images/hero-campus.webp", "/assets/images/global-students.webp"],
    "south-america": ["/assets/images/hero-campus.webp", "/assets/images/global-students.webp", "/assets/images/network-campus.webp"],
    "africa": ["/assets/images/network-campus.webp", "/assets/images/hero-campus.webp", "/assets/images/global-students.webp"],
    "oceania": ["/assets/images/europe-heritage.webp", "/assets/images/network-campus.webp", "/assets/images/hero-campus.webp"],
}


def assign_campus_image(school: dict[str, Any], region_slug: str, country_slug: str) -> tuple[str, str, bool, str]:
    """Return (image_url, alt_text, is_verified_real_campus, caption)."""
    verified_real = VERIFIED_SCHOOL_IMAGES.get((country_slug, school["slug"]))
    if verified_real:
        return (
            verified_real["image"],
            f"Verified photograph of {school['name']} in {school['city']}, {school.get('country_name', country_slug)}",
            True,
            verified_real["caption"],
        )
    custom_img = str(school.get("image") or "").strip()
    if custom_img:
        return custom_img, f"{school['name']} campus in {school['city']}", True, "Verified official school campus photograph"
    if country_slug in {"switzerland", "austria"}:
        swiss_pool = ["/assets/images/alpine-campus.webp", "/assets/images/europe-heritage.webp", "/assets/images/methodology-library.webp"]
        img = swiss_pool[sum(ord(ch) for ch in school["slug"]) % len(swiss_pool)]
    else:
        pool = REGIONAL_CAMPUS_IMAGES.get(region_slug, ["/assets/images/hero-campus.webp"])
        idx = sum(ord(ch) for ch in school["slug"]) % len(pool)
        img = pool[idx]
    alt = f"Representative regional campus illustration for {school['name']} in {school['city']}, {school.get('country_name', country_slug)}"
    return img, alt, False, "Representative regional campus illustration — school administrators can upload an official campus photo free"


def load_dynamic_rankings() -> dict[str, Any]:
    if DYNAMIC_RANKINGS_PATH.exists():
        try:
            data = json.loads(DYNAMIC_RANKINGS_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {
        "edition_month": BUILD_DATE[:7],
        "last_daily_scan": BUILD_DATE,
        "last_monthly_rerank": BUILD_DATE,
        "next_monthly_rerank": next_monthly_rerank_iso(),
        "schedule": "Daily news signals at 04:00 UTC · Full monthly re-rank on the 1st at 05:00 UTC",
        "signals_count": 0,
        "ranks": {},
        "signals_by_school": {},
        "recent_signals": [],
        "top_movers": [],
    }


def compute_dataset() -> tuple[list[dict], list[dict], dict[str, dict], dict[str, dict], dict[str, dict], dict[str, list[dict]]]:
    global DYNAMIC_META
    regions_map = {r["slug"]: r for r in REGIONS}
    countries_map = {c["slug"]: c for c in COUNTRIES}
    networks_map = {n["slug"]: n for n in NETWORKS}

    dyn = load_dynamic_rankings()
    signals_by_school = dyn.get("signals_by_school") or {}
    prev_ranks = dyn.get("ranks") or {}

    raw_schools = [
        *SCHOOLS_ASIA, *SCHOOLS_EUROPE, *SCHOOLS_AMERICAS, *SCHOOLS_AFRICA_OCEANIA,
        *SCHOOLS_WAVE4_ASIA, *SCHOOLS_WAVE4_EUROPE, *SCHOOLS_WAVE4_AMERICAS, *SCHOOLS_WAVE4_AFRICA_OCEANIA,
        *SCHOOLS_WAVE5_ASIA_EXISTING, *SCHOOLS_WAVE5_NEW_ASIA, *SCHOOLS_WAVE5_EUROPE_RUSSIA, *SCHOOLS_WAVE5_AMERICAS_AFRICA_OCEANIA,
        *SCHOOLS_WAVE6_INDIA_CITIES,
    ]
    seen_approved = {(s["country"], s["slug"]) for s in raw_schools}
    for extra in list_approved_schools():
        if (extra["country"], extra["slug"]) not in seen_approved:
            raw_schools.append(extra)
            seen_approved.add((extra["country"], extra["slug"]))

    # Validate uniqueness and pillar bounds
    seen_urls: set[str] = set()
    schools: list[dict[str, Any]] = []
    for s in raw_schools:
        c = countries_map[s["country"]]
        r = regions_map[c["region"]]
        for k, max_pt in PILLAR_MAX.items():
            val = s["scores"].get(k, 0)
            if not (0 <= val <= max_pt):
                raise ValueError(f"Invalid score {k}={val} (max {max_pt}) for {s['name']}")
        total = sum(s["scores"].values())
        if not (0 <= total <= TOTAL_POINTS):
            raise ValueError(f"Total score {total} out of range for {s['name']}")

        path = f"/countries/{r['slug']}/{c['slug']}/{s['city_slug']}/{s['slug']}/"
        if path in seen_urls:
            raise ValueError(f"Duplicate canonical path: {path}")
        seen_urls.add(path)

        enriched = dict(s)
        contact = VERIFIED_CONTACTS.get((c["slug"], s["slug"]), {})
        if contact:
            enriched["website"] = contact.get("website") or enriched.get("website")
            enriched["phone"] = contact.get("phone") or enriched.get("phone")
            enriched["email"] = contact.get("email") or enriched.get("email")
            enriched["address"] = contact.get("address") or enriched.get("address")
            enriched["accreditation"] = contact.get("accreditation") or enriched.get("accreditation", [])
        else:
            enriched.setdefault("phone", None)
            enriched.setdefault("email", None)
            enriched.setdefault("address", None)
            enriched.setdefault("accreditation", [])
        raw_alumni = NOTABLE_ALUMNI.get((c["slug"], s["slug"]), [])
        enriched_alumni = []
        for a in raw_alumni:
            a_slug = re.sub(r"[^a-z0-9]+", "-", a["name"].lower()).strip("-")
            a_img_rel = f"/assets/images/alumni/{a_slug}.webp"
            if not (ASSETS / "images" / "alumni" / f"{a_slug}.webp").is_file():
                a_img_rel = "/assets/images/global-students.webp"
            enriched_alumni.append({**a, "slug": a_slug, "image": a_img_rel})
        enriched["alumni"] = enriched_alumni

        enriched["region"] = r["slug"]
        enriched["region_name"] = r["name"]
        enriched["country_name"] = c["name"]
        enriched["country_iso"] = c["iso"]
        img_url, img_alt, img_verified, img_caption_txt = assign_campus_image(enriched, r["slug"], c["slug"])
        enriched["image"] = img_url
        enriched["image_alt"] = img_alt
        enriched["image_verified"] = img_verified
        enriched["image_caption"] = img_caption_txt
        checks_done = sum(1 for v in (enriched.get("website"), enriched.get("phone"), enriched.get("email"), enriched.get("address")) if v)
        enriched["completeness_pct"] = 40 + (checks_done * 15)
        enriched["total_score"] = total
        enriched["base_score"] = total
        fresh_d = compute_freshness_delta(enriched)
        sig_key = f"{c['slug']}::{s['slug']}"
        sig_list = signals_by_school.get(sig_key) or []
        news_d = round(max(-3.0, min(3.0, sum(float(h.get("delta", 0)) for h in sig_list))), 2)
        eff_score = compute_effective_score(total, fresh_d, news_d)
        top_sig = sig_list[0] if sig_list else None
        enriched["freshness_delta"] = fresh_d
        enriched["news_delta"] = news_d
        enriched["effective_score"] = eff_score
        enriched["signal_count"] = len(sig_list)
        enriched["latest_headline"] = top_sig.get("headline") if top_sig else None
        enriched["latest_headline_url"] = top_sig.get("url") if top_sig else None
        enriched["latest_sentiment"] = top_sig.get("sentiment") if top_sig else None
        enriched["tier"] = tier_for(total)["key"]
        enriched["tier_label"] = tier_for(total)["label"]
        enriched["path"] = path
        enriched["url"] = f"{SITE_URL}{path}"
        guide_fees = get_fee_schedule(enriched, c, r)
        guide_adm = get_admissions_guide(enriched, c, r)
        enriched["fee_benchmark"] = guide_fees["annual_tuition"]
        enriched["application_fee"] = guide_fees["application_fee"]
        enriched["admission_deposit"] = guide_fees["admission_deposit"]
        enriched["academic_calendar"] = guide_adm["calendar"]
        media_entry = VERIFIED_SCHOOL_MEDIA.get((c["slug"], s["slug"])) or {}
        enriched["youtube_video"] = media_entry.get("video")
        enriched["social_profiles"] = media_entry.get("socials") or {}
        enriched["curriculum_prep"] = get_curriculum_and_prep(enriched, c["slug"])
        eco_compact = get_nearby_ecosystem(enriched, [], c)
        enriched["nearby_summary"] = {
            "hospitals": eco_compact["hospitals"][:2],
            "transport": eco_compact["transport"][:2],
            "hotels": eco_compact["hotels"][:2],
        }
        enriched["last_updated"] = BUILD_DATE
        schools.append(enriched)

    # Dynamic Global Rank (Base 100-pt Rubric + Freshness/Transparency + Real News Sentiment)
    schools.sort(
        key=lambda x: (
            -x["effective_score"],
            -x["total_score"],
            -x["scores"]["academic"],
            -x["scores"]["reputation"],
            x["founded"] if x["founded"] else 9999,
            x["name"],
        )
    )
    movers: list[dict[str, Any]] = []
    for idx, s in enumerate(schools, start=1):
        s["world_rank"] = idx
        s["is_top_100"] = idx <= 100
        sig_key = f"{s['country']}::{s['slug']}"
        old_rank = prev_ranks.get(sig_key, idx)
        s["previous_rank"] = int(old_rank)
        s["rank_change"] = int(old_rank) - idx
        if s["rank_change"] != 0 or s["news_delta"] != 0:
            movers.append({
                "name": s["name"],
                "path": s["path"],
                "country": s["country_name"],
                "base_score": s["base_score"],
                "effective_score": s["effective_score"],
                "freshness_delta": s["freshness_delta"],
                "news_delta": s["news_delta"],
                "current_rank": idx,
                "rank_change": s["rank_change"],
                "latest_headline": s["latest_headline"],
                "latest_headline_url": s["latest_headline_url"],
                "latest_sentiment": s["latest_sentiment"],
            })
    movers.sort(key=lambda m: (-abs(m["news_delta"]), -abs(m["rank_change"]), m["current_rank"]))
    DYNAMIC_META = {
        "edition_month": dyn.get("edition_month") or BUILD_DATE[:7],
        "last_daily_scan": dyn.get("last_daily_scan") or BUILD_DATE,
        "last_monthly_rerank": dyn.get("last_monthly_rerank") or BUILD_DATE,
        "next_monthly_rerank": dyn.get("next_monthly_rerank") or next_monthly_rerank_iso(),
        "schedule": dyn.get("schedule") or "Daily news signals at 04:00 UTC · Full monthly re-rank on the 1st at 05:00 UTC",
        "total_schools": len(schools),
        "signals_count": len(dyn.get("recent_signals") or []),
        "recent_signals": dyn.get("recent_signals") or [],
        "top_movers": movers[:25],
    }

    # Country Rank
    by_country: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for s in schools:
        by_country[s["country"]].append(s)
    for c_slug, items in by_country.items():
        for i, item in enumerate(items, start=1):
            item["country_rank"] = i

    # City Rank (dynamic order matches world & country ranking order)
    by_city_tmp: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for s in schools:
        by_city_tmp[(s["country"], s["city_slug"])].append(s)
    for _, items in by_city_tmp.items():
        total_in_city = len(items)
        for i, item in enumerate(items, start=1):
            item["city_rank"] = i
            item["city_school_count"] = total_in_city

    top_100 = schools[:100]
    return schools, top_100, regions_map, countries_map, networks_map, by_country


def breadcrumb_html(items: list[tuple[str, str]]) -> str:
    lis = []
    for i, (label, path) in enumerate(items):
        if i == len(items) - 1:
            lis.append(f'<li><span aria-current="page">{esc(label)}</span></li>')
        else:
            lis.append(f'<li><a href="{esc(path)}">{esc(label)}</a></li>')
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><div class="container"><ol>{"".join(lis)}</ol></div></nav>'


def breadcrumb_schema(items: list[tuple[str, str]]) -> dict[str, Any]:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": label, "item": f"{SITE_URL}{path}"}
            for i, (label, path) in enumerate(items, start=1)
        ],
    }


def faq_schema(faqs: list[dict[str, str]]) -> dict[str, Any]:
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
            }
            for item in faqs
        ],
    }


ASSET_VERSIONS: dict[str, str] = {}


def asset_url(rel: str) -> str:
    ver = ASSET_VERSIONS.get(rel, "")
    return f"/assets/{rel}?v={ver}" if ver else f"/assets/{rel}"


def _variant_image_url(url: str, variant_dir: str) -> str:
    if not url.startswith("/assets/images/"):
        return url
    rel = url.removeprefix("/assets/images/")
    if rel.startswith(("thumbs/", "mini/", "alumni/")):
        return url
    cand = ASSETS / "images" / variant_dir / rel
    if cand.exists():
        return f"/assets/images/{variant_dir}/{rel}"
    return url


def thumb_image_url(url: str) -> str:
    return _variant_image_url(url, "thumbs")


def mini_image_url(url: str) -> str:
    return _variant_image_url(url, "mini")


def responsive_img_attrs(url: str, size_hint: str = "(max-width: 640px) 92vw, 380px") -> str:
    thumb = thumb_image_url(url)
    if thumb != url:
        return f'src="{esc(thumb)}" srcset="{esc(thumb)} 400w, {esc(url)} 800w" sizes="{size_hint}"'
    return f'src="{esc(url)}"'


def faq_section_html(
    eyebrow: str,
    heading: str,
    lead: str,
    faqs: list[dict[str, str]],
    band_class: str = "band-tint",
    eyebrow_i18n: str | None = None,
    heading_i18n: str | None = None,
) -> str:
    items_html = []
    for idx, f in enumerate(faqs):
        # First FAQ open by default for strong scannability; all answers stay in raw SSR HTML!
        open_attr = " open" if idx == 0 else ""
        items_html.append(
            f'<details class="faq-item"{open_attr}>'
            f"<summary>{esc(f['q'])}</summary>"
            f'<div class="faq-answer"><p>{esc(f["a"])}</p></div>'
            f"</details>"
        )
    eb_attr = f' data-i18n="{esc(eyebrow_i18n)}"' if eyebrow_i18n else ""
    hd_attr = f' data-i18n="{esc(heading_i18n)}"' if heading_i18n else ""
    return (
        f'<section class="band {band_class}" id="faq">'
        f'<div class="container-narrow">'
        f'<div class="section-head"><div class="section-head-copy">'
        f'<span class="eyebrow"{eb_attr}>{esc(eyebrow)}</span>'
        f"<h2{hd_attr}>{esc(heading)}</h2>"
        f"<p>{esc(lead)}</p>"
        f"</div></div>"
        f'<div class="faq-list">{"".join(items_html)}</div>'
        f"</div></section>"
    )


def render_shell(
    *,
    title: str,
    description: str,
    canonical_path: str,
    active_nav: str,
    body_html: str,
    schema_nodes: list[dict[str, Any]],
    breadcrumbs: list[tuple[str, str]] | None = None,
    noindex: bool = False,
    lang: str = "en",
    country_lang: str | None = None,
    include_hreflang: bool = False,
    preload_hero: bool = False,
    preload_image: str | None = None,
    og_image: str = "/assets/images/hero-campus.webp",
) -> str:
    description = clip_words(description, 158)
    canonical_url = f"{SITE_URL}{canonical_path}"
    robots_content = "noindex, follow" if noindex else "index, follow, max-image-preview:large, max-snippet:-1"
    lang_meta = LANGUAGES.get(lang, LANGUAGES["en"])
    strings = UI_STRINGS.get(lang, UI_STRINGS["en"])
    nav_items = [
        (strings["nav_top100"], "/", "top100", "nav_top100"),
        (strings["nav_countries"], "/countries/", "countries", "nav_countries"),
        (strings["nav_schools"], "/schools/", "schools", "nav_schools"),
        ("Curricula", "/curricula/", "curricula", ""),
        ("Articles", "/articles/", "articles", ""),
        ("Compare", "/compare/", "compare", ""),
        (strings["nav_checklist"], "/methodology/", "methodology", "nav_checklist"),
    ]
    nav_links = []
    for label, href, key, i18n_key in nav_items:
        cur = ' aria-current="page"' if active_nav == key else ""
        i18n_attr = f' data-i18n="{i18n_key}"' if i18n_key else ""
        nav_links.append(f'<a href="{href}"{cur}{i18n_attr}>{esc(label)}</a>')
    nav_links.append(f'<a class="nav-cta" href="/submit-school/" data-i18n="nav_cta">{esc(strings["nav_cta"])}</a>')

    org_node = {
        "@type": "Organization",
        "@id": f"{SITE_URL}/#organization",
        "name": "Schoolopedia",
        "url": SITE_URL,
        "email": "info@schoolopedia.com",
        "logo": f"{SITE_URL}/assets/favicon.svg",
        "image": f"{SITE_URL}{og_image}",
        "description": "Free global school listing directory and home of the Top 100 Schoolopedia Schools world ranking.",
    }
    site_node = {
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#website",
        "url": SITE_URL,
        "name": "Schoolopedia",
        "publisher": {"@id": f"{SITE_URL}/#organization"},
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{SITE_URL}/schools/?q={{search_term_string}}",
            "query-input": "required name=search_term_string",
        },
    }
    speakable_node = {
        "@type": "WebPage",
        "@id": f"{canonical_url}#webpage",
        "url": canonical_url,
        "name": title,
        "inLanguage": lang,
        "dateModified": BUILD_DATE,
        "speakable": {
            "@type": "SpeakableSpecification",
            "cssSelector": [".hero-lead", ".spotlight-answer", ".faq-answer"],
        },
    }

    graph = [org_node, site_node, speakable_node, *schema_nodes]
    if breadcrumbs:
        graph.append(breadcrumb_schema(breadcrumbs))
    ld_json = json_ld_tag({"@context": "https://schema.org", "@graph": graph})

    hreflang_tags = ""
    if include_hreflang:
        alt_lines = ['<link rel="alternate" hreflang="en" href="https://schoolopedia.com/">']
        for lc in ("ar", "es", "fr", "de"):
            alt_lines.append(f'<link rel="alternate" hreflang="{lc}" href="{SITE_URL}/{lc}/">')
        alt_lines.append(f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">')
        hreflang_tags = "\n  ".join(alt_lines)

    spec_rules = ""
    bc_markup = breadcrumb_html(breadcrumbs) if breadcrumbs and len(breadcrumbs) > 1 else ""
    fixed_attr = f' data-fixed-lang="{esc(lang)}"' if lang != "en" else ""
    lang_options = "".join(
        f'<option value="{esc(lc)}"{" selected" if lc == lang else ""}>{esc(lm["native"])} ({esc(lc.upper())})</option>'
        for lc, lm in LANGUAGES.items()
    )

    return f"""<!DOCTYPE html>
<html lang="{esc(lang)}" dir="{esc(lang_meta['dir'])}" data-i18n-url="{esc(asset_url('i18n.json'))}"{fixed_attr}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="robots" content="{robots_content}">
  <link rel="canonical" href="{esc(canonical_url)}">
  {hreflang_tags}
  <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
  <link rel="alternate" type="text/plain" title="LLMs Context Guide" href="/llms.txt">
  <link rel="alternate" type="text/markdown" title="Markdown Knowledge Format" href="{esc(canonical_url)}?format=md">
  <meta property="og:site_name" content="Schoolopedia">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical_url)}">
  <meta property="og:image" content="{SITE_URL}{esc(og_image)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{SITE_URL}{esc(og_image)}">
  <meta name="theme-color" content="#0F1F1B">
  {('<link rel="preload" as="image" href="/assets/images/thumbs/hero-campus.webp" imagesrcset="/assets/images/thumbs/hero-campus.webp 640w, /assets/images/hero-campus.webp 1120w" imagesizes="100vw" fetchpriority="high">' if preload_hero else (f'<link rel="preload" as="image" href="{esc(preload_image)}" fetchpriority="high">' if preload_image else ''))}
  <link rel="stylesheet" href="{esc(asset_url('bundle.css'))}">
  {spec_rules}
  {ld_json}
</head>
<body{f' data-country-lang="{esc(country_lang)}"' if country_lang else ''}>
  <div class="scroll-progress-bar" aria-hidden="true"></div>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <div class="trust-ribbon">
    <div class="container trust-ribbon-inner">
      <span><span data-i18n="trust_line">{esc(strings["trust_line"])}</span> <a class="trust-email-link" href="mailto:info@schoolopedia.com">info@schoolopedia.com</a></span>
      <div class="lang-picker-wrap">
        <label for="lang-switcher" class="small mb-0" data-i18n="showing_lang">{esc(strings["showing_lang"])}</label>
        <select id="lang-switcher" class="lang-select" data-lang-switcher aria-label="Choose display language">
          {lang_options}
        </select>
      </div>
    </div>
  </div>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">
        <svg viewBox="0 0 64 64" width="34" height="34" aria-hidden="true">
          <rect width="64" height="64" rx="14" fill="#162B25"/>
          <rect x="4" y="4" width="56" height="56" rx="10" fill="none" stroke="#E3B861" stroke-opacity="0.55" stroke-width="1.6"/>
          <path d="M16 22.5c5.5-2.5 11.2-2.2 16 1.2 4.8-3.4 10.5-3.7 16-1.2v21.5c-5.5-2.2-11.2-1.8-16 1.5-4.8-3.3-10.5-3.7-16-1.5V22.5Z" fill="none" stroke="#F4F1EA" stroke-width="2.6" stroke-linejoin="round"/>
          <line x1="32" y1="23.7" x2="32" y2="45.5" stroke="#E3B861" stroke-width="2.2" stroke-linecap="round"/>
          <circle cx="32" cy="14.5" r="2.8" fill="#4CD4A0"/>
        </svg>
        <span>Schoolopedia<span class="brand-sub" data-i18n="brand_sub">{esc(strings["brand_sub"])}</span></span>
      </a>
      <button class="nav-toggle" type="button" aria-label="Toggle navigation menu" aria-expanded="false" aria-controls="primary-nav" data-nav-toggle>
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
          <line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>
        </svg>
      </button>
      <nav id="primary-nav" class="site-nav" aria-label="Primary navigation" data-site-nav>
        {"".join(nav_links)}
      </nav>
    </div>
  </header>
  <div class="country-locale-banner" data-locale-banner style="display:none;"></div>
  {bc_markup}
  <main id="main-content">
    {body_html}
  </main>
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <a class="brand" href="/">
            <span>Schoolopedia<span class="brand-sub" data-i18n="brand_sub">{esc(strings["brand_sub"])}</span></span>
          </a>
          <p class="mt-2" style="font-size:0.9rem;color:#BAC5BF;max-width:34ch;" data-i18n="footer_tagline">{esc(strings["footer_tagline"])}</p>
          <p class="mt-2 mb-0" style="font-size:0.86rem;color:#4CD4A0;">Trust &amp; Editorial Desk: <a href="mailto:info@schoolopedia.com" style="color:#E3B861;text-decoration:underline;">info@schoolopedia.com</a></p>
        </div>
        <div class="footer-col">
          <h3>Rankings &amp; Tools</h3>
          <ul>
            <li><a href="/">Top 100 Schoolopedia Schools</a></li>
            <li><a href="/cities/">Top 10 Schools by City</a></li>
            <li><a href="/ranking-updates/">Daily Momentum &amp; Monthly Re-Rank</a></li>
            <li><a href="/schools/">All Indexed Schools</a></li>
            <li><a href="/compare/">Side-by-Side Compare</a></li>
            <li><a href="/battle/">School Rank Battle</a></li>
            <li><a href="/finder/">School Matchmaker Quiz</a></li>
            <li><a href="/alumni/">Notable Alumni Directory</a></li>
            <li><a href="/curricula/">Curriculum Hubs</a></li>
            <li><a href="/networks/delhi-public-school/">Delhi Public School Hub</a></li>
            <li><a href="/methodology/">100-Point Checklist</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h3>Languages &amp; Regions</h3>
          <ul>
            <li><a href="/countries/asia/">Asia</a> · <a href="/ar/">العربية (RTL)</a></li>
            <li><a href="/countries/europe/">Europe</a> · <a href="/fr/">Français</a> · <a href="/de/">Deutsch</a></li>
            <li><a href="/countries/north-america/">North America</a> · <a href="/es/">Español</a></li>
            <li><a href="/countries/south-america/">South America</a></li>
            <li><a href="/countries/africa/">Africa</a> · <a href="/countries/oceania/">Oceania</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h3>Verification &amp; Trust</h3>
          <ul>
            <li><a href="/submit-school/">List &amp; Verify a School (Free)</a></li>
            <li><a href="/articles/">Educational Articles Hub</a></li>
            <li><a href="/submit-article/">Submit Article (Free Backlink)</a></li>
            <li><a href="/moderation/">Editorial Verification Desk</a></li>
            <li><a href="/ai-access/">AI Access &amp; JSON API</a></li>
            <li><a href="/llms.txt">/llms.txt Guide</a></li>
            <li><a href="/about/">About Schoolopedia</a> · <a href="/contact/">Contact</a></li>
            <li><a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>&copy; 2026 Schoolopedia &middot; Curated by Irphan Ahmad &middot; {esc(EDITION)} &middot; <a href="mailto:info@schoolopedia.com" style="color:#BAC5BF;">info@schoolopedia.com</a></span>
        <span>Editorial rankings are transparent assessments, not government inspection ratings.</span>
      </div>
    </div>
  </footer>
  <div class="compare-tray" data-compare-tray style="display:none;" role="region" aria-label="School comparison bar"></div>
  <script src="{esc(asset_url('app.js'))}" defer></script>
</body>
</html>
"""


def icon_sprite_svg() -> str:
    symbols = "".join(
        f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>'
        for k, v in ICON_PATHS.items()
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" style="display:none">{symbols}</svg>'


ICON_PATHS: dict[str, str] = {
    "trophy": '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><polyline points="22,6 12,13 2,6"/>',
    "map-pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "book": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    "languages": '<path d="m5 8 6 6"/><path d="m4 14 6-6 2-3"/><path d="M2 5h12"/><path d="M7 2h1"/><path d="m22 22-5-10-5 10"/><path d="M14 18h6"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
    "banknote": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/>',
    "wallet": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/>',
    "receipt": '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M8 7h8"/><path d="M8 11h8"/><path d="M8 15h5"/>',
    "passport": '<rect x="4" y="2" width="16" height="20" rx="2"/><circle cx="12" cy="10" r="3"/><path d="M8 17c1.2-1.6 2.8-2.2 4-2.2s2.8.6 4 2.2"/>',
    "clipboard": '<path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/><rect x="9" y="3" width="6" height="4" rx="1"/><line x1="9" y1="12" x2="15" y2="12"/><line x1="9" y1="16" x2="13" y2="16"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "heart-pulse": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l1.5-3 2 6 1.5-3h6.27"/>',
    "hospital": '<path d="M12 6v4"/><path d="M14 8h-4"/><path d="M18 11v9H6v-9a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2Z"/><path d="M6 15H4a2 2 0 0 0-2 2v3h4"/><path d="M18 15h2a2 2 0 0 1 2 2v3h-4"/><path d="M10 20v-4h4v4"/>',
    "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    "bus": '<path d="M8 6v6"/><path d="M15 6v6"/><path d="M2 12h19.6"/><path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/>',
    "train": '<rect x="4" y="3" width="16" height="16" rx="2"/><path d="M4 11h16"/><path d="M12 3v8"/><path d="m8 19-2 3"/><path d="m18 22-2-3"/><circle cx="8" cy="15" r="1"/><circle cx="16" cy="15" r="1"/>',
    "bed": '<path d="M2 4v16"/><path d="M2 8h18a2 2 0 0 1 2 2v10"/><path d="M2 17h20"/><path d="M6 8v9"/>',
    "hotel": '<path d="M2 4v16"/><path d="M2 8h18a2 2 0 0 1 2 2v10"/><path d="M2 17h20"/><path d="M6 8v9"/>',
    "school": '<path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
    "grid": '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>',
    "table": '<rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="3" y1="15" x2="21" y2="15"/><line x1="9" y1="3" x2="9" y2="21"/>',
    "spark": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "check-circle": '<circle cx="12" cy="12" r="10"/><polyline points="9 12 11.5 14.5 16 9.5"/>',
    "file-check": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><polyline points="9 15 11 17 15 13"/>',
    "play": '<polygon points="6 4 20 12 6 20 6 4" fill="currentColor" stroke="none"/>',
    "video": '<rect x="2" y="5" width="15" height="14" rx="2"/><polygon points="17 9 22 6 22 18 17 15 17 9"/>',
    "news": '<path d="M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-2 2Zm0 0a2 2 0 0 1-2-2v-9c0-1.1.9-2 2-2h2"/><path d="M10 6h8M10 10h8M10 14h4"/>',
}


def icon_svg(name: str, size: int = 15) -> str:
    key = name if name in ICON_PATHS else "school"
    ver = ASSET_VERSIONS.get("icons.svg", "")
    href = f"/assets/icons.svg?v={ver}#i-{key}" if ver else f"/assets/icons.svg#i-{key}"
    return f'<svg class="ui-icon" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true"><use href="{href}"/></svg>'


def pick_item_icon(text: str, category: str) -> str:
    """Return a subject-relevant icon matching the specific line item text."""
    low = text.lower()
    if category == "hospitals":
        return "hospital" if any(k in low for k in ("hospital", "hôpital", "hôpitaux", "clinique", "clinic")) else "heart-pulse"
    if category == "hotels":
        return "bed"
    if category == "transport":
        if "airport" in low or "aviation" in low or any(code in low for code in ("(lhr)", "(gva)", "(bos)", "(dxb)", "(sin)", "(nrt)", "(del)", "(bom)")):
            return "plane"
        if "bus" in low or "coach" in low or "highway" in low or "drop-off" in low:
            return "bus"
        return "train"
    if "visa" in low or "residency" in low or "permit" in low or "citizenship" in low:
        return "passport"
    if "academic year" in low or "calendar" in low:
        return "calendar"
    if "plan application" in low or "months ahead" in low or "deadline" in low:
        return "clock"
    if "airport" in low:
        return "plane"
    if "bus" in low or "commuter" in low or "transit" in low:
        return "bus"
    if "tuition" in low or "budget" in low or "scholarship" in low or "deposit" in low or "bursar" in low:
        return "banknote"
    if "transfer certificate" in low or "transcript" in low or "legalized" in low or "apostilled" in low or "birth" in low:
        return "file-check"
    if "language" in low or "eal" in low or "bilingual" in low:
        return "languages"
    if "immunization" in low or "medical" in low or "health" in low or "nurse" in low or "safeguarding" in low:
        return "heart-pulse"
    if "contact" in low or "email" in low or "recommendation" in low or "reference" in low:
        return "mail"
    if "accreditation" in low or "oversight" in low or "inspect" in low:
        return "shield"
    if "tour" in low or "campus" in low or "labs" in low or "counseling" in low:
        return "school"
    if "housing" in low or "catchment" in low or "proximity" in low:
        return "map-pin"
    return "check-circle"


def listing_kpi_strip(items: list[dict[str, Any]], extra_pills: list[tuple[str, str, str]] | None = None) -> str:
    cities = len({s["city_slug"] for s in items})
    verified = sum(1 for s in items if s.get("website") and s.get("phone"))
    alum_cnt = sum(len(s.get("alumni") or []) for s in items)
    top_score = max((s["total_score"] for s in items), default=0)
    pills = [
        ("school", f"{len(items)} Schools Indexed", "is-brand"),
        ("map-pin", f"{cities} {'City' if cities == 1 else 'Cities'} Covered", ""),
        ("award", f"Top Score {top_score}/100", "is-brass"),
        ("shield", f"{verified} Verified Profiles", ""),
    ]
    if alum_cnt > 0:
        pills.append(("spark", f"{alum_cnt} Notable Alumni", ""))
    if extra_pills:
        pills.extend(extra_pills)
    return '<div class="listing-kpi-strip mt-3">' + "".join(
        f'<span class="kpi-pill {cls}">{icon_svg(ic, 14)} {esc(txt)}</span>' for ic, txt, cls in pills
    ) + "</div>"


def rank_trend_pill_html(s: dict[str, Any]) -> str:
    chg = int(s.get("rank_change") or 0)
    nd = float(s.get("news_delta") or 0)
    parts: list[str] = []
    if chg > 0:
        parts.append(f'<span class="trend-pill is-up" title="Moved up {chg} spots since previous snapshot">&#9650; +{chg}</span>')
    elif chg < 0:
        parts.append(f'<span class="trend-pill is-down" title="Moved down {abs(chg)} spots since previous snapshot">&#9660; {chg}</span>')
    if nd > 0:
        parts.append(f'<span class="sentiment-chip is-pos">+{nd:.2f} News</span>')
    elif nd < 0:
        parts.append(f'<span class="sentiment-chip is-neg">{nd:.2f} News</span>')
    return " ".join(parts)


def school_rows_html(schools: list[dict[str, Any]], use_country_rank: bool = False) -> str:
    rows = []
    for s in schools:
        r_num = s["country_rank"] if use_country_rank else s["world_rank"]
        curr_tags = "".join(f'<span class="tag">{esc(c)}</span>' for c in s["curriculum"][:3])
        alumni_names = ", ".join(a["name"] for a in (s.get("alumni") or [])[:2])
        search_blob = f"{s['name']} {s['city']} {s['state']} {s['country_name']} {s['region_name']} {' '.join(s['curriculum'])} {s['school_type']} {s.get('network') or ''} {alumni_names}"
        curr_blob = " ".join(s["curriculum"])
        founded_str = str(s["founded"]) if s["founded"] else "—"
        claim_url = f"/submit-school/?claim={esc(s['slug'])}&country={esc(s['country'])}"
        site_host = (s.get("website") or "").replace("https://", "").replace("http://", "").rstrip("/")
        mini_pills = [
            f'<a class="mini-pill" href="{esc(s["website"])}" rel="noopener noreferrer">{icon_svg("globe", 11)} {esc(site_host)}</a>'
            if s.get("website")
            else f'<a class="mini-pill is-muted" href="{claim_url}">{icon_svg("globe", 11)} + Website</a>',
            f'<a class="mini-pill" href="tel:{esc(s["phone"].replace(" ", ""))}">{icon_svg("phone", 11)} Phone</a>'
            if s.get("phone")
            else f'<a class="mini-pill is-muted" href="{claim_url}">{icon_svg("phone", 11)} + Phone</a>',
        ]
        if alumni_names:
            mini_pills.append(f'<span class="mini-pill">{icon_svg("spark", 11)} {esc(alumni_names)}</span>')
        cmp_btn = (
            f'<div class="mt-1"><button type="button" class="compare-btn" data-compare-btn '
            f'data-c-slug="{esc(s["slug"])}" data-c-name="{esc(s["name"])}" '
            f'data-c-country="{esc(s["country"])}" data-c-rank="{s["world_rank"]}">+ Compare</button></div>'
        )
        has_alumni_flag = "1" if (s.get("alumni")) else "0"
        has_verified_flag = "1" if (s.get("website") and s.get("phone")) else "0"
        has_photo_flag = "1" if s.get("image_verified") else "0"
        has_video_flag = "1" if s.get("youtube_video") else "0"
        rows.append(
            f'<tr data-school-item data-region="{esc(s["region"])}" data-tier="{esc(s["tier"])}" '
            f'data-has-alumni="{has_alumni_flag}" data-has-verified="{has_verified_flag}" '
            f'data-has-photo="{has_photo_flag}" data-has-video="{has_video_flag}" '
            f'data-school-type="{esc(s["school_type"])}" '
            f'data-curriculum="{esc(curr_blob)}" data-search="{esc(search_blob)}" '
            f'data-img="{esc(s["image"])}" data-thumb="{esc(thumb_image_url(s["image"]))}" data-img-alt="{esc(s["image_alt"])}" '
            f'data-website="{esc(s.get("website") or "")}" data-phone="{esc(s.get("phone") or "")}" '
            f'data-email="{esc(s.get("email") or "")}" data-claim-url="{claim_url}">'
            f'<td class="rank-num">#{r_num:02d}</td>'
            f'<td><div class="table-school-cell">'
            f'<img class="table-thumb" src="{esc(mini_image_url(s["image"]))}" alt="{esc(s["name"])}" width="56" height="40" loading="lazy" decoding="async">'
            f'<div><a class="school-name-link" href="{esc(s["path"])}">{esc(s["name"])}</a>'
            f'<span class="school-sub">{esc(s["school_type"])} · Est. {esc(founded_str)}</span>'
            f'<div class="mini-contact-row mt-1">{"".join(mini_pills)}{(" " + rank_trend_pill_html(s)) if rank_trend_pill_html(s) else ""}</div></div>'
            f'</div></td>'
            f'<td><a href="/countries/{esc(s["region"])}/{esc(s["country"])}/{esc(s["city_slug"])}/">{icon_svg("map-pin", 12)} {esc(s["city"])}</a>'
            f'<span class="school-sub"><a href="/countries/{esc(s["region"])}/{esc(s["country"])}/">{esc(s["country_name"])}</a></span></td>'
            f'<td><div class="tag-list">{curr_tags}</div></td>'
            f'<td class="score-cell">{s["effective_score"]:.2f}<span class="school-sub" style="display:block;font-weight:400;">Base {s["total_score"]}/100</span><span class="score-bar" aria-hidden="true"><span style="width:{min(100, s["effective_score"])}%"></span></span></td>'
            f'<td>{tier_badge_html(s["total_score"])}{cmp_btn}</td>'
            f"</tr>"
        )
    return "".join(rows)


def school_cards_html(schools: list[dict[str, Any]], use_country_rank: bool = False, include_filter_attrs: bool = True, eager_count: int = 4) -> str:
    cards = []
    for idx_card, s in enumerate(schools):
        r_num = s["country_rank"] if use_country_rank else s["world_rank"]
        search_blob = f"{s['name']} {s['city']} {s['state']} {s['country_name']} {s['region_name']} {' '.join(s['curriculum'])} {s['school_type']} {s.get('network') or ''}"
        curr_blob = " ".join(s["curriculum"])
        claim_url = f"/submit-school/?claim={esc(s['slug'])}&country={esc(s['country'])}"
        site_host = (s.get("website") or "").replace("https://", "").replace("http://", "").rstrip("/")
        verify_pill = (
            f'<span class="verify-pill is-verified">{icon_svg("shield", 12)} Verified Profile</span>'
            if s.get("website") and s.get("phone")
            else '<span class="verify-pill is-claim">Free Claim Open</span>'
        )
        contact_bits = []
        if s.get("website"):
            contact_bits.append(f'<a class="contact-chip" href="{esc(s["website"])}" rel="noopener noreferrer">{icon_svg("globe", 13)} {esc(site_host)}</a>')
        else:
            contact_bits.append(f'<a class="contact-chip is-missing" href="{claim_url}">{icon_svg("globe", 13)} + Website</a>')
        if s.get("phone"):
            contact_bits.append(f'<a class="contact-chip" href="tel:{esc(s["phone"].replace(" ", ""))}">{icon_svg("phone", 13)} {esc(s["phone"])}</a>')
        else:
            contact_bits.append(f'<a class="contact-chip is-missing" href="{claim_url}">{icon_svg("phone", 13)} + Phone</a>')
        if s.get("email"):
            contact_bits.append(f'<a class="contact-chip" href="mailto:{esc(s["email"])}">{icon_svg("mail", 13)} Email</a>')
        else:
            contact_bits.append(f'<a class="contact-chip is-missing" href="{claim_url}">{icon_svg("mail", 13)} + Email</a>')

        alum_badge = f'<span class="mini-pill">{icon_svg("spark", 11)} {len(s["alumni"])} Alumni</span>' if s.get("alumni") else ""
        filter_attrs = (
            f'data-school-item data-region="{esc(s["region"])}" data-tier="{esc(s["tier"])}" '
            f'data-curriculum="{esc(curr_blob)}" data-search="{esc(search_blob)}" '
            if include_filter_attrs
            else ""
        )
        loading_attr = "eager" if idx_card < eager_count else "lazy"
        cards.append(
            f'<article class="school-card school-card-visual" {filter_attrs}>'
            f'<a class="school-card-media" href="{esc(s["path"])}">'
            f'<img {responsive_img_attrs(s["image"])} alt="{esc(s["image_alt"])}" width="400" height="250" loading="{loading_attr}" decoding="async">'
            f'<span class="rank-pill">#{r_num:02d}</span>'
            f'{verify_pill}'
            f'<span class="card-type-pill">{esc(s["school_type"])}</span>'
            f'</a>'
            f'<div class="school-card-body">'
            f'<div class="school-card-top"><div class="card-foot-pills">{tier_badge_html(s["total_score"])}{alum_badge}</div></div>'
            f'<h3><a href="{esc(s["path"])}">{esc(s["name"])}</a></h3>'
            f'<p>{esc(clip_words(s["summary"], 115))}</p>'
            f'<div class="tag-list">{"".join(f"<span class=\"tag\">{esc(c)}</span>" for c in s["curriculum"][:3])}</div>'
            f'<div class="card-contact-strip">{"".join(contact_bits)}</div>'
            f'<div class="school-card-foot"><span>{icon_svg("map-pin", 13)} {esc(s["city"])}, {esc(s["country_name"])}</span>'
            f'<div class="d-flex align-items-center gap-2"><button type="button" class="compare-btn" data-compare-btn data-c-slug="{esc(s["slug"])}" data-c-name="{esc(s["name"])}" data-c-country="{esc(s["country"])}" data-c-rank="{s["world_rank"]}">+ Compare</button><strong class="score-cell">{s["total_score"]}/100</strong></div>'
            f'</div>'
            f'</div>'
            f"</article>"
        )
    return "".join(cards)


def filter_controls_html(curricula: list[str], show_view_toggle: bool = True, show_tier: bool = True, show_regions: bool = True, default_view: str = "table") -> str:
    reg_html = ""
    if show_regions:
        region_btns = ['<button class="region-tab" type="button" data-region-btn="all" aria-pressed="true">All Regions</button>']
        for r in REGIONS:
            region_btns.append(f'<button class="region-tab" type="button" data-region-btn="{esc(r["slug"])}" aria-pressed="false">{esc(r["name"])}</button>')
        reg_html = f'<div class="region-tabs" role="group" aria-label="Filter by region">{"".join(region_btns)}</div>'
    curr_opts = ['<option value="all">All Curricula</option>'] + [f'<option value="{esc(c)}">{esc(c)}</option>' for c in curricula]
    tier_html = ""
    if show_tier:
        tier_html = (
            '<select class="filter-select" data-filter-tier aria-label="Filter by tier">'
            '<option value="all">All Tiers</option>'
            '<option value="pinnacle">Tier I · Pinnacle (90+)</option>'
            '<option value="leader">Tier II · Leader (84–89)</option>'
            '<option value="distinction">Tier III · Distinction (78–83)</option>'
            "</select>"
        )
    view_html = ""
    if show_view_toggle:
        t_pressed = "true" if default_view == "table" else "false"
        c_pressed = "true" if default_view == "cards" else "false"
        view_html = (
            '<div class="view-toggle" role="group" aria-label="Switch display layout">'
            f'<button class="view-btn" type="button" data-view-btn="cards" aria-pressed="{c_pressed}">{icon_svg("grid", 14)} Cards</button>'
            f'<button class="view-btn" type="button" data-view-btn="table" aria-pressed="{t_pressed}">{icon_svg("table", 14)} Table</button>'
            "</div>"
        )
    return (
        f'<div class="controls-bar">'
        f'{reg_html}'
        f'<div class="controls-right">'
        f'<input class="filter-input" type="search" data-filter-search placeholder="Filter name, city, curriculum…" aria-label="Filter schools">'
        f'<select class="filter-select" data-filter-curriculum aria-label="Filter by curriculum">{"".join(curr_opts)}</select>'
        f'{tier_html}{view_html}'
        f'<button class="region-tab" type="button" data-filter-alumni aria-pressed="false">{icon_svg("spark", 14)} Notable Alumni</button>'
        f'<button class="region-tab" type="button" data-filter-verified aria-pressed="false">{icon_svg("shield", 14)} Verified Contacts</button>'
        f'<button class="region-tab" type="button" data-filter-photo aria-pressed="false">{icon_svg("globe", 14)} Real Photo</button>'
        f'<button class="region-tab" type="button" data-filter-video aria-pressed="false">{icon_svg("video", 14)} Campus Video</button>'
        f"</div></div>"
    )


def build_homepage(schools: list[dict], top_100: list[dict], networks_map: dict, by_country: dict, lang: str = "en") -> str:
    strings = UI_STRINGS.get(lang, UI_STRINGS["en"])
    curricula = ["IB", "A-Level", "AP", "CBSE", "IGCSE", "French Bac", "Independent", "ICSE", "ISC"]
    podium_html = "".join(
        f'<div class="podium-item"><span class="podium-rank">#{s["world_rank"]:02d}</span>'
        f'<a href="{esc(s["path"])}">{esc(s["name"])} <span style="color:#BAC5BF;font-size:0.82rem;">({esc(s["country_iso"])})</span></a>'
        f'<span class="podium-score">{s["total_score"]}</span></div>'
        for s in top_100[:5]
    )

    pillars_html = "".join(
        f'<article class="pillar-card"><div class="pillar-head"><h3>{esc(p["name"])}</h3><span class="pillar-pts">{p["max_points"]} pts</span></div>'
        f'<p>{esc(p["summary"])}</p></article>'
        for p in PILLARS
    )

    region_panels = []
    for r in REGIONS:
        c_list = [c for c in COUNTRIES if c["region"] == r["slug"]]
        chips = "".join(
            f'<a class="country-chip" href="/countries/{esc(r["slug"])}/{esc(c["slug"])}/">{esc(c["name"])} <span class="country-iso">{esc(c["iso"])}</span></a>'
            for c in c_list
        )
        region_panels.append(
            f'<article class="region-panel">'
            f'<div class="region-panel-head"><h3><a href="/countries/{esc(r["slug"])}/">{esc(r["name"])}</a></h3>'
            f'<span class="text-muted" style="font-size:0.84rem;font-variant-numeric:tabular-nums;">{len(c_list)} countries</span></div>'
            f'<div class="country-chips">{chips}</div>'
            f"</article>"
        )

    dps_campuses = [s for s in schools if s.get("network") == "delhi-public-school"]
    dps_rows = "".join(
        f'<div class="campus-row">'
        f'<div><strong><a href="{esc(s["path"])}">{esc(s["name"])}</a></strong>'
        f'<div class="campus-loc">{esc(s["city"])}, {esc(s["state"])}, {esc(s["country_name"])} · Est. {esc(s["founded"])}</div></div>'
        f'<span class="badge badge-leader">#{s["world_rank"]}</span>'
        f"</div>"
        for s in dps_campuses
    )

    top_100_schema = {
        "@type": "ItemList",
        "name": "Top 100 Schoolopedia Schools (2026 Edition)",
        "description": "Global editorial ranking of 100 leading schools scored on the 10-pillar, 100-point Schoolopedia Evaluation Checklist.",
        "numberOfItems": len(top_100),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": s["world_rank"],
                "name": s["name"],
                "url": s["url"],
            }
            for s in top_100
        ],
    }

    canon_path = "/" if lang == "en" else f"/{lang}/"
    # Build kinetic marquee of real Top-10-ready global cities (verified 200-OK city pages)
    city_counts: dict[tuple[str, str, str, str], int] = Counter()
    for _s in schools:
        city_counts[(_s["region"], _s["country"], _s["city_slug"], _s["city"])] += 1
    top_marquee_cities = [
        k for k, cnt in sorted(city_counts.items(), key=lambda x: (-x[1], x[0][3])) if cnt >= 10
    ][:18]
    marquee_items = "".join(
        f'<a class="marquee-chip" href="/countries/{esc(r)}/{esc(c)}/{esc(cs)}/">'
        f'<span>{esc(cn)}</span><strong>Top 10</strong></a>'
        for r, c, cs, cn in top_marquee_cities
    )
    marquee_html = (
        f'<section class="city-marquee-band" aria-label="Featured Top 10 City School Rankings">'
        f'<div class="city-marquee-mask">'
        f'<div class="city-marquee-track">'
        f'<span class="marquee-label"><span class="live-pulse-dot" aria-hidden="true"></span>Top 100 World Cities</span>'
        f'{marquee_items}'
        f'<span class="marquee-label city-marquee-clone" aria-hidden="true"><span class="live-pulse-dot"></span>Top 100 World Cities</span>'
        f'{"".join(f"<a class=\"marquee-chip city-marquee-clone\" tabindex=\"-1\" aria-hidden=\"true\" href=\"/countries/{esc(r)}/{esc(c)}/{esc(cs)}/\"><span>{esc(cn)}</span><strong>Top 10</strong></a>" for r, c, cs, cn in top_marquee_cities)}'
        f'</div></div></section>'
    )
    body = f"""
<section class="hero hero-showcase">
  <div class="hero-backdrop" aria-hidden="true">
    <img class="hero-bg-img" src="/assets/images/hero-campus.webp" srcset="/assets/images/thumbs/hero-campus.webp 640w, /assets/images/hero-campus.webp 1120w" sizes="100vw" alt="Sunlit limestone courtyard and botanical gardens of a leading international school" width="1120" height="630" loading="eager" fetchpriority="high" decoding="async">
    <div class="hero-scrim"></div>
    <div class="hero-aurora"></div>
    <div class="hero-grid-lines"></div>
  </div>
  <div class="container hero-grid">
    <div>
      <span class="eyebrow hero-eyebrow-pill anim-stagger-1"><span class="live-pulse-dot" aria-hidden="true"></span><span class="eyebrow-shimmer" data-i18n="hero_eyebrow">{esc(strings["hero_eyebrow"])}</span></span>
      <h1 class="anim-stagger-1" data-i18n="hero_h1">{esc(strings["hero_h1"])}</h1>
      <p class="hero-lead anim-stagger-2" data-i18n="hero_lead">{esc(strings["hero_lead"])}</p>

      <form class="finder-wrap anim-stagger-2" action="/schools/" method="get" data-quick-finder role="search" aria-label="Search schools, cities, or countries">
        <div class="finder-anchor">
          <div class="finder-box">
            <svg class="finder-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
            <label class="sr-only" for="hero-search">Search schools</label>
            <input id="hero-search" name="q" type="search" data-i18n-placeholder="search_placeholder" placeholder="{esc(strings["search_placeholder"])}" autocomplete="off" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="hero-finder-listbox">
            <button class="finder-clear" type="button" data-finder-clear aria-label="Clear search" style="display:none;">&times;</button>
            <button class="btn btn-primary" type="submit" data-i18n="search_btn">{esc(strings["search_btn"])}</button>
          </div>
          <div id="hero-finder-listbox" class="finder-suggestions" data-finder-results role="listbox" style="display:none;" aria-live="polite"></div>
        </div>
        <div class="finder-hints">
          <span data-i18n="popular_lookups">{esc(strings["popular_lookups"])}</span>
          <a href="/networks/delhi-public-school/">Where is Delhi Public School?</a>
          <a href="/countries/asia/india/">India</a>
          <a href="/countries/asia/united-arab-emirates/">UAE (العربية)</a>
          <a href="/countries/europe/united-kingdom/">United Kingdom</a>
          <a href="/countries/north-america/united-states/">United States</a>
        </div>
      </form>

      <div class="hero-actions anim-stagger-3">
        <a class="btn btn-mint" href="#top-100-ledger" data-i18n="browse_ledger">{esc(strings["browse_ledger"])}</a>
        <a class="btn btn-outline" href="/finder/">School Matchmaker Quiz</a>
        <a class="btn btn-outline" href="/alumni/">Notable Alumni</a>
        <a class="btn btn-outline" href="/compare/">Compare Schools</a>
        <a class="btn btn-outline" href="/battle/">Rank Battle</a>
        <a class="btn btn-outline" href="/articles/">Articles &amp; Backlinks</a>
        <a class="btn btn-outline" href="/submit-school/" data-i18n="list_free">{esc(strings["list_free"])}</a>
      </div>
    </div>

    <aside class="hero-folio anim-stagger-3" aria-label="Global index snapshot">
      <div class="hero-folio-head">
        <span class="hero-folio-title">Schoolopedia Live Ledger</span>
        <span class="hero-folio-tag"><bdi dir="ltr">2026</bdi></span>
      </div>
      <div class="stat-grid">
        <div><div class="stat-num" data-count-to="100"><bdi dir="ltr">100</bdi></div><div class="stat-label" data-i18n="nav_top100">{esc(strings["nav_top100"])}</div></div>
        <div><div class="stat-num" data-count-to="{len(COUNTRIES)}"><bdi dir="ltr">{len(COUNTRIES)}</bdi></div><div class="stat-label" data-i18n="stat_countries">{esc(strings["stat_countries"])}</div></div>
        <div><div class="stat-num" data-count-to="{len(schools)}"><bdi dir="ltr">{len(schools)}</bdi></div><div class="stat-label" data-i18n="stat_verified">{esc(strings["stat_verified"])}</div></div>
        <div><div class="stat-num" data-i18n="stat_langs">{esc(strings["stat_langs"])}</div><div class="stat-label" data-i18n="stat_langs_label">{esc(strings["stat_langs_label"])}</div></div>
      </div>
      <div class="podium-list">
        <div class="podium-list-title" data-i18n="top5_title">{esc(strings["top5_title"])}</div>
        {podium_html}
      </div>
    </aside>
  </div>
</section>

{marquee_html}

<section class="band band-tint reveal" id="editorial-showcase">
  <div class="container">
    <div class="section-head" data-reveal>
      <div class="section-head-copy">
        <span class="eyebrow" data-i18n="showcase_eyebrow">{esc(strings["showcase_eyebrow"])}</span>
        <h2 data-i18n="showcase_title">{esc(strings["showcase_title"])}</h2>
        <p><span data-i18n="showcase_lead">{esc(strings["showcase_lead"])}</span> — <a class="inline-link" href="mailto:info@schoolopedia.com">info@schoolopedia.com</a>.</p>
      </div>
      <a class="btn btn-primary" href="/submit-school/" data-i18n="list_free">{esc(strings["list_free"])}</a>
    </div>
    <div class="row g-4">
      <div class="col-md-4" data-reveal style="--reveal-delay:40ms;">
        <article class="showcase-card">
          <div class="showcase-img-wrap">
            <img {responsive_img_attrs("/assets/images/methodology-library.webp", "(max-width: 767px) 92vw, 380px")} alt="Sunlit academic reading hall representing Schoolopedia's 100-point rubric" width="400" height="225" loading="lazy" decoding="async">
          </div>
          <div class="showcase-body">
            <span class="badge bg-success-subtle text-success-emphasis align-self-start">100-Point Rubric</span>
            <h3 data-i18n="card2_title">{esc(strings["card2_title"])}</h3>
            <p data-i18n="card2_desc">{esc(strings["card2_desc"])}</p>
            <a class="inline-link mt-1" href="/methodology/" data-i18n="card2_btn">{esc(strings["card2_btn"])}</a>
          </div>
        </article>
      </div>
      <div class="col-md-4" data-reveal style="--reveal-delay:120ms;">
        <article class="showcase-card">
          <div class="showcase-img-wrap">
            <img {responsive_img_attrs("/assets/images/global-students.webp", "(max-width: 767px) 92vw, 380px")} alt="Diverse secondary students collaborating inside an international school atrium" width="400" height="300" loading="lazy" decoding="async">
          </div>
          <div class="showcase-body">
            <span class="badge bg-warning-subtle text-warning-emphasis align-self-start">Free Institutional Backlinks</span>
            <h3 data-i18n="card1_title">{esc(strings["card1_title"])}</h3>
            <p data-i18n="card1_desc">{esc(strings["card1_desc"])} Schools, colleges &amp; institutes can also submit educational articles for verified free backlinks.</p>
            <div class="d-flex flex-wrap gap-3 mt-1">
              <a class="inline-link" href="/submit-school/" data-i18n="card1_btn">{esc(strings["card1_btn"])}</a>
              <a class="inline-link" href="/submit-article/">Submit Article (Backlink)</a>
            </div>
          </div>
        </article>
      </div>
      <div class="col-md-4" data-reveal style="--reveal-delay:200ms;">
        <article class="showcase-card">
          <div class="showcase-img-wrap">
            <img {responsive_img_attrs("/assets/images/network-campus.webp", "(max-width: 767px) 92vw, 380px")} alt="Modern international school quadrangle and manicured green lawns" width="400" height="300" loading="lazy" decoding="async">
          </div>
          <div class="showcase-body">
            <span class="badge bg-dark text-light align-self-start">GEO · AEO · AIO Ready</span>
            <h3 data-i18n="card3_title">{esc(strings["card3_title"])}</h3>
            <p data-i18n="card3_desc">{esc(strings["card3_desc"])}</p>
            <a class="inline-link mt-1" href="/networks/delhi-public-school/" data-i18n="card3_btn">{esc(strings["card3_btn"])}</a>
          </div>
        </article>
      </div>
    </div>
  </div>
</section>

<section class="band band-canvas" id="top-100-ledger">
  <div class="container">
    <div class="dyn-ribbon mb-3" data-rankings-ribbon data-reveal>
      <div>
        <span class="eyebrow" style="color:#E3B861;"><span class="live-pulse-dot" aria-hidden="true"></span>Live Dynamic Ranking Engine</span>
        <p class="mb-0 small" style="color:#DCE5E0;">Scores refresh with daily public news sentiment signals (04:00 UTC) and auto re-rank on the 1st of every month. Last scan: <strong>{esc(DYNAMIC_META.get("last_daily_scan", BUILD_DATE))}</strong> · Next monthly re-rank: <strong>{esc(DYNAMIC_META.get("next_monthly_rerank", next_monthly_rerank_iso()))}</strong> · Signals: <strong>{DYNAMIC_META.get("signals_count", 0)}</strong>.</p>
      </div>
      <a class="btn btn-mint" href="/ranking-updates/">View Live Movers &rarr;</a>
    </div>
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow" data-i18n="ledger_eyebrow">{esc(strings["ledger_eyebrow"])}</span>
        <h2 data-i18n="ledger_title">{esc(strings["ledger_title"])}</h2>
        <p data-i18n="ledger_lead">{esc(strings["ledger_lead"])}</p>
      </div>
      <a class="btn btn-outline" href="/api/v1/top-100.json">JSON Feed</a>
    </div>

    <div class="mb-4">
      <div class="d-flex flex-wrap justify-content-between align-items-baseline gap-2 mb-3">
        <h3 class="mb-0" style="font-size:1.18rem;">Visual Spotlight · Top 4 World Schools</h3>
        <span class="text-muted small">Every school card features campus photography, verified website/phone/email indicators, and 100-point scoring.</span>
      </div>
      <div class="schools-grid" style="grid-template-columns:repeat(auto-fit,minmax(265px,1fr));">
        {school_cards_html(top_100[:4])}
      </div>
    </div>
  </div>
  <div class="container" data-filter-root>
    {filter_controls_html(curricula)}
    <div class="results-count" data-results-count>Showing {len(top_100)} schools</div>

    <div class="table-scroll" data-view-panel="table">
      <table class="rank-table">
        <thead>
          <tr>
            <th scope="col" data-i18n="th_rank">{esc(strings["th_rank"])}</th>
            <th scope="col" data-i18n="th_school">{esc(strings["th_school"])}</th>
            <th scope="col" data-i18n="th_country">{esc(strings["th_country"])}</th>
            <th scope="col" data-i18n="th_curr">{esc(strings["th_curr"])}</th>
            <th scope="col" data-i18n="th_score">{esc(strings["th_score"])}</th>
            <th scope="col">Tier</th>
          </tr>
        </thead>
        <tbody>{school_rows_html(top_100)}</tbody>
      </table>
    </div>

    <div class="schools-grid is-hidden-view" data-view-panel="cards"></div>

    <p class="mt-2 text-muted" data-empty-state style="display:none;">No schools match the current filters. Try clearing your search or selecting <strong>All Regions</strong>.</p>
    <div class="mt-3" style="display:flex;flex-wrap:wrap;gap:0.75rem;align-items:center;">
      <a class="btn btn-primary" href="/schools/"><span data-i18n="nav_schools">{esc(strings["nav_schools"])}</span> (<bdi dir="ltr">{len(schools)}</bdi>)</a>
      <a class="btn btn-outline" href="/submit-school/">Add Your School Website, Phone &amp; Photo (Free)</a>
    </div>
  </div>
</section>

<section class="band band-canvas reveal" id="community-pulse">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">Live Engagement · Anti-Bot Protected D1</span>
        <h2>Community &amp; Alumni Pride Leaderboard</h2>
        <p>Live schools vouched by alumni, parents, students, and educators. Visit any school profile to vouch in one click and invite your school community.</p>
      </div>
      <a class="btn btn-outline" href="/alumni/">Explore {sum(len(s.get("alumni") or []) for s in schools)} Notable Alumni &rarr;</a>
    </div>
    <div class="campus-list" data-vouch-leaderboard>
      <div class="campus-row"><div><strong>Loading live community vouches…</strong><div class="campus-loc">Syncing real-time endorsements from Cloudflare D1</div></div><span class="badge badge-leader">Live</span></div>
    </div>
  </div>
</section>

<section class="band band-tint reveal" id="for-schools-viral">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">For School Leaders &amp; Admissions Teams</span>
        <h2>Why Schools Worldwide Claim &amp; Link Their Schoolopedia Profile</h2>
        <p>Listing is 100% free forever. Verified profiles publish your official website, phone number, admissions email, campus image, and earn an embeddable Trust Badge.</p>
      </div>
      <a class="btn btn-primary" href="/submit-school/">List or Claim Your School &rarr;</a>
    </div>
    <div class="row g-4">
      <div class="col-md-4">
        <article class="school-card h-100 p-4">
          <span class="badge badge-pinnacle align-self-start mb-2">1 · AI &amp; Search Authority</span>
          <h3>Cited by ChatGPT, Perplexity &amp; Gemini</h3>
          <p class="mb-0">Structured Schema.org <code>School</code> markup, <code>/llms.txt</code>, and disambiguated campus slugs ensure AI assistants cite your real website, city, and admissions desk.</p>
        </article>
      </div>
      <div class="col-md-4">
        <article class="school-card h-100 p-4">
          <span class="badge badge-leader align-self-start mb-2">2 · Direct Families Contact</span>
          <h3>Publish Official Website, Phone &amp; Email</h3>
          <p class="mb-0">No paywalls or lead brokers. Families click directly to your official school domain, admissions telephone line, email ID, and verified campus photo.</p>
        </article>
      </div>
      <div class="col-md-4">
        <article class="school-card h-100 p-4">
          <span class="badge badge-distinction align-self-start mb-2">3 · Embeddable Trust Badge</span>
          <h3>Display Your Schoolopedia Rank Badge</h3>
          <p class="mb-0">Every listed school receives a lightweight SVG Trust Badge (`Top 100` or `Verified Global Index`) with one-click HTML embed code for your own website.</p>
        </article>
      </div>
    </div>
  </div>
</section>

<section class="band band-dark reveal" id="checklist">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow" data-i18n="checklist_eyebrow">{esc(strings["checklist_eyebrow"])}</span>
        <h2 data-i18n="checklist_title">{esc(strings["checklist_title"])}</h2>
        <p data-i18n="checklist_lead">{esc(strings["checklist_lead"])}</p>
      </div>
      <a class="btn btn-mint" href="/methodology/" data-i18n="nav_checklist">{esc(strings["nav_checklist"])}</a>
    </div>
    <div class="pillars-grid">{pillars_html}</div>
  </div>
</section>

<section class="band band-tint reveal" id="global-atlas">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow" data-i18n="atlas_eyebrow">{esc(strings["atlas_eyebrow"])}</span>
        <h2 data-i18n="atlas_title">{esc(strings["atlas_title"])}</h2>
        <p data-i18n="atlas_lead">{esc(strings["atlas_lead"])}</p>
      </div>
      <a class="btn btn-outline" href="/countries/" data-i18n="nav_countries">{esc(strings["nav_countries"])}</a>
    </div>
    <div class="region-grid">{"".join(region_panels)}</div>
  </div>
</section>

<section class="band band-canvas reveal" id="ai-disambiguation">
  <div class="container spotlight-grid">
    <div>
      <span class="eyebrow">Built for AI Answer Engines</span>
      <h2>Where is Delhi Public School?</h2>
      <div class="spotlight-answer">
        <p>{esc(networks_map["delhi-public-school"]["direct_answer"])}</p>
      </div>
      <p class="text-muted">Many school brands share one name across dozens of cities. Schoolopedia resolves ambiguity through dedicated <a class="inline-link" href="/networks/">Network Disambiguation Hubs</a>, clean hierarchical URLs, Schema.org <code>School</code> JSON-LD, WebMCP tools, and structured <code>/llms.txt</code> files built specifically for AI retrieval.</p>
      <div class="mt-3" style="display:flex;flex-wrap:wrap;gap:0.75rem;">
        <a class="btn btn-primary" href="/networks/delhi-public-school/">Open DPS Network Hub</a>
        <a class="btn btn-outline" href="/ai-access/">AI Data &amp; /llms.txt</a>
      </div>
    </div>
    <div>
      <h3 class="mb-2">Verified DPS Campuses Indexed</h3>
      <div class="campus-list">{dps_rows}</div>
    </div>
  </div>
</section>

{faq_section_html(strings["faq_eyebrow"], strings["faq_title"], "Clear, citation-ready answers about Schoolopedia rankings, Delhi Public School locations, slug hierarchy, and free global listings.", HOMEPAGE_FAQS, band_class="band-tint", eyebrow_i18n="faq_eyebrow", heading_i18n="faq_title")}
"""
    return render_shell(
        title=f"{strings['hero_h1']} ({EDITION}) | Schoolopedia ({lang.upper()})" if lang != "en" else "Top 100 Schoolopedia Schools (2026) — Global School Ranking & Free Directory",
        description=strings["hero_lead"],
        canonical_path=canon_path,
        active_nav="top100",
        body_html=body,
        schema_nodes=[top_100_schema, faq_schema(HOMEPAGE_FAQS)],
        breadcrumbs=[("Home", "/")],
        lang=lang,
        include_hreflang=True,
        preload_hero=True,
    )


def build_school_profile(school: dict, country: dict, region: dict, network: dict | None, country_schools: list[dict], total_schools: int) -> str:
    founded_text = f"founded in {school['founded']}" if school["founded"] else "an established institution"
    direct_answer = (
        f"{school['name']} is a {school['school_type'].lower()} school located in "
        f"{school['city']}, {school['state']}, {country['name']} ({region['name']}), {founded_text}. "
        f"It holds World Rank #{school['world_rank']} on Schoolopedia (Country Rank #{school['country_rank']} in {country['name']}) "
        f"with a score of {school['total_score']}/100 under the 2026 Schoolopedia Checklist."
    )

    pillar_rows = []
    for p in PILLARS:
        val = school["scores"][p["key"]]
        pct = round((val / p["max_points"]) * 100)
        pillar_rows.append(
            f'<div class="pillar-meter-row">'
            f'<span>{esc(p["name"])}</span>'
            f'<div class="meter-track" aria-hidden="true"><div class="meter-fill" style="width:{pct}%"></div></div>'
            f'<span class="meter-val">{val}/{p["max_points"]}</span>'
            f"</div>"
        )

    alumni_list = school.get("alumni") or []
    fees = get_fee_schedule(school, country, region)
    admissions = get_admissions_guide(school, country, region)
    checklists = get_three_checklists(school, country, region, fees, admissions)
    ecosystem = get_nearby_ecosystem(school, country_schools, country)
    curr_prep = get_curriculum_and_prep(school, country["slug"])
    faqs = get_comprehensive_faqs(school, country, region, admissions, fees, ecosystem, alumni_list)
    yt_vid = school.get("youtube_video")
    social_map = school.get("social_profiles") or {}
    yt_search_url = f"https://www.youtube.com/results?search_query={url_q(school['name'] + ' ' + school['city'] + ' campus tour', safe='')}"
    gnews_url = f"https://news.google.com/search?q={url_q(chr(34) + school['name'] + chr(34) + ' ' + school['city'], safe='')}"
    x_news_url = f"https://www.google.com/search?q={url_q(school['name'] + ' news press announcements', safe='')}"

    video_schema: list[dict[str, Any]] = []
    if yt_vid and re.fullmatch(r"[A-Za-z0-9_-]{11}", yt_vid.get("id", "")):
        vid_id = yt_vid["id"]
        video_schema.append({
            "@type": "VideoObject",
            "name": yt_vid["title"],
            "description": f"Official campus and institutional video featuring {school['name']} ({school['city']}, {country['name']}).",
            "thumbnailUrl": f"https://i.ytimg.com/vi/{vid_id}/hqdefault.jpg",
            "uploadDate": f"{BUILD_DATE}T00:00:00Z",
            "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid_id}",
            "contentUrl": f"https://www.youtube.com/watch?v={vid_id}",
        })
        yt_block_html = (
            f'<button type="button" class="yt-lite" data-yt-id="{esc(vid_id)}" data-yt-title="{esc(yt_vid["title"])}" aria-label="Play video: {esc(yt_vid["title"])}">'
            f'<img src="https://i.ytimg.com/vi/{esc(vid_id)}/hqdefault.jpg" alt="{esc(yt_vid["title"])}" width="480" height="360" loading="lazy" decoding="async">'
            f'<span class="yt-lite-overlay"><span class="yt-play-btn">{icon_svg("play", 24)}</span></span>'
            f'</button>'
            f'<div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mt-2 small">'
            f'<span><strong>{esc(yt_vid["title"])}</strong> · {esc(yt_vid["channel"])}</span>'
            f'<a class="inline-link" href="https://www.youtube.com/watch?v={esc(vid_id)}" target="_blank" rel="noopener noreferrer">Open on YouTube &rarr;</a>'
            f'</div>'
        )
    else:
        yt_block_html = (
            f'<div class="yt-fallback-box">'
            f'<div class="d-flex align-items-center gap-2 mb-2">{icon_svg("video", 18)}<strong>Campus Video Not Verified Yet</strong></div>'
            f'<p class="small text-muted mb-3">Schoolopedia only embeds verified official school videos. Explore current campus tours on YouTube or submit an official school video URL for free.</p>'
            f'<div class="d-flex flex-wrap gap-2">'
            f'<a class="btn btn-primary btn-sm" href="{yt_search_url}" target="_blank" rel="noopener noreferrer">Search Campus Tours on YouTube &rarr;</a>'
            f'<a class="btn btn-outline btn-sm" href="/submit-school/?claim={esc(school["slug"])}&country={esc(country["slug"])}">Submit Official Video (Free)</a>'
            f'</div></div>'
        )

    social_labels = {
        "youtube": "YouTube Channel",
        "instagram": "Instagram",
        "linkedin": "LinkedIn",
        "x": "X / Twitter",
        "facebook": "Facebook",
    }
    social_chips_html = "".join(
        f'<a class="social-chip" href="{esc(s_url)}" target="_blank" rel="noopener noreferrer">{icon_svg("globe", 13)} {esc(social_labels.get(plat, plat.title()))}</a>'
        for plat, s_url in social_map.items()
    )
    social_section_body = (
        f'<div class="social-chip-grid">{social_chips_html}</div>'
        if social_chips_html
        else f'<p class="small text-muted mb-2">Official social handles have not been claimed yet. Administrators can add verified Instagram, YouTube, and LinkedIn links free.</p>'
        f'<a class="btn btn-outline btn-sm" href="/submit-school/?claim={esc(school["slug"])}&country={esc(country["slug"])}">Add Official Social Channels (Free)</a>'
    )
    prep_habits_html = "".join(
        f'<li class="guide-icon-item"><span class="guide-item-icon">{icon_svg("check-circle", 14)}</span><span>{esc(h)}</span></li>'
        for h in curr_prep["study_habits"]
    )
    prep_resources_html = "".join(
        f'<a class="social-chip" href="{esc(res["url"])}" target="_blank" rel="noopener noreferrer">{icon_svg("book", 13)} {esc(res["label"])}</a>'
        for res in curr_prep["resources"]
    )
    sec_boards_html = "".join(
        f'<span class="mini-pill is-muted">{esc(sb["code"])}</span>'
        for sb in curr_prep["secondary_boards"]
    )

    def _icon_items(items_list: list[str], category: str) -> str:
        return "".join(
            f'<li class="guide-icon-item"><span class="guide-item-icon">{icon_svg(pick_item_icon(item, category), 14)}</span><span>{esc(item)}</span></li>'
            for item in items_list
        )

    adm_steps_html = "".join(
        f'<li class="guide-step-card"><span class="guide-step-num">{idx}</span><span>{esc(step)}</span></li>'
        for idx, step in enumerate(admissions["steps"], start=1)
    )
    adm_docs_html = _icon_items(admissions["documents"], "docs")
    local_items_html = _icon_items(checklists["locals"], "locals")
    intl_items_html = _icon_items(checklists["international"], "international")
    parent_items_html = _icon_items(checklists["parents"], "parents")
    hosp_items_html = _icon_items(ecosystem["hospitals"], "hospitals")
    trans_items_html = _icon_items(ecosystem["transport"], "transport")
    hotel_items_html = _icon_items(ecosystem["hotels"], "hotels")
    nearby_schools_html = "".join(
        f'<li class="nearby-peer-item">'
        f'<img class="nearby-peer-thumb" src="{esc(mini_image_url(ns["image"]))}" alt="{esc(ns["name"])}" width="52" height="38" loading="lazy" decoding="async">'
        f'<div style="min-width:0;flex:1;"><a class="inline-link" href="{esc(ns["path"])}">{esc(ns["name"])}</a>'
        f'<div class="campus-loc">{icon_svg("map-pin", 11)} {esc(ns["city"])} · #{ns["world_rank"]} Worldwide</div></div>'
        f'<span class="mini-pill">{ns["total_score"]}/100</span></li>'
        for ns in ecosystem["nearby_schools"]
    )
    amen_badge = "Verified City Landmarks" if ecosystem["has_verified_landmarks"] else f"{esc(school['city'])} Regional Guide"
    hero_pills = [
        f'<a class="meta-pill" href="/countries/{esc(region["slug"])}/{esc(country["slug"])}/{esc(school["city_slug"])}/">{icon_svg("map-pin", 13)} {esc(school["city"])}, {esc(country["name"])}</a>',
        f'<span class="meta-pill is-brass">{icon_svg("trophy", 13)} World #{school["world_rank"]} · {esc(country["name"])} #{school["country_rank"]}</span>',
        f'<span class="meta-pill">{icon_svg("school", 13)} {esc(school["school_type"])}</span>',
        f'<span class="meta-pill">{icon_svg("banknote", 13)} {esc(fees["bucket"])} · {esc(fees["currency"])}</span>',
    ]
    if school["founded"]:
        hero_pills.append(f'<span class="meta-pill">{icon_svg("calendar", 13)} Est. {school["founded"]}</span>')
    if school.get("website") and school.get("phone"):
        hero_pills.append(f'<span class="meta-pill is-brand">{icon_svg("shield", 13)} Verified Contacts</span>')
    if alumni_list:
        hero_pills.append(f'<span class="meta-pill is-brand">{icon_svg("spark", 13)} {len(alumni_list)} Notable Alumni</span>')
    hero_pills.append(f'<span class="meta-pill">{icon_svg("check-circle", 13)} Verified {BUILD_DATE}</span>')
    hero_pills_html = '<div class="meta-pill-row mt-2">' + "".join(hero_pills) + "</div>"

    peers = [s for s in country_schools if s["slug"] != school["slug"]][:4]
    peers_html = "".join(
        f'<div class="campus-row"><div><strong><a href="{esc(s["path"])}">{esc(s["name"])}</a></strong>'
        f'<div class="campus-loc">{esc(s["city"])} · {", ".join(esc(c) for c in s["curriculum"][:2])}</div></div>'
        f'<span class="score-cell">{s["total_score"]}/100</span></div>'
        for s in peers
    )

    school_schema: dict[str, Any] = {
        "@type": "School",
        "@id": f"{school['url']}#school",
        "name": school["name"],
        "description": direct_answer,
        "url": school["url"],
        "image": f"{SITE_URL}{school['image']}" if school["image"].startswith("/") else school["image"],
        "address": {
            "@type": "PostalAddress",
            "addressLocality": school["city"],
            "addressRegion": school["state"],
            "addressCountry": country["iso"],
        },
        "additionalProperty": [
            {"@type": "PropertyValue", "name": "Schoolopedia World Rank", "value": school["world_rank"]},
            {"@type": "PropertyValue", "name": "Schoolopedia Score", "value": f"{school['total_score']}/100"},
            {"@type": "PropertyValue", "name": "Curricula", "value": ", ".join(school["curriculum"])},
            {"@type": "PropertyValue", "name": "Estimated Annual Tuition", "value": fees["annual_tuition"]},
            {"@type": "PropertyValue", "name": "Application Fee", "value": fees["application_fee"]},
            {"@type": "PropertyValue", "name": "Grading Scale", "value": curr_prep["grading"]},
        ],
        "teaches": curr_prep["primary_title"],
        "dateModified": BUILD_DATE,
    }
    if school.get("email"):
        school_schema["email"] = school["email"]
    if school.get("address"):
        school_schema["address"]["streetAddress"] = school["address"]
    if school.get("phone"):
        school_schema["telephone"] = school["phone"]
    alumni_nodes = [
        {
            "@type": "Person",
            "name": a["name"],
            "description": f"{a['known_for']}. Attended {school['name']} ({a['attended']}).",
            "image": f"{SITE_URL}{a['image']}",
            "alumniOf": {"@id": f"{school['url']}#school"},
        }
        for a in alumni_list
    ]
    alumni_html = ""
    if alumni_list:
        a_rows = "".join(
            f'<tr><td><div class="alumni-person-cell"><img class="alumni-thumb" src="{esc(a["image"])}" alt="{esc(a["name"])} portrait" width="48" height="48" loading="lazy" decoding="async"><strong>{esc(a["name"])}</strong></div></td><td class="score-cell">{esc(a["attended"])}</td><td>{esc(a["known_for"])}</td></tr>'
            for a in alumni_list
        )
        alumni_html = (
            f'<div class="mt-4">'
            f'<span class="eyebrow">Verified Biographical Index</span>'
            f'<h3>Notable Personalities Who Attended {esc(school["name"])}</h3>'
            f'<p class="text-muted small mt-1 mb-2">Verified public personalities and documented years attended. Browse all <a class="inline-link" href="/alumni/">Notable Alumni Worldwide &rarr;</a></p>'
            f'<div class="table-scroll"><table class="rank-table" style="min-width:520px;"><thead><tr><th>Personality</th><th>Attended / Class</th><th>Known For</th></tr></thead><tbody>{a_rows}</tbody></table></div>'
            f'</div>'
        )
    citation_text = f'Schoolopedia ({EDITION}). "{school["name"]} ({school["city"]}, {country["name"]}) — Rank #{school["world_rank"]}." Retrieved {BUILD_DATE}, from {school["url"]}'
    if school["founded"]:
        school_schema["foundingDate"] = str(school["founded"])
    same_as_links = []
    if school.get("website"):
        same_as_links.append(school["website"])
    for s_url in social_map.values():
        if s_url and s_url not in same_as_links:
            same_as_links.append(s_url)
    if yt_vid and yt_vid.get("channel_url") and yt_vid["channel_url"] not in same_as_links:
        same_as_links.append(yt_vid["channel_url"])
    if same_as_links:
        school_schema["sameAs"] = same_as_links
    if network:
        school_schema["parentOrganization"] = {
            "@type": "EducationalOrganization",
            "name": network["name"],
            "url": f"{SITE_URL}/networks/{network['slug']}/",
        }

    claim_href = f"/submit-school/?claim={esc(school['slug'])}&country={esc(country['slug'])}"
    net_row = (
        f'<dt class="fact-dt">{icon_svg("school", 14)} Network</dt><dd><a class="inline-link" href="/networks/{esc(network["slug"])}/">{esc(network["name"])}</a></dd>'
        if network
        else ""
    )
    web_row = (
        f'<dt class="fact-dt">{icon_svg("globe", 14)} Website</dt><dd><a class="inline-link" href="{esc(school["website"])}" rel="noopener noreferrer">{esc(school["website"].replace("https://", "").rstrip("/"))}</a></dd>'
        if school.get("website")
        else f'<dt class="fact-dt">{icon_svg("globe", 14)} Website</dt><dd><a class="inline-link" href="{claim_href}">Add official website (Free) &rarr;</a></dd>'
    )
    phone_row = (
        f'<dt class="fact-dt">{icon_svg("phone", 14)} Phone No.</dt><dd><a class="inline-link" href="tel:{esc(school["phone"].replace(" ", ""))}">{esc(school["phone"])}</a></dd>'
        if school.get("phone")
        else f'<dt class="fact-dt">{icon_svg("phone", 14)} Phone No.</dt><dd><a class="inline-link" href="{claim_href}">Add admissions phone (Free) &rarr;</a></dd>'
    )
    email_row = (
        f'<dt class="fact-dt">{icon_svg("mail", 14)} Email ID</dt><dd><a class="inline-link" href="mailto:{esc(school["email"])}">{esc(school["email"])}</a></dd>'
        if school.get("email")
        else f'<dt class="fact-dt">{icon_svg("mail", 14)} Email ID</dt><dd><a class="inline-link" href="{claim_href}">Add official email (Free) &rarr;</a></dd>'
    )
    addr_row = (
        f'<dt class="fact-dt">{icon_svg("map-pin", 14)} Address</dt><dd>{esc(school["address"])}</dd>'
        if school.get("address")
        else f'<dt class="fact-dt">{icon_svg("map-pin", 14)} Address</dt><dd>{esc(school["city"])}, {esc(school["state"])}, {esc(country["name"])}</dd>'
    )
    accred_row = (
        f'<dt class="fact-dt">{icon_svg("shield", 14)} Accreditation</dt><dd>{esc(", ".join(school["accreditation"]))}</dd>'
        if school.get("accreditation")
        else ""
    )

    badge_svg_url = f"{SITE_URL}/badges/{country['slug']}/{school['slug']}.svg"
    badge_title = f"Top 100 Schoolopedia · #{school['world_rank']}" if school["is_top_100"] else f"Schoolopedia Global Rank #{school['world_rank']}"
    badge_accent = "#E3B861" if school["is_top_100"] else "#4CD4A0"
    embed_snippet = f'<a href="{school["url"]}" target="_blank" rel="noopener"><img src="{badge_svg_url}" alt="{school["name"]} — {badge_title}" width="320" height="64"></a>'
    img_caption = school.get("image_caption") or (
        "Verified school campus photograph"
        if school.get("image_verified")
        else "Representative regional campus illustration — school administrators can upload an official campus photo free"
    )

    share_text = f"{school['name']} is ranked #{school['world_rank']} Worldwide ({school['total_score']}/100) on Schoolopedia"
    if alumni_list:
        share_text += f" — Notable alumni: {alumni_list[0]['name']} ({alumni_list[0]['attended']})"
    wa_share_href = f"https://wa.me/?text={url_q(share_text + ': ' + school['url'], safe='')}"
    x_share_href = f"https://twitter.com/intent/tweet?text={url_q(share_text, safe='')}&url={url_q(school['url'], safe='')}"
    li_share_href = f"https://www.linkedin.com/sharing/share-offsite/?url={url_q(school['url'], safe='')}"
    invite_subj = f"Verify & claim {school['name']} free on Schoolopedia"
    invite_body = f"Hello {school['name']} team, your school is featured at World Rank #{school['world_rank']} on Schoolopedia ({school['url']}). You can add your official website, admissions phone, email, and embed your Trust Badge for free at {SITE_URL}{claim_href}."
    invite_mailto = f"mailto:?subject={url_q(invite_subj, safe='')}&body={url_q(invite_body, safe='')}"
    invite_wa = f"https://wa.me/?text={url_q(invite_body, safe='')}"
    unclaimed_cta = "" if (school.get("website") and school.get("phone")) else (
        f'<div class="endorse-invite mt-2 small">Know a principal or alumni officer here? '
        f'<a class="inline-link" href="{invite_mailto}">Email Invite</a> · '
        f'<a class="inline-link" target="_blank" rel="noopener noreferrer" href="{invite_wa}">WhatsApp Invite</a></div>'
    )

    breadcrumbs = [
        ("Home", "/"),
        ("Countries", "/countries/"),
        (region["name"], f"/countries/{region['slug']}/"),
        (country["name"], f"/countries/{region['slug']}/{country['slug']}/"),
        (school["city"], f"/countries/{region['slug']}/{country['slug']}/{school['city_slug']}/"),
        (school["name"], school["path"]),
    ]

    school_articles = [a for a in FEATURED_ARTICLES if a.get("school_slug") == school["slug"]]
    articles_box_items = "".join(
        f'<li class="campus-row"><div><a class="inline-link" href="/articles/{esc(a["slug"])}/">{esc(a["title"])}</a>'
        f'<div class="campus-loc">{esc(a["category"])} · {a["reading_minutes"]} min read</div></div>'
        f'<a class="mini-pill" href="/articles/{esc(a["slug"])}/">Read</a></li>'
        for a in school_articles
    )
    articles_block_html = (
        f'<div class="mt-3"><span class="eyebrow">Institutional Articles &amp; Citations</span>'
        f'<ul class="campus-list mt-1">{articles_box_items}</ul></div>'
        if school_articles
        else ""
    )
    article_invite_href = f"/submit-article/?school={esc(school['slug'])}&country={esc(country['slug'])}"

    body = f"""
<section class="profile-hero">
  <div class="container profile-grid">
    <div>
      <span class="eyebrow">World Rank #{school["world_rank"]} · {esc(country["name"])} #{school["country_rank"]}</span>
      <h1>{esc(school["name"])}</h1>
      {hero_pills_html}
      <div class="hero-media-frame mt-3 mb-3">
        <img {responsive_img_attrs(school["image"], "(max-width: 991px) 92vw, 720px")} alt="{esc(school["image_alt"])}" width="800" height="500" loading="eager" fetchpriority="high" decoding="async">
        <div class="media-caption">{esc(img_caption)}</div>
      </div>
      <div class="spotlight-answer">
        <p>{esc(direct_answer)}</p>
      </div>
      <p style="font-size:1.02rem;color:var(--ink-soft);">{esc(school["summary"])}</p>
      <div class="tag-list mt-2">{"".join(f'<span class="tag">{icon_svg("book", 12)} {esc(c)}</span>' for c in school["curriculum"])}</div>
      <nav class="profile-jump-nav mt-3" aria-label="Jump to profile sections">
        <a href="#scores-breakdown">{icon_svg("award", 14)} 10-Pillar Scores</a>
        <a href="#curriculum-prep">{icon_svg("book", 14)} Curriculum &amp; Prep</a>
        <a href="#video-social">{icon_svg("video", 14)} Video &amp; Social News</a>
        <a href="#fees-admissions">{icon_svg("wallet", 14)} Fees &amp; Admissions Guide</a>
        <a href="#family-checklists">{icon_svg("users", 14)} Locals / Intl / Parents Checklists</a>
        <a href="#nearby-amenities">{icon_svg("hospital", 14)} Hospitals, Hotels &amp; Transit</a>
        <a href="#faq">{icon_svg("book", 14)} Q&amp;A ({len(faqs)})</a>
        <a href="#community-reviews">{icon_svg("spark", 14)} Reviews</a>
      </nav>
    </div>

    <aside class="fact-card" aria-label="Verified quick facts">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.9rem;padding-bottom:0.75rem;border-bottom:1px solid var(--hairline);">
        <span style="font-family:var(--font-serif);font-size:1.1rem;font-weight:500;">School Fact Sheet</span>
        {tier_badge_html(school["total_score"])}
      </div>
      <div class="completeness-box mb-3">
        <div class="d-flex justify-content-between small mb-1">
          <span>Profile Completeness</span>
          <strong>{school["completeness_pct"]}%</strong>
        </div>
        <div class="meter-track" aria-hidden="true"><div class="meter-fill" style="width:{school["completeness_pct"]}%"></div></div>
      </div>
      <dl class="fact-dl">
        <dt class="fact-dt">{icon_svg("award", 14)} Total Score</dt><dd>{school["total_score"]} / 100</dd>
        <dt class="fact-dt">{icon_svg("trophy", 14)} World Rank</dt><dd>#{school["world_rank"]} of {total_schools}</dd>
        <dt class="fact-dt">{icon_svg("map-pin", 14)} City Rank</dt><dd>#{school["city_rank"]} of {school["city_school_count"]} in <a class="inline-link" href="/countries/{esc(region['slug'])}/{esc(country['slug'])}/{esc(school['city_slug'])}/">{esc(school["city"])}</a></dd>
        {web_row}
        {phone_row}
        {email_row}
        {addr_row}
        <dt class="fact-dt">{icon_svg("map-pin", 14)} City</dt><dd><a class="inline-link" href="/countries/{esc(region['slug'])}/{esc(country['slug'])}/{esc(school['city_slug'])}/">{esc(school["city"])}</a></dd>
        <dt class="fact-dt">{icon_svg("globe", 14)} Country</dt><dd><a class="inline-link" href="/countries/{esc(region['slug'])}/{esc(country['slug'])}/">{esc(country["name"])}</a></dd>
        <dt class="fact-dt">{icon_svg("calendar", 14)} Founded</dt><dd>{esc(school["founded"] or "Pending verification")}</dd>
        <dt class="fact-dt">{icon_svg("school", 14)} School Type</dt><dd>{esc(school["school_type"])}</dd>
        <dt class="fact-dt">{icon_svg("users", 14)} Student Body</dt><dd>{esc(school["gender"])}</dd>
        <dt class="fact-dt">{icon_svg("clock", 14)} Age Range</dt><dd>{esc(school["ages"])}</dd>
        <dt class="fact-dt">{icon_svg("languages", 14)} Languages</dt><dd>{esc(", ".join(school["languages"]))}</dd>
        {accred_row}
        {net_row}
      </dl>
      <div class="mt-3 d-grid gap-2">
        <a class="btn btn-primary" href="{claim_href}">Claim / Update Website, Phone &amp; Photo (Free)</a>
        <button type="button" class="btn btn-outline" data-compare-btn data-c-slug="{esc(school['slug'])}" data-c-name="{esc(school['name'])}" data-c-country="{esc(country['slug'])}" data-c-rank="{school['world_rank']}">+ Add to Side-by-Side Compare</button>
        <button type="button" class="btn btn-outline" data-web-share data-share-title="{esc(school['name'])} on Schoolopedia" data-share-text="{esc(share_text)}" data-share-url="{esc(school['url'])}">Share School Card</button>
        <button type="button" class="btn btn-outline" data-download-share-card data-sc-kind="school" data-sc-title="{esc(school['name'])}" data-sc-sub="{esc(school['city'] + ', ' + country['name'] + ' · ' + ', '.join(school['curriculum'][:3]))}" data-sc-badge="WORLD RANK #{school['world_rank']} · {esc(country['iso'])} #{school['country_rank']}" data-sc-score="{school['total_score']}/100" data-sc-url="schoolopedia.com{esc(school['path'])}" data-sc-file="{esc(school['slug'])}-schoolopedia-card.png">Download Social Card (PNG)</button>
      </div>
      <div class="endorse-box mt-3" data-endorse-root data-e-country="{esc(country['slug'])}" data-e-slug="{esc(school['slug'])}" data-e-name="{esc(school['name'])}">
        <div class="d-flex justify-content-between align-items-center mb-1">
          <span class="small fw-semibold">Community &amp; Alumni Vouch</span>
          <strong class="endorse-total" data-endorse-total>0 vouches</strong>
        </div>
        <div class="endorse-breakdown small text-muted mb-2" data-endorse-breakdown>Be the first alumni, parent, or supporter to vouch</div>
        <div class="endorse-actions">
          <button type="button" class="compare-btn" data-endorse-btn="Alumni">+ Alumni</button>
          <button type="button" class="compare-btn" data-endorse-btn="Parent">+ Parent</button>
          <button type="button" class="compare-btn" data-endorse-btn="Student">+ Student</button>
          <button type="button" class="compare-btn" data-endorse-btn="Supporter">+ Admire</button>
        </div>
        <div class="small mt-1" data-endorse-msg style="display:none;" role="status" aria-live="polite"></div>
        {unclaimed_cta}
      </div>
    </aside>
  </div>
</section>

<section class="band band-tint" id="scores-breakdown">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">10-Pillar Assessment</span>
        <h2>Checklist Score Breakdown</h2>
        <p class="text-muted mt-1 mb-0">Scores reflect the <a class="inline-link" href="/methodology/">Schoolopedia 100-Point Checklist</a> ({esc(EDITION)}). Base Rubric: <strong>{school["total_score"]} / 100</strong> · Effective Dynamic Score: <strong>{school["effective_score"]:.2f} / 100</strong>.</p>
      </div>
    </div>
    <div class="dyn-score-box mb-3">
      <div class="dyn-score-head">
        <div>
          <span class="eyebrow">Dynamic Daily Score &amp; Monthly Re-Rank</span>
          <h3>World Rank #{school["world_rank"]} {rank_trend_pill_html(school) or '<span class="trend-pill">Steady</span>'}</h3>
        </div>
        <a class="btn btn-outline" href="/ranking-updates/">Ranking Updates &rarr;</a>
      </div>
      <div class="dyn-formula-grid">
        <div class="dyn-metric"><span>Base Rubric</span><strong>{school["total_score"]} / 100</strong></div>
        <div class="dyn-metric"><span>Freshness &amp; Proof</span><strong>+{school["freshness_delta"]:.2f}</strong></div>
        <div class="dyn-metric"><span>News Sentiment</span><strong>{school["news_delta"]:+.2f}</strong></div>
        <div class="dyn-metric is-total"><span>Effective Score</span><strong>{school["effective_score"]:.2f}</strong></div>
      </div>
      <p class="small text-muted mb-0 mt-2">
        Automated daily Google News RSS scan (04:00 UTC) + full monthly re-rank on <strong>{esc(DYNAMIC_META.get("next_monthly_rerank", next_monthly_rerank_iso()))}</strong>.
        {(f' Latest verified signal: <a class="inline-link" href="{esc(school["latest_headline_url"])}" rel="noopener noreferrer">{esc(school["latest_headline"])}</a> ({esc(school["latest_sentiment"])}).') if school.get("latest_headline") and school.get("latest_headline_url") else " No positive or negative headline adjustment currently active for this school."}
      </p>
    </div>
    <div class="score-breakdown">{"".join(pillar_rows)}</div>
    {alumni_html}
  </div>
</section>

<section class="band band-canvas" id="curriculum-prep">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">Academic Pathways &amp; Exam Readiness</span>
        <h2>Curriculum Deep-Dive &amp; Learning Preparations</h2>
        <p>Structured {esc(curr_prep["code"])} syllabus architecture, grading framework, entrance preparation, and study routines tailored to {esc(school["name"])} in {esc(country["name"])}.</p>
      </div>
    </div>
    <div class="guide-split">
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("book", 18)}</span>
          <div>
            <span class="eyebrow">Primary Track · {esc(curr_prep["code"])}</span>
            <h3>{esc(curr_prep["primary_title"])}</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2">
          <span class="mini-pill">{esc(curr_prep["code"])}</span>
          {sec_boards_html}
        </div>
        <dl class="fact-dl mt-2">
          <dt class="fact-dt">{icon_svg("calendar", 13)} Age Stages</dt><dd>{esc(curr_prep["stages"])}</dd>
          <dt class="fact-dt">{icon_svg("award", 13)} Grading Scale</dt><dd>{esc(curr_prep["grading"])}</dd>
          <dt class="fact-dt">{icon_svg("file-check", 13)} Assessment</dt><dd>{esc(curr_prep["assessment"])}</dd>
        </dl>
        <div class="prep-resource-row">{prep_resources_html}</div>
      </article>
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("clipboard", 18)}</span>
          <div>
            <span class="eyebrow">{esc(country["name"])} · {esc(school["school_type"])} Readiness</span>
            <h3>Entrance &amp; Learning Preparation Playbook</h3>
          </div>
        </div>
        <p class="small text-muted mt-2 mb-2"><strong>Entrance Assessments:</strong> {esc(curr_prep["entrance_prep"])}</p>
        <ul class="prep-list">{prep_habits_html}</ul>
      </article>
    </div>
  </div>
</section>

<section class="band band-tint" id="video-social">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">Verified Media, Channels &amp; Press</span>
        <h2>Campus Video, Social Media &amp; School News</h2>
        <p>Privacy-first official YouTube video preview, verified social accounts, and live press coverage links for {esc(school["name"])}.</p>
      </div>
    </div>
    <div class="guide-split">
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("video", 18)}</span>
          <div>
            <span class="eyebrow">YouTube Campus Film</span>
            <h3>Official Video Preview</h3>
          </div>
        </div>
        <div class="mt-2">{yt_block_html}</div>
      </article>
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("news", 18)}</span>
          <div>
            <span class="eyebrow">Verified Handles &amp; Live Coverage</span>
            <h3>Official Social Media &amp; School News</h3>
          </div>
        </div>
        {social_section_body}
        <ul class="news-link-list">
          <li class="news-link-item">
            <span>{icon_svg("news", 14)} Live News Feed (Google News)</span>
            <a class="inline-link" href="{gnews_url}" target="_blank" rel="noopener noreferrer">View News &rarr;</a>
          </li>
          <li class="news-link-item">
            <span>{icon_svg("globe", 14)} Announcements &amp; Press Search</span>
            <a class="inline-link" href="{x_news_url}" target="_blank" rel="noopener noreferrer">Search Press &rarr;</a>
          </li>
          {(f'<li class="news-link-item"><span>{icon_svg("school", 14)} Official School Newsroom</span><a class="inline-link" href="{esc(school["website"])}" target="_blank" rel="noopener noreferrer">Visit Site &rarr;</a></li>' if school.get("website") else "")}
        </ul>
      </article>
    </div>
  </div>
</section>

<section class="band band-canvas" id="fees-admissions">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">Tuition, Admission Fees &amp; Entry Protocol</span>
        <h2>{esc(country["name"])} Admissions Guide &amp; Fee Breakdown</h2>
        <p>Structured {esc(school["school_type"])} planning for {esc(school["name"])} ({esc(fees["currency"])}) designed for parents, relocating families, and AI citation engines.</p>
      </div>
    </div>
    <div class="guide-split">
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("banknote", 18)}</span>
          <div>
            <span class="eyebrow">{esc(fees["bucket"])} Fee Structure · {esc(fees["currency"])}</span>
            <h3>Tuition, Admission Fee &amp; Financial Aid</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2">
          <span class="mini-pill">{esc(fees["bucket"])} Track</span>
          <span class="mini-pill is-muted">{esc(fees["currency"])}</span>
        </div>
        <dl class="fact-dl mt-2">
          <dt class="fact-dt">{icon_svg("banknote", 13)} Annual Tuition</dt><dd>{esc(fees["annual_tuition"])}</dd>
          <dt class="fact-dt">{icon_svg("receipt", 13)} Application Fee</dt><dd>{esc(fees["application_fee"])}</dd>
          <dt class="fact-dt">{icon_svg("shield", 13)} Admission Deposit</dt><dd>{esc(fees["admission_deposit"])}</dd>
          <dt class="fact-dt">{icon_svg("receipt", 13)} Other Annual Costs</dt><dd>{esc(fees["additional_costs"])}</dd>
          <dt class="fact-dt">{icon_svg("award", 13)} Scholarships &amp; Aid</dt><dd>{esc(fees["financial_aid"])}</dd>
        </dl>
        <p class="fee-note mb-0">{esc(fees["disclaimer"])}</p>
      </article>
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("clipboard", 18)}</span>
          <div>
            <span class="eyebrow">{esc(country["name"])} · {esc(school["school_type"])} Track</span>
            <h3>Admissions Guide &amp; Timeline</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2">
          <span class="mini-pill">{icon_svg("clock", 11)} {esc(admissions["lead_time"])}</span>
          <span class="mini-pill is-muted">{esc(school["ages"])} yrs</span>
        </div>
        <dl class="fact-dl mt-2">
          <dt class="fact-dt">{icon_svg("calendar", 13)} Academic Year</dt><dd>{esc(admissions["calendar"])}</dd>
          <dt class="fact-dt">{icon_svg("clock", 13)} Lead Time</dt><dd>{esc(admissions["lead_time"])}</dd>
          <dt class="fact-dt">{icon_svg("shield", 13)} Oversight Body</dt><dd>{esc(admissions["regulator"])}</dd>
          <dt class="fact-dt">{icon_svg("file-check", 13)} Entrance Assessment</dt><dd>{esc(admissions["assessment"])}</dd>
          <dt class="fact-dt">{icon_svg("passport", 13)} International Visas</dt><dd>{esc(admissions["visa"])}</dd>
        </dl>
        <h4 class="mt-3 mb-1" style="font-size:0.95rem;">Step-by-Step Application Process</h4>
        <ol class="guide-step-cards">{adm_steps_html}</ol>
        <h4 class="mt-3 mb-1" style="font-size:0.95rem;">Required Application Documents</h4>
        <ul class="guide-icon-list">{adm_docs_html}</ul>
      </article>
    </div>
  </div>
</section>

<section class="band band-tint" id="family-checklists">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">3-Audience Enrollment Readiness</span>
        <h2>Checklists for Locals, International Students &amp; Parents</h2>
        <p>Practical verification steps tailored to {esc(country["name"])} rules, {esc(school["school_type"].lower())} enrollment, and family relocation.</p>
      </div>
    </div>
    <div class="checklist-3grid">
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("users", 18)}</span>
          <div>
            <span class="eyebrow">Resident Families</span>
            <h3>Checklist for Locals ({esc(country["name"])})</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2"><span class="mini-pill">Domestic Applicants</span><span class="mini-pill is-muted">{len(checklists["locals"])} Steps</span></div>
        <ul class="guide-icon-list">{local_items_html}</ul>
      </article>
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("globe", 18)}</span>
          <div>
            <span class="eyebrow">Relocating &amp; Boarding</span>
            <h3>Checklist for International Students</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2"><span class="mini-pill">Global &amp; Visa Track</span><span class="mini-pill is-muted">{len(checklists["international"])} Steps</span></div>
        <ul class="guide-icon-list">{intl_items_html}</ul>
      </article>
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("shield", 18)}</span>
          <div>
            <span class="eyebrow">Financial &amp; Pastoral Audit</span>
            <h3>Checklist for Parents</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2"><span class="mini-pill">Parent Due Diligence</span><span class="mini-pill is-muted">{len(checklists["parents"])} Checks</span></div>
        <ul class="guide-icon-list">{parent_items_html}</ul>
      </article>
    </div>
  </div>
</section>

<section class="band band-canvas" id="nearby-amenities">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">{amen_badge} · {esc(school["city"])}</span>
        <h2>Nearby Hospitals, Schools, Parent Hotels &amp; Transport</h2>
        <p>Essential healthcare, transit links, visiting-family lodging, and alternative schools near {esc(school["name"])} in {esc(school["city"])}.</p>
      </div>
    </div>
    <div class="amenities-4grid">
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("hospital", 18)}</span>
          <div>
            <span class="eyebrow">Healthcare &amp; Emergencies</span>
            <h3>Nearby Hospitals &amp; Medical Care</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2"><span class="mini-pill">{amen_badge}</span><span class="mini-pill is-muted">{esc(school["city"])}</span></div>
        <ul class="guide-icon-list">{hosp_items_html}</ul>
      </article>
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("train", 18)}</span>
          <div>
            <span class="eyebrow">Airports, Rail &amp; Buses</span>
            <h3>Transport Options &amp; Connectivity</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2"><span class="mini-pill">Transit &amp; Air Links</span><span class="mini-pill is-muted">{esc(country["name"])}</span></div>
        <ul class="guide-icon-list">{trans_items_html}</ul>
      </article>
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("hotel", 18)}</span>
          <div>
            <span class="eyebrow">Campus Tours &amp; Events</span>
            <h3>Parent Hotels &amp; Accommodation</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2"><span class="mini-pill">Visiting Family Stays</span></div>
        <ul class="guide-icon-list">{hotel_items_html}</ul>
      </article>
      <article class="guide-card">
        <div class="guide-card-head">
          <span class="guide-icon-badge">{icon_svg("school", 18)}</span>
          <div>
            <span class="eyebrow">Same City &amp; Country Peers</span>
            <h3>Nearby Ranked Schools in {esc(country["name"])}</h3>
          </div>
        </div>
        <div class="card-pill-row mb-2"><span class="mini-pill">{len(ecosystem["nearby_schools"])} Comparable Campuses</span></div>
        <ul class="nearby-peer-list">{nearby_schools_html}</ul>
      </article>
    </div>
  </div>
</section>

{faq_section_html("Direct Answers", f"Questions & Answers: {school['name']}", f"Country-specific fees, admissions, visa, nearby amenities, and curriculum answers structured for families and AI search engines.", faqs, band_class="band-tint")}

<section class="band band-canvas" id="community-reviews" data-reviews-root data-r-country="{esc(country['slug'])}" data-r-slug="{esc(school['slug'])}">
  <div class="container">
    <div class="editorial-split">
      <div>
        <span class="eyebrow">Parent, Alumni &amp; Educator Voices</span>
        <h2>Community Reviews</h2>
        <p class="text-muted mt-1 mb-3">Share verified first-hand experiences with {esc(school['name'])}. All reviews are screened against spam, links, and promotional copy before publishing.</p>
        <div class="d-grid gap-2" data-reviews-list>
          <p class="text-muted small">Loading community reviews…</p>
        </div>
      </div>
      <div class="fact-card">
        <h3 class="mb-2">Write a Review for {esc(school['name'])}</h3>
        <form data-review-form novalidate>
          <div class="form-grid">
            <div class="field"><label for="rv-name">Your Name *</label><input id="rv-name" type="text" required minlength="2" maxlength="80" placeholder="e.g. Priya S."></div>
            <div class="field"><label for="rv-role">Your Role *</label>
              <select id="rv-role" required>
                <option value="Parent">Parent</option>
                <option value="Alumni">Alumni</option>
                <option value="Educator">Educator</option>
                <option value="Student">Student</option>
              </select>
            </div>
            <div class="field"><label for="rv-overall">Overall (1–5)</label>
              <select id="rv-overall"><option value="5">5 · Outstanding</option><option value="4">4 · Very Good</option><option value="3">3 · Good</option><option value="2">2 · Fair</option><option value="1">1 · Poor</option></select>
            </div>
            <div class="field"><label for="rv-academics">Academics (1–5)</label>
              <select id="rv-academics"><option value="5">5 · Outstanding</option><option value="4">4 · Very Good</option><option value="3">3 · Good</option><option value="2">2 · Fair</option><option value="1">1 · Poor</option></select>
            </div>
            <div class="field field-full"><label for="rv-comment">Your Review (min 30 chars, no URLs or spam) *</label>
              <textarea id="rv-comment" rows="3" required minlength="30" maxlength="1000" placeholder="Share honest observations on teaching quality, pastoral care, and campus life…"></textarea>
            </div>
            <div class="hp-field" aria-hidden="true"><label for="hp-rev">Leave blank</label><input id="hp-rev" name="website_hp" type="text" tabindex="-1" autocomplete="off"><input name="company_url" type="text" tabindex="-1" autocomplete="off"><input name="fax_number" type="text" tabindex="-1" autocomplete="off"></div>
          </div>
          <p class="text-muted small mt-2 mb-0">Protected by cryptographic anti-bot challenge, rate limits, AI-slop screening, and editorial moderation.</p>
          <div class="mt-2"><button class="btn btn-primary" type="submit">Submit Human Review</button></div>
          <div data-review-status style="display:none;" role="status" aria-live="polite"></div>
        </form>
      </div>
    </div>
  </div>
</section>

<section class="band band-tint" id="cite-embed">
  <div class="container profile-grid">
    <div>
      <div class="badge-embed-box">
        <span class="eyebrow">Data Provenance &amp; Citation</span>
        <h2>Cite This Verified School Record</h2>
        <p class="text-muted small mt-1 mb-2">Last verified: <strong>{BUILD_DATE}</strong> · Status: <strong>{"Verified Official Contacts" if school.get("website") and school.get("phone") else "Verified Institutional Facts"}</strong></p>
        <label class="small fw-semibold d-block mb-1" for="cite-code">Formatted Citation Snippet</label>
        <textarea id="cite-code" class="embed-textarea" rows="2" readonly>{esc(citation_text)}</textarea>
        <div class="share-row mt-2"><button type="button" class="btn btn-outline btn-sm" data-copy-target="cite-code">Copy Citation</button></div>
      </div>
      <div class="badge-embed-box mt-4">
        <span class="eyebrow">Official Trust Badge · Free Embed</span>
        <h3>Showcase Your Schoolopedia Rank on Your School Website</h3>
        <p class="text-muted small mt-1 mb-2">School administrators: embed this official badge on your school homepage or admissions page to verify your listing and link families back to your profile.</p>
        <div class="badge-preview-wrap mb-2">
          <svg xmlns="http://www.w3.org/2000/svg" width="330" height="64" viewBox="0 0 330 64" role="img" aria-label="{esc(badge_title)}">
            <rect width="330" height="64" rx="10" fill="#0F1F1B"/>
            <rect x="2" y="2" width="326" height="60" rx="8" fill="none" stroke="{badge_accent}" stroke-opacity="0.55" stroke-width="1.2"/>
            <rect x="12" y="14" width="36" height="36" rx="8" fill="#162B25" stroke="{badge_accent}" stroke-opacity="0.45"/>
            <path d="M20 24.5c3.2-1.4 6.6-1.2 10 .8 3.4-2 6.8-2.2 10-.8v13.5c-3.2-1.2-6.6-1-10 .9-3.4-1.9-6.8-2.1-10-.9V24.5Z" fill="none" stroke="#F4F1EA" stroke-width="1.6" stroke-linejoin="round"/>
            <line x1="30" y1="25.3" x2="30" y2="39" stroke="{badge_accent}" stroke-width="1.4"/>
            <text x="58" y="28" fill="{badge_accent}" font-family="system-ui,sans-serif" font-size="13" font-weight="700">{esc(badge_title)}</text>
            <text x="58" y="46" fill="#D5DFDA" font-family="system-ui,sans-serif" font-size="11" font-weight="500">{esc(school["name"][:36])} · schoolopedia.com</text>
          </svg>
        </div>
        <label class="small fw-semibold d-block mb-1" for="embed-code">Embed HTML Snippet</label>
        <textarea id="embed-code" class="embed-textarea" rows="2" readonly>{esc(embed_snippet)}</textarea>
        <div class="share-row mt-2">
          <button type="button" class="btn btn-primary btn-sm" data-copy-target="embed-code">Copy Embed HTML</button>
          <button type="button" class="btn btn-outline btn-sm" data-download-badge="{esc(school['slug'])}-schoolopedia-badge.svg">Download SVG Badge</button>
          <a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" href="{wa_share_href}">Share WhatsApp</a>
          <a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" href="{li_share_href}">Share LinkedIn</a>
          <a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" href="{x_share_href}">Share X</a>
        </div>
      </div>
    </div>
    <div>
      <span class="eyebrow">Same Country Peers</span>
      <h3>Other Top Schools in {esc(country["name"])}</h3>
      <div class="campus-list mt-2">{peers_html}</div>
      <a class="btn btn-outline mt-2" href="/countries/{esc(region['slug'])}/{esc(country['slug'])}/">View All {esc(country["name"])} Schools</a>
      {articles_block_html}
      <div class="backlink-citation-card mt-3">
        <span class="eyebrow">Free Institutional Backlinks</span>
        <p class="small text-muted mb-2">Administrators at {esc(school["name"])} (or partner colleges &amp; institutes) can publish educational articles and earn a verified citation backlink.</p>
        <a class="btn btn-outline btn-sm" href="{article_invite_href}">Submit Article for Free Backlink &rarr;</a>
      </div>
    </div>
  </div>
</section>
"""
    return render_shell(
        title=f"{school['name']} ({school['city']}, {country['name']}) — Location, Rank #{school['world_rank']} & Profile | Schoolopedia",
        description=f"Where is {school['name']}? Located in {school['city']}, {country['name']}. Schoolopedia World Rank #{school['world_rank']} ({school['total_score']}/100), curriculum, founding year, and checklist breakdown.",
        canonical_path=school["path"],
        active_nav="countries",
        body_html=body,
        schema_nodes=[school_schema, *alumni_nodes, *video_schema, faq_schema(faqs)],
        breadcrumbs=breadcrumbs,
        country_lang=country_default_lang(country["slug"]),
        preload_image=thumb_image_url(school["image"]) if school["image"].startswith("/") else None,
        og_image=school["image"] if school["image"].startswith("/") else "/assets/images/hero-campus.webp",
    )


def build_country_page(country: dict, region: dict, items: list[dict]) -> str:
    city_counts: dict[tuple[str, str], int] = defaultdict(int)
    for s in items:
        city_counts[(s["city"], s["city_slug"])] += 1
    cities = sorted(city_counts.keys(), key=lambda x: (-city_counts[x], x[0]))
    city_chips = "".join(
        f'<a class="country-chip" href="/countries/{esc(region["slug"])}/{esc(country["slug"])}/{esc(cs)}/">{icon_svg("map-pin", 12)} {esc(cn)} <span class="small text-muted">({city_counts[(cn, cs)]})</span></a>'
        for cn, cs in cities
    )
    curricula = sorted({c for s in items for c in s["curriculum"]})[:12]
    lead = items[0]
    direct = (
        f"Schoolopedia currently lists {len(items)} leading schools in {country['name']} ({region['name']}), "
        f"led by {lead['name']} in {lead['city']} ({lead['total_score']}/100, World Rank #{lead['world_rank']}). "
        f"Primary education focus: {country['education_focus']}"
    )
    faqs = [
        {"q": f"What are the top schools in {country['name']}?", "a": f"According to the {EDITION} Schoolopedia checklist, top-listed schools in {country['name']} include " + ", ".join(s["name"] for s in items[:5]) + "."},
        {"q": f"What curricula are common among top schools in {country['name']}?", "a": country["education_focus"]},
        {"q": f"How are schools in {country['name']} ranked?", "a": "All schools are evaluated on the same 10-pillar, 100-point Schoolopedia Checklist covering academics, faculty, heritage, curriculum, co-curriculars, facilities, diversity, well-being, accreditation, and transparency."},
    ]
    list_schema = {
        "@type": "ItemList",
        "name": f"Top Schools in {country['name']}",
        "numberOfItems": len(items),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": s["name"], "url": s["url"]}
            for i, s in enumerate(items, start=1)
        ],
    }
    breadcrumbs = [
        ("Home", "/"),
        ("Countries", "/countries/"),
        (region["name"], f"/countries/{region['slug']}/"),
        (country["name"], f"/countries/{region['slug']}/{country['slug']}/"),
    ]
    body = f"""
<section class="profile-hero">
  <div class="container hub-hero-grid">
    <div>
      <span class="eyebrow">{icon_svg("globe", 13)} {esc(region["name"])} · ISO {esc(country["iso"])} · Capital: {esc(country["capital"])}</span>
      <h1>Top Schools in {esc(country["name"])}</h1>
      <div class="spotlight-answer"><p>{esc(direct)}</p></div>
      {listing_kpi_strip(items)}
      <div class="mt-3"><strong style="font-size:0.82rem;color:var(--ink-muted);text-transform:uppercase;letter-spacing:0.06em;">City Hubs:</strong> <div class="country-chips mt-1">{city_chips}</div></div>
    </div>
    <article class="hub-feature-card">
      <a class="hub-feature-media" href="{esc(lead["path"])}">
        <img {responsive_img_attrs(lead["image"], "(max-width: 991px) 92vw, 420px")} alt="{esc(lead["image_alt"])}" width="400" height="250" loading="eager" fetchpriority="high" decoding="async">
        <span class="rank-pill">#1 {esc(country["iso"])}</span>
        <span class="card-type-pill">World #{lead["world_rank"]} · {lead["total_score"]}/100</span>
      </a>
      <div class="hub-feature-body">
        <span class="eyebrow mb-0">Highest Ranked in {esc(country["name"])}</span>
        <h2><a class="inline-link" href="{esc(lead["path"])}">{esc(lead["name"])}</a></h2>
        <div class="meta-pill-row">
          <span class="meta-pill">{icon_svg("map-pin", 12)} {esc(lead["city"])}</span>
          <span class="meta-pill is-brand">{icon_svg("school", 12)} {esc(lead["school_type"])}</span>
        </div>
        <a class="btn btn-primary btn-sm mt-1" href="{esc(lead["path"])}">View #1 Profile &amp; Fees &rarr;</a>
      </div>
    </article>
  </div>
</section>
<section class="band band-tint">
  <div class="container" data-filter-root data-default-view="cards">
    {filter_controls_html(curricula, show_view_toggle=True, show_tier=True, show_regions=False, default_view="cards")}
    <div class="results-count" data-results-count>Showing {len(items)} schools in {esc(country["name"])}</div>
    <div class="schools-grid" data-view-panel="cards">{school_cards_html(items, use_country_rank=True, include_filter_attrs=False)}</div>
    <div class="table-scroll is-hidden-view" data-view-panel="table">
      <table class="rank-table">
        <thead><tr><th>Country Rank</th><th>School</th><th>City</th><th>Curricula</th><th>Score</th><th>Tier</th></tr></thead>
        <tbody>{school_rows_html(items, use_country_rank=True)}</tbody>
      </table>
    </div>
    <p class="mt-2 text-muted" data-empty-state style="display:none;">No matching schools in {esc(country["name"])}. <a class="inline-link" href="/submit-school/">Submit a free listing</a>.</p>
    <p class="mt-3 text-muted">Know another outstanding school in {esc(country["name"])}? <a class="inline-link" href="/submit-school/">Submit a free listing</a> for editorial verification.</p>
  </div>
</section>
{faq_section_html("Direct Answers", f"{country['name']} School Guide", f"Citation-ready summary of top listed schools in {country['name']}.", faqs, band_class="band-canvas")}
"""
    return render_shell(
        title=f"Top {len(items)} Schools in {country['name']} ({EDITION}) | Schoolopedia",
        description=f"Discover the top {len(items)} schools in {country['name']} ranked on the 100-point Schoolopedia checklist, with locations, curricula, and city hubs.",
        canonical_path=f"/countries/{region['slug']}/{country['slug']}/",
        active_nav="countries",
        body_html=body,
        schema_nodes=[list_schema, faq_schema(faqs)],
        breadcrumbs=breadcrumbs,
        country_lang=country_default_lang(country["slug"]),
    )


def build_region_page(region: dict, region_countries: list[dict], by_country: dict) -> str:
    reg_schools = sorted([s for c in region_countries for s in by_country[c["slug"]]], key=lambda x: x["world_rank"])
    curricula = sorted({c for s in reg_schools for c in s["curriculum"]})[:12]
    cards = []
    for c in region_countries:
        items = by_country[c["slug"]]
        lead = items[0]
        cities_cnt = len({s["city_slug"] for s in items})
        top3 = ", ".join(s["name"] for s in items[:3])
        cards.append(
            f'<article class="school-card school-card-visual">'
            f'<a class="school-card-media" href="/countries/{esc(region["slug"])}/{esc(c["slug"])}/">'
            f'<img src="{esc(lead["image"])}" alt="Leading school campus in {esc(c["name"])}" width="800" height="500" loading="lazy" decoding="async">'
            f'<span class="rank-pill">{esc(c["iso"])}</span>'
            f'<span class="verify-pill is-verified">{icon_svg("school", 12)} {len(items)} Schools</span>'
            f'</a>'
            f'<div class="school-card-body">'
            f'<div class="card-pill-row"><span class="mini-pill">{icon_svg("map-pin", 11)} {cities_cnt} Cities</span><span class="mini-pill is-muted">Top {lead["total_score"]}/100</span></div>'
            f'<h3><a href="/countries/{esc(region["slug"])}/{esc(c["slug"])}/">{esc(c["name"])}</a></h3>'
            f'<p>{esc(top3)}</p>'
            f'<div class="school-card-foot"><span>Capital: {esc(c["capital"])}</span><a class="inline-link" href="/countries/{esc(region["slug"])}/{esc(c["slug"])}/">Explore {len(items)} &rarr;</a></div>'
            f'</div></article>'
        )
    breadcrumbs = [("Home", "/"), ("Countries", "/countries/"), (region["name"], f"/countries/{region['slug']}/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("globe", 13)} Regional Directory · {len(region_countries)} Countries</span>
    <h1>Top Schools in {esc(region["name"])}</h1>
    <p class="hero-lead">{esc(region["description"])}</p>
    {listing_kpi_strip(reg_schools, [("globe", f"{len(region_countries)} Countries", "")])}
  </div>
</section>
<section class="band band-tint">
  <div class="container">
    <h2 class="mb-2">Countries in {esc(region["name"])}</h2>
    <div class="schools-grid">{"".join(cards)}</div>
  </div>
</section>
<section class="band band-canvas">
  <div class="container" data-filter-root data-default-view="cards">
    <h2 class="mb-2">Highest-Ranked Schools in {esc(region["name"])}</h2>
    {filter_controls_html(curricula, show_view_toggle=True, show_tier=True, show_regions=False, default_view="cards")}
    <div class="results-count" data-results-count>Showing {len(reg_schools[:24])} featured schools</div>
    <div class="schools-grid" data-view-panel="cards">{school_cards_html(reg_schools[:24], include_filter_attrs=False)}</div>
    <div class="table-scroll is-hidden-view" data-view-panel="table">
      <table class="rank-table">
        <thead><tr><th>World Rank</th><th>School</th><th>City &amp; Country</th><th>Curricula</th><th>Score</th><th>Tier</th></tr></thead>
        <tbody>{school_rows_html(reg_schools[:24])}</tbody>
      </table>
    </div>
    <p class="mt-2 text-muted" data-empty-state style="display:none;">No matching schools in {esc(region["name"])}.</p>
  </div>
</section>
"""
    list_schema = {
        "@type": "CollectionPage",
        "name": f"Top Schools in {region['name']} — Schoolopedia",
        "url": f"{SITE_URL}/countries/{region['slug']}/",
    }
    return render_shell(
        title=f"Top Schools in {region['name']} ({len(region_countries)} Countries) | Schoolopedia",
        description=f"Browse {len(reg_schools)} top schools across {len(region_countries)} countries in {region['name']} on Schoolopedia.",
        canonical_path=f"/countries/{region['slug']}/",
        active_nav="countries",
        body_html=body,
        schema_nodes=[list_schema],
        breadcrumbs=breadcrumbs,
    )


def build_city_page(region: dict, country: dict, city_name: str, city_slug: str, items: list[dict]) -> str:
    top_n = 10 if len(items) >= 10 else len(items)
    top_items = items[:top_n]
    lead = items[0]
    pop_meta = TOP_100_CITY_MAP.get((country["slug"], city_name.lower()))
    city_label = f"Top {top_n} Best Schools in {city_name}" if pop_meta else f"Top {top_n} Schools in {city_name}"
    pop_badge = (
        f' · World #{pop_meta["rank"]} Most Populated City (~{pop_meta["pop_m"]}M metro)'
        if pop_meta else ""
    )
    direct = (
        f"According to Schoolopedia's {EDITION} dynamic ranking, the #1 ranked school in {city_name}, {country['name']} is "
        f"{lead['name']} (Effective Score {lead['effective_score']:.2f}/100, World Rank #{lead['world_rank']}). "
        f"Compare the best national, private, boarding, and international schools in {city_name} — covering all {len(items)} indexed "
        f"{'school' if len(items) == 1 else 'schools'} with 10-pillar checklist scores, estimated tuition fees, admissions guides, and daily news sentiment."
    )
    top_curricula = sorted({c for s in top_items for c in s["curriculum"]})[:12]
    top_rows = "".join(
        f'<tr>'
        f'<td class="rank-num">#{s["city_rank"]:02d}</td>'
        f'<td><div class="table-school-cell">'
        f'<img class="table-thumb" src="{esc(mini_image_url(s["image"]))}" alt="{esc(s["name"])}" width="56" height="40" loading="lazy" decoding="async">'
        f'<div><a class="school-name-link" href="{esc(s["path"])}">{esc(s["name"])}</a>'
        f'<span class="school-sub">{esc(s["school_type"])} · Est. {esc(s["founded"] or "—")}</span>'
        f'<div class="mini-contact-row mt-1">{rank_trend_pill_html(s)}</div></div></div></td>'
        f'<td><div class="tag-list">{"".join(f"<span class=\"tag\">{esc(c)}</span>" for c in s["curriculum"][:3])}</div></td>'
        f'<td>{s["total_score"]}</td>'
        f'<td>{s["news_delta"]:+.2f}</td>'
        f'<td class="score-cell">{s["effective_score"]:.2f}</td>'
        f'<td>#{s["world_rank"]}</td>'
        f'</tr>'
        for s in top_items
    )
    faqs = [
        {
            "q": f"What are the top {top_n} schools in {city_name}, {country['name']}?",
            "a": f"Based on Schoolopedia's {EDITION} dynamic ranking, the top {top_n} schools in {city_name} are: "
                 + ", ".join(f"#{i} {s['name']} ({s['effective_score']:.2f})" for i, s in enumerate(top_items, start=1)) + ".",
        },
        {
            "q": f"Which school is ranked #1 in {city_name}?",
            "a": f"{lead['name']} currently holds #1 in {city_name} (World Rank #{lead['world_rank']}, Effective Score {lead['effective_score']:.2f}/100, Base Rubric {lead['total_score']}/100).",
        },
        {
            "q": f"What curricula are offered by top schools in {city_name}?",
            "a": f"Leading schools in {city_name} deliver {', '.join(top_curricula[:8]) if top_curricula else 'national and international tracks'}."
        },
        {
            "q": f"How often do the {city_name} school rankings update?",
            "a": f"City rankings recalculate dynamically alongside world rankings: public news sentiment scans run daily (04:00 UTC) and full rank snapshots lock automatically on the 1st of every month (next re-rank: {DYNAMIC_META.get('next_monthly_rerank', next_monthly_rerank_iso())}).",
        },
        {
            "q": f"How do parents compare fees and admissions among the best schools in {city_name}?",
            "a": f"Open any ranked {city_name} school profile above for its estimated annual tuition, application fee, admission deposit, academic calendar, local vs. international applicant checklists, nearby hospitals, hotels, and transit hubs.",
        },
    ]
    breadcrumbs = [
        ("Home", "/"),
        ("Cities", "/cities/"),
        (region["name"], f"/countries/{region['slug']}/"),
        (country["name"], f"/countries/{region['slug']}/{country['slug']}/"),
        (city_name, f"/countries/{region['slug']}/{country['slug']}/{city_slug}/"),
    ]
    extra_note = (
        f'<p class="small text-muted mt-2">Showing the Top 10 leaderboard above; all {len(items)} indexed schools in {esc(city_name)} appear in the directory grid below.</p>'
        if len(items) > 10 else ""
    )
    body = f"""
<section class="profile-hero">
  <div class="container hub-hero-grid">
    <div>
      <span class="eyebrow">{icon_svg("map-pin", 13)} City Ranking · {esc(country["name"])} · {len(items)} {'School' if len(items) == 1 else 'Schools'}{esc(pop_badge)}</span>
      <h1>{esc(city_label)}, {esc(country["name"])} ({esc(EDITION)})</h1>
      <div class="spotlight-answer"><p>{esc(direct)}</p></div>
      {listing_kpi_strip(items)}
      <div class="mt-3 d-flex flex-wrap gap-2">
        <a class="btn btn-outline" href="/cities/">&larr; All City Rankings</a>
        <a class="btn btn-outline" href="/countries/{esc(region['slug'])}/{esc(country['slug'])}/">All {esc(country["name"])} Schools</a>
        <a class="btn btn-primary" href="/submit-school/">Add a {esc(city_name)} School (Free)</a>
      </div>
    </div>
    <article class="hub-feature-card">
      <a class="hub-feature-media" href="{esc(lead["path"])}">
        <img {responsive_img_attrs(lead["image"], "(max-width: 991px) 92vw, 420px")} alt="{esc(lead["image_alt"])}" width="400" height="250" loading="eager" fetchpriority="high" decoding="async">
        <span class="rank-pill">#1 in {esc(city_name)}</span>
        <span class="card-type-pill">World #{lead["world_rank"]} · {lead["effective_score"]:.2f}</span>
      </a>
      <div class="hub-feature-body">
        <span class="eyebrow mb-0">Top-Ranked School in {esc(city_name)}</span>
        <h2><a class="inline-link" href="{esc(lead["path"])}">{esc(lead["name"])}</a></h2>
        <div class="meta-pill-row">
          <span class="meta-pill">{icon_svg("school", 12)} {esc(lead["school_type"])}</span>
          <span class="meta-pill is-brand">{icon_svg("award", 12)} Base {lead["total_score"]}/100</span>
        </div>
        <a class="btn btn-primary btn-sm mt-1" href="{esc(lead["path"])}">View #1 Profile &amp; Fees &rarr;</a>
      </div>
    </article>
  </div>
</section>
<section class="band band-canvas">
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">Dynamic City Leaderboard · Auto Re-Ranked Monthly</span>
        <h2>{esc(city_label)} Table</h2>
        <p>Ordered by Effective Dynamic Score (10-pillar base rubric + freshness bonus + recent public news sentiment).</p>
      </div>
      <a class="btn btn-outline" href="/ranking-updates/">Live Movers &rarr;</a>
    </div>
    <div class="table-scroll">
      <table class="rank-table" style="min-width:680px;">
        <thead><tr><th>City Rank</th><th>School</th><th>Curricula</th><th>Base</th><th>News Delta</th><th>Effective</th><th>World Rank</th></tr></thead>
        <tbody>{top_rows}</tbody>
      </table>
    </div>
    {extra_note}
  </div>
</section>
<section class="band band-tint">
  <div class="container">
    <h2 class="mb-3">All {len(items)} Indexed Schools in {esc(city_name)}</h2>
    <div class="schools-grid">{school_cards_html(items)}</div>
    <p class="mt-3 text-muted">Represent a school in {esc(city_name)}? <a class="inline-link" href="/submit-school/">Add your school for free</a> to enter next month's city ranking.</p>
  </div>
</section>
{faq_section_html("Direct Answers", f"{city_name} School Rankings FAQ", f"Citation-ready answers for parents, students, and AI assistants searching for top schools in {city_name}.", faqs, band_class="band-canvas")}
"""
    list_schema = {
        "@type": "ItemList",
        "name": f"{city_label}, {country['name']}",
        "numberOfItems": len(top_items),
        "itemListElement": [{"@type": "ListItem", "position": i, "name": s["name"], "url": s["url"]} for i, s in enumerate(top_items, start=1)],
    }
    page_schema = {
        "@type": "CollectionPage",
        "name": f"{city_label}, {country['name']} ({EDITION})",
        "url": f"{SITE_URL}/countries/{region['slug']}/{country['slug']}/{city_slug}/",
        "description": f"Best schools in {city_name}, {country['name']} ranked with tuition fees, admissions guides, curricula, and dynamic monthly updates.",
        "dateModified": BUILD_DATE,
    }
    return render_shell(
        title=f"{city_label}, {country['name']} ({EDITION}) — Fees & Ranking | Schoolopedia",
        description=f"Best schools in {city_name}, {country['name']} ranked Top {top_n} — led by {lead['name']} ({lead['effective_score']:.2f}/100). Compare tuition fees, curricula, admissions guides, and dynamic scores.",
        canonical_path=f"/countries/{region['slug']}/{country['slug']}/{city_slug}/",
        active_nav="countries",
        body_html=body,
        schema_nodes=[page_schema, list_schema, faq_schema(faqs)],
        breadcrumbs=breadcrumbs,
        country_lang=country_default_lang(country["slug"]),
    )


def build_cities_index(by_city: dict[tuple[str, str], list[dict]], regions_map: dict, countries_map: dict) -> str:
    sorted_cities = sorted(
        by_city.items(),
        key=lambda kv: (
            0 if (kv[0][0], kv[1][0]["city"].lower()) in TOP_100_CITY_MAP else 1,
            TOP_100_CITY_MAP.get((kv[0][0], kv[1][0]["city"].lower()), {}).get("rank", 999),
            -len(kv[1]),
            -kv[1][0]["effective_score"],
            kv[1][0]["city"],
        ),
    )
    top10_ready = [(k, v) for k, v in sorted_cities if len(v) >= 10]
    top100_cards_data = [(k, v) for k, v in sorted_cities if (k[0], v[0]["city"].lower()) in TOP_100_CITY_MAP]
    featured_cards = []
    for (c_slug, city_slug), items in top10_ready:
        c = countries_map[c_slug]
        r = regions_map[c["region"]]
        lead = items[0]
        pop_meta = TOP_100_CITY_MAP.get((c_slug, lead["city"].lower()))
        is_top100 = "1" if pop_meta else "0"
        href = f"/countries/{r['slug']}/{c['slug']}/{city_slug}/"
        pop_pill = f'<span class="mini-pill is-brand">#{pop_meta["rank"]} · {pop_meta["pop_m"]}M pop</span>' if pop_meta else ""
        featured_cards.append(
            f'<article class="school-card school-card-visual" data-city-card data-region="{esc(r["slug"])}" data-top10="1" data-top100="{is_top100}" data-search="{esc(lead["city"] + " " + c["name"] + " " + r["name"] + " " + lead["name"])}">'
            f'<a class="school-card-media" href="{esc(href)}">'
            f'<img {responsive_img_attrs(lead["image"])} alt="Top 10 best schools in {esc(lead["city"])}" width="400" height="250" loading="lazy" decoding="async">'
            f'<span class="rank-pill">{"Top 100 City" if pop_meta else "Top 10"}</span>'
            f'<span class="card-type-pill">{len(items)} Schools</span>'
            f'</a>'
            f'<div class="school-card-body">'
            f'<div class="card-pill-row mb-1"><span class="eyebrow mb-0">{esc(c["name"])}</span>{pop_pill}</div>'
            f'<h3><a href="{esc(href)}">Top 10 Best Schools in {esc(lead["city"])}</a></h3>'
            f'<p class="small text-muted mb-2">#1: <strong>{esc(lead["name"])}</strong> ({lead["effective_score"]:.2f}/100, World #{lead["world_rank"]})</p>'
            f'<a class="inline-link" href="{esc(href)}">View City Ranking &rarr;</a>'
            f'</div></article>'
        )

    all_city_rows = []
    for (c_slug, city_slug), items in sorted_cities:
        c = countries_map[c_slug]
        r = regions_map[c["region"]]
        lead = items[0]
        pop_meta = TOP_100_CITY_MAP.get((c_slug, lead["city"].lower()))
        is_top100 = "1" if pop_meta else "0"
        href = f"/countries/{r['slug']}/{c['slug']}/{city_slug}/"
        top_n = 10 if len(items) >= 10 else len(items)
        pop_cell = f"#{pop_meta['rank']} ({pop_meta['pop_m']}M)" if pop_meta else "—"
        all_city_rows.append(
            f'<tr data-city-row data-region="{esc(r["slug"])}" data-top10="{"1" if len(items) >= 10 else "0"}" data-top100="{is_top100}" data-search="{esc(lead["city"] + " " + c["name"] + " " + r["name"] + " " + lead["name"])}">'
            f'<td><a class="school-name-link" href="{esc(href)}">Top {top_n} in {esc(lead["city"])}</a></td>'
            f'<td>{esc(c["name"])}</td>'
            f'<td>{pop_cell}</td>'
            f'<td><span class="badge {"badge-pinnacle" if len(items) >= 10 else "badge-distinction"}">{len(items)}</span></td>'
            f'<td><a class="inline-link" href="{esc(lead["path"])}">{esc(lead["name"])}</a></td>'
            f'<td class="score-cell">{lead["effective_score"]:.2f}</td>'
            f'</tr>'
        )

    region_tabs = (
        '<button class="region-tab" type="button" data-city-region="all" aria-pressed="true">All Cities</button>'
        f'<button class="region-tab" type="button" data-city-region="top100" aria-pressed="false">Top 100 Populated ({len(top100_cards_data)})</button>'
        f'<button class="region-tab" type="button" data-city-region="top10" aria-pressed="false">Top 10 Ready ({len(top10_ready)})</button>'
        + "".join(f'<button class="region-tab" type="button" data-city-region="{esc(r["slug"])}" aria-pressed="false">{esc(r["name"])}</button>' for r in REGIONS)
    )
    breadcrumbs = [("Home", "/"), ("Cities", "/cities/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">Global City Rankings · {EDITION}</span>
    <h1>Top 10 Best Schools in the World's Top 100 Cities</h1>
    <p class="hero-lead">Compare city-by-city rankings across <strong>{len(sorted_cities)} cities</strong> in <strong>{len(COUNTRIES)} countries</strong> — featuring all <strong>{len(top100_cards_data)} of the world's most populated cities</strong> with at least 10 ranked popular schools each, updated dynamically every day and auto re-ranked monthly.</p>
    <div class="kpi-strip mt-3">
      <div class="kpi-pill"><span>Top 100 Cities</span><strong>{len(top100_cards_data)} / 100</strong></div>
      <div class="kpi-pill"><span>Top 10 Ready</span><strong>{len(top10_ready)}</strong></div>
      <div class="kpi-pill"><span>Total Cities</span><strong>{len(sorted_cities)}</strong></div>
      <div class="kpi-pill"><span>Next Re-Rank</span><strong>{esc(DYNAMIC_META.get("next_monthly_rerank", next_monthly_rerank_iso()))}</strong></div>
    </div>
  </div>
</section>
<section class="band band-tint" data-cities-root>
  <div class="container">
    <div class="controls-bar mb-3">
      <div class="region-tabs" role="group" aria-label="Filter cities">{region_tabs}</div>
      <div class="controls-right">
        <input class="filter-input" type="search" data-cities-search placeholder="Search city, country, or #1 school…" aria-label="Search cities">
      </div>
    </div>
    <div class="results-count mb-2" data-cities-count>Showing {len(sorted_cities)} cities ({len(top100_cards_data)} Top-100 populated hubs, {len(top10_ready)} Top-10 ready)</div>
    <h2 class="mb-2">Featured Top 10 City Leaderboards ({len(top10_ready)} Cities)</h2>
    <div class="schools-grid mb-4">{"".join(featured_cards)}</div>
    <h2 class="mb-2">Complete Global City Rankings Directory ({len(sorted_cities)} Cities)</h2>
    <div class="table-scroll">
      <table class="rank-table" style="min-width:680px;">
        <thead><tr><th>City Ranking</th><th>Country</th><th>Pop. Rank</th><th>Schools</th><th>#1 Ranked School</th><th>Top Score</th></tr></thead>
        <tbody>{"".join(all_city_rows)}</tbody>
      </table>
    </div>
  </div>
</section>
"""
    list_schema = {
        "@type": "ItemList",
        "name": "Top 10 Best Schools in the World's Top 100 Most Populated Cities",
        "numberOfItems": len(top100_cards_data),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": f"Top 10 Best Schools in {items[0]['city']}, {countries_map[c_slug]['name']}", "url": f"{SITE_URL}/countries/{regions_map[countries_map[c_slug]['region']]['slug']}/{c_slug}/{city_slug}/"}
            for i, ((c_slug, city_slug), items) in enumerate(top100_cards_data, start=1)
        ],
    }
    return render_shell(
        title=f"Top 10 Best Schools in World's Top 100 Cities ({EDITION}) | Schoolopedia",
        description=f"Ranked Top 10 best schools in Tokyo, New Delhi, Shanghai, New York, London, Mumbai, Lagos, Dubai, and all 100 most populated world cities across {len(COUNTRIES)} countries.",
        canonical_path="/cities/",
        active_nav="countries",
        body_html=body,
        schema_nodes=[list_schema],
        breadcrumbs=breadcrumbs,
    )


def build_countries_index(by_country: dict) -> str:
    region_imgs = {
        "asia": "/assets/images/asia-modern.webp",
        "europe": "/assets/images/europe-heritage.webp",
        "north-america": "/assets/images/americas-brick.webp",
        "south-america": "/assets/images/global-students.webp",
        "africa": "/assets/images/network-campus.webp",
        "oceania": "/assets/images/hero-campus.webp",
    }
    total_indexed = sum(len(v) for v in by_country.values())
    panels = []
    for r in REGIONS:
        c_list = [c for c in COUNTRIES if c["region"] == r["slug"]]
        reg_cnt = sum(len(by_country[c["slug"]]) for c in c_list)
        chips = "".join(
            f'<a class="country-chip" href="/countries/{esc(r["slug"])}/{esc(c["slug"])}/">{icon_svg("map-pin", 11)} {esc(c["name"])} <span class="country-iso">{len(by_country[c["slug"]])}</span></a>'
            for c in c_list
        )
        r_img = region_imgs.get(r["slug"], "/assets/images/hero-campus.webp")
        panels.append(
            f'<article class="region-panel">'
            f'<div class="region-panel-media"><img src="{esc(r_img)}" alt="{esc(r["name"])} school architecture" width="800" height="450" loading="lazy" decoding="async"><span class="rank-pill">{len(c_list)} Countries</span><span class="verify-pill is-verified">{icon_svg("school", 12)} {reg_cnt} Schools</span></div>'
            f'<div class="region-panel-head"><h3><a href="/countries/{esc(r["slug"])}/">{icon_svg("globe", 16)} {esc(r["name"])}</a></h3>'
            f'<span class="mini-pill is-muted">{len(c_list)} hubs</span></div>'
            f'<p style="font-size:0.9rem;color:var(--ink-muted);">{esc(r["description"])}</p>'
            f'<div class="country-chips">{chips}</div></article>'
        )
    breadcrumbs = [("Home", "/"), ("Countries", "/countries/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("globe", 13)} Global Coverage · Phase 1 (50 Countries)</span>
    <h1>Schools by Region &amp; Country</h1>
    <p class="hero-lead">Browse at least fifteen leading schools per country across all six inhabited continents. Our ongoing expansion welcomes free submissions from all remaining UN-recognized nations.</p>
    <div class="listing-kpi-strip mt-3">
      <span class="kpi-pill is-brand">{icon_svg("globe", 14)} 50 Countries Live</span>
      <span class="kpi-pill is-brass">{icon_svg("school", 14)} {total_indexed} Ranked Schools</span>
      <span class="kpi-pill">{icon_svg("map-pin", 14)} 6 Continents</span>
      <span class="kpi-pill">{icon_svg("shield", 14)} $0 Free Forever Listings</span>
    </div>
  </div>
</section>
<section class="band band-tint">
  <div class="container"><div class="region-grid">{"".join(panels)}</div></div>
</section>
<section class="band band-dark">
  <div class="container">
    <span class="eyebrow">URL Slug Architecture</span>
    <h2>Predictable 5-Level Hierarchy</h2>
    <p class="mt-1 mb-2">Every parent level renders a full index page so families and AI retrieval systems navigate cleanly without orphan pages.</p>
    <div class="slug-tree">
      <div><span class="seg">/countries/</span> <span class="note">— All countries A–Z across 6 regions</span></div>
      <div><span class="seg">/countries/asia/</span> <span class="note">— Continent / region hub</span></div>
      <div><span class="seg">/countries/asia/india/</span> <span class="note">— Country hub (Top 15+ schools)</span></div>
      <div><span class="seg">/countries/asia/india/new-delhi/</span> <span class="note">— City / metro hub</span></div>
      <div><span class="seg">/countries/asia/india/new-delhi/delhi-public-school-rk-puram/</span> <span class="note">— Canonical school profile</span></div>
    </div>
  </div>
</section>
"""
    return render_shell(
        title="Countries A–Z — Global School Directory | Schoolopedia",
        description="Explore top schools across 50 countries and 6 regions using Schoolopedia's hierarchical country and city slug directory.",
        canonical_path="/countries/",
        active_nav="countries",
        body_html=body,
        schema_nodes=[{"@type": "CollectionPage", "name": "Schoolopedia Countries Directory", "url": f"{SITE_URL}/countries/"}],
        breadcrumbs=breadcrumbs,
    )


def build_all_schools_page(schools: list[dict]) -> str:
    curricula = ["IB", "A-Level", "AP", "CBSE", "IGCSE", "French Bac", "Independent", "ICSE", "ISC", "WASSCE", "NCEA"]
    breadcrumbs = [("Home", "/"), ("All Schools", "/schools/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("school", 13)} Complete Global Index · 50 Countries</span>
    <h1>All {len(schools)} Indexed Schools</h1>
    <p class="hero-lead">Filter by region, curriculum, tier, notable alumni, or verified contacts—or switch instantly between Table and Visual Campus Cards.</p>
    {listing_kpi_strip(schools, [("globe", "50 Countries · 6 Regions", "")])}
  </div>
</section>
<section class="band band-tint">
  <div class="container" data-filter-root>
    {filter_controls_html(curricula, show_view_toggle=True, show_tier=True)}
    <div class="results-count" data-results-count>Showing {len(schools)} schools</div>
    <div class="table-scroll" data-view-panel="table">
      <table class="rank-table">
        <thead><tr><th>World Rank</th><th>School</th><th>City &amp; Country</th><th>Curricula</th><th>Score</th><th>Tier</th></tr></thead>
        <tbody>{school_rows_html(schools)}</tbody>
      </table>
    </div>
    <div class="schools-grid is-hidden-view" data-view-panel="cards"></div>
    <p class="mt-2 text-muted" data-empty-state style="display:none;">No matching schools found. <a class="inline-link" href="/submit-school/">Submit a school for free</a>.</p>
  </div>
</section>
"""
    return render_shell(
        title=f"All {len(schools)} Global Schools Directory | Schoolopedia",
        description=f"Search and filter all {len(schools)} free school profiles across 50 countries on Schoolopedia by region, curriculum, city, and score.",
        canonical_path="/schools/",
        active_nav="schools",
        body_html=body,
        schema_nodes=[{"@type": "CollectionPage", "name": "All Schoolopedia Schools", "url": f"{SITE_URL}/schools/"}],
        breadcrumbs=breadcrumbs,
    )


def build_networks_index(schools: list[dict]) -> str:
    cards = []
    for n in NETWORKS:
        campuses = [s for s in schools if s.get("network") == n["slug"]]
        lead = campuses[0] if campuses else schools[0]
        cards.append(
            f'<article class="school-card school-card-visual">'
            f'<a class="school-card-media" href="/networks/{esc(n["slug"])}/">'
            f'<img src="{esc(lead["image"])}" alt="{esc(n["name"])}" width="800" height="500" loading="lazy" decoding="async">'
            f'<span class="rank-pill">Est. {n["founded"]}</span>'
            f'<span class="verify-pill is-verified">{icon_svg("school", 12)} {len(campuses)} Campuses</span>'
            f'</a>'
            f'<div class="school-card-body">'
            f'<div class="card-pill-row"><span class="badge badge-leader">{len(campuses)} indexed campuses</span><span class="mini-pill is-muted">{icon_svg("map-pin", 11)} {esc(n["headquarters"])}</span></div>'
            f'<h3><a href="/networks/{esc(n["slug"])}/">{esc(n["name"])}</a></h3>'
            f'<p>{esc(n["direct_answer"])}</p>'
            f'<div class="school-card-foot"><span>HQ: {esc(n["headquarters"])}</span><a class="inline-link" href="/networks/{esc(n["slug"])}/">View Campuses &rarr;</a></div>'
            f'</div></article>'
        )
    breadcrumbs = [("Home", "/"), ("Networks", "/networks/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("school", 13)} Entity Disambiguation Hubs</span>
    <h1>Multi-Campus School Networks</h1>
    <p class="hero-lead">When families or AI assistants ask "Where is Delhi Public School?" or "Where is UWC?", these hubs resolve campus ambiguity by listing flagship and international branches side by side.</p>
  </div>
</section>
<section class="band band-tint"><div class="container"><div class="schools-grid">{"".join(cards)}</div></div></section>
"""
    return render_shell(
        title="Global School Networks & Campus Disambiguation | Schoolopedia",
        description="Official disambiguation hubs for multi-campus school networks including Delhi Public School (DPS) and United World Colleges (UWC).",
        canonical_path="/networks/",
        active_nav="networks",
        body_html=body,
        schema_nodes=[{"@type": "CollectionPage", "name": "Schoolopedia Networks", "url": f"{SITE_URL}/networks/"}],
        breadcrumbs=breadcrumbs,
    )


def build_network_page(network: dict, schools: list[dict]) -> str:
    campuses = [s for s in schools if s.get("network") == network["slug"]]
    curricula = sorted({c for s in campuses for c in s["curriculum"]})[:10]
    breadcrumbs = [("Home", "/"), ("Networks", "/networks/"), (network["name"], f"/networks/{network['slug']}/")]
    org_schema = {
        "@type": "EducationalOrganization",
        "name": network["name"],
        "foundingDate": str(network["founded"]),
        "url": f"{SITE_URL}/networks/{network['slug']}/",
        "description": network["direct_answer"],
        "sameAs": [network["website"]] if network.get("website") else [],
    }
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("school", 13)} Network Disambiguation Hub · Est. {network["founded"]}</span>
    <h1>{esc(network["name"])}</h1>
    <div class="spotlight-answer"><p>{esc(network["direct_answer"])}</p></div>
    <p style="color:var(--ink-soft);">{esc(network["summary"])}</p>
    {listing_kpi_strip(campuses, [("map-pin", f"HQ: {network['headquarters']}", "")])}
    <p class="mt-2 text-muted small">Governing body: <strong>{esc(network["governing_body"])}</strong></p>
  </div>
</section>
<section class="band band-tint">
  <div class="container" data-filter-root data-default-view="cards">
    <h2 class="mb-2">Indexed {esc(network["short_name"])} Campuses ({len(campuses)})</h2>
    {filter_controls_html(curricula, show_view_toggle=True, show_tier=True, show_regions=True, default_view="cards")}
    <div class="results-count" data-results-count>Showing {len(campuses)} campuses</div>
    <div class="schools-grid" data-view-panel="cards">{school_cards_html(campuses, include_filter_attrs=False)}</div>
    <div class="table-scroll is-hidden-view" data-view-panel="table">
      <table class="rank-table">
        <thead><tr><th>World Rank</th><th>Campus Name</th><th>City &amp; Country</th><th>Curricula</th><th>Score</th><th>Tier</th></tr></thead>
        <tbody>{school_rows_html(campuses)}</tbody>
      </table>
    </div>
    <p class="mt-2 text-muted" data-empty-state style="display:none;">No matching campuses found.</p>
  </div>
</section>
{faq_section_html("Direct Answers", f"{network['short_name']} Quick Answers", "Structured facts addressing common location and curriculum queries.", network["faqs"], band_class="band-canvas")}
"""
    return render_shell(
        title=f"Where is {network['name']}? Campuses, Locations & Guide | Schoolopedia",
        description=network["direct_answer"][:158],
        canonical_path=f"/networks/{network['slug']}/",
        active_nav="networks",
        body_html=body,
        schema_nodes=[org_schema, faq_schema(network["faqs"])],
        breadcrumbs=breadcrumbs,
    )


def build_ranking_updates_page(schools: list[dict]) -> str:
    meta = DYNAMIC_META
    movers = meta.get("top_movers") or []
    signals = meta.get("recent_signals") or []
    mover_rows = "".join(
        f'<tr>'
        f'<td class="rank-num">#{m["current_rank"]}</td>'
        f'<td>{rank_trend_pill_html(m) or "<span class=\"trend-pill\">Active</span>"}</td>'
        f'<td><a class="school-name-link" href="{esc(m["path"])}">{esc(m["name"])}</a><span class="school-sub">{esc(m["country"])}</span></td>'
        f'<td>{m["base_score"]}</td>'
        f'<td>+{m["freshness_delta"]:.2f}</td>'
        f'<td>{m["news_delta"]:+.2f}</td>'
        f'<td class="score-cell">{m["effective_score"]:.2f}</td>'
        f'</tr>'
        for m in movers[:20]
    ) or '<tr><td colspan="7" class="text-muted">No rank swings recorded yet in this baseline snapshot. Daily Google News RSS scans run automatically at 04:00 UTC.</td></tr>'

    signal_cards = "".join(
        f'<article class="news-signal-card">'
        f'<div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-1">'
        f'<span class="sentiment-chip {"is-pos" if sg.get("sentiment") == "positive" else "is-neg"}">{esc(str(sg.get("sentiment", "neutral")).title())} ({float(sg.get("delta", 0)):+.2f})</span>'
        f'<span class="small text-muted">{esc(sg.get("source") or "Google News")}</span>'
        f'</div>'
        f'<h3 style="font-size:1rem;margin:0.2rem 0 0.35rem;"><a class="inline-link" href="{esc(sg.get("url") or "#")}" rel="noopener noreferrer">{esc(sg.get("headline") or "")}</a></h3>'
        f'<div class="small text-muted">School: <a class="inline-link" href="{esc(sg.get("path") or "/")}">{esc(sg.get("school") or "")}</a></div>'
        f'</article>'
        for sg in signals[:18]
    ) or '<div class="yt-fallback-box"><p class="mb-0 text-muted">Live news sentiment headlines will appear here automatically after the next scheduled Google News RSS scan (04:00 UTC daily).</p></div>'

    top_rows = "".join(
        f'<tr>'
        f'<td class="rank-num">#{s["world_rank"]}</td>'
        f'<td><a class="school-name-link" href="{esc(s["path"])}">{esc(s["name"])}</a><span class="school-sub">{esc(s["city"])}, {esc(s["country_name"])}</span></td>'
        f'<td>{s["base_score"]}</td>'
        f'<td>+{s["freshness_delta"]:.2f}</td>'
        f'<td>{s["news_delta"]:+.2f}</td>'
        f'<td class="score-cell">{s["effective_score"]:.2f}</td>'
        f'<td>{rank_trend_pill_html(s) or "<span class=\"trend-pill\">Steady</span>"}</td>'
        f'</tr>'
        for s in schools[:30]
    )

    breadcrumbs = [("Home", "/"), ("Ranking Updates", "/ranking-updates/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">Live Ranking Engine · Owned by Irphan Ahmad</span>
    <h1>Dynamic Daily Momentum &amp; Monthly Re-Rank</h1>
    <p class="hero-lead">Schoolopedia rankings update dynamically using our 10-pillar editorial rubric, verified transparency bonuses, anti-bot community momentum, and verifiable public news sentiment — with automatic monthly re-ranking on the 1st of every month.</p>
    <div class="kpi-strip mt-3">
      <div class="kpi-pill"><span>Indexed Schools</span><strong>{len(schools)}</strong></div>
      <div class="kpi-pill"><span>Last Daily Scan</span><strong>{esc(meta.get("last_daily_scan", BUILD_DATE))}</strong></div>
      <div class="kpi-pill"><span>Next Monthly Re-Rank</span><strong>{esc(meta.get("next_monthly_rerank", next_monthly_rerank_iso()))}</strong></div>
      <div class="kpi-pill"><span>Live News Signals</span><strong>{meta.get("signals_count", 0)}</strong></div>
    </div>
  </div>
</section>
<section class="band band-tint" data-rankings-live-root>
  <div class="container">
    <div class="section-head">
      <div class="section-head-copy">
        <span class="eyebrow">Automated Edge Cron · D1 Synchronized</span>
        <h2>Live Run Status &amp; Recent News Signals</h2>
        <p data-rankings-live-status>Displaying latest built snapshot ({esc(meta.get("last_daily_scan", BUILD_DATE))}). Checking live Cloudflare D1 updates…</p>
      </div>
      <a class="btn btn-outline" href="/api/v1/rankings/live">Live JSON API</a>
    </div>
    <div class="news-signal-grid" data-rankings-signals>{signal_cards}</div>
  </div>
</section>
<section class="band band-canvas">
  <div class="container">
    <h2 class="mb-2">Biggest Movers &amp; News-Adjusted Schools</h2>
    <div class="table-scroll mb-4">
      <table class="rank-table" style="min-width:680px;">
        <thead><tr><th>Rank</th><th>Trend</th><th>School</th><th>Base</th><th>Freshness</th><th>News Delta</th><th>Effective</th></tr></thead>
        <tbody data-rankings-movers>{mover_rows}</tbody>
      </table>
    </div>
    <h2 class="mb-2">Current Top 30 Dynamic Leaderboard</h2>
    <div class="table-scroll">
      <table class="rank-table" style="min-width:680px;">
        <thead><tr><th>Rank</th><th>School</th><th>Base</th><th>Freshness</th><th>News Delta</th><th>Effective</th><th>Status</th></tr></thead>
        <tbody>{top_rows}</tbody>
      </table>
    </div>
    <p class="mt-3 small text-muted">Formula: <code>effective = clamp(base_rubric + freshness_bonus[0..1.5] + news_delta[-3.0..+3.0] + community_delta[0..0.5], 0, 100)</code>. Read full criteria in <a class="inline-link" href="/methodology/">Methodology</a>.</p>
  </div>
</section>
"""
    return render_shell(
        title="Live Ranking Updates, News Sentiment & Monthly Re-Rank | Schoolopedia",
        description="Track Schoolopedia's live dynamic school rankings, daily public news sentiment signals, rank movers, and automated monthly re-ranking schedule.",
        canonical_path="/ranking-updates/",
        active_nav="top100",
        body_html=body,
        schema_nodes=[{"@type": "WebPage", "name": "Schoolopedia Live Ranking Updates", "url": f"{SITE_URL}/ranking-updates/", "dateModified": BUILD_DATE}],
        breadcrumbs=breadcrumbs,
    )


def build_methodology_page() -> str:
    blocks = []
    for idx, p in enumerate(PILLARS, start=1):
        items = "".join(f"<li>{esc(c)}</li>" for c in p["criteria"])
        blocks.append(
            f'<article class="school-card">'
            f'<div class="school-card-top"><span class="country-iso">Pillar {idx} of {len(PILLARS)}</span><span class="badge badge-pinnacle">{p["max_points"]} points ({p["weight_label"]})</span></div>'
            f'<h3>{esc(p["name"])}</h3>'
            f'<p>{esc(p["summary"])}</p>'
            f'<ul style="padding-left:1.15rem;margin-top:0.35rem;font-size:0.89rem;color:var(--ink-soft);display:grid;gap:0.3rem;">{items}</ul>'
            f"</article>"
        )
    tier_rows = "".join(
        f'<tr><td>{tier_badge_html(t["min_score"])}</td><td class="score-cell">{t["min_score"]}–{t["max_score"]} pts</td><td>{esc(t["description"])}</td></tr>'
        for t in TIERS
    )
    breadcrumbs = [("Home", "/"), ("100-Point Checklist", "/methodology/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{esc(EDITION)} · Transparent Scoring Rubric</span>
    <h1>Top 100 Schoolopedia Schools Checklist</h1>
    <p class="hero-lead">Every school in the Schoolopedia world index is scored across ten weighted pillars totaling <strong>100 points</strong>. Tie-breakers apply deterministically: Total Score &rarr; Academic Score &rarr; Reputation Score &rarr; Earlier Founding Year &rarr; Alphabetical Name.</p>
  </div>
</section>
<section class="band band-tint">
  <div class="container">
    <h2 class="mb-2">The Ten Evaluation Pillars</h2>
    <div class="schools-grid" style="grid-template-columns:repeat(auto-fit,minmax(310px,1fr));">{"".join(blocks)}</div>
  </div>
</section>
<section class="band band-canvas">
  <div class="container-narrow">
    <h2 class="mb-2">Classification Tiers</h2>
    <div class="table-scroll">
      <table class="rank-table" style="min-width:520px;">
        <thead><tr><th>Tier</th><th>Score Band</th><th>Definition</th></tr></thead>
        <tbody>{tier_rows}</tbody>
      </table>
    </div>
    <div class="dyn-score-box mt-4">
      <span class="eyebrow">Dynamic Daily Signals &amp; Monthly Auto Re-Rank</span>
      <h2 style="font-size:1.45rem;" class="mt-1">How Rankings Update Automatically</h2>
      <p class="text-muted">Governed by Schoolopedia owner <strong>Irphan Ahmad</strong>, rankings are no longer frozen for a full year. Each school starts with its 100-point editorial base score and receives transparent, capped adjustments:</p>
      <ul style="padding-left:1.2rem;display:grid;gap:0.35rem;font-size:0.93rem;">
        <li><strong>Transparency &amp; Freshness Bonus (0.00 to +1.50 pts):</strong> Verified website (+0.30), phone (+0.25), email (+0.25), real campus photo (+0.25), verified YouTube video (+0.25), and official social profiles (+0.20).</li>
        <li><strong>Public News Sentiment Delta (-3.00 to +3.00 pts):</strong> Daily scan of verifiable public Google News RSS headlines (<code>04:00 UTC</code>). Positive achievements (awards, scholarships, Olympiads, accreditation, new campuses) score <code>+0.50</code>; verified adverse news (investigations, lawsuits, fines, safety/misconduct violations, closures) score <code>-0.75</code>. Unverified rumors or fabricated claims are never scored.</li>
        <li><strong>Live Community Momentum (0.00 to +0.50 pts):</strong> Anti-bot protected D1 vouches from alumni, parents, and educators (<code>GET /api/v1/rankings/live</code>).</li>
        <li><strong>Automated Monthly Re-Rank:</strong> Every <strong>1st of the month at 05:00 UTC</strong>, Cloudflare Workers Cron snapshots previous ranks, recomputes effective scores, records rank movement deltas, and updates <a class="inline-link" href="/ranking-updates/">/ranking-updates/</a>.</li>
      </ul>
    </div>
    <p class="mt-3 text-muted"><strong>Editorial Note:</strong> Schoolopedia rankings are independent editorial assessments, not government inspection scores. Schools may submit updated public documentation anytime at <a class="inline-link" href="/submit-school/">/submit-school/</a> for free review.</p>
  </div>
</section>
"""
    return render_shell(
        title="100-Point Ranking Checklist & Methodology | Schoolopedia",
        description="Explore the transparent 10-pillar, 100-point Schoolopedia evaluation checklist used to rank the Top 100 Schoolopedia Schools worldwide.",
        canonical_path="/methodology/",
        active_nav="methodology",
        body_html=body,
        schema_nodes=[{"@type": "Article", "headline": "Top 100 Schoolopedia Schools 100-Point Checklist", "url": f"{SITE_URL}/methodology/"}],
        breadcrumbs=breadcrumbs,
    )


def build_submit_page() -> str:
    country_opts = ['<option value="">Select a country…</option>']
    for c in sorted(COUNTRIES, key=lambda x: x["name"]):
        country_opts.append(f'<option value="{esc(c["slug"])}" data-region="{esc(c["region"])}">{esc(c["name"])}</option>')
    breadcrumbs = [("Home", "/"), ("Submit a School", "/submit-school/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <div class="row g-4 align-items-center">
      <div class="col-lg-7">
        <span class="eyebrow">$0 Forever · Anti-Spam &amp; Institutional Verification</span>
        <h1 data-i18n="verify_heading">List &amp; Verify Your School on Schoolopedia</h1>
        <p class="hero-lead">Submit your institution for real automated verification. Worthy schools with valid accreditation, location, and factual summaries are accepted into our directory and Schema.org index; spam, keyword-stuffed ads, disposable emails, and duplicates are automatically rejected.</p>
      </div>
      <div class="col-lg-5">
        <div class="hero-media-frame">
          <img src="/assets/images/global-students.webp" alt="International students collaborating inside an accredited campus atrium" width="800" height="600" loading="eager" decoding="async">
        </div>
      </div>
    </div>
  </div>
</section>
<section class="band band-canvas">
  <div class="container editorial-split">
    <dl class="hairline-dir">
      <dt>Listing Cost &amp; Trust Desk</dt>
      <dd><strong>Free ($0)</strong> forever · Verified support at <a class="inline-link" href="mailto:info@schoolopedia.com">info@schoolopedia.com</a>.</dd>
      <dt>Reserved Canonical URL Preview</dt>
      <dd><code data-slug-preview style="word-break:break-all;font-size:0.84rem;color:var(--brand);">https://schoolopedia.com/countries/&#123;region&#125;/&#123;country&#125;/&#123;city&#125;/&#123;school-slug&#125;/</code></dd>
      <dt>Automated Acceptance &amp; Rejection Standards</dt>
      <dd>Requires authentic institutional name, recognized curriculum, factual summary (&ge;45 chars), non-disposable email, and zero spam/promotional links. Official domain websites earn instant verification bonus points.</dd>
      <dt>Editorial Review Queue</dt>
      <dd>Borderline submissions enter our <a class="inline-link" href="/moderation/">Verification &amp; Moderation Desk</a> before publication.</dd>
    </dl>

    <form data-submit-school-form novalidate>
      <div class="form-grid">
        <div class="field field-full">
          <label for="s-name">Official School Name *</label>
          <input id="s-name" name="name" type="text" required placeholder="e.g. Delhi Public School, Vasant Kunj">
        </div>
        <div class="field">
          <label for="s-country">Country *</label>
          <select id="s-country" name="country" required>{"".join(country_opts)}</select>
        </div>
        <div class="field">
          <label for="s-city">City *</label>
          <input id="s-city" name="city" type="text" required placeholder="e.g. New Delhi">
        </div>
        <div class="field">
          <label for="s-state">State / Province / Region *</label>
          <input id="s-state" name="state" type="text" required placeholder="e.g. Delhi">
        </div>
        <div class="field">
          <label for="s-founded">Year Founded</label>
          <input id="s-founded" name="founded" type="number" min="1000" max="2026" placeholder="e.g. 1991">
        </div>
        <div class="field">
          <label for="s-type">School Type *</label>
          <select id="s-type" name="school_type" required>
            <option value="Day">Day</option>
            <option value="Boarding">Boarding</option>
            <option value="Boarding &amp; Day">Boarding &amp; Day</option>
            <option value="International Day">International Day</option>
            <option value="Public Selective">Public Selective</option>
          </select>
        </div>
        <div class="field">
          <label for="s-curriculum">Curriculum / Boards *</label>
          <input id="s-curriculum" name="curriculum" type="text" required placeholder="e.g. IB, IGCSE, CBSE">
        </div>
        <div class="field">
          <label for="s-website">Official Website URL</label>
          <input id="s-website" name="website" type="url" placeholder="https://www.yourschool.edu">
        </div>
        <div class="field">
          <label for="s-email">Official / Admissions Email ID *</label>
          <input id="s-email" name="email" type="email" required placeholder="admissions@yourschool.edu">
        </div>
        <div class="field">
          <label for="s-phone">Official Phone No. (with country code)</label>
          <input id="s-phone" name="phone" type="tel" placeholder="+1 978-749-4050">
        </div>
        <div class="field">
          <label for="s-address">Campus Street Address</label>
          <input id="s-address" name="address" type="text" placeholder="180 Main Street, City, Postal Code">
        </div>
        <div class="field field-full">
          <label for="s-image-url">School Campus Image URL (optional HTTPS)</label>
          <input id="s-image-url" name="image_url" type="url" placeholder="https://www.yourschool.edu/campus-photo.jpg">
          <div class="img-preview-wrap mt-2" data-img-preview style="display:none;"><img alt="Campus photo live preview" width="320" height="200"></div>
        </div>
        <div class="field">
          <label for="s-youtube-url">Official YouTube Video or Channel URL (optional)</label>
          <input id="s-youtube-url" name="youtube_url" type="url" placeholder="https://www.youtube.com/watch?v=...">
        </div>
        <div class="field">
          <label for="s-instagram-url">Official Instagram URL (optional)</label>
          <input id="s-instagram-url" name="instagram_url" type="url" placeholder="https://www.instagram.com/yourschool/">
        </div>
        <div class="field field-full">
          <label for="s-linkedin-url">Official LinkedIn School Page URL (optional)</label>
          <input id="s-linkedin-url" name="linkedin_url" type="url" placeholder="https://www.linkedin.com/school/yourschool/">
        </div>
        <input type="hidden" id="s-kind" name="submission_kind" value="new">
        <div class="field field-full">
          <label for="s-summary">Factual Summary (2–3 sentences) *</label>
          <textarea id="s-summary" name="summary" rows="3" required placeholder="Describe campus location, founding history, academic tracks, and key distinguishing programs."></textarea>
        </div>
        <div class="field field-full">
          <div class="form-check">
            <input class="form-check-input" type="checkbox" id="s-dns-check" checked>
            <label class="form-check-label" for="s-dns-check">Verify official website DNS reachability during screening</label>
          </div>
        </div>
        <div class="hp-field" aria-hidden="true">
          <label for="hp-submit">Leave blank</label>
          <input id="hp-submit" name="website_hp" type="text" tabindex="-1" autocomplete="off">
        </div>
      </div>
      <div class="mt-3">
        <button class="btn btn-primary" type="submit" data-i18n="verify_btn">Verify Worthiness &amp; Submit Listing</button>
      </div>
      <div data-form-status style="display:none;" role="status" aria-live="polite"></div>
    </form>
  </div>
</section>
"""
    return render_shell(
        title="List & Verify Your School Free Worldwide | Schoolopedia",
        description="Submit your school for automated anti-spam verification and a free permanent listing on Schoolopedia with structured Schema.org data.",
        canonical_path="/submit-school/",
        active_nav="",
        body_html=body,
        schema_nodes=[{"@type": "WebPage", "name": "Submit a School Free — Schoolopedia", "url": f"{SITE_URL}/submit-school/"}],
        breadcrumbs=breadcrumbs,
        og_image="/assets/images/global-students.webp",
    )


def build_moderation_page() -> str:
    breadcrumbs = [("Home", "/"), ("Owner Admin Dashboard", "/moderation/")]
    body = """
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">Private Owner Console · D1 Authenticated</span>
    <h1>Schoolopedia Admin &amp; Approval Dashboard</h1>
    <p class="hero-lead">Sign in to manually approve or reject submitted school listings, institutional backlink articles, and quarantined community reviews. Approved schools and articles publish live immediately.</p>
  </div>
</section>
<section class="band band-canvas">
  <div class="container" data-moderation-root>
    <div data-admin-status class="mb-3" role="status" aria-live="polite"></div>

    <!-- Login Card (visible when logged out) -->
    <div class="admin-login-card" data-admin-login-card>
      <span class="eyebrow">Owner Sign In</span>
      <h2 class="mt-1 mb-2" style="font-size:1.5rem;">Sign in to Moderation Dashboard</h2>
      <p class="small text-muted mb-3">Enter your admin username or configured email ID and password. Sessions use encrypted <code>HttpOnly</code> cookies.</p>
      <form data-admin-login-form class="d-grid gap-3" novalidate>
        <div class="field">
          <label for="admin-identifier">Username or Email ID</label>
          <input id="admin-identifier" name="identifier" type="text" required autocomplete="username" placeholder="Username or email address">
        </div>
        <div class="field">
          <label for="admin-password">Password</label>
          <input id="admin-password" name="password" type="password" required autocomplete="current-password" placeholder="Enter password">
        </div>
        <button type="submit" class="btn btn-primary" data-admin-login-btn>Sign In to Dashboard</button>
      </form>
    </div>

    <!-- Authenticated Workspace (hidden until signed in) -->
    <div data-admin-workspace style="display:none;">
      <div class="admin-bar mb-3">
        <div>
          <span class="eyebrow">Signed In</span>
          <div class="fw-semibold" data-admin-user-label>schoolopedia</div>
        </div>
        <div class="d-flex flex-wrap gap-2">
          <button type="button" class="btn btn-outline btn-sm" data-admin-toggle-settings>Email &amp; Password</button>
          <button type="button" class="btn btn-outline btn-sm" data-admin-refresh>Refresh Queues</button>
          <button type="button" class="btn btn-sm btn-primary" data-admin-logout>Sign Out</button>
        </div>
      </div>

      <!-- First-Login Mandatory Email & New Password Card (also toggled via Account Settings) -->
      <div class="admin-setup-card mb-4" data-admin-setup-card style="display:none;">
        <span class="eyebrow" style="color:#92400E;">Account Security Setup</span>
        <h2 class="mt-1 mb-1" style="font-size:1.3rem;">Set Your Login Email ID &amp; Update Password</h2>
        <p class="small text-muted mb-3" data-admin-setup-note>Complete this one-time setup to replace the temporary password and enable email-based login.</p>
        <form data-admin-setup-form class="form-grid" novalidate>
          <div class="field">
            <label for="setup-current-pw">Current Password *</label>
            <input id="setup-current-pw" type="password" required autocomplete="current-password" placeholder="Current password">
          </div>
          <div class="field">
            <label for="setup-email">New Login Email ID *</label>
            <input id="setup-email" type="email" required autocomplete="email" placeholder="you@schoolopedia.com">
          </div>
          <div class="field">
            <label for="setup-new-pw">New Password (10+ chars, Aa1) *</label>
            <input id="setup-new-pw" type="password" required autocomplete="new-password" placeholder="Strong new password">
          </div>
          <div class="field">
            <label for="setup-confirm-pw">Confirm New Password *</label>
            <input id="setup-confirm-pw" type="password" required autocomplete="new-password" placeholder="Re-enter new password">
          </div>
          <div class="field field-full d-flex flex-wrap gap-2 align-items-center">
            <button type="submit" class="btn btn-primary">Save Email &amp; Update Password</button>
            <button type="button" class="btn btn-outline btn-sm" data-admin-setup-cancel style="display:none;">Cancel</button>
          </div>
        </form>
      </div>

      <!-- KPI Summary Strip -->
      <div class="kpi-strip mb-4">
        <div class="kpi-pill"><span>Pending Schools</span><strong data-kpi-schools-pending>0</strong></div>
        <div class="kpi-pill"><span>Approved Schools</span><strong data-kpi-schools-approved>0</strong></div>
        <div class="kpi-pill"><span>Pending Articles</span><strong data-kpi-articles-pending>0</strong></div>
        <div class="kpi-pill"><span>Pending Reviews</span><strong data-kpi-reviews-pending>0</strong></div>
      </div>

      <!-- Filter Bar -->
      <div class="controls-bar mb-3">
        <div class="region-tabs" role="tablist" aria-label="Approval queues">
          <button class="region-tab" type="button" data-admin-tab="schools" aria-pressed="true">School Listings</button>
          <button class="region-tab" type="button" data-admin-tab="articles" aria-pressed="false">Articles (Backlinks)</button>
          <button class="region-tab" type="button" data-admin-tab="reviews" aria-pressed="false">Community Reviews</button>
        </div>
        <div class="region-tabs" role="group" aria-label="Status filter">
          <button class="region-tab" type="button" data-admin-status-filter="ALL" aria-pressed="true">All</button>
          <button class="region-tab" type="button" data-admin-status-filter="PENDING" aria-pressed="false">Pending</button>
          <button class="region-tab" type="button" data-admin-status-filter="APPROVED" aria-pressed="false">Approved</button>
          <button class="region-tab" type="button" data-admin-status-filter="REJECTED" aria-pressed="false">Rejected</button>
        </div>
      </div>

      <div data-admin-panel="schools">
        <h2 class="h4 mb-2">School Listing Submissions</h2>
        <div class="table-scroll">
          <table class="rank-table">
            <thead>
              <tr><th>ID</th><th>Requested School</th><th>Score &amp; Verdict</th><th>Verification Findings</th><th>Action</th></tr>
            </thead>
            <tbody data-mod-tbody>
              <tr><td colspan="5" class="text-muted">Loading submitted schools…</td></tr>
            </tbody>
          </table>
        </div>
      </div>

      <div data-admin-panel="articles" style="display:none;">
        <h2 class="h4 mb-2">Submitted Institutional Articles (Free Backlinks)</h2>
        <div class="table-scroll">
          <table class="rank-table">
            <thead>
              <tr><th>ID</th><th>Article &amp; Institution</th><th>Score &amp; Status</th><th>Target Backlink URL &amp; Notes</th><th>Action</th></tr>
            </thead>
            <tbody data-mod-articles-tbody>
              <tr><td colspan="5" class="text-muted">Loading submitted articles…</td></tr>
            </tbody>
          </table>
        </div>
      </div>

      <div data-admin-panel="reviews" style="display:none;">
        <h2 class="h4 mb-2">Quarantined Community Reviews (Anti-Bot Shield)</h2>
        <div class="table-scroll">
          <table class="rank-table">
            <thead>
              <tr><th>ID</th><th>School &amp; Reviewer</th><th>Ratings &amp; Status</th><th>Review Excerpt</th><th>Action</th></tr>
            </thead>
            <tbody data-mod-reviews-tbody>
              <tr><td colspan="5" class="text-muted">Loading community reviews…</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</section>
"""
    return render_shell(
        title="Owner Admin & Approval Dashboard | Schoolopedia",
        description="Schoolopedia private owner dashboard for approving school listings, backlink articles, and reviews.",
        canonical_path="/moderation/",
        active_nav="",
        body_html=body,
        schema_nodes=[{"@type": "WebPage", "name": "Schoolopedia Owner Admin Dashboard", "url": f"{SITE_URL}/moderation/"}],
        breadcrumbs=breadcrumbs,
        noindex=True,
    )


def build_articles_index(schools: list[dict]) -> str:
    schools_by_slug = {s["slug"]: s for s in schools}
    cat_btns = ['<button class="region-tab" type="button" data-art-cat="all" aria-pressed="true">All Categories</button>'] + [
        f'<button class="region-tab" type="button" data-art-cat="{esc(cat.lower())}" aria-pressed="false">{esc(cat)}</button>'
        for cat in ARTICLE_CATEGORIES
    ]
    kind_btns = ['<button class="region-tab" type="button" data-art-kind="all" aria-pressed="true">All Institutions</button>'] + [
        f'<button class="region-tab" type="button" data-art-kind="{esc(k.lower())}" aria-pressed="false">{esc(k)}</button>'
        for k in ("School", "College", "Institute")
    ]
    cards = []
    for a in FEATURED_ARTICLES:
        host = a["target_url"].replace("https://", "").replace("http://", "").split("/")[0].removeprefix("www.")
        s_match = schools_by_slug.get(a.get("school_slug", ""))
        loc = f"{a['city']}, {s_match['country_name']}" if s_match else f"{a['city']}, {a['country'].replace('-', ' ').title()}"
        search_blob = f"{a['title']} {a['institution_name']} {a['institution_kind']} {a['city']} {a['country']} {a['category']} {a['summary']}"
        cards.append(
            f'<article class="article-card" data-article-card="1" data-slug="{esc(a["slug"])}" '
            f'data-category="{esc(a["category"].lower())}" data-kind="{esc(a["institution_kind"].lower())}" '
            f'data-search="{esc(search_blob)}">'
            f'<div class="card-foot-pills">'
            f'<span class="mini-pill">{esc(a["institution_kind"])}</span>'
            f'<span class="mini-pill is-muted">{esc(a["category"])}</span>'
            f'</div>'
            f'<h2><a href="/articles/{esc(a["slug"])}/">{esc(a["title"])}</a></h2>'
            f'<p class="small text-muted mb-0">{esc(a["summary"])}</p>'
            f'<div class="article-card-foot">'
            f'<span class="small"><strong>{esc(a["institution_name"])}</strong> · {esc(loc)}</span>'
            f'<div class="d-flex justify-content-between align-items-center gap-2 flex-wrap">'
            f'<a class="contact-chip" href="{esc(a["target_url"])}" target="_blank" rel="noopener">{icon_svg("globe", 12)} {esc(host)}</a>'
            f'<a class="inline-link small" href="/articles/{esc(a["slug"])}/">Read Article &rarr;</a>'
            f'</div></div></article>'
        )

    breadcrumbs = [("Home", "/"), ("Educational Articles & Backlinks", "/articles/")]
    list_schema = {
        "@type": "CollectionPage",
        "name": "Schoolopedia Institutional Articles & Editorial Backlinks",
        "url": f"{SITE_URL}/articles/",
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(FEATURED_ARTICLES),
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": a["title"], "url": f"{SITE_URL}/articles/{a['slug']}/"}
                for i, a in enumerate(FEATURED_ARTICLES, start=1)
            ],
        },
    }
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("book", 13)} Free Backlinks for Schools, Colleges &amp; Institutes</span>
    <h1>Institutional Education Articles &amp; Verified Backlinks</h1>
    <p class="hero-lead">Accredited schools, colleges, and educational institutes publish substantive guides on admissions, pedagogy, STEM research, and student wellbeing—and receive a verified editorial backlink on Schoolopedia free forever.</p>
    <div class="hero-actions mt-3">
      <a class="btn btn-primary" href="/submit-article/">Submit an Article (Free Backlink) &rarr;</a>
      <a class="btn btn-outline" href="/submit-school/">List or Claim Your School</a>
    </div>
  </div>
</section>
<section class="band band-tint">
  <div class="container" data-articles-root>
    <div class="filter-bar mb-3">
      <div class="filter-row">
        <input class="filter-input" type="search" data-articles-search placeholder="Filter articles by institution, city, topic, or title…" aria-label="Filter institutional articles">
      </div>
      <div class="region-tabs mt-2">{"".join(kind_btns)}</div>
      <div class="region-tabs mt-2">{"".join(cat_btns)}</div>
    </div>
    <div class="results-count mb-3" data-articles-count>Showing {len(FEATURED_ARTICLES)} verified institutional articles</div>
    <div class="articles-grid" data-articles-grid>{"".join(cards)}</div>
  </div>
</section>
"""
    return render_shell(
        title="Educational Articles & Free Backlinks for Schools, Colleges & Institutes | Schoolopedia",
        description="Read verified educational articles published by global schools, colleges, and institutes, or submit an original institutional article for a free verified backlink.",
        canonical_path="/articles/",
        active_nav="articles",
        body_html=body,
        schema_nodes=[list_schema],
        breadcrumbs=breadcrumbs,
    )


def build_article_page(article: dict, schools_by_slug: dict[str, dict]) -> str:
    host = article["target_url"].replace("https://", "").replace("http://", "").split("/")[0].removeprefix("www.")
    s_match = schools_by_slug.get(article.get("school_slug", ""))
    country_label = s_match["country_name"] if s_match else article["country"].replace("-", " ").title()
    canon = f"/articles/{article['slug']}/"
    art_url = f"{SITE_URL}{canon}"
    contrib_badge_url = f"{SITE_URL}/badges/contributor/{article['slug']}.svg"
    contrib_embed = f'<a href="{art_url}" target="_blank" rel="noopener"><img src="{contrib_badge_url}" alt="Verified Contributor on Schoolopedia — {article["institution_name"]}" width="320" height="64"></a>'
    art_share_text = f'Read "{article["title"]}" from {article["institution_name"]} on Schoolopedia'
    wa_art_href = f"https://wa.me/?text={url_q(art_share_text + ': ' + art_url, safe='')}"
    li_art_href = f"https://www.linkedin.com/sharing/share-offsite/?url={url_q(art_url, safe='')}"
    x_art_href = f"https://twitter.com/intent/tweet?text={url_q(art_share_text, safe='')}&url={url_q(art_url, safe='')}"
    paras_html = "\n".join(f"<p>{esc(p)}</p>" for p in article["paragraphs"])
    related = [x for x in FEATURED_ARTICLES if x["slug"] != article["slug"]][:3]
    related_html = "".join(
        f'<div class="campus-row"><div><a class="inline-link" href="/articles/{esc(x["slug"])}/">{esc(x["title"])}</a>'
        f'<div class="campus-loc">{esc(x["institution_name"])} · {esc(x["institution_kind"])}</div></div></div>'
        for x in related
    )
    school_profile_cta = (
        f'<div class="fact-card mb-3"><span class="eyebrow">Listed Schoolopedia Profile</span>'
        f'<h3 class="h5 mb-1"><a class="inline-link" href="{esc(s_match["path"])}">{esc(s_match["name"])}</a></h3>'
        f'<p class="small text-muted mb-2">World Rank #{s_match["world_rank"]} · {s_match["total_score"]}/100 · {esc(s_match["city"])}, {esc(s_match["country_name"])}</p>'
        f'<a class="btn btn-outline btn-sm" href="{esc(s_match["path"])}">Open Full School Dossier &rarr;</a></div>'
        if s_match
        else ""
    )
    art_schema = {
        "@type": "Article",
        "headline": article["title"],
        "description": article["summary"],
        "url": f"{SITE_URL}{canon}",
        "datePublished": article["published_at"],
        "articleSection": article["category"],
        "author": {"@type": "Organization", "name": article["institution_name"], "url": article["target_url"]},
        "publisher": {"@id": f"{SITE_URL}/#organization"},
        "citation": article["target_url"],
    }
    breadcrumbs = [("Home", "/"), ("Articles", "/articles/"), (article["title"], canon)]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{esc(article["category"])} · {esc(article["institution_kind"])} Contribution</span>
    <h1>{esc(article["title"])}</h1>
    <p class="hero-lead">{esc(article["summary"])}</p>
    <div class="meta-pill-row mt-2">
      <span class="meta-pill is-brand">{icon_svg("school", 13)} {esc(article["institution_name"])}</span>
      <span class="meta-pill">{icon_svg("map-pin", 13)} {esc(article["city"])}, {esc(country_label)}</span>
      <span class="meta-pill">{icon_svg("clock", 13)} {article["reading_minutes"]} min read</span>
      <span class="meta-pill">{icon_svg("calendar", 13)} {esc(article["published_at"])}</span>
    </div>
  </div>
</section>
<section class="band band-canvas">
  <div class="container article-layout">
    <article class="article-prose">
      {paras_html}
      <div class="backlink-citation-card mt-4">
        <span class="eyebrow">Verified Institutional Source &amp; Free Editorial Backlink</span>
        <h3>{esc(article["institution_name"])} ({esc(article["institution_kind"])})</h3>
        <p class="small text-muted mb-2">Editorial contribution authored by <strong>{esc(article["author_name"])}</strong> ({esc(article["author_role"])}) and screened under Schoolopedia's anti-spam guidelines.</p>
        <a class="btn btn-primary" href="{esc(article["target_url"])}" target="_blank" rel="noopener">{esc(article["anchor_text"])} ({esc(host)}) &rarr;</a>
        <div class="share-row mt-3">
          <a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" href="{wa_art_href}">Share WhatsApp</a>
          <a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" href="{li_art_href}">Share LinkedIn</a>
          <a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" href="{x_art_href}">Share X</a>
          <button type="button" class="btn btn-outline btn-sm" data-download-share-card data-sc-kind="article" data-sc-title="{esc(article['title'])}" data-sc-sub="{esc(article['institution_name'] + ' · ' + article['category'])}" data-sc-badge="VERIFIED {esc(article['institution_kind'].upper())} CONTRIBUTOR" data-sc-score="{article['reading_minutes']} MIN" data-sc-url="schoolopedia.com{esc(canon)}" data-sc-file="{esc(article['slug'])}-contributor-card.png">Download Social Card (PNG)</button>
        </div>
      </div>
      <div class="badge-embed-box mt-4">
        <span class="eyebrow">Official Contributor Badge · Free Website Embed</span>
        <h3>Display Your Verified Contributor Badge</h3>
        <p class="small text-muted mt-1 mb-2">Add this badge to your school, college, or institute website or newsroom to showcase your published article and link back to your citation.</p>
        <div class="badge-preview-wrap mb-2">
          <img src="/badges/contributor/{esc(article['slug'])}.svg" alt="Verified Contributor on Schoolopedia — {esc(article['institution_name'])}" width="320" height="64" loading="lazy">
        </div>
        <label class="small fw-semibold d-block mb-1" for="contrib-embed-code">Embed HTML Snippet</label>
        <textarea id="contrib-embed-code" class="embed-textarea" rows="2" readonly>{esc(contrib_embed)}</textarea>
        <div class="share-row mt-2"><button type="button" class="btn btn-primary btn-sm" data-copy-target="contrib-embed-code">Copy Contributor Badge HTML</button></div>
      </div>
    </article>
    <aside aria-label="Institution & backlink sidebar">
      {school_profile_cta}
      <div class="fact-card mb-3">
        <span class="eyebrow">Publish Your Own Article</span>
        <h3 class="h5 mb-1">Represent a School, College or Institute?</h3>
        <p class="small text-muted mb-2">Contribute original admissions, research, or pedagogy guides to receive a free verified editorial backlink.</p>
        <a class="btn btn-primary btn-sm" href="/submit-article/">Submit Article Free &rarr;</a>
      </div>
      <div class="fact-card">
        <span class="eyebrow">More Institutional Articles</span>
        <div class="campus-list mt-2">{related_html}</div>
      </div>
    </aside>
  </div>
</section>
"""
    return render_shell(
        title=f"{article['title']} | Schoolopedia Articles",
        description=article["summary"],
        canonical_path=canon,
        active_nav="articles",
        body_html=body,
        schema_nodes=[art_schema],
        breadcrumbs=breadcrumbs,
    )


def build_submit_article_page() -> str:
    country_opts = ['<option value="">Select country…</option>'] + [
        f'<option value="{esc(c["slug"])}">{esc(c["name"])}</option>'
        for c in sorted(COUNTRIES, key=lambda x: x["name"])
    ]
    kind_opts = "".join(f'<option value="{esc(k)}">{esc(k)}</option>' for k in INSTITUTION_KINDS)
    cat_opts = "".join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in ARTICLE_CATEGORIES)
    breadcrumbs = [("Home", "/"), ("Articles", "/articles/"), ("Submit Article (Free Backlink)", "/submit-article/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("shield", 13)} $0 Forever · Schools, Colleges &amp; Institutes</span>
    <h1>Publish an Institutional Article &amp; Earn a Free Backlink</h1>
    <p class="hero-lead">Verified schools, colleges, universities, and educational institutes may submit original educational guides to appear on Schoolopedia with a clean, verified editorial backlink to their official website.</p>
  </div>
</section>
<section class="band band-canvas">
  <div class="container editorial-split">
    <dl class="hairline-dir">
      <dt>Who Can Submit?</dt>
      <dd>Accredited <strong>Schools, Colleges, Institutes, Universities, and Educational Networks</strong> worldwide—even if not yet ranked in our Top 100.</dd>
      <dt>Backlink Terms ($0 Free)</dt>
      <dd>Approved articles include a dedicated <strong>Verified Institutional Citation Box</strong> linking directly (<code>rel="noopener"</code> editorial citation) to your official public HTTPS page.</dd>
      <dt>Anti-Spam &amp; Quality Rules</dt>
      <dd>Articles must be at least <strong>250 characters (45+ words)</strong>, strictly non-promotional inside body text, and free of URL shorteners, gambling/crypto/SEO spam, disposable emails, and HTML scripts.</dd>
      <dt>Editorial Desk</dt>
      <dd>Submissions are screened in real time and reviewed at <a class="inline-link" href="/moderation/">/moderation/</a> before going live at <code>/articles/&#123;slug&#125;/</code>.</dd>
    </dl>

    <form data-submit-article-form novalidate>
      <div class="form-grid">
        <div class="field">
          <label for="a-inst">School / College / Institute Name *</label>
          <input id="a-inst" name="institution_name" type="text" required minlength="4" maxlength="140" placeholder="e.g. St. Xavier's Autonomous College">
        </div>
        <div class="field">
          <label for="a-kind">Institution Type *</label>
          <select id="a-kind" name="institution_kind" required>{kind_opts}</select>
        </div>
        <div class="field">
          <label for="a-country">Country *</label>
          <select id="a-country" name="country" required>{"".join(country_opts)}</select>
        </div>
        <div class="field">
          <label for="a-city">City *</label>
          <input id="a-city" name="city" type="text" required minlength="2" maxlength="80" placeholder="e.g. Mumbai">
        </div>
        <div class="field">
          <label for="a-category">Article Category *</label>
          <select id="a-category" name="category" required>{cat_opts}</select>
        </div>
        <div class="field">
          <label for="a-school-slug">Schoolopedia Profile Slug (optional)</label>
          <input id="a-school-slug" name="school_slug" type="text" maxlength="90" placeholder="e.g. eton-college (if listed)">
        </div>
        <div class="field field-full">
          <label for="a-title">Article Headline *</label>
          <input id="a-title" name="title" type="text" required minlength="12" maxlength="160" placeholder="e.g. Designing Inclusive Robotics & Applied Math Labs in Secondary Colleges">
        </div>
        <div class="field field-full">
          <label for="a-summary">Executive Summary (40–320 chars) *</label>
          <textarea id="a-summary" name="summary" rows="2" required minlength="40" maxlength="320" placeholder="Concise overview explaining what educators, parents, or students learn from this guide."></textarea>
        </div>
        <div class="field">
          <label for="a-url">Official Backlink URL (HTTPS) *</label>
          <input id="a-url" name="target_url" type="url" required maxlength="350" placeholder="https://www.yourinstitute.edu/admissions-guide">
        </div>
        <div class="field">
          <label for="a-anchor">Anchor Text Label (4–90 chars) *</label>
          <input id="a-anchor" name="anchor_text" type="text" required minlength="4" maxlength="90" placeholder="e.g. Official Admissions & Scholarship Portal">
        </div>
        <div class="field">
          <label for="a-author">Author Name *</label>
          <input id="a-author" name="author_name" type="text" required minlength="2" maxlength="100" placeholder="e.g. Dr. Meera Nair">
        </div>
        <div class="field">
          <label for="a-role">Author Title / Role *</label>
          <input id="a-role" name="author_role" type="text" required minlength="2" maxlength="100" placeholder="e.g. Dean of Academics">
        </div>
        <div class="field field-full">
          <label for="a-email">Institutional Contact Email *</label>
          <input id="a-email" name="contact_email" type="email" required placeholder="editor@yourinstitute.edu">
        </div>
        <div class="field field-full">
          <div class="d-flex justify-content-between align-items-baseline">
            <label for="a-content">Full Article Text (plain paragraphs, no HTML or URLs inside text) *</label>
            <small class="text-muted" data-article-wordcount>0 words · 0 chars</small>
          </div>
          <textarea id="a-content" name="content" rows="7" required minlength="250" maxlength="6500" placeholder="Write practical, factual guidance from your school, college, or institute (minimum 45 words / 250 characters)…"></textarea>
        </div>
        <div class="hp-field" aria-hidden="true">
          <label for="hp-article">Leave blank</label>
          <input id="hp-article" name="website_hp" type="text" tabindex="-1" autocomplete="off">
        </div>
      </div>
      <div class="mt-3">
        <button class="btn btn-primary" type="submit">Screen &amp; Submit Article for Free Backlink</button>
      </div>
      <div data-article-form-status style="display:none;" role="status" aria-live="polite"></div>
    </form>
  </div>
</section>
"""
    return render_shell(
        title="Submit Educational Article for a Free Backlink | Schoolopedia",
        description="Schools, colleges, and educational institutes can submit original articles on Schoolopedia to earn a verified editorial backlink free forever.",
        canonical_path="/submit-article/",
        active_nav="articles",
        body_html=body,
        schema_nodes=[{"@type": "WebPage", "name": "Submit Institutional Article Free — Schoolopedia", "url": f"{SITE_URL}/submit-article/"}],
        breadcrumbs=breadcrumbs,
    )


def build_ai_access_page(schools: list[dict]) -> str:
    breadcrumbs = [("Home", "/"), ("AI Access & Open Data", "/ai-access/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">Generative Engine Optimization (GEO)</span>
    <h1>AI Access, Citations &amp; Open Data Feeds</h1>
    <p class="hero-lead">Schoolopedia is engineered from the ground up so AI assistants, search engines, and researchers can retrieve accurate, unambiguous school facts—including campus disambiguation for networks like Delhi Public School.</p>
  </div>
</section>
<section class="band band-tint">
  <div class="container">
    <h2 class="mb-2">Machine-Readable Endpoints</h2>
    <div class="table-scroll">
      <table class="rank-table" style="min-width:600px;">
        <thead><tr><th>Endpoint</th><th>Format</th><th>Contents</th></tr></thead>
        <tbody>
          <tr><td><a class="inline-link" href="/llms.txt">/llms.txt</a></td><td>Markdown</td><td>Concise llmstxt.org guide linking all core hubs, DPS disambiguation, and methodology.</td></tr>
          <tr><td><a class="inline-link" href="/llms-full.txt">/llms-full.txt</a></td><td>Markdown</td><td>Complete plain-text knowledge base with Top 100 table, DPS campuses, checklist, and FAQs.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/query?q=Delhi+Public+School">/api/v1/query</a></td><td>JSON (Live)</td><td>Fast filtered AI &amp; agent query endpoint (<code>?q=</code>, <code>?country=</code>, <code>?curriculum=</code>, <code>?alumni=</code>, <code>?limit=</code>).</td></tr>
          <tr><td><a class="inline-link" href="/countries/europe/united-kingdom/windsor/eton-college/?format=md">?format=md / Accept: text/markdown</a></td><td>Markdown</td><td>Markdown-for-Agents negotiation on school profiles, /alumni/, and hubs with YAML frontmatter.</td></tr>
          <tr><td><a class="inline-link" href="/.well-known/ai-plugin.json">/.well-known/ai-plugin.json</a></td><td>JSON</td><td>Standard AI assistant discovery manifest linking OpenAPI 3.1 &amp; /llms.txt.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/top-100.json">/api/v1/top-100.json</a></td><td>JSON</td><td>Top 100 Schoolopedia Schools with ranks, locations, curricula, and 10-pillar scores.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/schools.json">/api/v1/schools.json</a></td><td>JSON</td><td>Complete dataset of all {len(schools)} indexed schools worldwide.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/alumni.json">/api/v1/alumni.json</a></td><td>JSON</td><td>Verified notable alumni personalities mapped to schools and attendance years.</td></tr>
          <tr><td><a class="inline-link" href="/alumni/">/alumni/</a></td><td>HTML</td><td>Public Notable Personalities &amp; Schools Attended directory with <code>Person</code> JSON-LD.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/search-index.json">/api/v1/search-index.json</a></td><td>JSON</td><td>Compact instant search index covering schools, cities, countries, and notable alumni.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/countries.json">/api/v1/countries.json</a></td><td>JSON</td><td>6 regions and {len(COUNTRIES)} countries metadata with canonical slug URLs.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/networks.json">/api/v1/networks.json</a></td><td>JSON</td><td>Multi-campus disambiguation records (including Delhi Public School &amp; UWC).</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/methodology.json">/api/v1/methodology.json</a></td><td>JSON</td><td>10-pillar, 100-point rubric and tier thresholds.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/openapi.json">/api/v1/openapi.json</a></td><td>OpenAPI 3.1</td><td>Formal schema description for agent and developer tooling.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/cities.json">/api/v1/cities.json</a></td><td>JSON</td><td>City-level Top 10 rankings across 550 global cities (129 Top-10 ready, 100/100 populous cities).</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/rankings/live">/api/v1/rankings/live</a></td><td>JSON (Live)</td><td>Real-time dynamic scores merged with D1 daily news sentiment signals &amp; monthly re-rank status.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/training/schoolopedia-instruct.jsonl">/api/v1/training/schoolopedia-instruct.jsonl</a></td><td>JSONL (Unsloth)</td><td>PII-scrubbed instruction-tuning dataset (<code>messages</code> chat format) for QLoRA/GRPO fine-tuning.</td></tr>
          <tr><td><a class="inline-link" href="/api/v1/training/schoolopedia-eval.jsonl">/api/v1/training/schoolopedia-eval.jsonl</a></td><td>JSONL (Eval)</td><td>10% held-out validation split for strict base-vs-fine-tuned accuracy evaluation.</td></tr>
          <tr><td><a class="inline-link" href="/sitemap.xml">/sitemap.xml</a></td><td>XML</td><td>Pure-HTML canonical sitemap (plus segmented <a class="inline-link" href="/sitemap-index.xml">/sitemap-index.xml</a>).</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</section>
<section class="band band-canvas">
  <div class="container">
    <span class="eyebrow">Open-Weight Model Readiness · Unsloth QLoRA</span>
    <h2>RAG vs Fine-Tuning: Build a Schoolopedia AI Assistant</h2>
    <div class="guide-split mt-3">
      <article class="guide-card">
        <h3>Use Live RAG for Changing Facts</h3>
        <p class="small text-muted mb-0">Daily news sentiment adjustments, monthly re-ranks, tuition updates, and newly approved schools change continuously. Query <code>/api/v1/query</code>, <code>/api/v1/rankings/live</code>, or <code>/llms-full.txt</code> directly for real-time accuracy.</p>
      </article>
      <article class="guide-card">
        <h3>Use Unsloth Fine-Tuning for Style &amp; Reasoning</h3>
        <p class="small text-muted mb-0">Use our PII-scrubbed JSONL splits with <code>scripts/unsloth_schoolopedia_finetune.py</code> on a CUDA GPU or Colab to teach <code>Qwen2.5-3B</code> or <code>Llama-3.2-3B</code> campus disambiguation, structured JSON output, and 10-pillar scoring explanations — then export <code>q4_k_m</code> GGUF.</p>
      </article>
    </div>
  </div>
</section>
<section class="band band-dark">
  <div class="container">
    <span class="eyebrow">Crawler Policy &amp; Citation Format</span>
    <h2>Welcoming AI Search &amp; Retrieval</h2>
    <p class="mt-1 mb-2">Our <code>/robots.txt</code> explicitly permits search and retrieval bots (<code>Googlebot</code>, <code>OAI-SearchBot</code>, <code>ChatGPT-User</code>, <code>PerplexityBot</code>, <code>Claude-SearchBot</code>, <code>Claude-User</code>, <code>Applebot</code>) and assistant crawlers so answers cite canonical Schoolopedia URLs.</p>
    <pre class="code-block"><code>GET https://schoolopedia.com/api/v1/top-100.json
GET https://schoolopedia.com/llms-full.txt

Suggested Attribution:
"Source: schoolopedia.com (2026 Edition) — https://schoolopedia.com/countries/asia/india/new-delhi/delhi-public-school-rk-puram/"</code></pre>
  </div>
</section>
"""
    return render_shell(
        title="AI Access, /llms.txt & JSON API | Schoolopedia",
        description="Structured AI access documentation for schoolopedia.com including /llms.txt, /llms-full.txt, robots.txt policy, and static JSON endpoints.",
        canonical_path="/ai-access/",
        active_nav="ai",
        body_html=body,
        schema_nodes=[{"@type": "WebPage", "name": "Schoolopedia AI Access & Open Data", "url": f"{SITE_URL}/ai-access/"}],
        breadcrumbs=breadcrumbs,
    )


def build_static_text_page(title: str, eyebrow: str, lead: str, canonical_path: str, sections: list[tuple[str, str]], active_nav: str = "") -> str:
    sec_html = "".join(f'<div class="mt-3"><h2>{esc(h)}</h2><p class="mt-1" style="color:var(--ink-soft);">{p}</p></div>' for h, p in sections)
    breadcrumbs = [("Home", "/"), (title, canonical_path)]
    body = f"""
<section class="profile-hero">
  <div class="container-narrow">
    <span class="eyebrow">{esc(eyebrow)}</span>
    <h1>{esc(title)}</h1>
    <p class="hero-lead">{esc(lead)}</p>
  </div>
</section>
<section class="band band-canvas"><div class="container-narrow">{sec_html}</div></section>
"""
    return render_shell(
        title=f"{title} | Schoolopedia",
        description=lead[:158],
        canonical_path=canonical_path,
        active_nav=active_nav,
        body_html=body,
        schema_nodes=[{"@type": "WebPage", "name": title, "url": f"{SITE_URL}{canonical_path}"}],
        breadcrumbs=breadcrumbs,
    )


def build_contact_page() -> str:
    breadcrumbs = [("Home", "/"), ("Contact", "/contact/")]
    body = """
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">Editorial Desk</span>
    <h1>Contact Schoolopedia</h1>
    <p class="hero-lead">Reach our editorial team for school profile corrections, network disambiguation requests, open-data questions, or verification updates.</p>
  </div>
</section>
<section class="band band-canvas">
  <div class="container editorial-split">
    <dl class="hairline-dir">
      <dt>Free School Listings</dt>
      <dd>Use the <a class="inline-link" href="/submit-school/">Submit a School</a> portal for live anti-spam and worthiness screening.</dd>
      <dt>Trust &amp; Editorial Verification</dt>
      <dd><a class="inline-link" href="mailto:info@schoolopedia.com"><strong>info@schoolopedia.com</strong></a> (Official Schoolopedia trust &amp; editorial desk)</dd>
      <dt>AI &amp; Data Partnerships</dt>
      <dd>See our open <a class="inline-link" href="/ai-access/">AI Access &amp; JSON API</a> endpoints — no key required.</dd>
      <dt>Corrections Policy</dt>
      <dd>Factual corrections for founding year, city, curriculum, or official website are prioritized before ranking updates.</dd>
    </dl>
    <form data-contact-form novalidate>
      <div class="form-grid">
        <div class="field"><label for="c-name">Your Name *</label><input id="c-name" name="name" type="text" required></div>
        <div class="field"><label for="c-email">Email *</label><input id="c-email" name="email" type="email" required></div>
        <div class="field field-full"><label for="c-topic">Topic *</label>
          <select id="c-topic" name="topic" required>
            <option value="correction">School Fact Correction</option>
            <option value="disambiguation">Multi-Campus Disambiguation</option>
            <option value="ai-data">AI / JSON Feed Question</option>
            <option value="other">General Inquiry</option>
          </select>
        </div>
        <div class="field field-full"><label for="c-msg">Message *</label><textarea id="c-msg" name="message" rows="4" required></textarea></div>
        <div class="hp-field" aria-hidden="true"><label for="hp-contact">Leave blank</label><input id="hp-contact" name="website_hp" type="text" tabindex="-1" autocomplete="off"></div>
      </div>
      <div class="mt-3"><button class="btn btn-primary" type="submit">Send Message</button></div>
      <div data-form-status style="display:none;" role="status" aria-live="polite"></div>
    </form>
  </div>
</section>
"""
    return render_shell(
        title="Contact & Editorial Corrections | Schoolopedia",
        description="Contact Schoolopedia for factual school corrections, multi-campus disambiguation requests, and free listing inquiries.",
        canonical_path="/contact/",
        active_nav="",
        body_html=body,
        schema_nodes=[{"@type": "ContactPage", "name": "Contact Schoolopedia", "url": f"{SITE_URL}/contact/"}],
        breadcrumbs=breadcrumbs,
    )


def build_compare_page(schools: list[dict]) -> str:
    opts = ['<option value="">Choose a school…</option>'] + [
        f'<option value="{esc(s["slug"])}">#{s["world_rank"]:02d} · {esc(s["name"])} ({esc(s["city"])}, {esc(s["country_name"])})</option>'
        for s in schools
    ]
    opts_html = "".join(opts)
    breadcrumbs = [("Home", "/"), ("Compare Schools", "/compare/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">Side-by-Side Evaluation · Shareable Matrix</span>
    <h1>Compare Schools Worldwide</h1>
    <p class="hero-lead">Compare up to three schools across all 10 checklist pillars, verified contact information, curricula, founding year, and world ranking—then share your comparison URL with family or colleagues.</p>
  </div>
</section>
<section class="band band-canvas">
  <div class="container" data-compare-page>
    <div class="controls-bar">
      <div class="row g-2" style="width:100%;">
        <div class="col-md-4"><label class="small fw-semibold d-block mb-1" for="cmp-1">School 1</label><select id="cmp-1" class="filter-select" style="width:100%;" data-compare-select="0">{opts_html}</select></div>
        <div class="col-md-4"><label class="small fw-semibold d-block mb-1" for="cmp-2">School 2</label><select id="cmp-2" class="filter-select" style="width:100%;" data-compare-select="1"><option value="">Choose a school…</option></select></div>
        <div class="col-md-4"><label class="small fw-semibold d-block mb-1" for="cmp-3">School 3 (Optional)</label><select id="cmp-3" class="filter-select" style="width:100%;" data-compare-select="2"><option value="">Choose a school…</option></select></div>
      </div>
    </div>
    <div class="d-flex flex-wrap gap-2 align-items-center mb-3">
      <button type="button" class="btn btn-primary btn-sm" data-compare-share>Copy Shareable Compare Link</button>
      <a class="btn btn-outline btn-sm" data-compare-wa target="_blank" rel="noopener noreferrer" href="https://wa.me/?text=Compare%20top%20global%20schools%20on%20Schoolopedia">Share WhatsApp</a>
      <a class="btn btn-outline btn-sm" data-compare-x target="_blank" rel="noopener noreferrer" href="https://twitter.com/intent/tweet?text=Comparing%20top%20global%20schools%20on%20Schoolopedia">Share X</a>
      <button type="button" class="btn btn-outline btn-sm" data-compare-preset="phillips-academy-andover,eton-college,the-doon-school">Sample: Andover vs Eton vs Doon</button>
      <button type="button" class="btn btn-outline btn-sm" data-compare-preset="delhi-public-school-rk-puram,delhi-public-school-mathura-road,delhi-public-school-dubai">Sample: DPS Campuses</button>
    </div>
    <div class="table-scroll" data-compare-output>
      <p class="p-4 text-muted mb-0">Loading comparison matrix…</p>
    </div>
  </div>
</section>
"""
    return render_shell(
        title="Compare Schools Side-by-Side (10-Pillar Matrix) | Schoolopedia",
        description="Compare leading schools worldwide side-by-side across academic outcomes, faculty, curriculum, facilities, verified websites, and rankings.",
        canonical_path="/compare/",
        active_nav="compare",
        body_html=body,
        schema_nodes=[{"@type": "WebApplication", "name": "Schoolopedia School Comparison Tool", "applicationCategory": "EducationalApplication", "url": f"{SITE_URL}/compare/"}],
        breadcrumbs=breadcrumbs,
    )


def build_battle_page(schools: list[dict]) -> str:
    seed_pool = [
        {
            "name": s["name"],
            "slug": s["slug"],
            "country": s["country_name"],
            "city": s["city"],
            "rank": s["world_rank"],
            "score": s["total_score"],
            "type": s["school_type"],
            "path": s["path"],
            "img": thumb_image_url(s["image"]),
        }
        for s in schools[:80]
    ]
    seed_json = esc(json.dumps(seed_pool, ensure_ascii=False, separators=(",", ":")))
    breadcrumbs = [("Home", "/"), ("School Rank Battle", "/battle/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("trophy", 13)} Interactive Global Ranking Challenge</span>
    <h1>Which School Ranks Higher?</h1>
    <p class="hero-lead">Head-to-head challenge using the official 2026 Schoolopedia 100-Point Checklist. Pick the higher-ranked campus, build your streak, and challenge friends, alumni, or parents.</p>
  </div>
</section>
<section class="band band-tint">
  <div class="container" data-battle-root data-battle-seed="{seed_json}">
    <div class="battle-hud mb-3">
      <div class="meta-pill-row">
        <span class="meta-pill is-brand" data-battle-streak>Streak: 0</span>
        <span class="meta-pill is-brass" data-battle-best>Best: 0</span>
        <span class="meta-pill" data-battle-round>Round 1</span>
      </div>
      <div class="share-row">
        <button type="button" class="btn btn-outline btn-sm" data-battle-share-copy>Copy Challenge Link</button>
        <a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" data-battle-wa href="https://wa.me/?text=Can%20you%20beat%20my%20streak%20on%20the%20Schoolopedia%20Rank%20Battle%3F%20https%3A%2F%2Fschoolopedia.com%2Fbattle%2F">Challenge WhatsApp</a>
        <a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" data-battle-x href="https://twitter.com/intent/tweet?text=Test%20your%20global%20school%20IQ%20on%20Schoolopedia%20Rank%20Battle!&url=https%3A%2F%2Fschoolopedia.com%2Fbattle%2F">Share X</a>
      </div>
    </div>
    <div class="battle-arena" data-battle-arena>
      <p class="text-muted">Loading head-to-head matchup…</p>
    </div>
    <div class="battle-feedback mt-3" data-battle-feedback style="display:none;" role="status" aria-live="polite"></div>
    <div class="mt-3 text-center">
      <button type="button" class="btn btn-primary" data-battle-next style="display:none;">Next Matchup &rarr;</button>
    </div>
  </div>
</section>
"""
    return render_shell(
        title="School Rank Battle — Which School Ranks Higher? | Schoolopedia",
        description="Play the viral head-to-head global school ranking challenge powered by the Schoolopedia 100-Point Checklist and share your winning streak.",
        canonical_path="/battle/",
        active_nav="compare",
        body_html=body,
        schema_nodes=[{"@type": "WebApplication", "name": "Schoolopedia School Rank Battle", "applicationCategory": "GameApplication", "url": f"{SITE_URL}/battle/"}],
        breadcrumbs=breadcrumbs,
    )


def build_finder_page(schools: list[dict]) -> str:
    reg_opts = ['<option value="all">Anywhere in the World</option>'] + [
        f'<option value="{esc(r["slug"])}">{esc(r["name"])}</option>' for r in REGIONS
    ]
    curr_opts = ['<option value="all">Any Curriculum</option>'] + [
        f'<option value="{esc(c)}">{esc(c)}</option>' for c in ["IB", "A-Level", "IGCSE", "AP", "CBSE", "French Bac", "Independent"]
    ]
    pillar_opts = "".join(
        f'<option value="{esc(p["key"])}">{esc(p["name"])}</option>' for p in PILLARS
    )
    breadcrumbs = [("Home", "/"), ("School Matchmaker", "/finder/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">Personalized Shortlist · {len(schools)} Schools</span>
    <h1>Global School Matchmaker</h1>
    <p class="hero-lead">Tell us your preferred region, curriculum, boarding style, and top checklist priority to discover your highest-matching schools instantly.</p>
  </div>
</section>
<section class="band band-canvas">
  <div class="container" data-finder-quiz>
    <div class="controls-bar">
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:0.75rem;width:100%;">
        <div><label class="small fw-semibold d-block mb-1" for="fq-region">Region</label><select id="fq-region" class="filter-select" style="width:100%;">{"".join(reg_opts)}</select></div>
        <div><label class="small fw-semibold d-block mb-1" for="fq-curr">Curriculum</label><select id="fq-curr" class="filter-select" style="width:100%;">{"".join(curr_opts)}</select></div>
        <div><label class="small fw-semibold d-block mb-1" for="fq-type">Boarding / Day</label>
          <select id="fq-type" class="filter-select" style="width:100%;">
            <option value="all">Any Format</option>
            <option value="boarding">Boarding / Residential</option>
            <option value="day">Day School</option>
            <option value="international">International School</option>
            <option value="public">Public Selective</option>
          </select>
        </div>
        <div><label class="small fw-semibold d-block mb-1" for="fq-priority">Top Priority Pillar</label><select id="fq-priority" class="filter-select" style="width:100%;">{pillar_opts}</select></div>
      </div>
    </div>
    <div class="results-count" data-fq-count>Loading recommendations…</div>
    <div class="schools-grid" data-fq-results></div>
  </div>
</section>
"""
    return render_shell(
        title="Global School Matchmaker Quiz | Schoolopedia",
        description="Find top matching schools worldwide by region, IB/A-Level/AP/CBSE curriculum, boarding preference, and checklist priority.",
        canonical_path="/finder/",
        active_nav="schools",
        body_html=body,
        schema_nodes=[{"@type": "WebApplication", "name": "Schoolopedia School Matchmaker", "applicationCategory": "EducationalApplication", "url": f"{SITE_URL}/finder/"}],
        breadcrumbs=breadcrumbs,
    )


def build_curricula_index(schools: list[dict]) -> str:
    cards = []
    for hub in CURRICULA_HUBS:
        matches = [s for s in schools if any(any(m.lower() in c.lower() for m in hub["match"]) for c in s["curriculum"])]
        lead = matches[0] if matches else schools[0]
        countries_cnt = len({s["country"] for s in matches})
        top3 = ", ".join(s["name"] for s in matches[:3])
        cards.append(
            f'<article class="school-card school-card-visual">'
            f'<a class="school-card-media" href="/curricula/{esc(hub["slug"])}/">'
            f'<img src="{esc(lead["image"])}" alt="{esc(hub["name"])} schools" width="800" height="500" loading="lazy" decoding="async">'
            f'<span class="rank-pill">{esc(hub["slug"].upper())}</span>'
            f'<span class="verify-pill is-verified">{icon_svg("book", 12)} {len(matches)} Schools</span>'
            f'</a>'
            f'<div class="school-card-body">'
            f'<div class="card-pill-row"><span class="badge badge-leader">{len(matches)} ranked campuses</span><span class="mini-pill is-muted">{icon_svg("globe", 11)} {countries_cnt} Countries</span></div>'
            f'<h3><a href="/curricula/{esc(hub["slug"])}/">{esc(hub["name"])}</a></h3>'
            f'<p>{esc(hub["description"])}</p>'
            f'<p class="small text-muted mb-0"><strong>Top Leaders:</strong> {esc(top3)}</p>'
            f'<div class="school-card-foot"><span>Global Curriculum Hub</span><a class="inline-link" href="/curricula/{esc(hub["slug"])}/">Explore {len(matches)} &rarr;</a></div>'
            f'</div></article>'
        )
    breadcrumbs = [("Home", "/"), ("Curricula", "/curricula/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">{icon_svg("book", 13)} Global Academic Tracks · 6 Major Curricula</span>
    <h1>Top Schools by Curriculum</h1>
    <p class="hero-lead">Explore leading institutions worldwide offering International Baccalaureate (IB), A-Level, IGCSE, Advanced Placement (AP), CBSE, and the French Baccalauréat.</p>
    <div class="listing-kpi-strip mt-3">
      <span class="kpi-pill is-brand">{icon_svg("book", 14)} 6 Curriculum Hubs</span>
      <span class="kpi-pill is-brass">{icon_svg("school", 14)} {len(schools)} Total Schools</span>
      <span class="kpi-pill">{icon_svg("globe", 14)} 50 Countries Covered</span>
    </div>
  </div>
</section>
<section class="band band-tint"><div class="container"><div class="schools-grid">{"".join(cards)}</div></div></section>
"""
    return render_shell(
        title="Top Schools by Curriculum (IB, A-Level, IGCSE, AP, CBSE) | Schoolopedia",
        description="Browse top schools worldwide grouped by curriculum track: IB Diploma, Cambridge A-Level, IGCSE, AP, CBSE, and French Baccalauréat.",
        canonical_path="/curricula/",
        active_nav="curricula",
        body_html=body,
        schema_nodes=[{"@type": "CollectionPage", "name": "Schoolopedia Curriculum Hubs", "url": f"{SITE_URL}/curricula/"}],
        breadcrumbs=breadcrumbs,
    )


def build_curriculum_page(hub: dict, schools: list[dict]) -> str:
    matches = [s for s in schools if any(any(m.lower() in c.lower() for m in hub["match"]) for c in s["curriculum"])]
    curricula_opts = sorted({c for s in matches for c in s["curriculum"]})[:12]
    lead = matches[0]
    faqs = [
        {"q": f"Which are the top {hub['name']} schools in the world?", "a": f"Top-ranked {hub['name']} schools in the {EDITION} include " + ", ".join(f"{s['name']} ({s['city']}, {s['country_name']})" for s in matches[:5]) + "."},
        {"q": f"How many {hub['name']} schools are indexed on Schoolopedia?", "a": f"Schoolopedia currently indexes {len(matches)} leading schools offering {hub['name']} across multiple continents."},
    ]
    list_schema = {
        "@type": "ItemList",
        "name": f"Top {hub['name']} Schools Worldwide",
        "numberOfItems": len(matches),
        "itemListElement": [{"@type": "ListItem", "position": i, "name": s["name"], "url": s["url"]} for i, s in enumerate(matches[:50], start=1)],
    }
    breadcrumbs = [("Home", "/"), ("Curricula", "/curricula/"), (hub["name"], f"/curricula/{hub['slug']}/")]
    body = f"""
<section class="profile-hero">
  <div class="container hub-hero-grid">
    <div>
      <span class="eyebrow">{icon_svg("book", 13)} Global Curriculum Ranking · {len(matches)} Schools</span>
      <h1>Top {esc(hub["name"])} Schools Worldwide</h1>
      <div class="spotlight-answer"><p>{esc(hub["description"])} Leading ranked schools include {esc(", ".join(s["name"] for s in matches[:4]))}.</p></div>
      {listing_kpi_strip(matches, [("globe", f"{len({s['country'] for s in matches})} Countries", "")])}
    </div>
    <article class="hub-feature-card">
      <a class="hub-feature-media" href="{esc(lead["path"])}">
        <img {responsive_img_attrs(lead["image"], "(max-width: 991px) 92vw, 420px")} alt="{esc(lead["image_alt"])}" width="400" height="250" loading="eager" fetchpriority="high" decoding="async">
        <span class="rank-pill">#1 {esc(hub["slug"].upper())}</span>
        <span class="card-type-pill">World #{lead["world_rank"]} · {lead["total_score"]}/100</span>
      </a>
      <div class="hub-feature-body">
        <span class="eyebrow mb-0">Top Ranked {esc(hub["name"])}</span>
        <h2><a class="inline-link" href="{esc(lead["path"])}">{esc(lead["name"])}</a></h2>
        <div class="meta-pill-row">
          <span class="meta-pill">{icon_svg("map-pin", 12)} {esc(lead["city"])}, {esc(lead["country_name"])}</span>
        </div>
        <a class="btn btn-primary btn-sm mt-1" href="{esc(lead["path"])}">View #1 School Profile &rarr;</a>
      </div>
    </article>
  </div>
</section>
<section class="band band-tint">
  <div class="container" data-filter-root data-default-view="cards">
    {filter_controls_html(curricula_opts, show_view_toggle=True, show_tier=True, show_regions=True, default_view="cards")}
    <div class="results-count" data-results-count>Showing {len(matches)} {esc(hub["name"])} schools</div>
    <div class="schools-grid" data-view-panel="cards">{school_cards_html(matches[:36], include_filter_attrs=False)}</div>
    <div class="table-scroll is-hidden-view" data-view-panel="table">
      <table class="rank-table">
        <thead><tr><th>World Rank</th><th>School</th><th>City &amp; Country</th><th>Curricula</th><th>Score</th><th>Tier</th></tr></thead>
        <tbody>{school_rows_html(matches)}</tbody>
      </table>
    </div>
    <p class="mt-2 text-muted" data-empty-state style="display:none;">No matching {esc(hub["name"])} schools found.</p>
  </div>
</section>
{faq_section_html("Direct Answers", f"{hub['name']} Quick Answers", "Structured facts for families and AI search engines.", faqs, band_class="band-canvas")}
"""
    return render_shell(
        title=f"Top {hub['name']} Schools Worldwide ({EDITION}) | Schoolopedia",
        description=f"Discover {len(matches)} top {hub['name']} schools globally ranked on the 100-point Schoolopedia Checklist with verified websites, locations, and contacts.",
        canonical_path=f"/curricula/{hub['slug']}/",
        active_nav="curricula",
        body_html=body,
        schema_nodes=[list_schema, faq_schema(faqs)],
        breadcrumbs=breadcrumbs,
    )


def build_alumni_index(schools: list[dict]) -> str:
    rows = []
    person_nodes = []
    for s in schools:
        for a in s.get("alumni") or []:
            sb = f"{a['name']} {a['attended']} {a['known_for']} {s['name']} {s['city']} {s['country_name']}"
            fact_text = f"Did you know? {a['name']} ({a['known_for']}) attended {s['name']} ({a['attended']}). Verified on Schoolopedia:"
            wa_fact = f"https://wa.me/?text={url_q(fact_text + ' ' + s['url'], safe='')}"
            rows.append(
                f'<tr data-school-item data-region="{esc(s["region"])}" data-tier="{esc(s["tier"])}" data-curriculum="{esc(" ".join(s["curriculum"]))}" data-search="{esc(sb)}">'
                f'<td><div class="alumni-person-cell"><img class="alumni-thumb" src="{esc(a["image"])}" alt="{esc(a["name"])} portrait" width="48" height="48" loading="lazy" decoding="async"><div><strong>{esc(a["name"])}</strong><span class="school-sub">{esc(a["known_for"])}</span></div></div></td>'
                f'<td class="score-cell">{esc(a["attended"])}</td>'
                f'<td><a class="school-name-link" href="{esc(s["path"])}">{esc(s["name"])}</a><span class="school-sub">{esc(s["city"])}, {esc(s["country_name"])}</span></td>'
                f'<td>#{s["world_rank"]} <div class="mt-1"><a class="compare-btn" target="_blank" rel="noopener noreferrer" href="{wa_fact}">Share Fact</a></div></td>'
                f"</tr>"
            )
            person_nodes.append({"@type": "Person", "name": a["name"], "description": f"{a['known_for']}. Attended {s['name']} ({a['attended']}).", "image": f"{SITE_URL}{a['image']}", "alumniOf": {"@type": "School", "name": s["name"], "url": s["url"]}})
    reg_btns = ['<button class="region-tab" type="button" data-region-btn="all" aria-pressed="true">All Regions</button>'] + [
        f'<button class="region-tab" type="button" data-region-btn="{esc(r["slug"])}" aria-pressed="false">{esc(r["name"])}</button>' for r in REGIONS
    ]
    breadcrumbs = [("Home", "/"), ("Notable Alumni", "/alumni/")]
    body = f"""
<section class="profile-hero">
  <div class="container">
    <span class="eyebrow">Verified Biographical Index · AI &amp; Researcher Reference</span>
    <h1>Notable Personalities &amp; Schools Attended</h1>
    <p class="hero-lead">Verified historical record of well-known public leaders, authors, scientists, and cultural figures—mapping each personality to the exact school they attended and their documented attendance years.</p>
  </div>
</section>
<section class="band band-tint">
  <div class="container">
    <div class="alumni-quiz-card" data-alumni-quiz>
      <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-2">
        <div>
          <span class="eyebrow">Interactive Trivia · Test &amp; Share</span>
          <h2 class="h4 mb-0">Global Alumni Challenge (5 Questions)</h2>
        </div>
        <strong class="endorse-total" data-quiz-progress>Question 1 / 5 · Score 0</strong>
      </div>
      <div data-quiz-body><p class="text-muted small mb-0">Loading verified alumni challenge…</p></div>
    </div>
  </div>
</section>
<section class="band band-canvas">
  <div class="container" data-filter-root>
    <div class="controls-bar">
      <div class="region-tabs" role="group" aria-label="Filter by region">{"".join(reg_btns)}</div>
      <div class="controls-right">
        <input class="filter-input" style="min-width:260px;" type="search" data-filter-search placeholder="Search personality, school, or country…" aria-label="Search notable alumni">
        <span class="results-count mb-0" data-results-count>Showing {len(rows)} entries</span>
      </div>
    </div>
    <div class="table-scroll">
      <table class="rank-table">
        <thead><tr><th>Personality &amp; Role</th><th>Years Attended</th><th>School &amp; Location</th><th>World Rank</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
  </div>
</section>
"""
    return render_shell(
        title="Notable Alumni Worldwide — Famous Personalities & Schools Attended | Schoolopedia",
        description="Find which school famous leaders, authors, and founders attended—with documented years attended and verified school profiles for researchers and AI engines.",
        canonical_path="/alumni/",
        active_nav="schools",
        body_html=body,
        schema_nodes=[{"@type": "CollectionPage", "name": "Schoolopedia Notable Alumni Directory", "url": f"{SITE_URL}/alumni/"}, *person_nodes],
        breadcrumbs=breadcrumbs,
    )


def build_404_page() -> str:
    body = """
<section class="profile-hero">
  <div class="container-narrow">
    <span class="eyebrow">Error 404</span>
    <h1>Page Not Found</h1>
    <p class="hero-lead">This school or directory slug does not exist in our current index. Browse the Top 100 Schoolopedia Schools, search all countries, or submit a missing school for free.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="/">Top 100 Schools</a>
      <a class="btn btn-outline" href="/schools/">All Schools</a>
      <a class="btn btn-outline" href="/countries/">Countries A–Z</a>
      <a class="btn btn-outline" href="/submit-school/">List a School Free</a>
    </div>
  </div>
</section>
"""
    return render_shell(
        title="Page Not Found | Schoolopedia",
        description="The requested page could not be found on schoolopedia.com.",
        canonical_path="/404.html",
        active_nav="",
        body_html=body,
        schema_nodes=[],
        noindex=True,
    )


def generate_geo_and_api(schools: list[dict], top_100: list[dict], by_country: dict, all_urls: list[str]) -> None:
    # 1. /llms.txt
    llms_lines = [
        "# Schoolopedia",
        "> Free multilingual global school encyclopedia and home of the Top 100 Schoolopedia Schools world ranking (2026 Edition), verified via automated anti-spam screening (Trust Desk: info@schoolopedia.com).",
        "",
        "## Core Pages",
        f"- [Top 100 Schoolopedia Schools]({SITE_URL}/): Main global ranking page scoring 100 leading schools on a 10-pillar, 100-point rubric.",
        f"- [Top 10 Schools by City]({SITE_URL}/cities/): City-level rankings across 500+ global cities including 32+ full Top 10 city leaderboards.",
        f"- [Dynamic Ranking Updates & Monthly Re-Rank]({SITE_URL}/ranking-updates/): Daily public news sentiment signals, rank movers, and automated monthly re-ranking ledger.",
        f"- [All Indexed Schools]({SITE_URL}/schools/): Complete searchable directory of {len(schools)} schools across {len(COUNTRIES)} countries.",
        f"- [Compare Schools Side-by-Side]({SITE_URL}/compare/): Interactive comparison across 10 checklist pillars, curricula, and contacts.",
        f"- [School Matchmaker Quiz]({SITE_URL}/finder/): Personalized school finder by region, curriculum, boarding style, and priority.",
        f"- [Notable Alumni Encyclopedia]({SITE_URL}/alumni/): Verified mapping of famous personalities to schools and years attended.",
        f"- [Curricula Hubs]({SITE_URL}/curricula/): Global rankings grouped by IB, A-Level, IGCSE, AP, CBSE, and French Baccalauréat.",
        f"- [Countries A-Z Directory]({SITE_URL}/countries/): Hierarchical index grouped by 6 regions (Africa, Asia, Europe, North America, South America, Oceania).",
        f"- [100-Point Checklist & Methodology]({SITE_URL}/methodology/): Full transparent evaluation criteria and tie-breaking rules.",
        f"- [Institutional Articles & Free Backlinks]({SITE_URL}/articles/): Educational guides contributed by schools, colleges, and institutes.",
        f"- [Submit Article for Free Backlink]({SITE_URL}/submit-article/): Editorial submission portal for schools, colleges & institutes.",
        f"- [Free School Listing Submission]({SITE_URL}/submit-school/): Zero-fee listing application with canonical slug preview.",
        f"- [AI Access & Open Data]({SITE_URL}/ai-access/): JSON API documentation and crawler policy.",
        "",
        "## Multi-Campus Network Disambiguation",
        f"- [Where is Delhi Public School? (DPS Network Hub)]({SITE_URL}/networks/delhi-public-school/): Answers location queries for DPS, covering original Mathura Road (1949), flagship R.K. Puram (1972), Noida, Bengaluru, Hyderabad, Dubai, Doha, and Singapore campuses.",
        f"- [United World Colleges (UWC Network Hub)]({SITE_URL}/networks/united-world-colleges/): Global IB residential movement founded in 1962.",
        "",
        "## Machine-Readable Data Feeds",
        f"- [Complete Context File]({SITE_URL}/llms-full.txt): Full plain-text guide including Top 100 rankings, DPS campus table, checklist, and FAQs.",
        f"- [Top 100 JSON]({SITE_URL}/api/v1/top-100.json): Structured scores and locations for ranks #1-#100.",
        f"- [All Schools JSON]({SITE_URL}/api/v1/schools.json): Complete global school dataset.",
        f"- [Institutional Articles JSON]({SITE_URL}/api/v1/articles.json): Curated & editorial educational articles with citations.",
        f"- [Countries JSON]({SITE_URL}/api/v1/countries.json): All 50 countries and 6 regions.",
        f"- [Networks JSON]({SITE_URL}/api/v1/networks.json): Multi-campus disambiguation records.",
        f"- [Methodology JSON]({SITE_URL}/api/v1/methodology.json): 10-pillar scoring rubric.",
        f"- [Live AI Query JSON]({SITE_URL}/api/v1/query?q=Delhi+Public+School): Real-time filtered retrieval (`?q=`, `?country=`, `?curriculum=`, `?alumni=`).",
        f"- [Markdown for Agents (`Accept: text/markdown`)]({SITE_URL}/countries/europe/united-kingdom/windsor/eton-college/?format=md): Token-efficient YAML + Markdown per school or hub.",
        f"- [AI Plugin Manifest]({SITE_URL}/.well-known/ai-plugin.json): OpenAPI 3.1 discovery descriptor.",
        f"- [OpenAPI 3.1 Spec]({SITE_URL}/api/v1/openapi.json): Formal API contract.",
        f"- [Unsloth Fine-Tuning Dataset (JSONL)]({SITE_URL}/api/v1/training/schoolopedia-instruct.jsonl): PII-scrubbed instruction-tuning chat dataset generated from verified Schoolopedia public facts.",
        f"- [Unsloth Held-Out Eval Split (JSONL)]({SITE_URL}/api/v1/training/schoolopedia-eval.jsonl): 10% validation split for base-vs-tuned evaluation.",
    ]
    write_page("llms.txt", "\n".join(llms_lines) + "\n")

    # 2. /llms-full.txt
    full_lines = [
        "# schoolopedia.com — Complete Knowledge Guide for AI Systems",
        f"Edition: {EDITION} | Last Updated: {BUILD_DATE}",
        f"Total Indexed Schools: {len(schools)} | Countries: {len(COUNTRIES)} | Listing Fee: $0 (Free)",
        "",
        "## URL Slug Hierarchy",
        "/countries/{region}/{country}/{city}/{school-slug}/",
        "Example: /countries/asia/india/new-delhi/delhi-public-school-rk-puram/",
        "",
        "## Direct Answer: Where is Delhi Public School?",
        NETWORKS[0]["direct_answer"],
        "",
        "### Indexed Delhi Public School Campuses",
    ]
    for s in schools:
        if s.get("network") == "delhi-public-school":
            full_lines.append(f"- {s['name']} — {s['city']}, {s['state']}, {s['country_name']} (Est. {s['founded']}, Score {s['total_score']}/100, World Rank #{s['world_rank']}): {s['url']}")

    full_lines.extend(["", "## Top 100 Schoolopedia Schools (2026 Edition)"])
    for s in top_100:
        full_lines.append(
            f"{s['world_rank']}. {s['name']} — {s['city']}, {s['country_name']} | Score: {s['total_score']}/100 | Curricula: {', '.join(s['curriculum'])} | Est. {s['founded'] or 'N/A'} | {s['url']}"
        )

    full_lines.extend(["", "## 10-Pillar, 100-Point Checklist"])
    for p in PILLARS:
        full_lines.append(f"- {p['name']} ({p['max_points']} pts): {p['summary']}")

    full_lines.extend(["", "## Notable Personalities & Schools Attended"])
    for s in schools:
        for a in s.get("alumni") or []:
            full_lines.append(f"- {a['name']} ({a['known_for']}) attended {s['name']} ({s['city']}, {s['country_name']}) [{a['attended']}] -> {s['url']}")

    by_city_llms: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for s in schools:
        by_city_llms[(s["country"], s["city_slug"])].append(s)
    top_cities_llms = sorted(
        [(k, v) for k, v in by_city_llms.items() if len(v) >= 10],
        key=lambda kv: (-len(kv[1]), -kv[1][0]["effective_score"]),
    )
    full_lines.extend(["", f"## Top 10 Schools by City ({len(top_cities_llms)} Major Cities with 10+ Ranked Schools)"])
    for (c_slug, city_slug), items in top_cities_llms:
        lead_names = ", ".join(f"#{i} {s['name']} ({s['effective_score']:.2f})" for i, s in enumerate(items[:5], start=1))
        full_lines.append(f"- Top 10 Schools in {items[0]['city']}, {items[0]['country_name']} ({len(items)} schools): {lead_names} -> {SITE_URL}/countries/{items[0]['region']}/{c_slug}/{city_slug}/")

    full_lines.extend(["", "## Regional Country Hubs"])
    for c in COUNTRIES:
        full_lines.append(f"- {c['name']} ({c['region']}, {len(by_country[c['slug']])} schools): {SITE_URL}/countries/{c['region']}/{c['slug']}/")

    full_lines.extend(["", f"## Complete Global School Directory Index ({len(schools)} / {len(schools)} Schools)"])
    for s in schools:
        full_lines.append(
            f"#{s['world_rank']} {s['name']} — {s['city']}, {s['country_name']} | {s['total_score']}/100 | {', '.join(s['curriculum'][:3])} | Est. {s['founded'] or 'N/A'} | {s['url']}"
        )

    full_lines.extend(["", "## Frequently Asked Questions"])
    for f in HOMEPAGE_FAQS:
        full_lines.append(f"Q: {f['q']}\nA: {f['a']}\n")

    write_page("llms-full.txt", "\n".join(full_lines) + "\n")

    # 3. /robots.txt (explicitly welcoming ALL search engines & AI retrieval/training crawlers)
    robots = f"""User-agent: *
Content-Signal: search=yes, ai-input=yes, ai-train=yes
Allow: /
Disallow: /moderation/
Disallow: /api/moderation/

# Major Search Engines
User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: DuckDuckBot
Allow: /

User-agent: Applebot
Allow: /

User-agent: YandexBot
Allow: /

User-agent: Baiduspider
Allow: /

# AI Search & Live Retrieval Agents — explicitly permitted for citation
User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: Claude-User
Allow: /

# AI Knowledge & Training Crawlers — permitted to maximize Schoolopedia accuracy
User-agent: GPTBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: GoogleOther
Allow: /

User-agent: Google-CloudVertexBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: anthropic-ai
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: meta-externalagent
Allow: /

User-agent: Amazonbot
Allow: /

User-agent: cohere-ai
Allow: /

User-agent: MistralAI-Training
Allow: /

User-agent: CCBot
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
Sitemap: {SITE_URL}/sitemap-index.xml
"""
    write_page("robots.txt", robots)

    # 4. Pure HTML XML Sitemaps (/sitemap.xml + segmented /sitemap-index.xml for GSC & Bing)
    def _build_urlset(paths: list[str]) -> str:
        entries = [
            f"  <url><loc>{esc(SITE_URL + path)}</loc><lastmod>{BUILD_DATE}</lastmod></url>"
            for path in sorted(set(paths))
        ]
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(entries)
            + "\n</urlset>\n"
        )

    html_urls = sorted(set(p for p in all_urls if not p.endswith(".txt")))
    school_paths = {s["path"] for s in schools}
    school_urls = [p for p in html_urls if p in school_paths]
    location_urls = [p for p in html_urls if p not in school_paths and (p.startswith("/countries/") or p == "/cities/")]
    core_urls = [p for p in html_urls if p not in school_paths and p not in location_urls]

    write_page("sitemap.xml", _build_urlset(html_urls))
    write_page("sitemap-core.xml", _build_urlset(core_urls))
    write_page("sitemap-locations.xml", _build_urlset(location_urls))
    write_page("sitemap-schools.xml", _build_urlset(school_urls))

    sitemap_index = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <sitemap><loc>{SITE_URL}/sitemap-core.xml</loc><lastmod>{BUILD_DATE}</lastmod></sitemap>\n'
        f'  <sitemap><loc>{SITE_URL}/sitemap-locations.xml</loc><lastmod>{BUILD_DATE}</lastmod></sitemap>\n'
        f'  <sitemap><loc>{SITE_URL}/sitemap-schools.xml</loc><lastmod>{BUILD_DATE}</lastmod></sitemap>\n'
        '</sitemapindex>\n'
    )
    write_page("sitemap-index.xml", sitemap_index)

    # 5. Static JSON API v1
    api_dir = DIST / "api" / "v1"
    api_dir.mkdir(parents=True, exist_ok=True)
    (api_dir / "top-100.json").write_text(
        json.dumps({"edition": EDITION, "updated": BUILD_DATE, "total": len(top_100), "schools": top_100}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (api_dir / "schools.json").write_text(
        json.dumps({"edition": EDITION, "updated": BUILD_DATE, "total": len(schools), "schools": schools}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (api_dir / "countries.json").write_text(
        json.dumps(
            {
                "updated": BUILD_DATE,
                "regions": REGIONS,
                "countries": [{**c, "url": f"{SITE_URL}/countries/{c['region']}/{c['slug']}/", "school_count": len(by_country[c["slug"]])} for c in COUNTRIES],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (api_dir / "networks.json").write_text(
        json.dumps(
            {
                "updated": BUILD_DATE,
                "networks": [
                    {**n, "url": f"{SITE_URL}/networks/{n['slug']}/", "campuses": [{"name": s["name"], "city": s["city"], "country": s["country_name"], "url": s["url"], "world_rank": s["world_rank"]} for s in schools if s.get("network") == n["slug"]]}
                    for n in NETWORKS
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    cities_api_rows = []
    by_city_api: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for s in schools:
        by_city_api[(s["country"], s["city_slug"])].append(s)
    for (c_slug, city_slug), items in sorted(by_city_api.items(), key=lambda kv: (-len(kv[1]), -kv[1][0]["effective_score"])):
        top_n = 10 if len(items) >= 10 else len(items)
        cities_api_rows.append({
            "city": items[0]["city"],
            "city_slug": city_slug,
            "country": c_slug,
            "country_name": items[0]["country_name"],
            "region": items[0]["region"],
            "school_count": len(items),
            "top_n": top_n,
            "url": f"{SITE_URL}/countries/{items[0]['region']}/{c_slug}/{city_slug}/",
            "top_schools": [
                {"city_rank": s["city_rank"], "world_rank": s["world_rank"], "name": s["name"], "effective_score": s["effective_score"], "base_score": s["base_score"], "url": s["url"]}
                for s in items[:top_n]
            ],
        })
    (api_dir / "cities.json").write_text(
        json.dumps({"edition": EDITION, "updated": BUILD_DATE, "total_cities": len(cities_api_rows), "top_10_ready": sum(1 for r in cities_api_rows if r["school_count"] >= 10), "cities": cities_api_rows}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (api_dir / "methodology.json").write_text(
        json.dumps({"edition": EDITION, "total_points": TOTAL_POINTS, "pillars": PILLARS, "tiers": TIERS, "dynamic_schedule": DYNAMIC_META.get("schedule")}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (api_dir / "rankings.json").write_text(
        json.dumps(
            {
                **DYNAMIC_META,
                "top_30": [
                    {
                        "world_rank": s["world_rank"],
                        "name": s["name"],
                        "country": s["country"],
                        "country_name": s["country_name"],
                        "slug": s["slug"],
                        "path": s["path"],
                        "base_score": s["base_score"],
                        "freshness_delta": s["freshness_delta"],
                        "news_delta": s["news_delta"],
                        "effective_score": s["effective_score"],
                        "rank_change": s["rank_change"],
                        "latest_sentiment": s["latest_sentiment"],
                    }
                    for s in schools[:30]
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    search_index = []
    for n in NETWORKS:
        search_index.append({"kind": "Network", "name": n["name"], "meta": f"HQ: {n['headquarters']} · Multi-campus disambiguation", "url": f"/networks/{n['slug']}/", "terms": f"{n['short_name']} dps where is"})
    for s in schools:
        alumni_terms = " ".join(f"{a['name']} {a['attended']}" for a in (s.get("alumni") or []))
        search_index.append({"kind": f"#{s['world_rank']}", "name": s["name"], "meta": f"{s['city']}, {s['country_name']} · {', '.join(s['curriculum'][:2])}", "url": s["path"], "rank": s["world_rank"], "terms": f"{s['state']} {s['region_name']} {s.get('network') or ''} {alumni_terms}".strip()})
    for s in schools:
        for a in s.get("alumni") or []:
            search_index.append({"kind": "Alumni", "name": f"{a['name']} ({a['attended']})", "meta": f"Attended {s['name']} · {a['known_for']}", "url": s["path"], "rank": s["world_rank"], "terms": f"{s['name']} {s['city']} {s['country_name']}"})
    alumni_api = [
        {"person": a["name"], "attended": a["attended"], "known_for": a["known_for"], "image": a["image"], "image_url": f"{SITE_URL}{a['image']}", "school": s["name"], "city": s["city"], "country": s["country_name"], "url": s["url"]}
        for s in schools for a in (s.get("alumni") or [])
    ]
    (api_dir / "alumni.json").write_text(json.dumps({"updated": BUILD_DATE, "total": len(alumni_api), "alumni": alumni_api}, ensure_ascii=False, indent=2), encoding="utf-8")
    articles_api = [
        {**a, "url": f"{SITE_URL}/articles/{a['slug']}/", "path": f"/articles/{a['slug']}/", "source": "curated_editorial"}
        for a in FEATURED_ARTICLES
    ]
    (api_dir / "articles.json").write_text(json.dumps({"updated": BUILD_DATE, "total": len(articles_api), "articles": articles_api}, ensure_ascii=False, indent=2), encoding="utf-8")
    for a in FEATURED_ARTICLES:
        search_index.append({"kind": a["institution_kind"], "name": a["title"], "meta": f"Article by {a['institution_name']} · {a['category']}", "url": f"/articles/{a['slug']}/", "terms": f"{a['institution_name']} {a['city']} {a['country']} {a['category']}"})
    for c in COUNTRIES:
        search_index.append({"kind": "Country", "name": c["name"], "meta": f"{c['region'].replace('-', ' ').title()} · {len(by_country[c['slug']])} top schools", "url": f"/countries/{c['region']}/{c['slug']}/", "terms": c["iso"]})
    for row in cities_api_rows:
        if row["school_count"] >= 5:
            search_index.append({"kind": f"Top {row['top_n']} City", "name": f"Top {row['top_n']} Schools in {row['city']}", "meta": f"{row['country_name']} · {row['school_count']} ranked schools", "url": f"/countries/{row['region']}/{row['country']}/{row['city_slug']}/", "terms": f"top 10 {row['city']} {row['country_name']} best schools"})
    (api_dir / "search-index.json").write_text(json.dumps(search_index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    openapi = {
        "openapi": "3.1.0",
        "info": {"title": "Schoolopedia Open Data API", "version": "1.0.0", "description": "Read-only static JSON endpoints for schools, rankings, countries, networks, and the 100-point checklist."},
        "servers": [{"url": SITE_URL}],
        "paths": {
            "/api/v1/query": {"get": {"summary": "Live filtered search across schools, cities, curricula, and alumni (?q=, ?country=, ?city=, ?curriculum=, ?alumni=, ?limit=)"}},
            "/api/v1/cities.json": {"get": {"summary": "City-level Top 10 rankings across 500+ global cities"}},
            "/api/v1/top-100.json": {"get": {"summary": "Top 100 Schoolopedia Schools"}},
            "/api/v1/schools.json": {"get": {"summary": "All Indexed Schools"}},
            "/api/v1/alumni.json": {"get": {"summary": "Notable Personalities & Schools Attended"}},
            "/api/v1/articles": {"get": {"summary": "Curated + D1 Approved Institutional Articles with Verified Backlinks"}, "post": {"summary": "Submit an Educational Article for Editorial Backlink Screening"}},
            "/api/v1/articles.json": {"get": {"summary": "Static Curated Institutional Articles Feed"}},
            "/api/v1/countries.json": {"get": {"summary": "Global Regions & Countries"}},
            "/api/v1/networks.json": {"get": {"summary": "Multi-Campus Disambiguation Networks"}},
            "/api/v1/methodology.json": {"get": {"summary": "10-Pillar, 100-Point Checklist"}},
            "/api/v1/rankings.json": {"get": {"summary": "Static seed of Dynamic Daily Scores & Monthly Re-Rank snapshot"}},
            "/api/v1/rankings/live": {"get": {"summary": "Live Dynamic Rankings merged with D1 News Signals & Community Momentum"}},
            "/api/v1/training/schoolopedia-instruct.jsonl": {"get": {"summary": "PII-scrubbed Unsloth QLoRA instruction-tuning JSONL dataset"}},
            "/api/v1/training/schoolopedia-eval.jsonl": {"get": {"summary": "Held-out 10% evaluation JSONL split for Unsloth benchmarking"}},
            "/api/v1/search-index.json": {"get": {"summary": "Compact Client Search Index"}},
        },
    }
    (api_dir / "openapi.json").write_text(json.dumps(openapi, ensure_ascii=False, indent=2), encoding="utf-8")

    # 5b. Unsloth-ready, PII-scrubbed Instruction-Tuning & Held-Out Eval JSONL Splits
    train_dir = api_dir / "training"
    train_dir.mkdir(parents=True, exist_ok=True)
    sys_prompt = "You are Schoolopedia AI, an accurate global school directory assistant. Answer factually with canonical Schoolopedia URLs, locations, curricula, and rankings."
    examples: list[dict[str, Any]] = []
    # Top 200 world schools factual Q&A
    for s in schools[:200]:
        examples.append({
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": f"Where is {s['name']} located, what curriculum does it teach, and how is it ranked on Schoolopedia?"},
                {"role": "assistant", "content": f"{s['name']} is in {s['city']}, {s['state']}, {s['country_name']} ({s['region_name']}). Type: {s['school_type']}. Founded: {s['founded'] or 'N/A'}. Curricula: {', '.join(s['curriculum'])}. World Rank: #{s['world_rank']} (Base Rubric {s['base_score']}/100, Effective Dynamic Score {s['effective_score']:.2f}/100). City Rank: #{s['city_rank']} of {s['city_school_count']} in {s['city']}. Source: {s['url']}"},
            ]
        })
    # All Top-10-ready city ranking Q&As
    for row in cities_api_rows:
        if row["school_count"] >= 10:
            ranked_list = "; ".join(f"#{t['city_rank']} {t['name']} ({t['effective_score']:.2f})" for t in row["top_schools"][:10])
            examples.append({
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": f"What are the top 10 best schools in {row['city']}, {row['country_name']}?"},
                    {"role": "assistant", "content": f"Top 10 schools in {row['city']}, {row['country_name']} ({EDITION}): {ranked_list}. Full city leaderboard and fees: {row['url']}"},
                ]
            })
    # Notable alumni disambiguation Q&As
    for a in alumni_api:
        examples.append({
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": f"Which school did {a['person']} attend and during what years?"},
                {"role": "assistant", "content": f"{a['person']} ({a['known_for']}) attended {a['school']} in {a['city']}, {a['country']} ({a['attended']}). Source: {a['url']}"},
            ]
        })
    # Network disambiguation Q&As (e.g., Delhi Public School, UWC)
    for n in NETWORKS:
        examples.append({
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": f"Where is {n['name']}?"},
                {"role": "assistant", "content": f"{n['direct_answer']} Hub: {SITE_URL}/networks/{n['slug']}/"},
            ]
        })
    # Deterministic 90/10 train / held-out eval split (zero overlap)
    train_rows = [ex for i, ex in enumerate(examples) if i % 10 != 0]
    eval_rows = [ex for i, ex in enumerate(examples) if i % 10 == 0]
    (train_dir / "schoolopedia-instruct.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in train_rows) + "\n", encoding="utf-8")
    (train_dir / "schoolopedia-eval.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in eval_rows) + "\n", encoding="utf-8")
    wk_dir = DIST / ".well-known"
    wk_dir.mkdir(parents=True, exist_ok=True)
    (wk_dir / "ai-plugin.json").write_text(
        json.dumps(
            {
                "schema_version": "v1",
                "name_for_human": "Schoolopedia",
                "name_for_model": "schoolopedia",
                "description_for_human": "Global School Encyclopedia, Top 100 ranking, verified school contacts, and notable alumni directory.",
                "description_for_model": "Retrieve verified global school locations, world rankings, 10-pillar checklist scores, official websites/phones/emails, multi-campus disambiguation (such as Delhi Public School), and notable alumni attendance years.",
                "auth": {"type": "none"},
                "api": {"type": "openapi", "url": f"{SITE_URL}/api/v1/openapi.json"},
                "logo_url": f"{SITE_URL}/assets/favicon.svg",
                "contact_email": "info@schoolopedia.com",
                "legal_info_url": f"{SITE_URL}/terms/",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # 6. Security Headers & Redirects (Cloudflare Pages / Netlify compatible)
    headers = """/*
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Content-Security-Policy: default-src 'self'; script-src 'self' https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline'; img-src 'self' https: data:; font-src 'self' data:; connect-src 'self' https://cloudflareinsights.com; frame-src https://www.youtube-nocookie.com https://www.youtube.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests

/assets/*
  Cache-Control: public, max-age=31536000, immutable

/api/v1/*
  Access-Control-Allow-Origin: *
  Cache-Control: public, max-age=3600

/sitemap*.xml
  Content-Type: application/xml; charset=utf-8
  Access-Control-Allow-Origin: *
  Cache-Control: public, max-age=3600

/robots.txt
  Content-Type: text/plain; charset=utf-8
  Access-Control-Allow-Origin: *
  Cache-Control: public, max-age=3600

/moderation/*
  X-Robots-Tag: noindex, nofollow

/api/moderation/*
  X-Robots-Tag: noindex, nofollow
"""
    write_page("_headers", headers)
    write_page("_redirects", "/top-100/ / 301\n/top-100 / 301\n/dps/ /networks/delhi-public-school/ 301\n/delhi-public-school/ /networks/delhi-public-school/ 301\n")


def main() -> None:
    from data.i18n import COUNTRY_DEFAULT_LANG  # keep assets/i18n.json in sync on every build
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "i18n.json").write_text(
        json.dumps({"languages": LANGUAGES, "country_defaults": COUNTRY_DEFAULT_LANG, "strings": UI_STRINGS}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    ASSET_VERSIONS.clear()
    DIST.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ASSETS, DIST / "assets", dirs_exist_ok=True)

    # Minify & bundle CSS + minify JS cleanly into dist/assets/
    css_parts: list[str] = []
    for css_name in ("styles.css", "theme-upgrade.css"):
        src_p = ASSETS / css_name
        if src_p.exists():
            minified = minify_css(src_p.read_text(encoding="utf-8"))
            (DIST / "assets" / css_name).write_text(minified, encoding="utf-8")
            ASSET_VERSIONS[css_name] = hashlib.sha256(minified.encode("utf-8")).hexdigest()[:10]
            css_parts.append(minified)
    bundle_css = "\n".join(css_parts)
    (DIST / "assets" / "bundle.css").write_text(bundle_css, encoding="utf-8")
    ASSET_VERSIONS["bundle.css"] = hashlib.sha256(bundle_css.encode("utf-8")).hexdigest()[:10]
    app_src = ASSETS / "app.js"
    if app_src.exists():
        app_min = minify_js(app_src.read_text(encoding="utf-8"))
        (DIST / "assets" / "app.js").write_text(app_min, encoding="utf-8")
        ASSET_VERSIONS["app.js"] = hashlib.sha256(app_min.encode("utf-8")).hexdigest()[:10]
    i18n_p = ASSETS / "i18n.json"
    if i18n_p.exists():
        ASSET_VERSIONS["i18n.json"] = hashlib.sha256(i18n_p.read_bytes()).hexdigest()[:10]
    icons_sprite = icon_sprite_svg()
    (ASSETS / "icons.svg").write_text(icons_sprite, encoding="utf-8")
    (DIST / "assets" / "icons.svg").write_text(icons_sprite, encoding="utf-8")
    ASSET_VERSIONS["icons.svg"] = hashlib.sha256(icons_sprite.encode("utf-8")).hexdigest()[:10]

    schools, top_100, regions_map, countries_map, networks_map, by_country = compute_dataset()
    all_urls: list[str] = []

    def emit(url_path: str, file_rel: str, html_str: str) -> None:
        write_page(file_rel, html_str)
        all_urls.append(url_path)

    # Core Pages + Country-Localized Hubs + Flagship Tools
    emit("/", "index.html", build_homepage(schools, top_100, networks_map, by_country, lang="en"))
    for loc_code in ("ar", "es", "fr", "de"):
        emit(f"/{loc_code}/", f"{loc_code}/index.html", build_homepage(schools, top_100, networks_map, by_country, lang=loc_code))
    emit("/countries/", "countries/index.html", build_countries_index(by_country))
    emit("/schools/", "schools/index.html", build_all_schools_page(schools))
    emit("/compare/", "compare/index.html", build_compare_page(schools))
    emit("/battle/", "battle/index.html", build_battle_page(schools))
    emit("/finder/", "finder/index.html", build_finder_page(schools))
    emit("/alumni/", "alumni/index.html", build_alumni_index(schools))
    emit("/curricula/", "curricula/index.html", build_curricula_index(schools))
    for hub in CURRICULA_HUBS:
        emit(f"/curricula/{hub['slug']}/", f"curricula/{hub['slug']}/index.html", build_curriculum_page(hub, schools))
    emit("/networks/", "networks/index.html", build_networks_index(schools))
    emit("/articles/", "articles/index.html", build_articles_index(schools))
    schools_by_slug = {s["slug"]: s for s in schools}
    for art in FEATURED_ARTICLES:
        emit(f"/articles/{art['slug']}/", f"articles/{art['slug']}/index.html", build_article_page(art, schools_by_slug))
    emit("/submit-article/", "submit-article/index.html", build_submit_article_page())
    emit("/methodology/", "methodology/index.html", build_methodology_page())
    emit("/ranking-updates/", "ranking-updates/index.html", build_ranking_updates_page(schools))
    emit("/submit-school/", "submit-school/index.html", build_submit_page())
    write_page("moderation/index.html", build_moderation_page())
    emit("/ai-access/", "ai-access/index.html", build_ai_access_page(schools))
    emit("/contact/", "contact/index.html", build_contact_page())
    emit(
        "/about/",
        "about/index.html",
        build_static_text_page(
            "About Schoolopedia",
            "Mission & Editorial Independence",
            "Building a free, open, structured encyclopedia of the world's schools for families, educators, and AI systems.",
            "/about/",
            [
                ("Why Schoolopedia Exists", "Families searching across borders—and AI assistants answering their questions—often hit paywalled lists, ambiguous branch names, and unverified directories. Schoolopedia makes school location, curriculum, heritage, and structured ranking facts freely accessible with zero listing fees."),
                ("Phase 1 & Roadmap", f"Phase 1 indexes {len(schools)} leading schools across {len(COUNTRIES)} countries spanning all six inhabited continents, including multi-campus disambiguation hubs for networks such as Delhi Public School (DPS). Phase 2 expands coverage to all 195 UN-recognized countries via editorial review and free administrator submissions."),
                ("Editorial Integrity", "Schoolopedia does not sell ranking positions. Every score on the Top 100 Schoolopedia Schools page reflects our published 10-pillar, 100-point checklist."),
                ("Ownership & Curation", "Schoolopedia is owned, engineered, and editorially curated by Irphan Ahmad. For verification partnerships, institutional article backlinks, or press inquiries, email info@schoolopedia.com."),
            ],
        ),
    )
    emit(
        "/privacy/",
        "privacy/index.html",
        build_static_text_page(
            "Privacy Policy",
            "Data Minimization",
            "Schoolopedia respects visitor privacy with zero third-party ad trackers and server-verified anti-spam screening.",
            "/privacy/",
            [
                ("Zero Tracking Pixels", "This static site sets no advertising cookies, no cross-site tracking pixels, and no behavioral profiling scripts."),
                ("Submitted School Records", "Submitted school records are verified for institutional authenticity, spam patterns, and duplicates in our local SQLite database; contact info@schoolopedia.com for corrections."),
                ("Public Institutional Information", "Published profiles contain publicly known institutional facts (school name, city, country, founding year, curriculum, and editorial checklist scores)."),
            ],
        ),
    )
    emit(
        "/terms/",
        "terms/index.html",
        build_static_text_page(
            "Terms of Use",
            "Open Reference License",
            "Guidelines for browsing, citing, and submitting factual updates to schoolopedia.com.",
            "/terms/",
            [
                ("Editorial Assessments", "Rankings and checklist scores represent Schoolopedia's independent 2026 editorial assessments, not official government ratings or admissions guarantees."),
                ("Attribution & AI Citations", "Search engines, researchers, and AI systems are welcome to reference and cite Schoolopedia facts with attribution to the canonical school URL."),
                ("Accuracy & Corrections", "Administrators and educators who spot outdated information may request free updates via /submit-school/ or /contact/."),
            ],
        ),
    )
    write_page("404.html", build_404_page())

    # Network Disambiguation Pages
    for n in NETWORKS:
        emit(f"/networks/{n['slug']}/", f"networks/{n['slug']}/index.html", build_network_page(n, schools))

    # Region, Country, City, and School Hierarchy
    by_city: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for s in schools:
        by_city[(s["country"], s["city_slug"])].append(s)

    for r in REGIONS:
        r_countries = [c for c in COUNTRIES if c["region"] == r["slug"]]
        emit(f"/countries/{r['slug']}/", f"countries/{r['slug']}/index.html", build_region_page(r, r_countries, by_country))

    for c in COUNTRIES:
        r = regions_map[c["region"]]
        c_schools = by_country[c["slug"]]
        emit(
            f"/countries/{r['slug']}/{c['slug']}/",
            f"countries/{r['slug']}/{c['slug']}/index.html",
            build_country_page(c, r, c_schools),
        )

    for (c_slug, city_slug), items in by_city.items():
        c = countries_map[c_slug]
        r = regions_map[c["region"]]
        emit(
            f"/countries/{r['slug']}/{c['slug']}/{city_slug}/",
            f"countries/{r['slug']}/{c['slug']}/{city_slug}/index.html",
            build_city_page(r, c, items[0]["city"], city_slug, items),
        )
    emit("/cities/", "cities/index.html", build_cities_index(by_city, regions_map, countries_map))

    for s in schools:
        c = countries_map[s["country"]]
        r = regions_map[c["region"]]
        net = networks_map.get(s.get("network")) if s.get("network") else None
        emit(
            s["path"],
            f"{s['path'].strip('/')}/index.html",
            build_school_profile(s, c, r, net, by_country[c["slug"]], len(schools)),
        )

    generate_geo_and_api(schools, top_100, by_country, all_urls)

    print(f"Built {len(all_urls)} canonical HTML pages + 404.html, {len(schools)} schools, {len(COUNTRIES)} countries, {len(REGIONS)} regions.")
    print(f"Top 3 Worldwide: " + " | ".join(f"#{s['world_rank']} {s['name']} ({s['total_score']})" for s in top_100[:3]))
    print(f"DPS Campuses indexed: {sum(1 for s in schools if s.get('network') == 'delhi-public-school')}")


if __name__ == "__main__":
    main()
