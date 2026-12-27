-- Live Privacy-Safe Community & Alumni Endorsement Counters
CREATE TABLE IF NOT EXISTS school_endorsements (
    school_country TEXT NOT NULL,
    school_slug TEXT NOT NULL,
    total_vouches INTEGER NOT NULL DEFAULT 0,
    alumni_vouches INTEGER NOT NULL DEFAULT 0,
    parent_vouches INTEGER NOT NULL DEFAULT 0,
    student_vouches INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (school_country, school_slug)
);
