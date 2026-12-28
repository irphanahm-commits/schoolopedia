"""Dynamic ranking & news sentiment scoring engine for Schoolopedia.

Rules (governed by Schoolopedia owner Irphan Ahmad):
- Base Score (0-100): 10-pillar editorial rubric.
- Freshness & Transparency Delta (0.0 to +1.5): verified website (+0.30), phone (+0.25),
  email (+0.25), real campus photo (+0.25), verified YouTube video (+0.25), official socials (+0.20).
- Live News Sentiment Delta (-3.0 to +3.0): scored strictly from verifiable public news
  headlines (Google News RSS) with conservative editorial weights (+0.5 positive, -0.75 negative).
  No fabricated scandals or unverified claims are ever scored.
- Effective Score: clamp(round(base_score + freshness_delta + news_delta, 2), 0.0, 100.0).
- Schedule: Daily live news signal scans (04:00 UTC) + full monthly re-rank on the 1st (05:00 UTC).
"""

from __future__ import annotations

import datetime as dt
import re
from typing import Any

POSITIVE_TERMS: tuple[str, ...] = (
    "award", "scholarship", "olympiad", "top-ranked", "ranked #1", "ranked first",
    "innovation", "grant", "sustainability", "accredited", "expansion", "new campus",
    "research", "championship", "winner", "fellowship", "breakthrough", "milestone",
    "record results", "honored", "celebrates", "distinction", "excellence",
)

NEGATIVE_TERMS: tuple[str, ...] = (
    "scandal", "investigation", "lawsuit", "sued", "closure", "suspended", "suspension",
    "fined", "regulatory penalty", "violation", "safety concern", "bullying", "fraud", "misconduct",
    "arrest", "resigns", "resigned", "revoked", "abuse", "sanctioned", "teachers strike", "staff strike",
)


def next_monthly_rerank_iso(ref: dt.datetime | None = None) -> str:
    now = ref or dt.datetime.now(dt.timezone.utc)
    if now.month == 12:
        nxt = dt.datetime(now.year + 1, 1, 1, 5, 0, tzinfo=dt.timezone.utc)
    else:
        nxt = dt.datetime(now.year, now.month + 1, 1, 5, 0, tzinfo=dt.timezone.utc)
    return nxt.strftime("%Y-%m-%d")


def score_headline_sentiment(headline: str) -> tuple[str, float]:
    """Return ('positive'|'negative'|'neutral', delta) for a real news headline."""
    low = re.sub(r"\s+", " ", str(headline or "").lower())
    pos_hits = sum(1 for t in POSITIVE_TERMS if t in low)
    neg_hits = sum(1 for t in NEGATIVE_TERMS if t in low)
    if neg_hits > pos_hits and neg_hits >= 1:
        return "negative", -0.75
    if pos_hits > neg_hits and pos_hits >= 1:
        return "positive", 0.5
    return "neutral", 0.0


def compute_freshness_delta(school: dict[str, Any]) -> float:
    bonus = 0.0
    if school.get("website"):
        bonus += 0.30
    if school.get("phone"):
        bonus += 0.25
    if school.get("email"):
        bonus += 0.25
    if school.get("image_verified"):
        bonus += 0.25
    if school.get("youtube_video"):
        bonus += 0.25
    if school.get("social_profiles"):
        bonus += 0.20
    return round(min(1.5, bonus), 2)


def compute_effective_score(base_score: float, freshness_delta: float, news_delta: float, community_delta: float = 0.0) -> float:
    clamped_news = max(-3.0, min(3.0, float(news_delta)))
    clamped_fresh = max(0.0, min(1.5, float(freshness_delta)))
    clamped_comm = max(0.0, min(0.5, float(community_delta)))
    return round(max(0.0, min(100.0, float(base_score) + clamped_fresh + clamped_news + clamped_comm)), 2)
