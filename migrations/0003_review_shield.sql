-- Anti-Bot Nonce Replay Protection & Per-IP Sliding Rate Limiter
CREATE TABLE IF NOT EXISTS review_nonces (
    nonce TEXT PRIMARY KEY,
    issued_at INTEGER NOT NULL,
    used INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS rate_limits (
    ip_hash TEXT NOT NULL,
    bucket TEXT NOT NULL,
    window_start INTEGER NOT NULL,
    hit_count INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (ip_hash, bucket, window_start)
);

CREATE INDEX IF NOT EXISTS idx_review_nonces_issued ON review_nonces(issued_at);
