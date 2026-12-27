"""SQLite persistence layer for schoolopedia.com submissions, moderation, contact inquiries, and approved schools."""

from __future__ import annotations

import json
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = ROOT / "data" / "schoolopedia.db"


@contextmanager
def get_conn(db_path: Path = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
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
                email TEXT NOT NULL,
                summary TEXT NOT NULL,
                worthiness_score INTEGER NOT NULL,
                verdict TEXT NOT NULL CHECK (verdict IN ('ACCEPTED', 'NEEDS_REVIEW', 'REJECTED')),
                decision_status TEXT NOT NULL DEFAULT 'PENDING' CHECK (decision_status IN ('PENDING', 'APPROVED', 'REJECTED')),
                checks_json TEXT NOT NULL,
                reasons_json TEXT NOT NULL,
                reviewer_note TEXT DEFAULT '',
                ip_hash TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                reviewed_at TEXT
            );

            CREATE TABLE IF NOT EXISTS approved_schools (
                country TEXT NOT NULL,
                slug TEXT NOT NULL,
                city TEXT NOT NULL,
                city_slug TEXT NOT NULL,
                state TEXT NOT NULL,
                name TEXT NOT NULL,
                founded INTEGER,
                school_type TEXT NOT NULL,
                gender TEXT NOT NULL DEFAULT 'Co-educational',
                curriculum_json TEXT NOT NULL,
                ages TEXT NOT NULL DEFAULT '5-18',
                languages_json TEXT NOT NULL,
                summary TEXT NOT NULL,
                website TEXT,
                scores_json TEXT NOT NULL,
                source_submission_id INTEGER,
                approved_at TEXT NOT NULL,
                PRIMARY KEY (country, slug)
            );

            CREATE TABLE IF NOT EXISTS contact_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_ref TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                topic TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'OPEN',
                ip_hash TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS rate_limits (
                ip_hash TEXT NOT NULL,
                bucket TEXT NOT NULL,
                window_start INTEGER NOT NULL,
                hit_count INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (ip_hash, bucket, window_start)
            );
            """
        )
        # Migrate legacy approved_schools table (slug-only PK) to composite (country, slug) PK
        cols = conn.execute("PRAGMA table_info(approved_schools)").fetchall()
        pk_cols = {c["name"] for c in cols if c["pk"] > 0}
        if pk_cols == {"slug"}:
            conn.executescript(
                """
                CREATE TABLE approved_schools_v2 (
                    country TEXT NOT NULL,
                    slug TEXT NOT NULL,
                    city TEXT NOT NULL,
                    city_slug TEXT NOT NULL,
                    state TEXT NOT NULL,
                    name TEXT NOT NULL,
                    founded INTEGER,
                    school_type TEXT NOT NULL,
                    gender TEXT NOT NULL DEFAULT 'Co-educational',
                    curriculum_json TEXT NOT NULL,
                    ages TEXT NOT NULL DEFAULT '5-18',
                    languages_json TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    website TEXT,
                    scores_json TEXT NOT NULL,
                    source_submission_id INTEGER,
                    approved_at TEXT NOT NULL,
                    PRIMARY KEY (country, slug)
                );
                INSERT INTO approved_schools_v2 (
                    country, slug, city, city_slug, state, name, founded, school_type,
                    gender, curriculum_json, ages, languages_json, summary, website,
                    scores_json, source_submission_id, approved_at
                )
                SELECT
                    country, slug, city, city_slug, state, name, founded, school_type,
                    gender, curriculum_json, ages, languages_json, summary, website,
                    scores_json, source_submission_id, approved_at
                FROM approved_schools;
                DROP TABLE approved_schools;
                ALTER TABLE approved_schools_v2 RENAME TO approved_schools;
                """
            )


def check_rate_limit(ip_hash: str, bucket: str, max_hits: int = 10, window_seconds: int = 3600, db_path: Path = DEFAULT_DB_PATH) -> bool:
    """Return True if request is allowed, False if rate-limited."""
    now_ts = int(datetime.now(timezone.utc).timestamp())
    window_start = now_ts - (now_ts % window_seconds)
    init_db(db_path)
    with get_conn(db_path) as conn:
        row = conn.execute(
            "SELECT hit_count FROM rate_limits WHERE ip_hash = ? AND bucket = ? AND window_start = ?",
            (ip_hash, bucket, window_start),
        ).fetchone()
        if row and row["hit_count"] >= max_hits:
            return False
        conn.execute(
            """
            INSERT INTO rate_limits (ip_hash, bucket, window_start, hit_count)
            VALUES (?, ?, ?, 1)
            ON CONFLICT(ip_hash, bucket, window_start)
            DO UPDATE SET hit_count = hit_count + 1
            """,
            (ip_hash, bucket, window_start),
        )
    return True


def save_submission(record: dict[str, Any], db_path: Path = DEFAULT_DB_PATH) -> int:
    init_db(db_path)
    now = datetime.now(timezone.utc).isoformat()
    initial_decision = "REJECTED" if record["verdict"] == "REJECTED" else ("APPROVED" if record.get("auto_publish") and record["verdict"] == "ACCEPTED" else "PENDING")
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO submissions (
                name, slug, country, city, city_slug, state, founded, school_type,
                curriculum_json, website, email, summary, worthiness_score, verdict,
                decision_status, checks_json, reasons_json, ip_hash, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["name"],
                record["slug"],
                record["country"],
                record["city"],
                record["city_slug"],
                record["state"],
                record.get("founded"),
                record["school_type"],
                json.dumps(record["curriculum"]),
                record.get("website"),
                record["email"],
                record["summary"],
                record["worthiness_score"],
                record["verdict"],
                initial_decision,
                json.dumps(record["checks"]),
                json.dumps(record["reasons"]),
                record.get("ip_hash", ""),
                now,
            ),
        )
        return int(cur.lastrowid)


def promote_submission_to_directory(sub_id: int, reviewer_note: str = "", db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any] | None:
    init_db(db_path)
    now = datetime.now(timezone.utc).isoformat()
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM submissions WHERE id = ?", (sub_id,)).fetchone()
        if not row:
            return None
        default_scores = {
            "academic": 15, "faculty": 9, "reputation": 7, "curriculum": 8,
            "cocurricular": 7, "facilities": 6, "diversity": 6, "wellbeing": 6,
            "accreditation": 7 if row["website"] else 5, "transparency": 6,
        }
        conn.execute(
            "UPDATE submissions SET decision_status = 'APPROVED', reviewer_note = ?, reviewed_at = ? WHERE id = ?",
            (reviewer_note, now, sub_id),
        )
        conn.execute(
            """
            INSERT INTO approved_schools (
                slug, country, city, city_slug, state, name, founded, school_type,
                gender, curriculum_json, ages, languages_json, summary, website,
                scores_json, source_submission_id, approved_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Co-educational', ?, '5-18', ?, ?, ?, ?, ?, ?)
            ON CONFLICT(country, slug) DO UPDATE SET
                name = excluded.name,
                website = COALESCE(excluded.website, approved_schools.website),
                summary = excluded.summary,
                approved_at = excluded.approved_at
            """,
            (
                row["slug"], row["country"], row["city"], row["city_slug"], row["state"],
                row["name"], row["founded"], row["school_type"], row["curriculum_json"],
                json.dumps(["English"]), row["summary"], row["website"],
                json.dumps(default_scores), sub_id, now,
            ),
        )
        return dict(row)


def reject_submission(sub_id: int, reviewer_note: str = "Rejected by editorial moderation", db_path: Path = DEFAULT_DB_PATH) -> bool:
    init_db(db_path)
    now = datetime.now(timezone.utc).isoformat()
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "UPDATE submissions SET decision_status = 'REJECTED', verdict = 'REJECTED', reviewer_note = ?, reviewed_at = ? WHERE id = ?",
            (reviewer_note, now, sub_id),
        )
        return cur.rowcount > 0


def list_submissions(limit: int = 100, db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    init_db(db_path)
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT * FROM submissions ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        out = []
        for r in rows:
            item = dict(r)
            item["curriculum"] = json.loads(item.pop("curriculum_json"))
            item["checks"] = json.loads(item.pop("checks_json"))
            item["reasons"] = json.loads(item.pop("reasons_json"))
            out.append(item)
        return out


def list_approved_schools(db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    if not db_path.exists():
        return []
    init_db(db_path)
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT * FROM approved_schools ORDER BY approved_at ASC").fetchall()
        out = []
        for r in rows:
            out.append({
                "name": r["name"],
                "slug": r["slug"],
                "country": r["country"],
                "city": r["city"],
                "city_slug": r["city_slug"],
                "state": r["state"],
                "founded": r["founded"],
                "school_type": r["school_type"],
                "gender": r["gender"],
                "curriculum": json.loads(r["curriculum_json"]),
                "ages": r["ages"],
                "languages": json.loads(r["languages_json"]),
                "summary": r["summary"],
                "scores": json.loads(r["scores_json"]),
                "network": None,
                "website": r["website"],
            })
        return out


def save_contact_message(name: str, email: str, topic: str, message: str, ip_hash: str = "", db_path: Path = DEFAULT_DB_PATH) -> str:
    init_db(db_path)
    now = datetime.now(timezone.utc)
    ticket = f"SCH-{now.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(2).upper()}"
    with get_conn(db_path) as conn:
        conn.execute(
            "INSERT INTO contact_messages (ticket_ref, name, email, topic, message, ip_hash, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (ticket, name, email, topic, message, ip_hash, now.isoformat()),
        )
    return ticket


def list_contact_messages(limit: int = 100, db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    init_db(db_path)
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT * FROM contact_messages ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]
