"""Deterministic anti-spam, worthiness, and institutional verification engine for Schoolopedia listings."""

from __future__ import annotations

import ipaddress
import re
import socket
import unicodedata
from typing import Any
from urllib.parse import urlparse

SPAM_PHRASES = {
    "casino", "gambling", "poker", "slots", "crypto", "bitcoin giveaway", "forex",
    "payday loan", "buy backlinks", "seo service", "essay writing service",
    "buy thesis", "cheap viagra", "cialis", "adult entertainment", "onlyfans",
    "weight loss pills", "miracle cure", "earn $", "click here now", "guaranteed rank #1",
    "free iphone", "whatsapp +", "telegram @",
}

DISPOSABLE_EMAIL_DOMAINS = {
    "mailinator.com", "tempmail.com", "10minutemail.com", "guerrillamail.com",
    "yopmail.com", "trashmail.com", "throwawaymail.com", "getnada.com",
    "sharklasers.com", "dispostable.com", "maildrop.cc",
}

FREE_WEBMAIL_DOMAINS = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com", "icloud.com", "proton.me"}

RECOGNIZED_CURRICULA = {
    "ib", "igcse", "a-level", "ap", "cbse", "icse", "isc", "french bac", "baccalaureat",
    "abitur", "matura", "ncea", "hsc", "vce", "ieb", "wassce", "csec", "cape",
    "montessori", "cambridge", "american", "british", "national", "stem", "ip",
    "o-level", "bagrut", "bachillerato", "leaving certificate", "state",
    "harkness", "independent",
}

PROMO_SHOUT_RE = re.compile(r"\b(?:BEST IN WORLD|#1 TOP CHEAP|HURRY|LIMITED OFFER|DM FOR ADMISSION|BUY NOW)\b", re.IGNORECASE)
URL_IN_TEXT_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
XSS_OR_INJECT_RE = re.compile(r"<[^>]+>|javascript:|on\w+\s*=", re.IGNORECASE)
REPEAT_CHAR_RE = re.compile(r"(.)\1{5,}")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", str(text or ""))
    ascii_str = norm.encode("ascii", "ignore").decode("ascii").lower()
    cleaned = re.sub(r"[^a-z0-9]+", "-", ascii_str).strip("-")
    return cleaned[:80]


def _check_ip_forbidden(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_reserved
        or ip_obj.is_multicast
        or ip_obj.is_unspecified
    )


def is_safe_public_url(url: str, resolve_dns: bool = False) -> tuple[bool, str]:
    """Validate URL syntax and block SSRF internal, credentialed, or obfuscated IP targets."""
    try:
        parsed = urlparse(url.strip())
    except Exception:
        return False, "Malformed website URL."
    if parsed.scheme not in ("https", "http") or not parsed.hostname:
        return False, "Website URL must use https:// or http:// with a valid hostname."
    if parsed.username or parsed.password:
        return False, "Embedded credentials in website URL are not permitted."
    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost", "127.0.0.1", "0.0.0.0", "::1"} or host.endswith((".local", ".internal", ".localhost")):
        return False, "Internal/local URLs are not permitted."
    try:
        ip_obj = ipaddress.ip_address(host)
        if _check_ip_forbidden(ip_obj):
            return False, "Private or reserved IP URLs are blocked."
    except ValueError:
        pass
    # Block decimal, hex, octal, and shortened IPv4 forms (e.g. 2130706433, 0x7f000001, 127.1)
    if host.isdigit():
        return False, "Numeric IP hostnames are not permitted."
    try:
        packed = socket.inet_aton(host)
        ip4 = ipaddress.IPv4Address(packed)
        if _check_ip_forbidden(ip4):
            return False, "Obfuscated private or reserved IP URLs are blocked."
    except OSError:
        if "." not in host:
            return False, "Website URL must contain a valid public domain name."
    if resolve_dns:
        try:
            addrs = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
            for _, _, _, _, sockaddr in addrs:
                ip_obj = ipaddress.ip_address(sockaddr[0])
                if _check_ip_forbidden(ip_obj):
                    return False, "Domain resolves to a private/internal IP address."
        except OSError:
            return False, f"Domain '{host}' could not be resolved via DNS."
    return True, f"Valid public URL ({host})."


