-- Institutional Articles & Free Editorial Backlinks Portal for schoolopedia-directory-db
CREATE TABLE IF NOT EXISTS article_submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    institution_name TEXT NOT NULL,
    institution_kind TEXT NOT NULL CHECK (institution_kind IN ('School', 'College', 'Institute', 'University', 'Educational Network')),
    school_slug TEXT,
    country TEXT NOT NULL,
    city TEXT NOT NULL,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    slug TEXT NOT NULL,
    summary TEXT NOT NULL,
    content TEXT NOT NULL,
    target_url TEXT NOT NULL,
    anchor_text TEXT NOT NULL,
    author_name TEXT NOT NULL,
    author_role TEXT NOT NULL,
    contact_email TEXT NOT NULL,
    reading_minutes INTEGER NOT NULL DEFAULT 3,
    worthiness_score INTEGER NOT NULL DEFAULT 0,
    verdict TEXT NOT NULL DEFAULT 'PENDING',
    decision_status TEXT NOT NULL DEFAULT 'PENDING' CHECK (decision_status IN ('PENDING', 'APPROVED', 'REJECTED')),
    reasons_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_articles_status ON article_submissions(decision_status, created_at);
CREATE INDEX IF NOT EXISTS idx_articles_slug ON article_submissions(slug);
CREATE INDEX IF NOT EXISTS idx_articles_country ON article_submissions(country, decision_status);
