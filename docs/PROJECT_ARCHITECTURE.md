# Schoolopedia.com — Project Architecture

## 1. Archetype & Stack Decision
- **Archetype:** Hybrid **Global Directory (#23)** + **Educational Platform (#19)** optimized for **GEO/AEO AI Citation**.
- **Filesystem Constraint:** Workspace resides on `G:\My Drive\...` (Google Drive FUSE/cloud-synced). Heavy `node_modules` trees suffer `EBADF` / `TAR_ENTRY_ERROR` issues on cloud mounts.
- **Chosen Stack:** **Python 3.14 Static Site Generator** (`scripts/build.py`) + **SQLite & HTTP Verification Backend** (`backend/db.py`, `backend/verifier.py`, `scripts/serve.py`) -> Pure semantic HTML5 + Bootstrap 5.3.3 CDN CSS + custom design tokens (`assets/styles.css`, `assets/theme-upgrade.css`) + minimal vanilla ES2022 JS (`assets/app.js`).
- **Benefits:**
  - Instant ~1s clean rebuild of 450+ pages on any OS.
  - 100% SSR/SSG HTML text parity for AI bots and search crawlers.
  - Zero runtime dependencies, zero CVE surface, instant CDN deployment (Cloudflare Pages / Netlify / S3+CloudFront / Nginx).
  - Read-only static JSON API (`/api/v1/*.json`) and OpenAPI spec generated alongside HTML from one single source of truth.

## 2. Repository Structure
```
schoolopedia.com/
├── docs/
│   ├── DEVELOPMENT_PLAN.md
│   ├── PROJECT_ARCHITECTURE.md
│   └── PROJECT_MEMORY.md
├── data/
│   ├── methodology.py          # 10-pillar, 100-point rubric & FAQ definitions
│   ├── i18n.py                 # Country-adaptive EN/AR/ES/FR/DE localization
│   ├── countries.py            # 6 regions & 50 countries metadata
│   ├── networks.py             # Multi-campus network disambiguation (e.g., DPS)
│   ├── schools_asia.py         # Asia (16 countries x 5 + extra DPS campuses)
│   ├── schools_europe.py       # Europe (14 countries x 5)
│   ├── schools_americas.py     # North & South America (10 countries x 5)
│   └── schools_africa_oceania.py # Africa (7 x 5) + Oceania (3 x 5)
├── backend/
│   ├── db.py                   # SQLite WAL persistence (submissions, approved_schools, contacts)
│   └── verifier.py             # Deterministic anti-spam, SSRF & worthiness scoring (0–100)
├── assets/
│   ├── styles.css              # Design tokens, alternating surface tiers, responsive layout
│   ├── theme-upgrade.css       # Bootstrap overrides, hero photography showcase & animations
│   ├── app.js                  # Search, filters, localization, moderation & submission UI
│   ├── i18n.json               # Client translation dictionary generated from data/i18n.py
│   ├── images/*.webp           # Local optimized WebP editorial campus photography
│   └── favicon.svg             # Inline brand mark SVG
├── scripts/
│   ├── build.py                # Main SSG generator (HTML + JSON-LD + GEO + JSON API)
│   ├── verify.py               # Automated integrity, link, JSON-LD, SEO & GEO verifier
│   ├── audit_listings.py       # Dataset worthiness, duplicate & enrichment auditor
│   ├── test_schoolopedia.py    # Unit & integration regression suite for verifier/DB
│   └── serve.py                # Threaded HTTP + gzip + SQLite API + moderation server
└── dist/                       # Built static output (deployable directly to CDN)
    ├── index.html              # Top 100 Schoolopedia Schools (Main Page)
    ├── countries/...           # Region / Country / City / School hierarchy
    ├── networks/...            # Disambiguation hubs (e.g., /networks/delhi-public-school/)
    ├── schools/index.html      # Full global directory
    ├── methodology/index.html  # 100-point checklist
    ├── submit-school/index.html
    ├── ai-access/index.html
    ├── about/, contact/, privacy/, terms/, 404.html
    ├── llms.txt & llms-full.txt
    ├── robots.txt & sitemap.xml
    ├── _headers & _redirects
    └── api/v1/*.json
```

## 3. Structured Data Graph (`@graph` JSON-LD)
Every HTML page embeds strictly visible-content-matched JSON-LD with `<` escaped as `\u003c`:
- **Homepage (`/`):** `Organization`, `WebSite` (with `SearchAction`), `ItemList` (Top 100 Schoolopedia Schools), `FAQPage`, `BreadcrumbList`.
- **School Profile:** `School` (subtype of `EducationalOrganization` with `address`, `foundingDate`, `url` if verified, `parentOrganization` if part of a network, `description`), `FAQPage` (visible Quick-Answer Q&As such as "Where is [School] located?"), `BreadcrumbList`.
- **Network Disambiguation (`/networks/delhi-public-school/`):** `EducationalOrganization` + `ItemList` of campuses + `FAQPage` answering "Where is Delhi Public School?" directly.
- **Country / Region / City Hubs:** `CollectionPage`, `ItemList` of listed schools, `BreadcrumbList`, `FAQPage`.