def verify_listing(
    payload: dict[str, Any],
    *,
    valid_country_slugs: set[str],
    existing_schools: list[dict[str, Any]],
    resolve_dns: bool = False,
) -> dict[str, Any]:
    """Evaluate a requested school listing for authenticity, worthiness, and spam rejection."""
    name = str(payload.get("name") or "").strip()
    country = str(payload.get("country") or "").strip().lower()
    city = str(payload.get("city") or "").strip()
    state = str(payload.get("state") or "").strip()
    summary = str(payload.get("summary") or "").strip()
    email = str(payload.get("email") or "").strip().lower()
    website = str(payload.get("website") or "").strip() or None
    school_type = str(payload.get("school_type") or "Day").strip()
    raw_curr = payload.get("curriculum") or []
    if isinstance(raw_curr, str):
        curriculum = [x.strip() for x in raw_curr.split(",") if x.strip()]
    else:
        curriculum = [str(x).strip() for x in raw_curr if str(x).strip()]
    founded_raw = payload.get("founded")
    founded = int(founded_raw) if str(founded_raw or "").strip().isdigit() else None

    hard_rejects: list[str] = []
    warnings: list[str] = []
    positives: list[str] = []
    score = 0

    # 1. XSS / HTML injection & gibberish check
    combined = f"{name} {city} {state} {summary}"
    if XSS_OR_INJECT_RE.search(combined):
        hard_rejects.append("Rejected: HTML/script injection syntax detected.")
    if REPEAT_CHAR_RE.search(name) or REPEAT_CHAR_RE.search(summary):
        hard_rejects.append("Rejected: Repeated character flooding detected.")

    # 2. Spam & promotional link-farm checks
    low_combined = combined.lower()
    hit_spam = [kw for kw in SPAM_PHRASES if kw in low_combined]
    if hit_spam:
        hard_rejects.append(f"Rejected as spam: prohibited commercial/spam keywords detected ({', '.join(hit_spam[:3])}).")
    if PROMO_SHOUT_RE.search(combined):
        hard_rejects.append("Rejected as promotional spam: aggressive marketing phrasing detected.")
    if len(URL_IN_TEXT_RE.findall(summary)) > 0:
        hard_rejects.append("Rejected: embedded URLs inside description text indicate link-spam.")

    # 3. Core institutional metadata checks
    if len(name) < 4 or len(name) > 140:
        hard_rejects.append("Rejected: School name must be between 4 and 140 characters.")
    else:
        score += 15
        positives.append("Valid official school name.")

    if country not in valid_country_slugs:
        hard_rejects.append(f"Rejected: Unrecognized country slug '{country}'.")
    else:
        score += 15

    if len(city) < 2 or len(state) < 2:
        hard_rejects.append("Rejected: Valid city and state/province are required.")
    else:
        score += 10

    # 4. Duplicate check against existing schools (skipped for legitimate profile claims)
    slug = slugify(name)
    city_slug = slugify(city)
    is_claim = str(payload.get("submission_kind") or "new").strip().lower() == "claim"
    existing_slugs = {(s["country"], s["slug"]) for s in existing_schools}
    if not is_claim and (country, slug) in existing_slugs:
        hard_rejects.append(f"Rejected as duplicate: '{name}' is already indexed for this country.")

    # 5. Summary factual quality check
    if len(summary) < 45:
        hard_rejects.append("Rejected as unworthy/thin content: summary must be at least 45 factual characters.")
    else:
        words = len(summary.split())
        if words >= 12:
            score += 15
            positives.append("Factual, descriptive institutional overview.")
        else:
            score += 8
            warnings.append("Summary is brief; additional campus/curriculum context recommended.")

    # 6. Curriculum recognition
    if not curriculum:
        hard_rejects.append("Rejected: At least one curriculum or accreditation track must be provided.")
    else:
        matched = any(any(rc in c.lower() for rc in RECOGNIZED_CURRICULA) for c in curriculum)
        score += 15 if matched else 8
        if matched:
            positives.append(f"Recognized curriculum track(s): {', '.join(curriculum[:3])}.")
        else:
            warnings.append("Curriculum requires manual verification by editorial desk.")

    # 7. Founding year plausibility
    if founded is not None:
        if founded < 800 or founded > 2026:
            hard_rejects.append("Rejected: Founding year must fall between 800 and 2026.")
        else:
            score += 5

    # 8. Email reputation & official website check
    if not email:
        hard_rejects.append("Rejected: Valid institutional or contact email is required.")
    elif not EMAIL_RE.match(email):
        hard_rejects.append("Rejected: Invalid administrator email syntax.")
    else:
        domain = email.split("@", 1)[1]
        if domain in DISPOSABLE_EMAIL_DOMAINS:
            hard_rejects.append(f"Rejected as spam: disposable/temporary email domain '{domain}' is blocked.")
        elif domain in FREE_WEBMAIL_DOMAINS:
            score += 5
            warnings.append("Submitted with personal webmail instead of official school domain email; placed in manual verification if score borderline.")
        else:
            score += 15
            positives.append(f"Institutional or custom domain email verified syntactically ({domain}).")

    if website:
        ok_url, url_msg = is_safe_public_url(website, resolve_dns=resolve_dns)
        if not ok_url:
            hard_rejects.append(f"Rejected website: {url_msg}")
        else:
            score += 15
            positives.append(url_msg)
    else:
        warnings.append("No official school website provided; manual verification required before ranking.")

    score = max(0, min(100, score))
    if hard_rejects:
        verdict = "REJECTED"
    elif score >= 75 and not warnings:
        verdict = "ACCEPTED"
    elif score >= 55:
        verdict = "NEEDS_REVIEW"
    else:
        verdict = "REJECTED"
        hard_rejects.append("Rejected as insufficient verification evidence (worthiness score below 55/100).")

    return {
        "name": name,
        "slug": slug,
        "country": country,
        "city": city,
        "city_slug": city_slug,
        "state": state,
        "founded": founded,
        "school_type": school_type,
        "curriculum": curriculum,
        "website": website,
        "email": email,
        "summary": summary,
        "worthiness_score": score,
        "verdict": verdict,
        "checks": {"positives": positives, "warnings": warnings},
        "reasons": hard_rejects if hard_rejects else (warnings or positives),
    }
