-- Community & Alumni Reviews Table for schoolopedia-directory-db
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_country TEXT NOT NULL,
    school_slug TEXT NOT NULL,
    reviewer_name TEXT NOT NULL,
    reviewer_role TEXT NOT NULL CHECK (reviewer_role IN ('Parent', 'Alumni', 'Educator', 'Student')),
    rating_overall INTEGER NOT NULL CHECK (rating_overall BETWEEN 1 AND 5),
    rating_academics INTEGER NOT NULL CHECK (rating_academics BETWEEN 1 AND 5),
    rating_wellbeing INTEGER NOT NULL CHECK (rating_wellbeing BETWEEN 1 AND 5),
    comment TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'APPROVED' CHECK (status IN ('APPROVED', 'PENDING', 'REJECTED')),
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_reviews_school ON reviews(school_country, school_slug, status, created_at);
