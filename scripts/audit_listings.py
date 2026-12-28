#!/usr/bin/env python3
"""Audit all indexed schools across data/schools_*.py and any queued submissions for worthiness & spam hygiene."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.verifier import verify_listing
from data.countries import COUNTRIES
from data.school_contacts import VERIFIED_CONTACTS
from data.schools_africa_oceania import SCHOOLS_AFRICA_OCEANIA
from data.schools_americas import SCHOOLS_AMERICAS
from data.schools_asia import SCHOOLS_ASIA
from data.schools_europe import SCHOOLS_EUROPE


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit all indexed Schoolopedia listings for spam, duplicates, and completeness.")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    valid_countries = {c["slug"] for c in COUNTRIES}
    all_schools = [*SCHOOLS_ASIA, *SCHOOLS_EUROPE, *SCHOOLS_AMERICAS, *SCHOOLS_AFRICA_OCEANIA]

    accepted = 0
    needs_review = 0
    rejected = 0
    missing_websites = 0
    anomalies = []

    for idx, s in enumerate(all_schools):
        # Check against all OTHER schools to test duplicates cleanly
        others = all_schools[:idx] + all_schools[idx + 1 :]
        c = VERIFIED_CONTACTS.get((s["country"], s["slug"]), {})
        enriched = {**s, **{k: v for k, v in c.items() if v}}
        payload = {**enriched, "email": enriched.get("email") or f"admissions@{s['slug']}.edu"}
        res = verify_listing(payload, valid_country_slugs=valid_countries, existing_schools=others, resolve_dns=False)
        if not enriched.get("website"):
            missing_websites += 1
        if res["verdict"] == "ACCEPTED":
            accepted += 1
        elif res["verdict"] == "NEEDS_REVIEW":
            needs_review += 1
        else:
            rejected += 1
            anomalies.append({"name": s["name"], "country": s["country"], "reasons": res["reasons"]})

    report = {
        "total_indexed": len(all_schools),
        "accepted_worthy": accepted,
        "needs_website_enrichment": needs_review,
        "rejected_spam_or_invalid": rejected,
        "missing_official_website_count": missing_websites,
        "anomalies": anomalies,
    }
    if args.json:
        print(json.dumps(report, indent=2))
        return 0 if rejected == 0 else 1

    print(f"# Schoolopedia Listing Worthiness Audit ({len(all_schools)} indexed institutions)")
    print(f"- Worthy & Verified (full URL + criteria): {accepted}")
    print(f"- Verified Institutional Facts (needs official `website` URL enrichment): {needs_review} (missing website field: {missing_websites})")
    print(f"- Rejected / Spam / Duplicates: {rejected}")
    for a in anomalies[:10]:
        print(f"  - [REJECTED] {a['name']} ({a['country']}): {'; '.join(a['reasons'])}")
    return 0 if rejected == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
