-- Schoolopedia Directory D1 Schema (dedicated to schoolopedia-web live submissions & inquiries)
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_kind TEXT NOT NULL DEFAULT 'new',
    name TEXT NOT NULL,
    slug TEXT NOT NULL,
    country TEXT NOT NULL,
    city TEXT NOT NULL,
    city_slug TEXT NOT NULL,
    state TEXT NOT NULL,
    founded INTEGER,
    school_type TEXT NOT NULL,
    curriculum_json TEXT NOT NULL,
    website TEXT,
    phone TEXT,
    email TEXT NOT NULL,
    address TEXT,
    image_url TEXT,
    summary TEXT NOT NULL,
    worthiness_score INTEGER NOT NULL,
    verdict TEXT NOT NULL,
    decision_status TEXT NOT NULL DEFAULT 'PENDING',
    checks_json TEXT NOT NULL,
    reasons_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS contact_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_ref TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    topic TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_submissions_country_slug ON submissions(country, slug);
CREATE INDEX IF NOT EXISTS idx_submissions_status ON submissions(decision_status, created_at);
