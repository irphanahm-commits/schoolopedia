#!/usr/bin/env python3
"""Production-grade Python HTTP + SQLite verification backend & static server for schoolopedia.com."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import hmac
import http.server
import json
import os
import secrets
import socketserver
import sys
import threading
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.db import (
    check_rate_limit,
    init_db,
    list_approved_schools,
    list_contact_messages,
    list_submissions,
    promote_submission_to_directory,
    reject_submission,
    save_contact_message,
    save_submission,
)
from backend.verifier import EMAIL_RE, verify_listing
from data.countries import COUNTRIES
from data.schools_africa_oceania import SCHOOLS_AFRICA_OCEANIA
from data.schools_americas import SCHOOLS_AMERICAS
from data.schools_asia import SCHOOLS_ASIA
from data.schools_europe import SCHOOLS_EUROPE

DIST = ROOT / "dist"
BUILD_LOCK = threading.Lock()
VALID_COUNTRIES = {c["slug"] for c in COUNTRIES}

CSP_POLICY = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' https: data:; "
    "font-src 'self' data:; "
    "connect-src 'self'; "
    "frame-src https://www.youtube-nocookie.com https://www.youtube.com; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'none'"
)


def resolve_admin_key() -> str:
    env_key = os.environ.get("SCHOOLOPEDIA_ADMIN_KEY", "").strip()
    if env_key:
        return env_key
    key_file = ROOT / "data" / ".admin-key"
    if key_file.exists():
        return key_file.read_text(encoding="utf-8").strip()
    generated = secrets.token_urlsafe(24)
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key_file.write_text(generated, encoding="utf-8")
    return generated


ADMIN_KEY = resolve_admin_key()


def rebuild_site_safe() -> None:
    """Trigger SSG rebuild synchronously under lock after an approved school is added."""
    import scripts.build as build_mod  # lazy import avoids circular startup work
    with BUILD_LOCK:
        build_mod.main()


def all_existing_schools() -> list[dict]:
    base = [*SCHOOLS_ASIA, *SCHOOLS_EUROPE, *SCHOOLS_AMERICAS, *SCHOOLS_AFRICA_OCEANIA]
    return [*base, *list_approved_schools()]


class SchoolopediaHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST), **kwargs)

    def end_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        self.send_header("Content-Security-Policy", CSP_POLICY)
        if self.path.startswith("/assets/"):
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
        elif self.path.startswith("/api/v1/"):
            self.send_header("Cache-Control", "public, max-age=3600")
        super().end_headers()

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

    def _ip_hash(self) -> str:
        raw = self.client_address[0] if self.client_address else "local"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    def _is_admin(self) -> bool:
        token = self.headers.get("X-Admin-Token", "").strip()
        return bool(token) and hmac.compare_digest(token, ADMIN_KEY)

    def _send_compressed(self, status: int, content_type: str, raw_bytes: bytes, cache_control: str | None = None) -> None:
        accepts_gzip = "gzip" in self.headers.get("Accept-Encoding", "").lower()
        body = gzip.compress(raw_bytes, compresslevel=6) if (accepts_gzip and len(raw_bytes) >= 512) else raw_bytes
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if accepts_gzip and len(raw_bytes) >= 512:
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        if cache_control:
            self.send_header("Cache-Control", cache_control)
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, data: dict) -> None:
        raw_bytes = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self._send_compressed(status, "application/json; charset=utf-8", raw_bytes, cache_control="no-store")

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0 or length > 262_144:
            raise ValueError("Invalid request body length.")
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        obj = json.loads(raw)
        if not isinstance(obj, dict):
            raise ValueError("JSON object expected.")
        return obj

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self._send_json(200, {"status": "ok", "service": "schoolopedia", "schools_indexed": len(all_existing_schools())})
            return

        if parsed.path == "/api/moderation/submissions":
            if not self._is_admin():
                self._send_json(401, {"error": "Editorial authentication required (X-Admin-Token)."})
                return
            rows = list_submissions(limit=100)
            self._send_json(200, {"total": len(rows), "submissions": rows})
            return

        if parsed.path == "/api/moderation/contacts":
            if not self._is_admin():
                self._send_json(401, {"error": "Editorial authentication required (X-Admin-Token)."})
                return
            rows = list_contact_messages(limit=100)
            self._send_json(200, {"total": len(rows), "contacts": rows})
            return

        fs_path = Path(self.translate_path(parsed.path))
        if fs_path.is_dir():
            fs_path = fs_path / "index.html"
        if not fs_path.exists() or not fs_path.is_file():
            not_found = DIST / "404.html"
            if not_found.exists():
                self._send_compressed(404, "text/html; charset=utf-8", not_found.read_bytes(), cache_control="no-store")
                return
            self.send_error(404, "File not found")
            return

        ext = fs_path.suffix.lower()
        text_types = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".txt": "text/plain; charset=utf-8",
            ".xml": "application/xml; charset=utf-8",
            ".svg": "image/svg+xml",
        }
        if ext in text_types:
            self._send_compressed(200, text_types[ext], fs_path.read_bytes())
            return

        super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            payload = self._read_json()
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return

        ip_hash = self._ip_hash()

        if parsed.path == "/api/submissions":
            if payload.get("website_hp"):
                self._send_json(400, {"ok": False, "verdict": "REJECTED", "reasons": ["Spam honeypot triggered."]})
                return
            if not check_rate_limit(ip_hash, "submit_school", max_hits=15, window_seconds=3600):
                self._send_json(429, {"ok": False, "error": "Submission rate limit exceeded. Please try again later."})
                return

            result = verify_listing(
                payload,
                valid_country_slugs=VALID_COUNTRIES,
                existing_schools=all_existing_schools(),
                resolve_dns=bool(payload.get("check_dns", False)),
            )
            result["ip_hash"] = ip_hash
            # Require editorial sign-off in /moderation/ before any public submission modifies static output
            result["auto_publish"] = False
            sub_id = save_submission(result)

            verdict_out = "ACCEPTED_QUEUED" if result["verdict"] == "ACCEPTED" else result["verdict"]
            status_code = 422 if result["verdict"] == "REJECTED" else 202
            self._send_json(status_code, {
                "ok": result["verdict"] != "REJECTED",
                "submission_id": sub_id,
                "verdict": verdict_out,
                "worthiness_score": result["worthiness_score"],
                "checks": result["checks"],
                "reasons": result["reasons"],
                "published_url": None,
            })
            return

        if parsed.path == "/api/moderation/decide":
            if not self._is_admin():
                self._send_json(401, {"error": "Editorial authentication required (X-Admin-Token)."})
                return
            try:
                sub_id = int(payload.get("submission_id") or 0)
            except (TypeError, ValueError):
                self._send_json(400, {"error": "submission_id must be a positive integer."})
                return
            action = str(payload.get("action") or "").lower()
            note = str(payload.get("note") or "").strip()[:400]
            if sub_id <= 0 or action not in {"accept", "reject"}:
                self._send_json(400, {"error": "Valid submission_id and action ('accept' | 'reject') required."})
                return
            if action == "accept":
                row = promote_submission_to_directory(sub_id, reviewer_note=note or "Accepted via Schoolopedia moderation desk.")
                if not row:
                    self._send_json(404, {"error": "Submission not found."})
                    return
                try:
                    rebuild_site_safe()
                except Exception as exc:
                    self._send_json(500, {"ok": False, "error": f"Approved in database, but site rebuild failed: {exc}"})
                    return
                region_map = {c["slug"]: c["region"] for c in COUNTRIES}
                reg = region_map.get(row["country"], "asia")
                published_url = f"/countries/{reg}/{row['country']}/{row['city_slug']}/{row['slug']}/"
                self._send_json(200, {"ok": True, "status": "APPROVED", "submission_id": sub_id, "published_url": published_url})
            else:
                ok = reject_submission(sub_id, reviewer_note=note or "Rejected as spam or unworthy.")
                if not ok:
                    self._send_json(404, {"error": "Submission not found."})
                    return
                self._send_json(200, {"ok": True, "status": "REJECTED", "submission_id": sub_id})
            return

        if parsed.path == "/api/contact":
            if payload.get("website_hp"):
                self._send_json(400, {"ok": False, "error": "Spam check failed."})
                return
            if not check_rate_limit(ip_hash, "contact", max_hits=15, window_seconds=3600):
                self._send_json(429, {"ok": False, "error": "Too many inquiries. Please wait before trying again."})
                return
            name = str(payload.get("name") or "").strip()
            email = str(payload.get("email") or "").strip()
            topic = str(payload.get("topic") or "general").strip()
            message = str(payload.get("message") or "").strip()
            if len(name) < 2 or not EMAIL_RE.match(email) or len(message) < 10:
                self._send_json(422, {"ok": False, "error": "Provide a valid name, email, and message (min 10 chars)."})
                return
            ticket = save_contact_message(name, email, topic, message, ip_hash=ip_hash)
            self._send_json(201, {
                "ok": True,
                "ticket_ref": ticket,
                "routed_to": "info@schoolopedia.com",
            })
            return

        self._send_json(404, {"error": "Endpoint not found"})


class ReusableTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    init_db()
    with ReusableTCPServer(("127.0.0.1", args.port), SchoolopediaHandler) as httpd:
        print(f"Serving Schoolopedia full-stack app at http://127.0.0.1:{args.port}/ (admin key initialized in data/.admin-key)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
