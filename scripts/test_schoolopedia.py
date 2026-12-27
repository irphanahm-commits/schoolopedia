#!/usr/bin/env python3
"""Automated unit & integration tests for Schoolopedia verifier, SQLite persistence, and moderation."""

from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.db import init_db, list_approved_schools, list_contact_messages, list_submissions, promote_submission_to_directory, reject_submission, save_contact_message, save_submission
from backend.verifier import verify_listing
from data.countries import COUNTRIES
from data.schools_asia import SCHOOLS_ASIA


def run_tests() -> None:
    valid_countries = {c["slug"] for c in COUNTRIES}

    # 1. Worthy institutional submission -> ACCEPTED
    worthy = {
        "name": "Nord Anglia International School Abu Dhabi",
        "country": "united-arab-emirates",
        "city": "Abu Dhabi",
        "state": "Abu Dhabi",
        "founded": 2023,
        "school_type": "International Day",
        "curriculum": ["IB", "IGCSE"],
        "website": "https://www.nordangliaeducation.com",
        "email": "admissions@nordanglia.ae",
        "summary": "Accredited K-12 international school on Al Reem Island delivering British IGCSE and IB Diploma tracks.",
    }
    res_ok = verify_listing(worthy, valid_country_slugs=valid_countries, existing_schools=SCHOOLS_ASIA, resolve_dns=False)
    assert res_ok["verdict"] == "ACCEPTED", f"Expected ACCEPTED, got {res_ok}"
    assert res_ok["worthiness_score"] >= 75

    # 2. Spam keyword / link-spam / disposable email submission -> REJECTED
    spam = {
        "name": "BEST TOP CHEAP CASINO SCHOOL BUY NOW",
        "country": "india",
        "city": "Delhi",
        "state": "Delhi",
        "founded": 2024,
        "school_type": "Day",
        "curriculum": ["General"],
        "website": "http://127.0.0.1/evil",
        "email": "spammer@mailinator.com",
        "summary": "Buy backlinks and casino poker bonuses https://spam.example.com click here now!",
    }
    res_spam = verify_listing(spam, valid_country_slugs=valid_countries, existing_schools=SCHOOLS_ASIA, resolve_dns=False)
    assert res_spam["verdict"] == "REJECTED", f"Expected REJECTED, got {res_spam}"
    assert any("spam" in r.lower() or "disposable" in r.lower() for r in res_spam["reasons"])

    # 3. Duplicate existing school -> REJECTED
    dup = {
        "name": "The Doon School",
        "country": "india",
        "city": "Dehradun",
        "state": "Uttarakhand",
        "founded": 1935,
        "school_type": "Boarding",
        "curriculum": ["IB"],
        "website": "https://doonschool.com",
        "email": "info@doonschool.com",
        "summary": "Historic all-boys residential school in Dehradun delivering IB and ISC instruction.",
    }
    res_dup = verify_listing(dup, valid_country_slugs=valid_countries, existing_schools=SCHOOLS_ASIA, resolve_dns=False)
    assert res_dup["verdict"] == "REJECTED"
    assert any("duplicate" in r.lower() for r in res_dup["reasons"])

    # 4. Borderline without website -> NEEDS_REVIEW, then Admin Accept -> approved_schools
    borderline = {
        "name": "St. Jude Regional Academy",
        "country": "india",
        "city": "Pune",
        "state": "Maharashtra",
        "founded": 1998,
        "school_type": "Day",
        "curriculum": ["CBSE"],
        "website": "",
        "email": "principal@gmail.com",
        "summary": "Co-educational secondary day school in Pune offering CBSE science and humanities tracks since 1998.",
    }
    res_rev = verify_listing(borderline, valid_country_slugs=valid_countries, existing_schools=SCHOOLS_ASIA, resolve_dns=False)
    assert res_rev["verdict"] == "NEEDS_REVIEW", f"Expected NEEDS_REVIEW, got {res_rev}"

    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "test.db"
        init_db(db_path)
        sub_id = save_submission(res_rev, db_path=db_path)
        subs = list_submissions(db_path=db_path)
        assert len(subs) == 1 and subs[0]["verdict"] == "NEEDS_REVIEW"

        promoted = promote_submission_to_directory(sub_id, "Verified manually", db_path=db_path)
        assert promoted is not None
        approved = list_approved_schools(db_path=db_path)
        assert len(approved) == 1 and approved[0]["slug"] == "st-jude-regional-academy"

        sub_id2 = save_submission(res_spam, db_path=db_path)
        assert reject_submission(sub_id2, "Spam rejected", db_path=db_path) is True

        ticket = save_contact_message("Test User", "user@example.org", "correction", "Please verify founding year.", db_path=db_path)
        assert ticket.startswith("SCH-")
        contacts = list_contact_messages(db_path=db_path)
        assert len(contacts) == 1 and contacts[0]["ticket_ref"] == ticket

    # 5. P1/P2 Regression tests: empty email rejected, obfuscated SSRF blocked, <input onfocus=> XSS blocked, cross-country slug allowed
    no_email = {**worthy, "email": ""}
    res_no_email = verify_listing(no_email, valid_country_slugs=valid_countries, existing_schools=SCHOOLS_ASIA, resolve_dns=False)
    assert res_no_email["verdict"] == "REJECTED"
    assert any("email is required" in r.lower() for r in res_no_email["reasons"])

    for bad_url in ("http://2130706433/admin", "http://0x7f000001/", "http://127.1/", "https://user:pass@nordanglia.com"):
        obf = {**worthy, "website": bad_url}
        res_obf = verify_listing(obf, valid_country_slugs=valid_countries, existing_schools=SCHOOLS_ASIA, resolve_dns=False)
        assert res_obf["verdict"] == "REJECTED", f"Expected SSRF URL blocked for {bad_url}"

    xss = {**worthy, "summary": "International academy campus <input onfocus=alert(1)> offering accredited K-12 IB and IGCSE tracks."}
    res_xss = verify_listing(xss, valid_country_slugs=valid_countries, existing_schools=SCHOOLS_ASIA, resolve_dns=False)
    assert res_xss["verdict"] == "REJECTED"
    assert any("injection" in r.lower() for r in res_xss["reasons"])

    # Cross-country same slug collision test in approved_schools composite PK
    with tempfile.TemporaryDirectory() as tmp2:
        db2 = Path(tmp2) / "multi.db"
        init_db(db2)
        s1 = verify_listing({**worthy, "name": "St. Xavier Academy", "country": "india", "city": "Mumbai", "state": "Maharashtra"}, valid_country_slugs=valid_countries, existing_schools=[], resolve_dns=False)
        s2 = verify_listing({**worthy, "name": "St. Xavier Academy", "country": "canada", "city": "Toronto", "state": "Ontario"}, valid_country_slugs=valid_countries, existing_schools=[], resolve_dns=False)
        id1 = save_submission(s1, db_path=db2)
        id2 = save_submission(s2, db_path=db2)
        promote_submission_to_directory(id1, db_path=db2)
        promote_submission_to_directory(id2, db_path=db2)
        all_app = list_approved_schools(db_path=db2)
        assert len(all_app) == 2 and {a["country"] for a in all_app} == {"india", "canada"}

    print("ALL VERIFIER, ANTI-SPAM, SSRF, XSS & SQLITE MODERATION TESTS PASSED (8/8)")

    # 6. Notable Alumni dataset integrity: valid school tuples & complete provenance fields
    from data.notable_alumni import NOTABLE_ALUMNI
    from data.school_contacts import VERIFIED_CONTACTS
    from data.schools_europe import SCHOOLS_EUROPE
    from data.schools_americas import SCHOOLS_AMERICAS
    from data.schools_asia import SCHOOLS_ASIA as _S_ASIA
    from data.schools_africa_oceania import SCHOOLS_AFRICA_OCEANIA
    from data.schools_wave4_asia import SCHOOLS_WAVE4_ASIA
    from data.schools_wave4_europe import SCHOOLS_WAVE4_EUROPE
    from data.schools_wave4_americas import SCHOOLS_WAVE4_AMERICAS
    from data.schools_wave4_africa_oceania import SCHOOLS_WAVE4_AFRICA_OCEANIA
    from data.schools_wave5_asia_existing import SCHOOLS_WAVE5_ASIA_EXISTING
    from data.schools_wave5_new_asia import SCHOOLS_WAVE5_NEW_ASIA
    from data.schools_wave5_europe_russia import SCHOOLS_WAVE5_EUROPE_RUSSIA
    from data.schools_wave5_americas_africa_oceania import SCHOOLS_WAVE5_AMERICAS_AFRICA_OCEANIA
    from data.schools_wave6_india_cities import SCHOOLS_WAVE6_INDIA_CITIES
    from data.top100_cities import TOP_100_POPULOUS_CITIES
    import re
    all_schools_raw = (
        SCHOOLS_EUROPE + SCHOOLS_AMERICAS + _S_ASIA + SCHOOLS_AFRICA_OCEANIA
        + SCHOOLS_WAVE4_ASIA + SCHOOLS_WAVE4_EUROPE + SCHOOLS_WAVE4_AMERICAS + SCHOOLS_WAVE4_AFRICA_OCEANIA
        + SCHOOLS_WAVE5_ASIA_EXISTING + SCHOOLS_WAVE5_NEW_ASIA + SCHOOLS_WAVE5_EUROPE_RUSSIA + SCHOOLS_WAVE5_AMERICAS_AFRICA_OCEANIA
        + SCHOOLS_WAVE6_INDIA_CITIES
    )
    all_school_keys = {(s["country"], s["slug"]) for s in all_schools_raw}
    assert len(all_schools_raw) >= 2027, f"Expected >=2027 total schools, got {len(all_schools_raw)}"
    assert len(all_school_keys) == len(all_schools_raw), "Duplicate (country, slug) detected in catalog"
    by_c_counts = {}
    for s in all_schools_raw:
        by_c_counts[s["country"]] = by_c_counts.get(s["country"], 0) + 1
    assert len(by_c_counts) == 62 and all(v >= 10 for v in by_c_counts.values()), f"Country count check failed: { {k:v for k,v in by_c_counts.items() if v < 10} }"
    assert len(VERIFIED_CONTACTS) >= 50, f"Expected >=50 verified school contacts, got {len(VERIFIED_CONTACTS)}"
    for ckey in VERIFIED_CONTACTS:
        assert ckey in all_school_keys, f"Verified contact key {ckey} does not match any school in catalog"
    assert len(NOTABLE_ALUMNI) >= 31, f"Expected >=31 schools with notable alumni, got {len(NOTABLE_ALUMNI)}"
    alumni_dir = ROOT / "assets" / "images" / "alumni"
    for key, people in NOTABLE_ALUMNI.items():
        assert key in all_school_keys, f"Notable alumni key {key} does not match any school in catalog"
        assert isinstance(people, list) and len(people) >= 1, f"Empty alumni list for {key}"
        for person in people:
            for req_field in ("name", "attended", "known_for"):
                val = str(person.get(req_field, "")).strip()
                assert val and "tbd" not in val.lower() and "unknown" not in val.lower(), f"Invalid {req_field} in {key}: {person}"
            a_slug = re.sub(r"[^a-z0-9]+", "-", person["name"].lower()).strip("-")
            assert (alumni_dir / f"{a_slug}.webp").is_file(), f"Missing alumni portrait thumbnail: {a_slug}.webp"

    print(f"ALL NOTABLE ALUMNI INTEGRITY TESTS PASSED ({len(NOTABLE_ALUMNI)} schools, {sum(len(v) for v in NOTABLE_ALUMNI.values())} alumni)")

    # 10. Country Admissions Guide, Fees, 3-Audience Checklists, Nearby Ecosystem & Comprehensive FAQs
    from data.school_guides import (
        get_admissions_guide,
        get_comprehensive_faqs,
        get_fee_schedule,
        get_nearby_ecosystem,
        get_three_checklists,
    )
    from data.countries import REGIONS

    c_map = {c["slug"]: c for c in COUNTRIES}
    r_map = {r["slug"]: r for r in REGIONS}
    sample_countries = ["united-kingdom", "india", "fiji"]
    for sc_slug in sample_countries:
        sc_schools = [s for s in all_schools_raw if s["country"] == sc_slug]
        assert len(sc_schools) >= 15, f"Sample country {sc_slug} has {len(sc_schools)} < 15"
        sample = dict(sc_schools[0])
        sample.setdefault("world_rank", 10)
        sample.setdefault("country_rank", 1)
        sample.setdefault("total_score", 92)
        c_obj = c_map[sc_slug]
        r_obj = r_map[c_obj["region"]]
        fees = get_fee_schedule(sample, c_obj, r_obj)
        assert fees["annual_tuition"] and fees["application_fee"] and fees["admission_deposit"]
        adm = get_admissions_guide(sample, c_obj, r_obj)
        assert len(adm["steps"]) == 4 and len(adm["documents"]) >= 5 and adm["calendar"]
        chk = get_three_checklists(sample, c_obj, r_obj, fees, adm)
        assert len(chk["locals"]) >= 5 and len(chk["international"]) >= 5 and len(chk["parents"]) >= 5
        eco = get_nearby_ecosystem(sample, sc_schools, c_obj)
        assert len(eco["hospitals"]) >= 2 and len(eco["transport"]) >= 2 and len(eco["hotels"]) >= 1 and len(eco["nearby_schools"]) >= 4
        faqs = get_comprehensive_faqs(sample, c_obj, r_obj, adm, fees, eco, [])
        assert len(faqs) >= 7, f"Expected >=7 comprehensive FAQs for {sample['name']}, got {len(faqs)}"
        assert any("tuition" in f["q"].lower() or "fee" in f["q"].lower() for f in faqs)
        assert any("international" in f["q"].lower() for f in faqs)
        assert any("hospitals" in f["q"].lower() for f in faqs)

    from data.school_guides import _type_bucket
    assert _type_bucket("International Day") == "Day"
    assert _type_bucket("International Boarding") == "Boarding"
    assert _type_bucket("International Bilingual") == "Day"
    assert _type_bucket("Public International") == "Public"
    assert _type_bucket("National Boarding") == "Public"
    ecolint = next(s for s in all_schools_raw if "ecolint" in s["name"].lower())
    ch_obj = c_map["switzerland"]
    ecolint_fees = get_fee_schedule(ecolint, ch_obj, r_map[ch_obj["region"]])
    assert ecolint_fees["bucket"] == "Day" and "Public cantonal" not in ecolint_fees["annual_tuition"], ecolint_fees

    from scripts.build import pick_item_icon
    assert pick_item_icon("Geneva International Airport (GVA)", "transport") == "plane"
    assert pick_item_icon("TPG Geneva Tram & Bus", "transport") == "bus"
    assert pick_item_icon("Gare de Genève-Cornavin Rail", "transport") == "train"
    assert pick_item_icon("Hotel d'Angleterre Geneva", "hotels") == "bed"
    assert pick_item_icon("Swiss Cantonal Student Visa (Type D)", "international") == "passport"
    assert pick_item_icon("Verify language readiness (English, French)", "locals") == "languages"
    assert pick_item_icon("Review merit scholarships & tuition", "locals") == "banknote"
    assert pick_item_icon("Hôpitaux Universitaires de Genève (HUG)", "hospitals") == "hospital"
    assert pick_item_icon("Confirm academic year alignment & certificate equivalence", "locals") == "calendar"
    assert pick_item_icon("Plan application 6–12 months ahead and book language-stream placement", "international") == "clock"

    print("ALL ADMISSIONS GUIDE, FEE, CHECKLIST, NEARBY ECOSYSTEM & COUNTRY FAQ TESTS PASSED")

    # 11. Security & Worker Hardening Invariants (CSRF Origin Guard, Rate Limiting, SVG Sandbox, YAML Escaping)
    worker_src = (ROOT / "src" / "worker.js").read_text(encoding="utf-8")
    assert "function assertSameOriginOrSafePost" in worker_src, "Missing CSRF/Content-Type POST guard in worker.js"
    assert worker_src.count("assertSameOriginOrSafePost(request)") >= 5, "All 5 POST handlers must invoke assertSameOriginOrSafePost"
    assert 'enforceRateLimit(env, ipHash, "submissions"' in worker_src, "Missing rate limit on handleSubmission"
    assert 'enforceRateLimit(env, ipHash, "contact"' in worker_src, "Missing rate limit on handleContact"
    assert 'enforceRateLimit(env, ipHash, "articles"' in worker_src, "Missing rate limit on handlePostArticle"
    assert "default-src 'none'; style-src 'none'; sandbox" in worker_src, "Missing sandbox CSP on SVG badge endpoint"
    assert 'it.kind.startsWith("#")' in worker_src, "Badge resolver must filter to ranked school items only"
    assert "JSON.stringify(String(v ?? \"\"))" in worker_src, "Missing YAML frontmatter quoting in schoolToMarkdown"
    assert "Service temporarily unavailable." in worker_src, "Missing top-level error boundary in worker.js"
    assert worker_src.count('if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);') >= 6, "Missing D1 guards in moderation handlers"
    assert "URL_SHORTENERS" in worker_src and "screenArticleSubmission" in worker_src, "Missing article spam & URL shortener checks"
    assert "/api/moderation/articles" in worker_src and "/api/moderation/article-decide" in worker_src, "Missing article moderation routes"
    assert "renderDynamicArticleHtml" in worker_src, "Missing SSR fallback for newly approved D1 articles"
    assert "withSecurityHeaders" in worker_src, "Missing centralized security headers wrapper in worker.js"
    assert "Sec-Fetch-Site" in worker_src, "Missing Sec-Fetch-Site CSRF guard in worker.js"
    assert "RETURNING hit_count" in worker_src, "Missing atomic rate limit query in worker.js"
    assert "www.schoolopedia.com" in worker_src and "301" in worker_src, "Missing www canonical 301 redirect in worker.js"
    assert "handleContributorBadgeSvg" in worker_src, "Missing contributor SVG badge endpoint in worker.js"

    build_src = (ROOT / "scripts" / "build.py").read_text(encoding="utf-8")
    assert '<h3><a class="inline-link" href="{esc(lead[' not in build_src, "hub-feature-body should use <h2> instead of <h3> for heading order"
    serve_src = (ROOT / "scripts" / "serve.py").read_text(encoding="utf-8")
    for label, text in (("build.py", build_src), ("serve.py", serve_src)):
        assert "sha256-JzMoV6NF5fZWNaaFTDogy" not in text, f"Stale CSP hash still present in {label}"
        assert "object-src 'none'" in text, f"Missing object-src 'none' in {label}"
    assert 'for="cite-code"' in build_src, "Missing accessible <label> for #cite-code textarea in build.py"

    print("ALL SECURITY HARDENING, CSRF, RATE-LIMIT & ACCESSIBILITY INVARIANT TESTS PASSED")

    # 12. Real School Campus Photographs Integrity
    from data.school_images import VERIFIED_SCHOOL_IMAGES
    assert len(VERIFIED_SCHOOL_IMAGES) >= 120, f"Expected >=120 verified school campus photos, got {len(VERIFIED_SCHOOL_IMAGES)}"
    for k, meta in VERIFIED_SCHOOL_IMAGES.items():
        assert k in all_school_keys, f"Verified photo key {k} not found in school catalog"
        img_rel = meta["image"].lstrip("/")
        fp = ROOT / img_rel
        assert fp.is_file() and fp.stat().st_size > 2000, f"Missing or empty school campus WebP: {fp}"
        thumb_fp = ROOT / "assets" / "images" / "thumbs" / Path(img_rel).relative_to("assets/images")
        mini_fp = ROOT / "assets" / "images" / "mini" / Path(img_rel).relative_to("assets/images")
        assert thumb_fp.is_file() and thumb_fp.stat().st_size < fp.stat().st_size, f"Missing or oversized thumb for {fp}"
        assert mini_fp.is_file() and mini_fp.stat().st_size < 12000, f"Missing or oversized mini thumb for {fp}"

    print(f"ALL REAL SCHOOL CAMPUS PHOTO INTEGRITY TESTS PASSED ({len(VERIFIED_SCHOOL_IMAGES)} schools + 400w/140w variants)")

    # 13. Institutional Articles & Free Backlinks Portal Integrity
    from data.articles import FEATURED_ARTICLES
    assert len(FEATURED_ARTICLES) >= 12
    kinds = {a["institution_kind"] for a in FEATURED_ARTICLES}
    assert {"School", "College", "Institute"}.issubset(kinds), f"Articles must cover School, College, Institute; got {kinds}"
    for art in FEATURED_ARTICLES:
        assert art["target_url"].startswith("https://")
        assert len(" ".join(art["paragraphs"])) >= 300
        art_html = ROOT / "dist" / "articles" / art["slug"] / "index.html"
        assert art_html.is_file(), f"Missing built article page: {art_html}"
        txt = art_html.read_text(encoding="utf-8")
        assert art["target_url"] in txt and 'rel="noopener"' in txt, f"Missing editorial backlink on {art_html}"
    assert (ROOT / "dist" / "articles" / "index.html").is_file()
    assert (ROOT / "dist" / "submit-article" / "index.html").is_file()
    assert (ROOT / "dist" / "api" / "v1" / "articles.json").is_file()
    assert '"/assets/images/mini/' in (ROOT / "dist" / "schools" / "index.html").read_text(encoding="utf-8")
    assert "data-mod-articles-tbody" in (ROOT / "dist" / "moderation" / "index.html").read_text(encoding="utf-8")
    wrangler_cfg = (ROOT / "wrangler.jsonc").read_text(encoding="utf-8")
    assert '"/articles/*"' in wrangler_cfg, "wrangler.jsonc must include /articles/* in run_worker_first"
    assert (ROOT / "dist" / "battle" / "index.html").is_file(), "Missing /battle/ viral game page"
    assert "data-download-share-card" in (ROOT / "dist" / "articles" / FEATURED_ARTICLES[0]["slug"] / "index.html").read_text(encoding="utf-8")
    assert "Disallow: /moderation/" in (ROOT / "dist" / "robots.txt").read_text(encoding="utf-8")
    assert "X-Robots-Tag: noindex, nofollow" in (ROOT / "dist" / "_headers").read_text(encoding="utf-8")
    assert "safeHttpUrl" in (ROOT / "assets" / "app.js").read_text(encoding="utf-8")

    print(f"ALL INSTITUTIONAL ARTICLES, FREE BACKLINK, VIRAL & IMAGE SPEED TESTS PASSED ({len(FEATURED_ARTICLES)} articles)")

    # 14. Curriculum Deep-Dive, Learning Prep, Verified YouTube Videos & Social Media Integrity
    from data.curriculum_prep import CURRICULUM_PROFILES, get_curriculum_and_prep
    from data.school_media import VERIFIED_SCHOOL_MEDIA
    assert len(CURRICULUM_PROFILES) >= 10
    sample_ib = get_curriculum_and_prep({"curriculum": ["IB"], "school_type": "Boarding"}, "switzerland")
    assert "45 points" in sample_ib["grading"] and len(sample_ib["study_habits"]) >= 3 and sample_ib["resources"]
    sample_uk = get_curriculum_and_prep({"curriculum": ["A-Level"], "school_type": "Boarding"}, "united-kingdom")
    assert "ISEB" in sample_uk["entrance_prep"]
    yt_count = 0
    for k, meta in VERIFIED_SCHOOL_MEDIA.items():
        assert k in all_school_keys, f"Verified media key {k} not found in catalog"
        vid = meta.get("video")
        if vid:
            assert re.fullmatch(r"[A-Za-z0-9_-]{11}", vid["id"]), f"Invalid YouTube video ID for {k}: {vid['id']}"
            yt_count += 1
        for plat, surl in (meta.get("socials") or {}).items():
            assert surl.startswith(("https://", "http://")), f"Unsafe social URL for {k} {plat}: {surl}"
            assert "/tr/" not in surl and "/2008/" not in surl, f"Pixel/tracking URL leaked for {k} {plat}: {surl}"
    assert yt_count >= 28 and len(VERIFIED_SCHOOL_MEDIA) >= 50
    eton_html = (ROOT / "dist" / "countries" / "europe" / "united-kingdom" / "windsor" / "eton-college" / "index.html").read_text(encoding="utf-8")
    assert 'data-yt-id="noxJsAnsvxg"' in eton_html and "VideoObject" in eton_html and "curriculum-prep" in eton_html and "video-social" in eton_html and 'id="cite-embed"' in eton_html
    sec_ids = re.findall(r'<section[^>]*id="([^"]+)"', eton_html)
    jump_block = re.search(r'<nav class="profile-jump-nav[^>]*>(.*?)</nav>', eton_html, re.S)
    jump_ids = [h.lstrip("#") for h in re.findall(r'href="(#[^"]+)"', jump_block.group(1))]
    assert jump_ids == [x for x in sec_ids if x in jump_ids], f"Jump-nav order mismatch: {jump_ids} vs {sec_ids}"
    import json as _json
    eton_ld = _json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', eton_html, re.S).group(1))
    eton_school_ld = next(n for n in eton_ld["@graph"] if n.get("@type") == "School")
    assert "dateModified" in eton_school_ld and "teaches" in eton_school_ld
    assert any("instagram.com/eton.college" in u for u in eton_school_ld.get("sameAs", [])), "Missing social profile in School.sameAs"
    assert any("Tuition" in str(p) for p in eton_school_ld.get("additionalProperty", [])), "Missing tuition property in School JSON-LD"
    llms_full = (ROOT / "dist" / "llms-full.txt").read_text(encoding="utf-8")
    all_schools_json = _json.loads((ROOT / "dist" / "api" / "v1" / "schools.json").read_text(encoding="utf-8"))["schools"]
    assert sum(1 for sc in all_schools_json if sc["url"] in llms_full) == len(all_schools_json), "llms-full.txt must list ALL schools"
    assert "2026-12-27" in (ROOT / "dist" / "sitemap.xml").read_text(encoding="utf-8")
    schools_html = (ROOT / "dist" / "schools" / "index.html").read_text(encoding="utf-8")
    assert "data-filter-photo" in schools_html and "data-filter-video" in schools_html and "data-thumb=" in schools_html
    assert "Curriculum Deep-Dive" in worker_src and "Nearby Hospitals, Transport" in worker_src
    assert "frame-src https://www.youtube-nocookie.com https://www.youtube.com" in (ROOT / "dist" / "_headers").read_text(encoding="utf-8")
    assert "frame-src https://www.youtube-nocookie.com https://www.youtube.com" in worker_src
    assert 'id="s-youtube-url"' in (ROOT / "dist" / "submit-school" / "index.html").read_text(encoding="utf-8")
    print(f"ALL PERFECTION, AI/SEO, ORDER, CURRICULUM, VIDEO & SOCIAL TESTS PASSED ({yt_count} videos, {len(VERIFIED_SCHOOL_MEDIA)} social profiles, {len(all_schools_json)} in llms-full.txt)")

    # 15. Wave-4 Expansion (+500 schools = 1,256) & Dynamic Daily News Sentiment / Monthly Re-Rank Engine
    from data.ranking_engine import (
        compute_effective_score,
        compute_freshness_delta,
        next_monthly_rerank_iso,
        score_headline_sentiment,
    )
    assert score_headline_sentiment("School wins global science olympiad award") == ("positive", 0.5)
    assert score_headline_sentiment("Regulator opens investigation into safety concern") == ("negative", -0.75)
    assert score_headline_sentiment("School announces autumn term dates") == ("neutral", 0.0)
    assert compute_effective_score(90, 2.0, 9.0, 1.0) == 95.0, "Clamping failed for positive overflow"
    assert compute_effective_score(90, -1.0, -9.0, -1.0) == 87.0, "Clamping failed for negative overflow"
    assert re.fullmatch(r"\d{4}-\d{2}-01", next_monthly_rerank_iso())
    assert compute_freshness_delta({"website": "https://a.org", "phone": "+1", "email": "a@a.org", "image_verified": True, "youtube_video": {"id": "abc"}, "social_profiles": {"x": "y"}}) == 1.5
    assert (ROOT / "data" / "dynamic_rankings.json").is_file(), "Missing data/dynamic_rankings.json"
    assert (ROOT / "dist" / "ranking-updates" / "index.html").is_file(), "Missing /ranking-updates/ page"
    assert (ROOT / "dist" / "api" / "v1" / "rankings.json").is_file(), "Missing /api/v1/rankings.json"
    assert "async scheduled(" in worker_src and "/api/v1/rankings/live" in worker_src, "Missing cron/live API in worker.js"
    assert '"crons"' in wrangler_cfg and "0 4 * * *" in wrangler_cfg and "0 5 1 * *" in wrangler_cfg, "Missing triggers.crons in wrangler.jsonc"
    assert (ROOT / "migrations" / "0006_dynamic_rankings.sql").is_file()
    assert (ROOT / ".github" / "workflows" / "monthly-rerank.yml").is_file()
    assert "Dynamic Daily Score" in eton_html, "Missing dynamic score box on school profile"
    assert "/ranking-updates/" in (ROOT / "dist" / "llms.txt").read_text(encoding="utf-8")
    print(f"ALL WAVE-4 (1,256 SCHOOLS) & DYNAMIC MONTHLY RE-RANK TESTS PASSED ({len(all_schools_json)} live schools)")

    # 16. City-Level Rankings ("Top 10 Schools in {City}") & /cities/ Hub
    assert (ROOT / "dist" / "cities" / "index.html").is_file(), "Missing /cities/ hub page"
    cities_json = _json.loads((ROOT / "dist" / "api" / "v1" / "cities.json").read_text(encoding="utf-8"))
    assert cities_json["total_cities"] >= 500 and cities_json["top_10_ready"] >= 30, cities_json["total_cities"]
    sg_html = (ROOT / "dist" / "countries" / "asia" / "singapore" / "singapore" / "index.html").read_text(encoding="utf-8")
    assert "Top 10 Best Schools in Singapore" in sg_html and "City Rank" in sg_html
    assert "city_rank" in eton_html or "City Rank" in eton_html
    assert 'url.searchParams.get("city")' in worker_src
    assert "/cities/" in (ROOT / "dist" / "llms.txt").read_text(encoding="utf-8")
    from collections import Counter
    cc = Counter((s["country"], s["city"].lower()) for s in all_schools_raw)
    missing_100 = [r["city"] for r in TOP_100_POPULOUS_CITIES if cc.get((r["country"], r["city"].lower()), 0) < 10]
    assert not missing_100, f"Top-100 populous cities missing 10 schools: {missing_100}"
    ind_counts = Counter(s["city"] for s in all_schools_raw if s["country"] == "india")
    ind_top10 = sum(1 for v in ind_counts.values() if v >= 10)
    assert ind_top10 >= 30, f"Expected >=30 Indian Top-10 cities, got {ind_top10}"
    print(f"ALL CITY RANKING TESTS PASSED ({cities_json['total_cities']} cities, {cities_json['top_10_ready']} Top-10 ready, 100/100 populous cities >= 10, {ind_top10} Indian Top-10 cities)")

    # 17. Search Engine & AI Sitemap / Robots Purity
    sm_txt = (ROOT / "dist" / "sitemap.xml").read_text(encoding="utf-8")
    assert "llms.txt" not in sm_txt and "llms-full.txt" not in sm_txt, "sitemap.xml must contain HTML URLs only"
    for sf in ("sitemap.xml", "sitemap-index.xml", "sitemap-core.xml", "sitemap-locations.xml", "sitemap-schools.xml"):
        assert (ROOT / "dist" / sf).is_file(), f"Missing {sf}"
    rob_txt = (ROOT / "dist" / "robots.txt").read_text(encoding="utf-8")
    assert "Bingbot" in rob_txt and "Content-Signal: search=yes, ai-input=yes, ai-train=yes" in rob_txt and "sitemap-index.xml" in rob_txt
    print("ALL SEARCH ENGINE & AI SITEMAP / ROBOTS PURITY TESTS PASSED")

    # 18. Owner Admin Login & Approval Dashboard Security Invariants
    app_js = (ROOT / "assets" / "app.js").read_text(encoding="utf-8")
    mod_html = (ROOT / "dist" / "moderation" / "index.html").read_text(encoding="utf-8")
    # Ensure salted PBKDF2 hashing is enforced and zero static passwords appear in client/worker code
    assert "pbkdf2HashHex(" in worker_src and "must_change_password" in worker_src
    assert 'value="' not in mod_html.split("admin-password")[1][:120] if "admin-password" in mod_html else True
    assert "PBKDF2" in worker_src and "HttpOnly; Secure; SameSite=Strict" in worker_src
    for ep in ("/api/admin/login", "/api/admin/logout", "/api/admin/me", "/api/admin/update-credentials", "/api/v1/schools/community"):
        assert ep in worker_src, f"Missing admin endpoint {ep} in worker.js"
    assert "renderDynamicSchoolHtml" in worker_src
    for marker in ("data-admin-login-form", "data-admin-setup-form", "data-mod-tbody", "data-mod-articles-tbody", "data-mod-reviews-tbody"):
        assert marker in mod_html, f"Missing {marker} in moderation/index.html"
    import os as _os
    if not _os.environ.get("CI"):
        assert (ROOT / "migrations" / "0007_admin_auth.sql").is_file()
    print("ALL OWNER ADMIN AUTH, PBKDF2, COOKIE & APPROVAL DASHBOARD TESTS PASSED")

    # 19. MotionSites.ai, ReactBits.dev & Unsloth Integration Integrity
    theme_css = (ROOT / "assets" / "theme-upgrade.css").read_text(encoding="utf-8")
    for cls in (".scroll-progress-bar", ".hero-aurora", ".eyebrow-shimmer", ".live-pulse-dot", "prefers-reduced-motion"):
        assert cls in theme_css, f"Missing motion token {cls} in theme-upgrade.css"
    home_html = (ROOT / "dist" / "index.html").read_text(encoding="utf-8")
    assert "scroll-progress-bar" in home_html and "hero-aurora" in home_html and "eyebrow-shimmer" in home_html
    train_jl = ROOT / "dist" / "api" / "v1" / "training" / "schoolopedia-instruct.jsonl"
    eval_jl = ROOT / "dist" / "api" / "v1" / "training" / "schoolopedia-eval.jsonl"
    assert train_jl.is_file() and eval_jl.is_file(), "Missing Unsloth JSONL training splits"
    t_lines = [l for l in train_jl.read_text(encoding="utf-8").splitlines() if l.strip()]
    e_lines = [l for l in eval_jl.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(t_lines) >= 300 and len(e_lines) >= 30, f"Unexpected JSONL sizes: {len(t_lines)} / {len(e_lines)}"
    jl_txt = train_jl.read_text(encoding="utf-8")
    assert not re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", jl_txt.replace("info@schoolopedia.com", "")), "Unexpected email PII in training JSONL!"
    assert (ROOT / "scripts" / "unsloth_schoolopedia_finetune.py").is_file()
    assert "schoolopedia-instruct.jsonl" in (ROOT / "dist" / "llms.txt").read_text(encoding="utf-8")
    print(f"ALL MOTIONSITES, REACTBITS & UNSLOTH DATASET TESTS PASSED (train={len(t_lines)}, eval={len(e_lines)})")


if __name__ == "__main__":
    run_tests()
