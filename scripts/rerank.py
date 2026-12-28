#!/usr/bin/env python3
"""Scan real public Google News RSS headlines & compute dynamic monthly re-rankings.

Usage:
  python scripts/rerank.py              # Scan live Google News RSS for Top 40 schools & save data/dynamic_rankings.json
  python scripts/rerank.py --skip-news  # Offline recompute using freshness bonus + existing news signals
"""

from __future__ import annotations

import argparse
import datetime as dt
import html as htmllib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from data.ranking_engine import (
    compute_effective_score,
    compute_freshness_delta,
    next_monthly_rerank_iso,
    score_headline_sentiment,
)

OUT_PATH = ROOT / "data" / "dynamic_rankings.json"


def fetch_google_news_signals(school_name: str, city: str, limit: int = 3) -> list[dict]:
    from email.utils import parsedate_to_datetime
    q = urllib.parse.quote(f'"{school_name}" "{city}" when:180d')
    url = f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; SchoolopediaRankBot/1.0)"})
        xml = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", "ignore")
    except Exception:
        return []
    items = re.findall(r"<item>(.*?)</item>", xml, re.S)
    results: list[dict] = []
    seen_titles: set[str] = set()
    now_utc = dt.datetime.now(dt.timezone.utc)
    blocked_sources = {"facebook", "instagram", "tiktok", "reddit", "youtube", "pinterest", "x"}
    name_toks = [w for w in re.findall(r"[a-z]{4,}", school_name.lower()) if w not in {"school", "college", "international", "academy", "high", "public"}]
    for block in items:
        mt = re.search(r"<title>(.*?)</title>", block, re.S)
        ml = re.search(r"<link>(.*?)</link>", block, re.S)
        md = re.search(r"<pubDate>(.*?)</pubDate>", block, re.S)
        ms = re.search(r"<source[^>]*>(.*?)</source>", block, re.S)
        if not mt or not ml:
            continue
        source_name = htmllib.unescape(ms.group(1)).strip() if ms else "Google News"
        if source_name.lower() in blocked_sources:
            continue
        pub_raw = htmllib.unescape(md.group(1)).strip() if md else ""
        if pub_raw:
            try:
                pub_dt = parsedate_to_datetime(pub_raw)
                if pub_dt.tzinfo is None:
                    pub_dt = pub_dt.replace(tzinfo=dt.timezone.utc)
                if (now_utc - pub_dt).days > 180:
                    continue
            except Exception:
                continue
        title = htmllib.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", mt.group(1))).strip()
        link = htmllib.unescape(ml.group(1)).strip()
        if not link.startswith("https://"):
            continue
        title_key = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()[:60]
        if title_key in seen_titles:
            continue
        if name_toks and not any(tok in title.lower() for tok in name_toks):
            continue
        # Guard against homonym schools (e.g., St. Paul's School London vs Concord NH)
        if "st. paul's school" in school_name.lower():
            if city.lower() == "london" and any(w in title.lower() for w in ("concord", "allman", "wmur", "nh ", "valley news")):
                continue
            if city.lower() == "concord" and any(w in title.lower() for w in ("barnes", "london", "uk ", "£")):
                continue
        sent, delta = score_headline_sentiment(title)
        if sent == "neutral":
            continue
        seen_titles.add(title_key)
        results.append({
            "headline": title[:220],
            "url": link,
            "source": source_name,
            "published_at": pub_raw,
            "sentiment": sent,
            "delta": delta,
        })
        if len(results) >= limit:
            break
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-news", action="store_true")
    parser.add_argument("--limit", type=int, default=40)
    args = parser.parse_args()

    from scripts.build import compute_dataset
    schools, *_ = compute_dataset()
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = now_iso[:10]
    month = now_iso[:7]

    existing = {}
    if OUT_PATH.exists():
        try:
            existing = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        except Exception:
            existing = {}
    prev_signals = existing.get("signals_by_school") or {}
    prev_ranks = existing.get("ranks") or {}

    signals_by_school: dict[str, list[dict]] = {}
    all_signals: list[dict] = []

    if not args.skip_news:
        print(f"Scanning real Google News RSS headlines for top {args.limit} schools...")
        for s in schools[: args.limit]:
            key = f"{s['country']}::{s['slug']}"
            hits = fetch_google_news_signals(s["name"], s["city"], limit=3)
            if hits:
                signals_by_school[key] = hits
                for h in hits:
                    all_signals.append({"school": s["name"], "country": s["country"], "slug": s["slug"], "path": s["path"], **h})
                print(f"  {s['name']}: {len(hits)} signal(s) -> {[(h['sentiment'], h['delta']) for h in hits]}")
    else:
        signals_by_school = prev_signals

    scored_rows = []
    for s in schools:
        key = f"{s['country']}::{s['slug']}"
        sig_list = signals_by_school.get(key) or []
        news_delta = round(max(-3.0, min(3.0, sum(float(h.get("delta", 0)) for h in sig_list))), 2)
        freshness_delta = compute_freshness_delta(s)
        eff = compute_effective_score(s["total_score"], freshness_delta, news_delta)
        scored_rows.append((s, key, eff, freshness_delta, news_delta, sig_list))

    scored_rows.sort(
        key=lambda x: (
            -x[2],
            -x[0]["total_score"],
            -x[0]["scores"]["academic"],
            x[0]["founded"] if x[0]["founded"] else 9999,
            x[0]["name"],
        )
    )

    new_ranks: dict[str, int] = {}
    deltas: dict[str, dict] = {}
    movers: list[dict] = []
    for idx, (s, key, eff, fresh_d, news_d, sig_list) in enumerate(scored_rows, start=1):
        new_ranks[key] = idx
        old_rank = prev_ranks.get(key, s["world_rank"])
        change = int(old_rank) - idx
        top_sig = sig_list[0] if sig_list else None
        deltas[key] = {
            "base_score": s["total_score"],
            "freshness_delta": fresh_d,
            "news_delta": news_d,
            "effective_score": eff,
            "previous_rank": old_rank,
            "current_rank": idx,
            "rank_change": change,
            "signal_count": len(sig_list),
            "latest_headline": top_sig["headline"] if top_sig else None,
            "latest_headline_url": top_sig["url"] if top_sig else None,
            "latest_sentiment": top_sig["sentiment"] if top_sig else None,
        }
        if change != 0 or news_d != 0:
            movers.append({
                "name": s["name"],
                "path": s["path"],
                "country": s["country_name"],
                "base_score": s["total_score"],
                "effective_score": eff,
                "freshness_delta": fresh_d,
                "news_delta": news_d,
                "current_rank": idx,
                "rank_change": change,
                "latest_headline": top_sig["headline"] if top_sig else None,
                "latest_sentiment": top_sig["sentiment"] if top_sig else None,
            })

    movers.sort(key=lambda m: (-abs(m["news_delta"]), -abs(m["rank_change"]), m["current_rank"]))
    payload = {
        "edition_month": month,
        "last_daily_scan": today,
        "last_monthly_rerank": today,
        "next_monthly_rerank": next_monthly_rerank_iso(),
        "updated_at": now_iso,
        "schedule": "Daily news signals at 04:00 UTC · Full monthly re-rank on the 1st at 05:00 UTC",
        "total_schools": len(schools),
        "signals_count": len(all_signals),
        "ranks": new_ranks,
        "deltas": deltas,
        "signals_by_school": signals_by_school,
        "recent_signals": all_signals[:30],
        "top_movers": movers[:25],
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {OUT_PATH.name}: {len(schools)} schools ranked | {len(all_signals)} live news signals | {len(movers)} movers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
