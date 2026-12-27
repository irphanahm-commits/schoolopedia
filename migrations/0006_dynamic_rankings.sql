-- Dynamic Daily News Signals & Automated Monthly Re-Ranking Tables
CREATE TABLE IF NOT EXISTS ranking_snapshots (
    school_country TEXT NOT NULL,
    school_slug TEXT NOT NULL,
    snapshot_month TEXT NOT NULL,
    base_score REAL NOT NULL,
    news_delta REAL NOT NULL DEFAULT 0,
    freshness_delta REAL NOT NULL DEFAULT 0,
    community_delta REAL NOT NULL DEFAULT 0,
    effective_score REAL NOT NULL,
    previous_rank INTEGER,
    current_rank INTEGER,
    rank_change INTEGER NOT NULL DEFAULT 0,
    latest_headline TEXT,
    latest_headline_url TEXT,
    latest_sentiment TEXT,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (school_country, school_slug)
);

CREATE TABLE IF NOT EXISTS school_news_signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_country TEXT NOT NULL,
    school_slug TEXT NOT NULL,
    headline TEXT NOT NULL,
    source_name TEXT,
    article_url TEXT NOT NULL,
    published_at TEXT,
    sentiment TEXT NOT NULL CHECK (sentiment IN ('positive', 'negative', 'neutral')),
    delta REAL NOT NULL DEFAULT 0,
    scanned_at TEXT NOT NULL,
    UNIQUE (school_country, school_slug, headline)
);

CREATE TABLE IF NOT EXISTS ranking_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_type TEXT NOT NULL CHECK (run_type IN ('daily_news', 'monthly_rerank')),
    schools_scanned INTEGER NOT NULL DEFAULT 0,
    signals_found INTEGER NOT NULL DEFAULT 0,
    ran_at TEXT NOT NULL,
    notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_news_signals_school ON school_news_signals(school_country, school_slug, scanned_at);
CREATE INDEX IF NOT EXISTS idx_ranking_runs_type ON ranking_runs(run_type, ran_at);
