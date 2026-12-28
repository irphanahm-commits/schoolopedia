# Schoolopedia.com — Project Memory

- **Domain:** `https://schoolopedia.com`
- **Archetype:** Global School Directory (#23) + Educational Platform (#19) + AI/GEO Reference Hub
- **Stack:** Python 3.14 SSG (`scripts/build.py`), SQLite + HTTP verification backend (`backend/db.py`, `backend/verifier.py`, `scripts/serve.py`), Bootstrap 5.3.3 CDN CSS + custom design tokens (`assets/styles.css`, `assets/theme-upgrade.css`), vanilla ES2022 JS (`assets/app.js`), static JSON API (`/api/v1/`).
- **Why no `node_modules`:** Project is mounted on Google Drive (`G:\My Drive\...`); Python stdlib + CDN CSS avoids FUSE/sync corruption and keeps builds ~1s.
- **Design Tokens:** Scholar obsidian-emerald hero/header/footer `#0F1F1B`, editorial warm ivory `#FAF8F4`, limestone tint `#F1EDE4`, heritage emerald `#14533C`, mint-on-dark `#4CD4A0`, antique brass `#9A6B1A` / `#E3B861` on dark, ink `#161B19`.
- **Visual Assets:** Local WebP photography in `assets/images/` (`hero-campus.webp`, `methodology-library.webp`, `global-students.webp`, `network-campus.webp`).
- **Multilingual Support:** Country-adaptive locales (`en`, `ar` RTL, `es`, `fr`, `de`) via `data/i18n.py` and `assets/i18n.json`.
- **Build Command:** `python scripts/build.py`
- **Verify Command:** `python scripts/verify.py` & `python scripts/test_schoolopedia.py` & `python scripts/audit_listings.py`
- **Publish (Build + Verify + Test + Live Deploy):** `python scripts/publish.py`
- **Auto-Watch & Deploy:** `python scripts/watch_and_deploy.py` (or `scripts/start-auto-deploy.cmd`)
- **Preview & Full-Stack Server:** `python scripts/serve.py --port 8765`
- **Production Deploy Target:** Cloudflare Workers Static Assets (`schoolopedia-web` via `wrangler.jsonc`), bound to `schoolopedia.com` and `www.schoolopedia.com` (`wrangler.cmd deploy`). `api.schoolopedia.com` (`schoolopedia-api`) remains separate and untouched.
- **Trust & Editorial Email:** `info@schoolopedia.com`
- **Ranking Formula:** 10-pillar, 100-point rubric (`data/methodology.py`), deterministically computed in `build.py`.
- **Data Scope (MVP v1.0):** 50 countries across 6 regions, 256 indexed schools (note: 249/256 still lack `website` metadata and are tracked in `audit_listings.py`).
