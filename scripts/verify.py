#!/usr/bin/env python3
"""Automated build, link, JSON-LD, SEO, a11y, and GEO verifier for dist/."""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.h1_count = 0
        self.title_text = ""
        self.in_title = False
        self.meta_desc = ""
        self.canonical = ""
        self.has_llms_alt = False
        self.hidden_attrs = 0
        self.links: list[str] = []
        self.ld_blocks: list[str] = []
        self.in_ld = False
        self.cur_ld = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag == "h1":
            self.h1_count += 1
        elif tag == "title":
            self.in_title = True
        elif tag == "meta" and (a.get("name") or "").lower() == "description":
            self.meta_desc = a.get("content") or ""
        elif tag == "link" and (a.get("rel") or "").lower() == "canonical":
            self.canonical = a.get("href") or ""
        elif tag == "link" and a.get("href") == "/llms.txt":
            self.has_llms_alt = True
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"] or "")
        elif tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self.in_ld = True
            self.cur_ld = ""
        if "hidden" in a:
            self.hidden_attrs += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "script" and self.in_ld:
            self.in_ld = False
            self.ld_blocks.append(self.cur_ld)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text += data
        elif self.in_ld:
            self.cur_ld += data


def resolve_internal_href(href: str, known_files: set[str] | None = None) -> Path | None:
    if href.startswith(("http://", "https://", "mailto:", "tel:", "#", "javascript:")):
        return None
    clean = href.split("#", 1)[0].split("?", 1)[0]
    if clean in ("/api/v1/query", "/api/v1/rankings/live", "/api/v1/articles", "/api/v1/schools/community"):
        return None
    if not clean or clean == "/":
        return DIST / "index.html"
    rel = clean.lstrip("/")
    if known_files is not None:
        if rel in known_files:
            return DIST / rel
        if f"{rel.rstrip('/')}/index.html" in known_files:
            return DIST / rel.rstrip("/") / "index.html"
        return DIST / rel
    p = DIST / rel
    if p.is_file():
        return p
    if (p / "index.html").is_file():
        return p / "index.html"
    return p


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    if not DIST.exists():
        print("FAIL: dist/ directory does not exist. Run python scripts/build.py first.")
        return 1

    import os
    known_files: set[str] = set()
    for root, _, files in os.walk(DIST):
        rel_root = os.path.relpath(root, DIST).replace("\\", "/")
        for fn in files:
            known_files.add(f"{rel_root}/{fn}" if rel_root != "." else fn)

    html_files = sorted(DIST / f for f in known_files if f.endswith(".html"))
    titles: dict[str, Path] = {}
    descs: dict[str, Path] = {}
    broken_links = 0
    ld_count = 0

    for f in html_files:
        text = f.read_text(encoding="utf-8")
        ins = PageInspector()
        ins.feed(text)

        rel = f.relative_to(DIST).as_posix()
        is_404 = rel == "404.html"

        if ins.h1_count != 1:
            errors.append(f"{rel}: expected exactly 1 <h1>, found {ins.h1_count}")
        if not ins.title_text.strip():
            errors.append(f"{rel}: missing <title>")
        elif not is_404:
            if ins.title_text in titles:
                errors.append(f"{rel}: duplicate <title> with {titles[ins.title_text]}")
            titles[ins.title_text] = f
        if not ins.meta_desc.strip():
            errors.append(f"{rel}: missing meta description")
        elif not is_404:
            if ins.meta_desc in descs:
                warnings.append(f"{rel}: duplicate meta description with {descs[ins.meta_desc]}")
            descs[ins.meta_desc] = f
        if not ins.canonical:
            errors.append(f"{rel}: missing canonical link")
        if not ins.has_llms_alt:
            errors.append(f"{rel}: missing <link rel='alternate' href='/llms.txt'>")
        if ins.hidden_attrs > 0:
            errors.append(f"{rel}: found {ins.hidden_attrs} HTML hidden attribute(s) — violates SSR parity!")

        if not ins.ld_blocks:
            errors.append(f"{rel}: missing JSON-LD structured data")
        for block in ins.ld_blocks:
            try:
                parsed = json.loads(block)
                if "@graph" not in parsed:
                    warnings.append(f"{rel}: JSON-LD missing @graph")
                ld_count += 1
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}: invalid JSON-LD: {exc}")

        for href in ins.links:
            target = resolve_internal_href(href, known_files)
            if target is not None:
                trel = target.relative_to(DIST).as_posix()
                if trel not in known_files:
                    broken_links += 1
                    if broken_links <= 20:
                        errors.append(f"{rel}: broken internal link '{href}' -> {target}")

    # Verify GEO & API files
    required_files = [
        "llms.txt",
        "llms-full.txt",
        "robots.txt",
        "sitemap.xml",
        "_headers",
        "_redirects",
        "assets/styles.css",
        "assets/theme-upgrade.css",
        "assets/app.js",
        "assets/i18n.json",
        "assets/favicon.svg",
        "assets/images/hero-campus.webp",
        "assets/images/methodology-library.webp",
        "assets/images/global-students.webp",
        "assets/images/network-campus.webp",
        "ar/index.html",
        "es/index.html",
        "fr/index.html",
        "de/index.html",
        "moderation/index.html",
        "alumni/index.html",
        "api/v1/alumni.json",
        "api/v1/top-100.json",
        "api/v1/schools.json",
        "api/v1/countries.json",
        "api/v1/networks.json",
        "api/v1/methodology.json",
        "api/v1/search-index.json",
        "api/v1/openapi.json",
        ".well-known/ai-plugin.json",
    ]
    for rf in required_files:
        p = DIST / rf
        if not p.is_file():
            errors.append(f"Missing required output file: {rf}")
        elif rf.endswith(".json"):
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid JSON in {rf}: {exc}")

    # Verify Top 100 count & exact pillar sums
    top100 = json.loads((DIST / "api/v1/top-100.json").read_text(encoding="utf-8"))
    if top100["total"] != 100 or len(top100["schools"]) != 100:
        errors.append(f"Expected 100 schools in top-100.json, got {len(top100['schools'])}")

    schools_all = json.loads((DIST / "api/v1/schools.json").read_text(encoding="utf-8"))
    by_country_counts: dict[str, int] = {}
    for s in schools_all["schools"]:
        by_country_counts[s["country"]] = by_country_counts.get(s["country"], 0) + 1
        if sum(s["scores"].values()) != s["total_score"]:
            errors.append(f"Score sum mismatch for {s['name']}")
    under_10 = [c for c, n in by_country_counts.items() if n < 10]
    if under_10:
        errors.append(f"Countries with <10 schools: {under_10}")

    # Verify llms.txt URLs resolve to real local files
    llms_text = (DIST / "llms.txt").read_text(encoding="utf-8")
    for match in re.findall(r"https://schoolopedia\.com(/[^\s)]*)", llms_text):
        t = resolve_internal_href(match, known_files)
        if t is not None and t.relative_to(DIST).as_posix() not in known_files:
            errors.append(f"llms.txt broken URL: {match}")

    print(f"Verified {len(html_files)} HTML pages | {ld_count} JSON-LD graphs | {len(schools_all['schools'])} schools | {len(by_country_counts)} countries.")
    print(f"Top 100 verified: {len(top100['schools'])} ranked | Countries with >=10 schools: {len(by_country_counts) - len(under_10)}/{len(by_country_counts)}")
    print(f"Broken internal links: {broken_links} | Warnings: {len(warnings)} | Errors: {len(errors)}")

    for w in warnings[:10]:
        print("WARN:", w)
    for e in errors[:25]:
        print("ERROR:", e)

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
