# Schoolopedia.com — Development Plan

**Version:** 1.0 (MVP Launch — Mode A: Autonomous Development)
**Domain:** `https://schoolopedia.com`
**Operating Framework:** Irphan Developer (UWEA) — Quality Gates 1–10

## 1. Vision & Core Objectives
1. **Free Global School Directory:** Provide free, structured, permanently accessible profiles for schools worldwide.
2. **Initial Global Target:** List **5 top schools per country** across **50 countries spanning all 6 inhabited continents** (250+ core country-ranked schools plus multi-campus network entries = **260+ real schools** in MVP), built on a schema that scales cleanly to all 195 UN-recognized countries.
3. **Hierarchical Canonical Slugs:** Predictable, collision-free, breadcrumb-aligned URL architecture where every parent segment resolves to a rich 200-OK hub page.
4. **AI-First Authority (GEO + AEO):** Structure every page so AI assistants and answer engines (ChatGPT Search, Perplexity, Google AI Overviews, Claude, Gemini) cite `schoolopedia.com` when answering questions such as *"Where is Delhi Public School?"*, *"What are the top schools in India?"*, or *"What are the Top 100 schools in the world?"*.
5. **Main Page — Top 100 Schoolopedia Schools:** The homepage (`/`) features the **Top 100 Schoolopedia Schools**, scored deterministically using the **10-Pillar, 100-Point Schoolopedia Evaluation Checklist** (publicly documented at `/methodology/`).

## 2. Slug Hierarchy Specification
| Depth | URL Pattern | Purpose | Example |
| --- | --- | --- | --- |
| 0 | `/` | Main Page: Top 100 Schoolopedia Schools + Quick Finder | `https://schoolopedia.com/` |
| 1 | `/countries/` | All Countries A–Z Directory | `/countries/` |
| 2 | `/countries/{region}/` | Continent / Region Hub (6 regions) | `/countries/asia/` |
| 3 | `/countries/{region}/{country}/` | Country Hub (Top 5+ Schools) | `/countries/asia/india/` |
| 4 | `/countries/{region}/{country}/{city}/` | City / Metro Hub | `/countries/asia/india/new-delhi/` |
| 5 | `/countries/{region}/{country}/{city}/{school-slug}/` | Canonical School Profile | `/countries/asia/india/new-delhi/delhi-public-school-rk-puram/` |
| 1–2 | `/networks/` & `/networks/{network-slug}/` | Multi-Campus Disambiguation Hubs | `/networks/delhi-public-school/` |
| 1 | `/schools/` | Full Searchable Global Directory | `/schools/` |
| 1 | `/methodology/` | 10-Pillar, 100-Point Ranking Checklist | `/methodology/` |
| 1 | `/submit-school/` | Free Global School Listing Submission | `/submit-school/` |
| 1 | `/ai-access/` | AI Crawler Policy, `/llms.txt` & JSON APIs | `/ai-access/` |
| 1 | `/about/`, `/contact/`, `/privacy/`, `/terms/` | Editorial Policy & Legal | `/about/` |

## 3. "Top 100 Schoolopedia Schools" 10-Pillar Checklist (100 Points)
1. **Academic Outcomes & Global Readiness** — 20 pts
2. **Faculty Quality & Student Support** — 12 pts
3. **Global Reputation & Heritage** — 10 pts
4. **Curriculum Breadth & Innovation** — 10 pts
5. **Co-Curricular Excellence** — 10 pts
6. **Campus, Labs & Learning Facilities** — 8 pts
7. **Diversity, Inclusion & Global Citizenship** — 8 pts
8. **Well-Being & Student Life** — 8 pts
9. **Accreditation & Independent Governance** — 8 pts
10. **Transparency & Public Data Verification** — 6 pts

- **Tier I — Global Pinnacle:** 90–100 pts
- **Tier II — World Leader:** 84–89 pts
- **Tier III — Global Distinction:** 78–83 pts
- Tie-breaking order: Total Score (desc) -> Academic Score (desc) -> Reputation Score (desc) -> Founded Year (asc) -> Name (asc).

## 4. Phased Build Milestones
1. **Phase 1 — Foundation & Plan** (Done): Workspace check (Google Drive FUSE -> zero-`node_modules` Python 3.14 SSG), slug spec, ranking checklist, design tokens.
2. **Phase 2 — Verified Structured Data**: Compile 50 countries × 5 top real schools across 6 regions (`data/countries.json`, `data/schools_*.py`, `data/networks.json`, `data/methodology.json`). Zero fabricated street addresses/phones/fake URLs.
3. **Phase 3 — Static Site Generator & Templates**: Build `scripts/build.py` generating semantic SSR HTML, BreadcrumbList + School/EducationalOrganization + ItemList + FAQPage + Organization/WebSite JSON-LD, `/llms.txt`, `/llms-full.txt`, `/robots.txt`, `/sitemap.xml`, and `/api/v1/*.json`.
4. **Phase 4 — Editorial UI & Tactile Interactions**: Warm parchment + scholar obsidian-emerald + heritage brass design system (`assets/styles.css`), vanilla JS progressive enhancer (`assets/app.js`) with instant search, multi-facet filters, animated tab glider, table/card toggle, interactive checklist scoring modal/drawer, and client-validated free listing submission form.
5. **Phase 5 — Build Generation & Automated Checks**: Build `dist/`, verify zero broken internal links, valid JSON-LD on every page, zero `hidden` attributes concealing SSR content, unique titles/descriptions, canonical consistency, and security headers (`_headers`, `_redirects`).
6. **Phase 6 — Live Browser, Visual & Audit Verification**: Start local server with scoped `try/finally` teardown, inspect desktop/mobile views via browser automation, check console/network errors, WCAG contrast, overflow, keyboard navigation, and complete Quality Gates 1–10 audit.

## 5. Honest Data & Verification Policy
- Every school listed is a real, established institution.
- Fields like exact street numbers, private phone lines, or tuition figures that change annually are omitted or linked as editorial notes rather than invented.
- Rankings represent the **Schoolopedia Editorial Assessment (2026 Edition)** based transparently on the published 10-pillar checklist, clearly distinguished from government inspection rankings.
