/**
 * Schoolopedia Edge Worker (Cloudflare Workers Static Assets + D1 + Dynamic SVG Badges)
 * - Serves static assets from dist/ via env.ASSETS
 * - Handles live POST /api/submissions (new listings & school profile claims with Website/Phone/Email/Image)
 * - Handles live POST /api/contact (editorial & verification inquiries)
 * - Serves dynamic SVG Trust Badges at /badges/{country}/{slug}.svg for viral school embeds
 */

const SPAM_KEYWORDS = [
  "casino", "gambling", "poker", "slots", "crypto", "bitcoin giveaway", "forex",
  "payday loan", "buy backlinks", "seo service", "essay writing service",
  "cheap viagra", "cialis", "onlyfans", "miracle cure", "click here now",
];

const DISPOSABLE_DOMAINS = new Set([
  "mailinator.com", "tempmail.com", "10minutemail.com", "guerrillamail.com",
  "yopmail.com", "trashmail.com", "throwawaymail.com", "getnada.com",
  "sharklasers.com", "dispostable.com", "maildrop.cc",
]);

const URL_SHORTENERS = new Set([
  "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rb.gy", "shorturl.at",
]);

const ARTICLE_ALLOWED_KINDS = new Set([
  "School", "College", "Institute", "University", "Educational Network",
]);

const ARTICLE_ALLOWED_CATEGORIES = new Set([
  "Admissions & Counseling",
  "Curriculum & Pedagogy",
  "STEM & Research",
  "Student Wellbeing",
  "Campus Life & Governance",
  "Scholarships & Financial Aid",
]);

const EMAIL_RE = /^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$/;
const PHONE_RE = /^\+?[0-9][0-9\s().\-]{6,22}$/;

function slugify(str) {
  return String(str || "")
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 80);
}

function escXml(str) {
  return String(str || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function isSafePublicUrl(rawUrl) {
  try {
    const u = new URL(String(rawUrl || "").trim());
    if (u.protocol !== "https:" && u.protocol !== "http:") return false;
    if (u.username || u.password) return false;
    const h = u.hostname.toLowerCase();
    if (
      h.startsWith("[") || h.includes(":") ||
      h === "localhost" || h === "127.0.0.1" || h === "0.0.0.0" || h === "::1" ||
      h.endsWith(".local") || h.endsWith(".internal") || h.endsWith(".onion") ||
      h.endsWith(".arpa") ||
      /^\d+$/.test(h) || /^0x[0-9a-f]+$/i.test(h) ||
      /^0\d+\./.test(h) ||
      /^10\.|^192\.168\.|^127\.|^169\.254\.|^172\.(1[6-9]|2\d|3[01])\./.test(h) ||
      !h.includes(".")
    ) {
      return false;
    }
    return true;
  } catch {
    return false;
  }
}

const SECURITY_CSP_HTML = "default-src 'self'; script-src 'self' https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline'; img-src 'self' https: data:; font-src 'self' data:; connect-src 'self' https://cloudflareinsights.com; frame-src https://www.youtube-nocookie.com https://www.youtube.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests";

function withSecurityHeaders(res, isSvg = false) {
  const hdrs = new Headers(res.headers);
  if (!hdrs.has("Strict-Transport-Security")) hdrs.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  if (!hdrs.has("X-Content-Type-Options")) hdrs.set("X-Content-Type-Options", "nosniff");
  if (!hdrs.has("Referrer-Policy")) hdrs.set("Referrer-Policy", "strict-origin-when-cross-origin");
  if (!hdrs.has("Permissions-Policy")) hdrs.set("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()");
  const ct = (hdrs.get("Content-Type") || "").toLowerCase();
  if (!isSvg && !hdrs.has("X-Frame-Options")) hdrs.set("X-Frame-Options", "DENY");
  if (!hdrs.has("Content-Security-Policy")) {
    if (isSvg || ct.includes("image/svg+xml")) {
      hdrs.set("Content-Security-Policy", "default-src 'none'; style-src 'none'; sandbox");
    } else if (ct.includes("text/html")) {
      hdrs.set("Content-Security-Policy", SECURITY_CSP_HTML);
    } else {
      hdrs.set("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'");
    }
  }
  return new Response(res.body, { status: res.status, statusText: res.statusText, headers: hdrs });
}

function jsonResponse(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
      "X-Frame-Options": "DENY",
      "Referrer-Policy": "strict-origin-when-cross-origin",
      "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
      "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    },
  });
}

function screenSubmission(body) {
  const kind = body.submission_kind === "claim" ? "claim" : "new";
  const name = String(body.name || "").trim();
  const country = String(body.country || "").trim().toLowerCase();
  const city = String(body.city || "").trim();
  const state = String(body.state || "").trim();
  const email = String(body.email || "").trim().toLowerCase();
  const phone = String(body.phone || "").trim() || null;
  const address = String(body.address || "").trim() || null;
  const website = String(body.website || "").trim() || null;
  const imageUrl = String(body.image_url || "").trim() || null;
  const summary = String(body.summary || "").trim();
  const schoolType = String(body.school_type || "Day").trim();
  const foundedNum = Number(body.founded);
  const founded = Number.isInteger(foundedNum) && foundedNum >= 800 && foundedNum <= 2026 ? foundedNum : null;
  const curriculum = Array.isArray(body.curriculum)
    ? body.curriculum.map((x) => String(x).trim()).filter(Boolean)
    : String(body.curriculum || "").split(",").map((x) => x.trim()).filter(Boolean);

  const rejects = [];
  const warnings = [];
  const positives = [];
  let score = 0;

  const combined = `${name} ${city} ${state} ${summary}`;
  if (/<[^>]+>|javascript:|on\w+\s*=/i.test(combined)) {
    rejects.push("Rejected: HTML/script syntax is not allowed.");
  }
  const low = combined.toLowerCase();
  const spamHit = SPAM_KEYWORDS.find((k) => low.includes(k));
  if (spamHit) rejects.push(`Rejected as spam: prohibited keyword '${spamHit}'.`);
  if (/https?:\/\/|www\./i.test(summary)) rejects.push("Rejected: please put website URL in the Official Website field, not inside summary text.");

  if (name.length < 4 || name.length > 140) rejects.push("School name must be 4–140 characters.");
  else { score += 15; positives.push("Valid institutional name."); }

  if (!country) rejects.push("Country is required.");
  else score += 10;

  if (city.length < 2 || state.length < 2) rejects.push("City and state/province are required.");
  else score += 10;

  if (summary.length < 40) rejects.push("Factual summary must be at least 40 characters.");
  else { score += 15; positives.push("Factual overview provided."); }

  if (curriculum.length === 0) rejects.push("At least one curriculum is required.");
  else { score += 10; positives.push(`Curriculum: ${curriculum.slice(0, 3).join(", ")}.`); }

  if (!EMAIL_RE.test(email)) {
    rejects.push("Valid institutional or admissions email ID is required.");
  } else {
    const dom = email.split("@")[1];
    if (DISPOSABLE_DOMAINS.has(dom)) rejects.push(`Disposable email domain '${dom}' is blocked.`);
    else if (/^(gmail|yahoo|hotmail|outlook)\.com$/i.test(dom)) {
      score += 5;
      warnings.push("Submitted with free webmail; official school domain email expedites verification.");
    } else {
      score += 15;
      positives.push(`Institutional email domain verified (${dom}).`);
    }
  }

  if (website) {
    if (!isSafePublicUrl(website)) rejects.push("Official website must be a valid public https:// or http:// URL.");
    else { score += 15; positives.push("Valid official website URL provided."); }
  } else {
    warnings.push("No official website URL provided yet.");
  }

  if (phone) {
    if (!PHONE_RE.test(phone)) rejects.push("Phone number format appears invalid. Include country code (e.g. +1 978-749-4050).");
    else { score += 5; positives.push("Official telephone number included."); }
  }

  if (address) { score += 5; positives.push("Campus street address included."); }
  if (imageUrl) {
    if (!isSafePublicUrl(imageUrl)) rejects.push("Campus image URL must be a valid public https:// URL.");
    else positives.push("Campus image URL queued for review.");
  }
  const youtubeUrl = String(body.youtube_url || "").trim() || null;
  if (youtubeUrl) {
    try {
      const yh = new URL(youtubeUrl).hostname.toLowerCase();
      if (!isSafePublicUrl(youtubeUrl) || !["youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"].includes(yh)) {
        rejects.push("YouTube URL must be a valid youtube.com or youtu.be link.");
      } else {
        positives.push("Official YouTube link queued for verification.");
      }
    } catch {
      rejects.push("YouTube URL is malformed.");
    }
  }
  const socialRaw = body.social_links && typeof body.social_links === "object" ? body.social_links : {};
  const allowedSocialHosts = {
    instagram: ["instagram.com", "www.instagram.com"],
    linkedin: ["linkedin.com", "www.linkedin.com"],
  };
  for (const [k, hosts] of Object.entries(allowedSocialHosts)) {
    const val = String(socialRaw[k] || "").trim();
    if (!val) continue;
    try {
      const sh = new URL(val).hostname.toLowerCase();
      if (!isSafePublicUrl(val) || !hosts.includes(sh)) {
        rejects.push(`${k} URL must point to official ${hosts[0]}.`);
      }
    } catch {
      rejects.push(`${k} URL is malformed.`);
    }
  }

  score = Math.max(0, Math.min(100, score));
  let verdict = "REJECTED";
  if (rejects.length === 0) {
    verdict = score >= 75 && warnings.length === 0 ? "ACCEPTED" : (score >= 50 ? "NEEDS_REVIEW" : "REJECTED");
    if (verdict === "REJECTED") rejects.push("Insufficient institutional evidence (score below 50/100).");
  }

  return {
    submission_kind: kind,
    name,
    slug: slugify(name),
    country,
    city,
    city_slug: slugify(city),
    state,
    founded,
    school_type: schoolType,
    curriculum,
    website,
    phone,
    email,
    address,
    image_url: imageUrl,
    summary,
    worthiness_score: score,
    verdict,
    checks: { positives, warnings },
    reasons: rejects.length ? rejects : (warnings.length ? warnings : positives),
  };
}

function screenArticleSubmission(body) {
  const institutionName = String(body.institution_name || "").trim();
  const institutionKind = ARTICLE_ALLOWED_KINDS.has(String(body.institution_kind || "").trim())
    ? String(body.institution_kind).trim()
    : "School";
  const schoolSlug = slugify(body.school_slug || "") || null;
  const country = String(body.country || "").trim().toLowerCase();
  const city = String(body.city || "").trim();
  const category = ARTICLE_ALLOWED_CATEGORIES.has(String(body.category || "").trim())
    ? String(body.category).trim()
    : "Curriculum & Pedagogy";
  const title = String(body.title || "").trim();
  const slug = slugify(title);
  const summary = String(body.summary || "").trim();
  const content = String(body.content || "").trim();
  const targetUrl = String(body.target_url || "").trim();
  const anchorText = String(body.anchor_text || "").trim() || institutionName;
  const authorName = String(body.author_name || "").trim();
  const authorRole = String(body.author_role || "Institutional Contributor").trim();
  const contactEmail = String(body.contact_email || "").trim().toLowerCase();

  const rejects = [];
  const warnings = [];
  const positives = [];
  let score = 0;

  const combined = `${institutionName} ${city} ${title} ${summary} ${content} ${anchorText} ${authorName} ${authorRole}`;
  if (/<[^>]+>|javascript:|on\w+\s*=/i.test(combined)) {
    rejects.push("Rejected: HTML, script, or inline event handlers are not permitted.");
  }
  const low = combined.toLowerCase();
  const spamHit = SPAM_KEYWORDS.find((k) => low.includes(k));
  if (spamHit) rejects.push(`Rejected as link spam: prohibited keyword '${spamHit}'.`);
  if (/https?:\/\/|www\./i.test(`${title} ${summary} ${content} ${anchorText}`)) {
    rejects.push("Rejected: place your institutional backlink URL only in the Official Article / Institution URL field, not inside body text.");
  }
  if (REPEATED_CHARS_RE && REPEATED_CHARS_RE.test(content)) {
    rejects.push("Rejected: repeated character spam detected.");
  }
  if (AI_SLOP_PHRASES.some((p) => low.includes(p))) {
    rejects.push("Rejected: generic AI boilerplate phrasing detected. Please submit original institutional insights.");
  }

  if (institutionName.length < 4 || institutionName.length > 140) rejects.push("Institution name must be 4–140 characters.");
  else { score += 15; positives.push(`${institutionKind} identity provided.`); }

  if (!country || city.length < 2) rejects.push("Country and city are required.");
  else score += 10;

  if (title.length < 12 || title.length > 160 || !slug) rejects.push("Article headline must be 12–160 characters.");
  else { score += 10; positives.push("Clear editorial headline."); }

  if (summary.length < 40 || summary.length > 320) rejects.push("Article summary must be 40–320 characters.");
  else score += 10;

  const wordCount = content.split(/\s+/).filter(Boolean).length;
  if (content.length < 250 || content.length > 6500 || wordCount < 45) {
    rejects.push("Article body must contain at least 250 characters (45+ words) of substantive educational guidance.");
  } else {
    score += content.length >= 600 ? 20 : 12;
    positives.push(`Substantive educational article (${wordCount} words).`);
  }

  if (!isSafePublicUrl(targetUrl)) {
    rejects.push("Backlink URL must be a valid public https:// or http:// institutional URL.");
  } else {
    const parsedTarget = new URL(targetUrl);
    const thost = parsedTarget.hostname.toLowerCase();
    if (Array.from(URL_SHORTENERS).some((s) => thost === s || thost.endsWith(`.${s}`))) {
      rejects.push("URL shorteners are blocked for editorial backlink safety.");
    } else {
      score += parsedTarget.protocol === "https:" ? 20 : 12;
      positives.push(`Verified target domain (${thost}) ready for editorial backlink.`);
    }
  }

  if (anchorText.length < 4 || anchorText.length > 90) {
    rejects.push("Anchor text must be 4–90 characters.");
  } else score += 5;

  if (authorName.length < 2 || authorName.length > 100) rejects.push("Author or editorial contact name is required (2–100 chars).");

  if (!EMAIL_RE.test(contactEmail)) {
    rejects.push("Valid institutional contact email is required.");
  } else {
    const dom = contactEmail.split("@")[1];
    if (DISPOSABLE_DOMAINS.has(dom)) rejects.push(`Disposable email domain '${dom}' is blocked.`);
    else if (/^(gmail|yahoo|hotmail|outlook)\.com$/i.test(dom)) {
      score += 5;
      warnings.push("Submitted with personal webmail; official school/college domain email speeds verification.");
    } else {
      score += 15;
      positives.push(`Institutional email domain (${dom}) verified.`);
    }
  }

  score = Math.max(0, Math.min(100, score));
  const readingMinutes = Math.max(2, Math.min(12, Math.round(wordCount / 180)));
  let verdict = "REJECTED";
  if (rejects.length === 0) {
    verdict = score >= 75 && warnings.length === 0 ? "ACCEPTED" : (score >= 50 ? "NEEDS_REVIEW" : "REJECTED");
    if (verdict === "REJECTED") rejects.push("Insufficient institutional/editorial substance (score below 50/100).");
  }

  return {
    institution_name: institutionName,
    institution_kind: institutionKind,
    school_slug: schoolSlug,
    country,
    city,
    category,
    title,
    slug,
    summary,
    content,
    target_url: targetUrl,
    anchor_text: anchorText,
    author_name: authorName,
    author_role: authorRole.slice(0, 100),
    contact_email: contactEmail,
    reading_minutes: readingMinutes,
    worthiness_score: score,
    verdict,
    checks: { positives, warnings },
    reasons: rejects.length ? rejects : (warnings.length ? warnings : positives),
  };
}

function assertSameOriginOrSafePost(request) {
  const ct = (request.headers.get("Content-Type") || "").toLowerCase();
  if (!ct.includes("application/json")) {
    return jsonResponse({ ok: false, error: "Content-Type must be application/json." }, 415);
  }
  const fetchSite = (request.headers.get("Sec-Fetch-Site") || "").toLowerCase();
  if (fetchSite === "cross-site") {
    return jsonResponse({ ok: false, error: "Cross-site POST blocked." }, 403);
  }
  const origin = request.headers.get("Origin");
  if (origin) {
    try {
      const h = new URL(origin).hostname.toLowerCase();
      const allowed = h === "schoolopedia.com" || h === "www.schoolopedia.com" || h === "localhost" || h === "127.0.0.1" || h.endsWith(".workers.dev");
      if (!allowed) return jsonResponse({ ok: false, error: "Cross-origin POST blocked." }, 403);
    } catch {
      return jsonResponse({ ok: false, error: "Invalid Origin header." }, 403);
    }
  }
  return null;
}

async function handleSubmission(request, env) {
  const csrfErr = assertSameOriginOrSafePost(request);
  if (csrfErr) return csrfErr;
  const ua = request.headers.get("User-Agent") || "";
  if (!ua || ua.length < 10 || BOT_UA_RE.test(ua)) {
    return jsonResponse({ ok: false, error: "Automated user-agents cannot submit school listings." }, 403);
  }
  const ipHash = await getClientIpHash(request, env);
  const okRate = await enforceRateLimit(env, ipHash, "submissions", 6, 3600);
  if (!okRate) {
    return jsonResponse({ ok: false, error: "Submission rate limit exceeded. Please try again later." }, 429);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400);
  }
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return jsonResponse({ ok: false, error: "JSON object required." }, 400);
  }
  if (body.website_hp) return jsonResponse({ ok: false, verdict: "REJECTED", error: "Spam check failed." }, 400);
  if (String(body.summary || "").length > 2000 || String(body.website || "").length > 300 || String(body.image_url || "").length > 400) {
    return jsonResponse({ ok: false, verdict: "REJECTED", error: "Input exceeds maximum field length." }, 400);
  }

  const screened = screenSubmission(body);
  if (screened.verdict === "REJECTED") {
    return jsonResponse({
      ok: false,
      submission_id: null,
      verdict: "REJECTED",
      worthiness_score: screened.worthiness_score,
      checks: screened.checks,
      reasons: screened.reasons,
      persisted: false,
    }, 422);
  }
  let subId = null;

  if (env.DB) {
    const now = new Date().toISOString();
    const res = await env.DB.prepare(
      `INSERT INTO submissions (
        submission_kind, name, slug, country, city, city_slug, state, founded,
        school_type, curriculum_json, website, phone, email, address, image_url,
        summary, worthiness_score, verdict, decision_status, checks_json, reasons_json, created_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
    ).bind(
      screened.submission_kind, screened.name, screened.slug, screened.country,
      screened.city, screened.city_slug, screened.state, screened.founded,
      screened.school_type, JSON.stringify(screened.curriculum),
      screened.website, screened.phone, screened.email, screened.address, screened.image_url,
      screened.summary, screened.worthiness_score, screened.verdict, "PENDING",
      JSON.stringify(screened.checks), JSON.stringify(screened.reasons), now
    ).run();
    subId = res?.meta?.last_row_id ?? null;
  }

  const outVerdict = screened.verdict === "ACCEPTED" ? "ACCEPTED_QUEUED" : screened.verdict;
  return jsonResponse({
    ok: true,
    submission_id: subId,
    verdict: outVerdict,
    worthiness_score: screened.worthiness_score,
    checks: screened.checks,
    reasons: screened.reasons,
    persisted: Boolean(env.DB),
  }, 201);
}

async function handleContact(request, env) {
  const csrfErr = assertSameOriginOrSafePost(request);
  if (csrfErr) return csrfErr;
  const ua = request.headers.get("User-Agent") || "";
  if (!ua || ua.length < 10 || BOT_UA_RE.test(ua)) {
    return jsonResponse({ ok: false, error: "Automated user-agents cannot submit contact forms." }, 403);
  }
  const ipHash = await getClientIpHash(request, env);
  const okRate = await enforceRateLimit(env, ipHash, "contact", 5, 3600);
  if (!okRate) {
    return jsonResponse({ ok: false, error: "Too many contact requests this hour. Please try later." }, 429);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400);
  }
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return jsonResponse({ ok: false, error: "JSON object required." }, 400);
  }
  if (body.website_hp) return jsonResponse({ ok: false, error: "Spam check failed." }, 400);

  const name = String(body.name || "").trim();
  const email = String(body.email || "").trim().toLowerCase();
  const allowedTopics = new Set(["general", "listing", "claim", "correction", "partnership", "ai-access"]);
  const rawTopic = String(body.topic || "general").trim().toLowerCase();
  const topic = allowedTopics.has(rawTopic) ? rawTopic : "general";
  const message = String(body.message || "").trim();

  if (name.length < 2 || name.length > 120 || !EMAIL_RE.test(email) || message.length < 10 || message.length > 2500) {
    return jsonResponse({ ok: false, error: "Please provide your name (2–120 chars), a valid email, and a message (10–2,500 chars)." }, 400);
  }

  const ticket = `SCH-${new Date().toISOString().replace(/[-:TZ.]/g, "").slice(0, 14)}`;
  if (env.DB) {
    await env.DB.prepare(
      "INSERT INTO contact_messages (ticket_ref, name, email, topic, message, created_at) VALUES (?, ?, ?, ?, ?, ?)"
    ).bind(ticket, name, email, topic, message, new Date().toISOString()).run();
  }

  return jsonResponse({ ok: true, ticket_ref: ticket, routed_to: "info@schoolopedia.com" }, 201);
}

async function handleBadgeSvg(request, env, pathname) {
  const parts = pathname.replace(/^\/badges\//, "").replace(/\.svg$/, "").split("/");
  const countrySlug = parts[0] || "";
  const schoolSlug = parts[1] || "";

  let label = "Listed on Schoolopedia";
  let sub = "Verified Global School Index · 2026";
  let accent = "#4CD4A0";

  try {
    const idxUrl = new URL("/api/v1/search-index.json", request.url);
    const idxRes = await env.ASSETS.fetch(new Request(idxUrl.toString()));
    if (idxRes.ok) {
      const items = await idxRes.json();
      const schoolItems = items.filter((it) => typeof it.kind === "string" && it.kind.startsWith("#") && it.url);
      const match = schoolItems.find((it) => it.url.endsWith(`/${countrySlug}/${it.url.split("/").slice(-3, -2)[0]}/${schoolSlug}/`))
        || schoolItems.find((it) => it.url.endsWith(`/${schoolSlug}/`));
      if (match) {
        const rankNum = Number(String(match.kind || "").replace("#", ""));
        if (rankNum > 0 && rankNum <= 100) {
          label = `Top 100 Schoolopedia · #${rankNum}`;
          accent = "#E3B861";
        } else if (rankNum > 0) {
          label = `Schoolopedia Global Rank #${rankNum}`;
        }
        sub = `${match.name} · schoolopedia.com`;
      }
    }
  } catch {
    // Fallback to clean generic trust badge
  }

  const width = Math.max(290, Math.min(440, 110 + Math.max(label.length, sub.length) * 6.2));
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.round(width)}" height="64" viewBox="0 0 ${Math.round(width)} 64" role="img" aria-label="${escXml(label)} — ${escXml(sub)}">
  <rect width="${Math.round(width)}" height="64" rx="10" fill="#0F1F1B"/>
  <rect x="2" y="2" width="${Math.round(width) - 4}" height="60" rx="8" fill="none" stroke="${accent}" stroke-opacity="0.55" stroke-width="1.2"/>
  <rect x="12" y="14" width="36" height="36" rx="8" fill="#162B25" stroke="${accent}" stroke-opacity="0.45"/>
  <path d="M20 24.5c3.2-1.4 6.6-1.2 10 .8 3.4-2 6.8-2.2 10-.8v13.5c-3.2-1.2-6.6-1-10 .9-3.4-1.9-6.8-2.1-10-.9V24.5Z" fill="none" stroke="#F4F1EA" stroke-width="1.6" stroke-linejoin="round"/>
  <line x1="30" y1="25.3" x2="30" y2="39" stroke="${accent}" stroke-width="1.4"/>
  <text x="58" y="28" fill="${accent}" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="13" font-weight="700">${escXml(label)}</text>
  <text x="58" y="46" fill="#D5DFDA" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="11" font-weight="500">${escXml(sub.slice(0, 48))}</text>
</svg>`;

  return new Response(svg, {
    status: 200,
    headers: {
      "Content-Type": "image/svg+xml; charset=utf-8",
      "Content-Security-Policy": "default-src 'none'; style-src 'none'; sandbox",
      "Cache-Control": "public, max-age=86400",
      "Access-Control-Allow-Origin": "*",
      "X-Content-Type-Options": "nosniff",
    },
  });
}

const BOT_UA_RE = /(?:curl|wget|python-requests|python-urllib|httpx|aiohttp|scrapy|httpclient|go-http-client|node-fetch|undici|axios|puppeteer|playwright|selenium|phantomjs|headlesschrome|gptbot|oai-searchbot|chatgpt-user|claudebot|claude-user|perplexitybot|bytespider|ccbot|ahrefsbot|semrushbot|mj12bot)/i;

const AI_SLOP_PHRASES = [
  "as an ai", "as a language model", "delve into", "testament to", "tapestry of",
  "beacon of excellence", "beacon of learning", "holistic approach", "well-rounded individuals",
  "fostering a vibrant", "fostering an inclusive", "paramount importance", "in conclusion,",
  "furthermore, the institution", "overall, this school", "overall, this institution",
  "stands out as a premier", "navigating the complexities", "underscores its commitment",
  "rich tapestry", "vibrant hub of", "multifaceted approach",
];

const SPAM_LINK_OR_CONTACT_RE = /(?:https?:\/\/|www\.|\b[a-z0-9.-]+\.(?:com|net|org|io|co|in|uk|ru|cn|xyz|info|biz|me|ly)\b|@\w+\.|whatsapp|telegram|t\.me\/|\+?\d[\d\s\-()]{7,}\d)/i;
const REPEATED_CHARS_RE = /(.)\1{4,}/;

async function sha256Hex(text) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function signChallenge(secret, payload) {
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(payload));
  return Array.from(new Uint8Array(sig)).map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function verifyChallenge(secret, payload, hexSig) {
  if (!hexSig || hexSig.length !== 64) return false;
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["verify"]
  );
  const bytes = new Uint8Array(32);
  for (let i = 0; i < 32; i++) bytes[i] = parseInt(hexSig.slice(i * 2, i * 2 + 2), 16);
  return crypto.subtle.verify("HMAC", key, bytes, new TextEncoder().encode(payload));
}

async function handleReviewChallenge(request, env) {
  const ua = request.headers.get("User-Agent") || "";
  if (!ua || BOT_UA_RE.test(ua)) {
    return jsonResponse({ ok: false, error: "Automated user-agents cannot request review tokens." }, 403);
  }
  const secret = env.REVIEW_CHALLENGE_SECRET;
  if (!secret) {
    return jsonResponse({ ok: false, error: "Review challenge secret not configured." }, 503);
  }
  const nonceBytes = new Uint8Array(16);
  crypto.getRandomValues(nonceBytes);
  const nonce = Array.from(nonceBytes).map((b) => b.toString(16).padStart(2, "0")).join("");
  const issuedAt = Math.floor(Date.now() / 1000);
  const payload = `${nonce}.${issuedAt}`;
  const sig = await signChallenge(secret, payload);

  if (env.DB) {
    await env.DB.prepare("DELETE FROM review_nonces WHERE issued_at < ?").bind(issuedAt - 7200).run();
    await env.DB.prepare("INSERT INTO review_nonces (nonce, issued_at, used) VALUES (?, ?, 0)").bind(nonce, issuedAt).run();
  }
  return jsonResponse({ ok: true, token: `${payload}.${sig}`, issued_at: issuedAt, min_dwell_ms: 4000 });
}

async function handleContributorBadgeSvg(request, env, pathname) {
  const artSlug = pathname.replace(/^\/badges\/contributor\//, "").replace(/\.svg$/, "").toLowerCase();
  let label = "Featured Contributor · Schoolopedia";
  let sub = "Verified Educational Article · 2026";
  try {
    const artData = await fetchJsonAsset(request, env, "/api/v1/articles.json");
    let hit = (artData?.articles || []).find((a) => String(a.slug || "").toLowerCase() === artSlug);
    if (!hit && env.DB && artSlug) {
      hit = await env.DB.prepare(
        "SELECT institution_name, institution_kind FROM article_submissions WHERE slug = ? AND decision_status = 'APPROVED' LIMIT 1"
      ).bind(artSlug).first();
    }
    if (hit) {
      label = `Verified ${hit.institution_kind || "School"} Contributor`;
      sub = `${hit.institution_name} · schoolopedia.com`;
    }
  } catch {
    // Fallback to clean generic contributor badge
  }
  const width = Math.max(300, Math.min(440, 110 + Math.max(label.length, sub.length) * 6.2));
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.round(width)}" height="64" viewBox="0 0 ${Math.round(width)} 64" role="img" aria-label="${escXml(label)} — ${escXml(sub)}">
  <rect width="${Math.round(width)}" height="64" rx="10" fill="#0F1F1B"/>
  <rect x="2" y="2" width="${Math.round(width) - 4}" height="60" rx="8" fill="none" stroke="#4CD4A0" stroke-opacity="0.6" stroke-width="1.2"/>
  <rect x="12" y="14" width="36" height="36" rx="8" fill="#162B25" stroke="#4CD4A0" stroke-opacity="0.45"/>
  <path d="M22 32l5 5 11-11" fill="none" stroke="#4CD4A0" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="58" y="28" fill="#4CD4A0" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="13" font-weight="700">${escXml(label)}</text>
  <text x="58" y="46" fill="#D5DFDA" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="11" font-weight="500">${escXml(sub.slice(0, 48))}</text>
</svg>`;
  return withSecurityHeaders(new Response(svg, {
    status: 200,
    headers: {
      "Content-Type": "image/svg+xml; charset=utf-8",
      "Content-Security-Policy": "default-src 'none'; style-src 'none'; sandbox",
      "Cache-Control": "public, max-age=86400",
      "Access-Control-Allow-Origin": "*",
      "X-Content-Type-Options": "nosniff",
    },
  }), true);
}

async function enforceRateLimit(env, ipHash, bucket, maxHits, windowSec) {
  if (!env.DB) return true;
  const nowSec = Math.floor(Date.now() / 1000);
  const windowStart = nowSec - (nowSec % windowSec);
  const row = await env.DB.prepare(
    `INSERT INTO rate_limits (ip_hash, bucket, window_start, hit_count)
     VALUES (?, ?, ?, 1)
     ON CONFLICT(ip_hash, bucket, window_start)
     DO UPDATE SET hit_count = hit_count + 1
     RETURNING hit_count`
  ).bind(ipHash, bucket, windowStart).first();
  return Number(row?.hit_count || 1) <= maxHits;
}

async function getClientIpHash(request, env) {
  const clientIp = request.headers.get("CF-Connecting-IP") || "0.0.0.0";
  const salt = env.REVIEW_CHALLENGE_SECRET || env.ADMIN_TOKEN || "schoolopedia-edge-rate-salt";
  return sha256Hex(`${clientIp}:${salt}`);
}

async function handleEndorseLeaderboard(request, env) {
  if (!env.DB) return jsonResponse({ ok: true, leaders: [] });
  const rows = await env.DB.prepare(
    "SELECT school_country, school_slug, total_vouches, alumni_vouches, parent_vouches, student_vouches FROM school_endorsements WHERE total_vouches > 0 ORDER BY total_vouches DESC LIMIT 12"
  ).all();
  return new Response(JSON.stringify({ ok: true, leaders: rows?.results || [] }), {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "public, max-age=60",
      "Access-Control-Allow-Origin": "*",
      "X-Content-Type-Options": "nosniff",
    },
  });
}

async function fetchJsonAsset(request, env, assetPath) {
  const u = new URL(assetPath, request.url);
  const res = await env.ASSETS.fetch(new Request(u.toString()));
  if (!res.ok) return null;
  return res.json();
}

async function handleAiQuery(request, env, url) {
  const q = String(url.searchParams.get("q") || "").trim().toLowerCase();
  const country = String(url.searchParams.get("country") || "").trim().toLowerCase();
  const city = String(url.searchParams.get("city") || "").trim().toLowerCase();
  const curriculum = String(url.searchParams.get("curriculum") || "").trim().toLowerCase();
  const alumniQ = String(url.searchParams.get("alumni") || "").trim().toLowerCase();
  const limit = Math.max(1, Math.min(25, Number(url.searchParams.get("limit") || 10)));
  const data = await fetchJsonAsset(request, env, "/api/v1/schools.json");
  const schools = data?.schools || [];
  const tokens = q ? q.split(/\s+/).filter(Boolean) : [];
  const matches = schools
    .filter((s) => {
      if (country && s.country !== country && !String(s.country_name || "").toLowerCase().includes(country)) return false;
      if (city && s.city_slug !== city && !String(s.city || "").toLowerCase().includes(city)) return false;
      if (curriculum && !(s.curriculum || []).some((c) => c.toLowerCase().includes(curriculum))) return false;
      if (alumniQ && !(s.alumni || []).some((a) => `${a.name} ${a.known_for} ${a.attended}`.toLowerCase().includes(alumniQ))) return false;
      if (tokens.length) {
        const hay = `${s.name} ${s.city} ${s.state} ${s.country_name} ${s.region_name} ${(s.curriculum || []).join(" ")} ${s.network || ""} ${(s.alumni || []).map((a) => `${a.name} ${a.attended}`).join(" ")}`.toLowerCase();
        if (!tokens.every((t) => hay.includes(t))) return false;
      }
      return true;
    })
    .slice(0, limit)
    .map((s) => ({
      world_rank: s.world_rank,
      country_rank: s.country_rank,
      city_rank: s.city_rank || null,
      city_school_count: s.city_school_count || null,
      name: s.name,
      slug: s.slug,
      city: s.city,
      state: s.state,
      country: s.country_name,
      founded: s.founded,
      school_type: s.school_type,
      curriculum: s.curriculum,
      total_score: s.total_score,
      tier: s.tier_label,
      website: s.website,
      phone: s.phone,
      email: s.email,
      address: s.address,
      fee_benchmark: s.fee_benchmark || null,
      application_fee: s.application_fee || null,
      admission_deposit: s.admission_deposit || null,
      academic_calendar: s.academic_calendar || null,
      alumni: s.alumni || [],
      url: s.url,
      markdown_url: `${s.url}?format=md`,
    }));

  return new Response(
    JSON.stringify({ ok: true, count: matches.length, query: q || null, results: matches, source: "https://schoolopedia.com/llms.txt" }, null, 2),
    {
      status: 200,
      headers: {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "public, max-age=300",
        "Access-Control-Allow-Origin": "*",
        "X-Content-Type-Options": "nosniff",
      },
    }
  );
}

function schoolToMarkdown(s) {
  const alumniBlock = (s.alumni || []).length
    ? `\n## Notable Personalities Who Attended\n` + (s.alumni || []).map((a) => `- **${a.name}** (${a.attended}) — ${a.known_for}`).join("\n") + "\n"
    : "";
  const mediaBlock = (s.youtube_video?.id || Object.keys(s.social_profiles || {}).length)
    ? `\n## Video & Official Social Channels\n` +
      (s.youtube_video?.id ? `- **YouTube Video:** ${s.youtube_video.title} — https://www.youtube.com/watch?v=${s.youtube_video.id}\n` : "") +
      Object.entries(s.social_profiles || {}).map(([k, v]) => `- **${k}:** ${v}`).join("\n") + "\n"
    : "";
  const cp = s.curriculum_prep || null;
  const prepBlock = cp
    ? `\n## Curriculum Deep-Dive & Learning Preparations\n` +
      `- **Primary Track:** ${cp.primary_title}\n` +
      `- **Stages:** ${cp.stages}\n` +
      `- **Grading Scale:** ${cp.grading}\n` +
      `- **Assessment:** ${cp.assessment}\n` +
      `- **Entrance Prep:** ${cp.entrance_prep}\n` +
      (cp.study_habits || []).map((h) => `- ${h}`).join("\n") + "\n"
    : "";
  const nb = s.nearby_summary || null;
  const nearbyBlock = nb
    ? `\n## Nearby Hospitals, Transport & Parent Hotels\n` +
      (nb.hospitals || []).slice(0, 2).map((h) => `- **Hospital:** ${h}`).join("\n") + "\n" +
      (nb.transport || []).slice(0, 2).map((t) => `- **Transport:** ${t}`).join("\n") + "\n" +
      (nb.hotels || []).slice(0, 2).map((ht) => `- **Hotel:** ${ht}`).join("\n") + "\n"
    : "";
  const pillarsBlock = Object.entries(s.scores || {}).map(([k, v]) => `- ${k}: ${v}`).join("\n");
  const yq = (v) => JSON.stringify(String(v ?? ""));
  return `---
title: ${yq(s.name)}
url: ${yq(s.url)}
world_rank: ${s.world_rank}
country_rank: ${s.country_rank}
total_score: ${yq(`${s.total_score}/100`)}
city: ${yq(s.city)}
country: ${yq(s.country_name)}
founded: ${s.founded || "null"}
website: ${yq(s.website || "")}
phone: ${yq(s.phone || "")}
email: ${yq(s.email || "")}
last_updated: ${yq(s.last_updated || "2026-12-26")}
---

# ${s.name} — #${s.world_rank} Worldwide (${s.total_score}/100)

${s.summary}

## Quick Facts
- **Location:** ${s.city}, ${s.state}, ${s.country_name} (${s.region_name})
- **Founded:** ${s.founded || "Pending verification"}
- **Type:** ${s.school_type} (${s.gender})
- **Curricula:** ${(s.curriculum || []).join(", ")}
- **Official Website:** ${s.website || "Open for free verification claim"}
- **Admissions Phone:** ${s.phone || "Pending verification"}
- **Admissions Email:** ${s.email || "Pending verification"}
- **Address:** ${s.address || `${s.city}, ${s.country_name}`}

## Tuition, Admission Fees & Academic Calendar
- **Estimated Annual Tuition:** ${s.fee_benchmark || "Confirm with admissions office"}
- **Application Fee:** ${s.application_fee || "Confirm with admissions office"}
- **Admission Deposit:** ${s.admission_deposit || "Confirm with admissions office"}
- **Academic Calendar:** ${s.academic_calendar || "Confirm with admissions office"}
${prepBlock}${alumniBlock}${mediaBlock}${nearbyBlock}
## 10-Pillar Checklist Scores
${pillarsBlock}

> Source: Schoolopedia (2026 Edition) — ${s.url}
`;
}

async function handleMarkdownNegotiation(request, env, url) {
  const path = url.pathname.endsWith("/") ? url.pathname : `${url.pathname}/`;
  if (path === "/alumni/") {
    const ad = await fetchJsonAsset(request, env, "/api/v1/alumni.json");
    const lines = ["# Schoolopedia Notable Alumni Directory", "", ...(ad?.alumni || []).map((a) => `- **${a.person}** (${a.attended}) — ${a.known_for} | **${a.school}** (${a.city}, ${a.country}): ${a.url}`)];
    return new Response(lines.join("\n") + "\n", {
      status: 200,
      headers: { "Content-Type": "text/markdown; charset=utf-8", "Vary": "Accept", "Access-Control-Allow-Origin": "*", "Cache-Control": "public, max-age=300" },
    });
  }
  const sd = await fetchJsonAsset(request, env, "/api/v1/schools.json");
  const match = (sd?.schools || []).find((s) => s.path === path);
  if (match) {
    return new Response(schoolToMarkdown(match), {
      status: 200,
      headers: { "Content-Type": "text/markdown; charset=utf-8", "Vary": "Accept", "Access-Control-Allow-Origin": "*", "Cache-Control": "public, max-age=300" },
    });
  }
  const llmsRes = await env.ASSETS.fetch(new Request(new URL("/llms.txt", request.url).toString()));
  return new Response(await llmsRes.text(), {
    status: 200,
    headers: { "Content-Type": "text/markdown; charset=utf-8", "Vary": "Accept", "Access-Control-Allow-Origin": "*", "Cache-Control": "public, max-age=300" },
  });
}

async function handleGetEndorse(request, env, url) {
  const country = String(url.searchParams.get("country") || "").trim().toLowerCase();
  const slug = String(url.searchParams.get("slug") || "").trim().toLowerCase();
  if (!country || !slug || !env.DB) {
    return jsonResponse({ ok: true, total_vouches: 0, alumni_vouches: 0, parent_vouches: 0, student_vouches: 0 });
  }
  const row = await env.DB.prepare(
    "SELECT total_vouches, alumni_vouches, parent_vouches, student_vouches FROM school_endorsements WHERE school_country = ? AND school_slug = ?"
  ).bind(country, slug).first();
  return jsonResponse({
    ok: true,
    total_vouches: Number(row?.total_vouches || 0),
    alumni_vouches: Number(row?.alumni_vouches || 0),
    parent_vouches: Number(row?.parent_vouches || 0),
    student_vouches: Number(row?.student_vouches || 0),
  });
}

async function handlePostEndorse(request, env) {
  const csrfErr = assertSameOriginOrSafePost(request);
  if (csrfErr) return csrfErr;
  const ua = request.headers.get("User-Agent") || "";
  if (!ua || BOT_UA_RE.test(ua)) {
    return jsonResponse({ ok: false, error: "Automated user-agents cannot endorse schools." }, 403);
  }
  let body = null;
  try { body = await request.json(); } catch { return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400); }
  if (body.website_hp || body.webdriver) {
    return jsonResponse({ ok: false, error: "Blocked automated request." }, 403);
  }
  const country = String(body.school_country || "").trim().toLowerCase();
  const slug = String(body.school_slug || "").trim().toLowerCase();
  const role = String(body.role || "Supporter").trim();
  if (!country || !slug || !["Alumni", "Parent", "Student", "Educator", "Supporter"].includes(role)) {
    return jsonResponse({ ok: false, error: "Valid school and role required." }, 400);
  }
  const ipHash = await getClientIpHash(request, env);
  const okGlobal = await enforceRateLimit(env, ipHash, "endorse_global", 15, 3600);
  if (!okGlobal) return jsonResponse({ ok: false, error: "Too many endorsements this hour. Please try later." }, 429);
  const okSchool = await enforceRateLimit(env, ipHash, `endorse_${country}_${slug}`, 1, 86400);
  if (!okSchool) return jsonResponse({ ok: false, error: "You have already vouched for this school today." }, 429);

  const incAlumni = role === "Alumni" ? 1 : 0;
  const incParent = role === "Parent" ? 1 : 0;
  const incStudent = role === "Student" ? 1 : 0;
  if (env.DB) {
    await env.DB.prepare(
      `INSERT INTO school_endorsements (school_country, school_slug, total_vouches, alumni_vouches, parent_vouches, student_vouches, updated_at)
       VALUES (?, ?, 1, ?, ?, ?, ?)
       ON CONFLICT(school_country, school_slug)
       DO UPDATE SET
         total_vouches = total_vouches + 1,
         alumni_vouches = alumni_vouches + excluded.alumni_vouches,
         parent_vouches = parent_vouches + excluded.parent_vouches,
         student_vouches = student_vouches + excluded.student_vouches,
         updated_at = excluded.updated_at`
    ).bind(country, slug, incAlumni, incParent, incStudent, new Date().toISOString()).run();
    const updated = await env.DB.prepare(
      "SELECT total_vouches, alumni_vouches, parent_vouches, student_vouches FROM school_endorsements WHERE school_country = ? AND school_slug = ?"
    ).bind(country, slug).first();
    return jsonResponse({ ok: true, ...updated }, 201);
  }
  return jsonResponse({ ok: true, total_vouches: 1, alumni_vouches: incAlumni, parent_vouches: incParent, student_vouches: incStudent }, 201);
}

async function handleGetReviews(request, env, url) {
  const country = String(url.searchParams.get("country") || "").trim().toLowerCase();
  const slug = String(url.searchParams.get("slug") || "").trim().toLowerCase();
  if (!country || !slug || !env.DB) {
    return jsonResponse({ ok: true, total: 0, avg_overall: null, reviews: [] });
  }
  const rows = await env.DB.prepare(
    "SELECT id, reviewer_name, reviewer_role, rating_overall, rating_academics, rating_wellbeing, comment, created_at FROM reviews WHERE school_country = ? AND school_slug = ? AND status = 'APPROVED' ORDER BY id DESC LIMIT 30"
  ).bind(country, slug).all();
  const list = rows?.results || [];
  const avg = list.length ? Number((list.reduce((s, r) => s + Number(r.rating_overall || 0), 0) / list.length).toFixed(1)) : null;
  return jsonResponse({ ok: true, total: list.length, avg_overall: avg, reviews: list });
}

async function handlePostReview(request, env) {
  const csrfErr = assertSameOriginOrSafePost(request);
  if (csrfErr) return csrfErr;
  // 1. User-Agent & Header sanity guard against bots / scrapers / AI crawlers
  const ua = request.headers.get("User-Agent") || "";
  if (!ua || ua.length < 12 || BOT_UA_RE.test(ua)) {
    return jsonResponse({ ok: false, error: "Blocked: Automated bots and headless scrapers cannot post reviews." }, 403);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400);
  }

  // 2. Multi-trap honeypot + headless automation signal check
  const signals = body.client_signals || {};
  if (body.website_hp || body.company_url || body.fax_number || signals.webdriver === true) {
    return jsonResponse({ ok: false, error: "Blocked: Bot behavior detected." }, 403);
  }

  // 3. Optional Cloudflare Turnstile server verification (if TURNSTILE_SECRET_KEY configured)
  if (env.TURNSTILE_SECRET_KEY) {
    const tsToken = String(body.cf_turnstile_response || "");
    if (!tsToken) return jsonResponse({ ok: false, error: "Human verification challenge required." }, 403);
    const verifyRes = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({ secret: env.TURNSTILE_SECRET_KEY, response: tsToken }),
    });
    const tsJson = await verifyRes.json();
    if (!tsJson.success) return jsonResponse({ ok: false, error: "Turnstile verification failed." }, 403);
  }

  // 4. Cryptographic HMAC challenge + >=4s human dwell-time + single-use nonce replay guard
  const secret = env.REVIEW_CHALLENGE_SECRET;
  const challengeToken = String(body.challenge_token || "");
  const parts = challengeToken.split(".");
  if (!secret || parts.length !== 3) {
    return jsonResponse({ ok: false, error: "Missing or invalid anti-bot challenge token. Reload the page and try again." }, 403);
  }
  const [nonce, issuedStr, sig] = parts;
  const issuedAt = Number(issuedStr);
  const nowSec = Math.floor(Date.now() / 1000);
  const validSig = await verifyChallenge(secret, `${nonce}.${issuedStr}`, sig);
  if (!validSig || !Number.isFinite(issuedAt)) {
    return jsonResponse({ ok: false, error: "Invalid security challenge signature." }, 403);
  }
  if (nowSec - issuedAt < 4) {
    return jsonResponse({ ok: false, error: "Submitted too quickly. Please spend a few seconds writing a genuine review." }, 429);
  }
  if (nowSec - issuedAt > 7200) {
    return jsonResponse({ ok: false, error: "Security token expired. Refresh the page and submit again." }, 403);
  }
  if (Number(signals.keystrokes || 0) < 12 || Number(signals.dwell_ms || 0) < 4000) {
    return jsonResponse({ ok: false, error: "Human typing interaction required before submitting a review." }, 403);
  }

  if (env.DB) {
    const upd = await env.DB.prepare(
      "UPDATE review_nonces SET used = 1 WHERE nonce = ? AND used = 0"
    ).bind(nonce).run();
    if ((upd?.meta?.changes ?? 0) === 0) {
      return jsonResponse({ ok: false, error: "Replay blocked: security token already consumed." }, 403);
    }
  }

  // 5. Field validation
  const country = String(body.school_country || "").trim().toLowerCase();
  const slug = String(body.school_slug || "").trim().toLowerCase();
  const name = String(body.reviewer_name || "").trim();
  const role = String(body.reviewer_role || "Parent").trim();
  const rOver = Number(body.rating_overall);
  const rAcad = Number(body.rating_academics || rOver);
  const rWell = Number(body.rating_wellbeing || rOver);
  const comment = String(body.comment || "").trim();

  if (!country || !slug || name.length < 2 || name.length > 80) {
    return jsonResponse({ ok: false, error: "Please provide your name (2–80 characters)." }, 400);
  }
  if (!["Parent", "Alumni", "Educator", "Student"].includes(role)) {
    return jsonResponse({ ok: false, error: "Role must be Parent, Alumni, Educator, or Student." }, 400);
  }
  if (![rOver, rAcad, rWell].every((n) => Number.isInteger(n) && n >= 1 && n <= 5)) {
    return jsonResponse({ ok: false, error: "Ratings must be integers from 1 to 5." }, 400);
  }
  if (comment.length < 30 || comment.length > 1000) {
    return jsonResponse({ ok: false, error: "Review must be between 30 and 1,000 characters." }, 400);
  }

  // 6. Anti-AI-Slop, Anti-Scam, Link-Spam & All-Caps Content Checks
  const combined = `${name} ${comment}`;
  const low = combined.toLowerCase();
  if (/<[^>]+>|javascript:|on\w+\s*=/i.test(combined)) {
    return jsonResponse({ ok: false, error: "Blocked: HTML or script syntax is not permitted." }, 422);
  }
  if (SPAM_LINK_OR_CONTACT_RE.test(combined) || SPAM_KEYWORDS.some((k) => low.includes(k))) {
    return jsonResponse({ ok: false, error: "Blocked: URLs, domain links, phone numbers, and promotional/spam phrases are prohibited in reviews." }, 422);
  }
  if (AI_SLOP_PHRASES.some((p) => low.includes(p))) {
    return jsonResponse({ ok: false, error: "Blocked: Automated AI-generated phrasing detected. Please write specific, first-hand observations." }, 422);
  }
  if (REPEATED_CHARS_RE.test(comment)) {
    return jsonResponse({ ok: false, error: "Blocked: Repeated character spam detected." }, 422);
  }
  const letters = comment.replace(/[^A-Za-z]/g, "");
  const uppers = comment.replace(/[^A-Z]/g, "");
  if (letters.length >= 20 && uppers.length / letters.length > 0.55) {
    return jsonResponse({ ok: false, error: "Blocked: Excessive ALL-CAPS shouting is not permitted." }, 422);
  }
  const words = comment.split(/\s+/).filter(Boolean);
  if (words.length < 6 || new Set(words.map((w) => w.toLowerCase())).size < 5) {
    return jsonResponse({ ok: false, error: "Please write a meaningful review with at least 6 distinct words." }, 422);
  }

  // 7. Per-IP Sliding-Window Rate Limiting & Duplicate Comment Detection
  const ipHash = await getClientIpHash(request, env);
  const okGlobal = await enforceRateLimit(env, ipHash, "reviews_global", 3, 3600);
  if (!okGlobal) {
    return jsonResponse({ ok: false, error: "Rate limit exceeded: maximum 3 review submissions per hour." }, 429);
  }
  const okSchool = await enforceRateLimit(env, ipHash, `review_${country}_${slug}`, 1, 86400);
  if (!okSchool) {
    return jsonResponse({ ok: false, error: "You have already submitted a review for this school today." }, 429);
  }

  if (env.DB) {
    const dup = await env.DB.prepare(
      "SELECT id FROM reviews WHERE lower(trim(comment)) = lower(trim(?)) LIMIT 1"
    ).bind(comment).first();
    if (dup) {
      return jsonResponse({ ok: false, error: "Blocked: Duplicate copy-paste review detected." }, 422);
    }

    // 8. Quarantine-first: legitimate verified reviews enter PENDING moderation before public display
    await env.DB.prepare(
      "INSERT INTO reviews (school_country, school_slug, reviewer_name, reviewer_role, rating_overall, rating_academics, rating_wellbeing, comment, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'PENDING', ?)"
    ).bind(country, slug, name, role, rOver, rAcad, rWell, comment, new Date().toISOString()).run();
  }
  return jsonResponse({
    ok: true,
    status: "PENDING",
    message: "Verified human submission received and queued for editorial moderation before appearing publicly.",
  }, 202);
}

async function handleGetArticles(request, env, url) {
  const slugFilter = String(url.searchParams.get("slug") || "").trim().toLowerCase();
  const schoolFilter = String(url.searchParams.get("school_slug") || "").trim().toLowerCase();
  const countryFilter = String(url.searchParams.get("country") || "").trim().toLowerCase();
  const catFilter = String(url.searchParams.get("category") || "").trim().toLowerCase();
  const kindFilter = String(url.searchParams.get("kind") || "").trim().toLowerCase();

  const staticPayload = await fetchJsonAsset(request, env, "/api/v1/articles.json");
  const baseArticles = Array.isArray(staticPayload?.articles) ? staticPayload.articles : [];
  let dbArticles = [];

  if (env.DB) {
    try {
      const rows = await env.DB.prepare(
        `SELECT id, institution_name, institution_kind, school_slug, country, city, category, title, slug, summary, content, target_url, anchor_text, author_name, author_role, reading_minutes, created_at
         FROM article_submissions WHERE decision_status = 'APPROVED' ORDER BY id DESC LIMIT 100`
      ).all();
      dbArticles = (rows?.results || [])
        .filter((r) => isSafePublicUrl(r.target_url))
        .map((r) => ({
          slug: r.slug,
          title: r.title,
          category: r.category,
          institution_name: r.institution_name,
          institution_kind: r.institution_kind,
          school_slug: r.school_slug || "",
          country: r.country,
          city: r.city,
          target_url: r.target_url,
          anchor_text: r.anchor_text,
          author_name: r.author_name,
          author_role: r.author_role,
          published_at: String(r.created_at || "").slice(0, 10),
          reading_minutes: Number(r.reading_minutes || 3),
          summary: r.summary,
          paragraphs: String(r.content || "").split(/\n+/).map((p) => p.trim()).filter(Boolean),
          url: `https://schoolopedia.com/articles/${r.slug}/`,
          path: `/articles/${r.slug}/`,
          source: "live_editorial",
        }));
    } catch {
      dbArticles = [];
    }
  }

  const merged = [...dbArticles, ...baseArticles];
  const filtered = merged.filter((a) => {
    if (slugFilter && String(a.slug || "").toLowerCase() !== slugFilter) return false;
    if (schoolFilter && String(a.school_slug || "").toLowerCase() !== schoolFilter) return false;
    if (countryFilter && String(a.country || "").toLowerCase() !== countryFilter) return false;
    if (catFilter && String(a.category || "").toLowerCase() !== catFilter) return false;
    if (kindFilter && String(a.institution_kind || "").toLowerCase() !== kindFilter) return false;
    return true;
  });
  return jsonResponse({ ok: true, count: filtered.length, articles: filtered });
}

async function handlePostArticle(request, env) {
  const csrfErr = assertSameOriginOrSafePost(request);
  if (csrfErr) return csrfErr;
  const ua = request.headers.get("User-Agent") || "";
  if (!ua || ua.length < 10 || BOT_UA_RE.test(ua)) {
    return jsonResponse({ ok: false, error: "Automated user-agents cannot submit articles." }, 403);
  }
  const ipHash = await getClientIpHash(request, env);
  const okRate = await enforceRateLimit(env, ipHash, "articles", 4, 3600);
  if (!okRate) {
    return jsonResponse({ ok: false, error: "Article submission rate limit exceeded. Please try again later." }, 429);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400);
  }
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return jsonResponse({ ok: false, error: "JSON object required." }, 400);
  }
  if (body.website_hp || body.webdriver) {
    return jsonResponse({ ok: false, verdict: "REJECTED", error: "Spam check failed." }, 400);
  }
  if (String(body.content || "").length > 7000 || String(body.target_url || "").length > 350) {
    return jsonResponse({ ok: false, verdict: "REJECTED", error: "Input exceeds maximum length." }, 400);
  }

  const screened = screenArticleSubmission(body);
  if (screened.verdict === "REJECTED") {
    return jsonResponse({
      ok: false,
      article_id: null,
      slug: "",
      verdict: "REJECTED",
      worthiness_score: screened.worthiness_score,
      checks: screened.checks,
      reasons: screened.reasons,
      backlink_status: "Not eligible for backlink",
      persisted: false,
    }, 422);
  }
  let artId = null;

  if (env.DB) {
    const now = new Date().toISOString();
    const rand = new Uint8Array(2);
    crypto.getRandomValues(rand);
    const hex = Array.from(rand).map((b) => b.toString(16).padStart(2, "0")).join("");
    const uniqueSlug = `${screened.slug}-${now.slice(2, 10).replace(/-/g, "")}-${hex}`;
    screened.slug = uniqueSlug;
    const res = await env.DB.prepare(
      `INSERT INTO article_submissions (
        institution_name, institution_kind, school_slug, country, city, category,
        title, slug, summary, content, target_url, anchor_text,
        author_name, author_role, contact_email, reading_minutes,
        worthiness_score, verdict, decision_status, reasons_json, created_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
    ).bind(
      screened.institution_name, screened.institution_kind, screened.school_slug,
      screened.country, screened.city, screened.category,
      screened.title, screened.slug, screened.summary, screened.content,
      screened.target_url, screened.anchor_text,
      screened.author_name, screened.author_role, screened.contact_email,
      screened.reading_minutes, screened.worthiness_score, screened.verdict,
      "PENDING", JSON.stringify(screened.reasons), now
    ).run();
    artId = res?.meta?.last_row_id ?? null;
  }

  const outVerdict = screened.verdict === "ACCEPTED" ? "ACCEPTED_QUEUED" : screened.verdict;
  return jsonResponse({
    ok: true,
    article_id: artId,
    slug: screened.slug,
    verdict: outVerdict,
    worthiness_score: screened.worthiness_score,
    checks: screened.checks,
    reasons: screened.reasons,
    backlink_status: "Queued for editorial approval — verified institutions receive a live dofollow editorial citation backlink upon approval.",
    persisted: Boolean(env.DB),
  }, 201);
}

function renderDynamicArticleHtml(row) {
  const safeTarget = isSafePublicUrl(row.target_url) ? row.target_url : "https://schoolopedia.com/";
  const targetHost = (() => { try { return new URL(safeTarget).hostname.replace(/^www\./, ""); } catch { return ""; } })();
  const paragraphs = String(row.content || "")
    .split(/\n+/)
    .map((p) => p.trim())
    .filter(Boolean)
    .map((p) => `<p>${escXml(p)}</p>`)
    .join("\n");
  const canonicalUrl = `https://schoolopedia.com/articles/${row.slug}/`;
  const ld = JSON.stringify({
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": row.title,
    "description": row.summary,
    "url": canonicalUrl,
    "datePublished": String(row.created_at || "").slice(0, 10),
    "author": { "@type": "Organization", "name": row.institution_name, "url": safeTarget },
    "publisher": { "@type": "Organization", "name": "Schoolopedia", "url": "https://schoolopedia.com" },
    "citation": safeTarget,
  }).replaceAll("<", "\\u003c");
  const html = `<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${escXml(row.title)} | Schoolopedia</title>
  <meta name="description" content="${escXml(row.summary)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="${escXml(canonicalUrl)}">
  <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
  <link rel="stylesheet" href="/assets/bundle.css">
  <script type="application/ld+json">${ld}</script>
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/"><span>Schoolopedia<span class="brand-sub">Global School Index</span></span></a>
      <nav class="site-nav" aria-label="Primary navigation">
        <a href="/">Top 100</a>
        <a href="/countries/">Countries</a>
        <a href="/schools/">All Schools</a>
        <a href="/articles/" aria-current="page">Articles</a>
        <a class="nav-cta" href="/submit-article/">Publish Article (Free Backlink)</a>
      </nav>
    </div>
  </header>
  <main id="main-content">
    <section class="profile-hero">
      <div class="container">
        <span class="eyebrow">${escXml(row.category)} · ${escXml(row.institution_kind)} Perspective</span>
        <h1>${escXml(row.title)}</h1>
        <p class="hero-lead">${escXml(row.summary)}</p>
        <div class="hero-meta-row mt-2">
          <span class="pill-chip">${escXml(row.institution_name)}</span>
          <span class="pill-chip">${escXml(row.city)} · ${escXml(row.country.replaceAll("-", " "))}</span>
          <span class="pill-chip">${Number(row.reading_minutes || 3)} min read</span>
        </div>
      </div>
    </section>
    <section class="band band-canvas">
      <div class="container article-layout">
        <article class="article-prose">
          ${paragraphs}
          <div class="backlink-citation-card mt-4">
            <span class="eyebrow">Verified Institutional Source &amp; Editorial Backlink</span>
            <h3>${escXml(row.institution_name)} (${escXml(row.institution_kind)})</h3>
            <p class="text-muted mb-2">Reviewed &amp; published under Schoolopedia's institutional contributor policy. Author: <strong>${escXml(row.author_name)}</strong> (${escXml(row.author_role)}).</p>
            <a class="btn btn-primary" href="${escXml(safeTarget)}" target="_blank" rel="noopener">${escXml(row.anchor_text)} (${escXml(targetHost)}) &rarr;</a>
          </div>
        </article>
      </div>
    </section>
  </main>
  <script src="/assets/app.js" defer></script>
</body>
</html>`;
  return withSecurityHeaders(new Response(html, {
    status: 200,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "public, max-age=300",
      "X-Content-Type-Options": "nosniff",
    },
  }));
}

const ADMIN_COOKIE_NAME = "schoolopedia_admin_sid";
const ADMIN_SESSION_TTL_SEC = 43200; // 12 hours

function bytesToHex(bytes) {
  return Array.from(new Uint8Array(bytes)).map((b) => b.toString(16).padStart(2, "0")).join("");
}

function hexToBytes(hex) {
  const clean = String(hex || "").trim();
  if (!clean || clean.length % 2 !== 0 || !/^[0-9a-f]+$/i.test(clean)) return null;
  const out = new Uint8Array(clean.length / 2);
  for (let i = 0; i < out.length; i += 1) out[i] = parseInt(clean.slice(i * 2, i * 2 + 2), 16);
  return out;
}

function timingSafeEqualHex(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length || !a.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i += 1) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

async function pbkdf2HashHex(password, saltHex) {
  const salt = hexToBytes(saltHex);
  if (!salt) return "";
  const keyMat = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(String(password || "")),
    { name: "PBKDF2" },
    false,
    ["deriveBits"]
  );
  const bits = await crypto.subtle.deriveBits(
    { name: "PBKDF2", hash: "SHA-256", salt, iterations: 100000 },
    keyMat,
    256
  );
  return bytesToHex(bits);
}

function parseCookies(request) {
  const raw = request.headers.get("Cookie") || "";
  const map = {};
  raw.split(";").forEach((part) => {
    const idx = part.indexOf("=");
    if (idx <= 0) return;
    const k = part.slice(0, idx).trim();
    const v = part.slice(idx + 1).trim();
    if (k) map[k] = v;
  });
  return map;
}

function makeAdminCookie(token, maxAgeSec = ADMIN_SESSION_TTL_SEC) {
  return `${ADMIN_COOKIE_NAME}=${token}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=${maxAgeSec}`;
}

async function getAdminSession(request, env) {
  if (!env.DB) return null;
  const cookies = parseCookies(request);
  const rawToken = cookies[ADMIN_COOKIE_NAME] || "";
  if (!rawToken || rawToken.length < 32) return null;
  const tokenHash = await sha256Hex(rawToken);
  const nowSec = Math.floor(Date.now() / 1000);
  try {
    const row = await env.DB.prepare(
      `SELECT s.token_hash, s.admin_id, s.expires_at, u.username, u.email, u.must_change_password, u.role
       FROM admin_sessions s
       JOIN admin_users u ON u.id = s.admin_id
       WHERE s.token_hash = ? AND s.expires_at > ?
       LIMIT 1`
    ).bind(tokenHash, nowSec).first();
    return row || null;
  } catch {
    return null;
  }
}

async function checkAdminAuth(request, env) {
  const session = await getAdminSession(request, env);
  if (session) {
    return {
      ok: true,
      mode: "session",
      user: {
        id: session.admin_id,
        username: session.username,
        email: session.email || null,
        must_change_password: Number(session.must_change_password) === 1,
        role: session.role || "owner",
        token_hash: session.token_hash,
      },
    };
  }
  if (env.ADMIN_TOKEN) {
    const token = request.headers.get("X-Admin-Token") || "";
    if (token) {
      const enc = new TextEncoder();
      const [a, b] = await Promise.all([
        crypto.subtle.digest("SHA-256", enc.encode(token)),
        crypto.subtle.digest("SHA-256", enc.encode(String(env.ADMIN_TOKEN))),
      ]);
      if (timingSafeEqualHex(bytesToHex(a), bytesToHex(b))) {
        return { ok: true, mode: "token", user: { username: "api-token", email: null, must_change_password: false, role: "owner" } };
      }
    }
  }
  return { ok: false, status: 401, error: "Please sign in with your Schoolopedia admin credentials." };
}

async function handleAdminLogin(request, env) {
  const csrfErr = assertSameOriginOrSafePost(request);
  if (csrfErr) return csrfErr;
  if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);
  const ipHash = await getClientIpHash(request, env);
  const okRate = await enforceRateLimit(env, ipHash, "admin_login", 10, 900);
  if (!okRate) return jsonResponse({ ok: false, error: "Too many login attempts. Please wait 15 minutes and try again." }, 429);

  let body;
  try { body = await request.json(); } catch { return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400); }
  const identifier = String(body?.identifier || body?.username || "").trim().toLowerCase();
  const password = String(body?.password || "");
  if (!identifier || !password || identifier.length > 160 || password.length > 128) {
    return jsonResponse({ ok: false, error: "Username/email and password are required." }, 400);
  }

  const user = await env.DB.prepare(
    "SELECT id, username, email, password_hash, password_salt, must_change_password, role FROM admin_users WHERE lower(username) = ? OR (email IS NOT NULL AND lower(email) = ?) LIMIT 1"
  ).bind(identifier, identifier).first();
  if (!user) return jsonResponse({ ok: false, error: "Invalid username/email or password." }, 401);

  const computedHash = await pbkdf2HashHex(password, user.password_salt);
  if (!timingSafeEqualHex(computedHash, String(user.password_hash || "").toLowerCase())) {
    return jsonResponse({ ok: false, error: "Invalid username/email or password." }, 401);
  }

  const rawBytes = new Uint8Array(32);
  crypto.getRandomValues(rawBytes);
  const sessionToken = bytesToHex(rawBytes);
  const tokenHash = await sha256Hex(sessionToken);
  const nowSec = Math.floor(Date.now() / 1000);
  const nowIso = new Date().toISOString();

  await env.DB.prepare("DELETE FROM admin_sessions WHERE expires_at < ?").bind(nowSec).run();
  await env.DB.prepare(
    "INSERT INTO admin_sessions (token_hash, admin_id, expires_at, created_at) VALUES (?, ?, ?, ?)"
  ).bind(tokenHash, user.id, nowSec + ADMIN_SESSION_TTL_SEC, nowIso).run();
  await env.DB.prepare("UPDATE admin_users SET last_login_at = ? WHERE id = ?").bind(nowIso, user.id).run();

  const res = jsonResponse({
    ok: true,
    user: {
      username: user.username,
      email: user.email || null,
      must_change_password: Number(user.must_change_password) === 1,
      role: user.role || "owner",
    },
  }, 200);
  res.headers.append("Set-Cookie", makeAdminCookie(sessionToken));
  return res;
}

async function handleAdminLogout(request, env) {
  const csrfErr = assertSameOriginOrSafePost(request);
  if (csrfErr) return csrfErr;
  const session = await getAdminSession(request, env);
  if (session && env.DB) {
    await env.DB.prepare("DELETE FROM admin_sessions WHERE token_hash = ?").bind(session.token_hash).run();
  }
  const res = jsonResponse({ ok: true });
  res.headers.append("Set-Cookie", makeAdminCookie("", 0));
  return res;
}

async function handleAdminMe(request, env) {
  const auth = await checkAdminAuth(request, env);
  if (!auth.ok) return jsonResponse({ ok: false, authenticated: false, error: auth.error }, 401);
  return jsonResponse({
    ok: true,
    authenticated: true,
    user: {
      username: auth.user.username,
      email: auth.user.email,
      must_change_password: auth.user.must_change_password,
      role: auth.user.role,
    },
  });
}

async function handleAdminUpdateCredentials(request, env) {
  const csrfErr = assertSameOriginOrSafePost(request);
  if (csrfErr) return csrfErr;
  const auth = await checkAdminAuth(request, env);
  if (!auth.ok || auth.mode !== "session") return jsonResponse({ ok: false, error: "Please sign in first." }, 401);
  if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);

  let body;
  try { body = await request.json(); } catch { return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400); }
  const currentPassword = String(body?.current_password || "");
  const newEmail = String(body?.email || "").trim().toLowerCase();
  const newPassword = String(body?.new_password || "");

  if (!EMAIL_RE.test(newEmail) || newEmail.length > 160) {
    return jsonResponse({ ok: false, error: "Please enter a valid login email address." }, 400);
  }
  if (newPassword.length < 10 || newPassword.length > 128 || !/[A-Z]/.test(newPassword) || !/[a-z]/.test(newPassword) || !/[0-9]/.test(newPassword)) {
    return jsonResponse({ ok: false, error: "New password must be 10–128 characters with at least one uppercase letter, lowercase letter, and number." }, 400);
  }

  const user = await env.DB.prepare(
    "SELECT id, password_hash, password_salt FROM admin_users WHERE id = ? LIMIT 1"
  ).bind(auth.user.id).first();
  if (!user) return jsonResponse({ ok: false, error: "Admin account not found." }, 404);

  const checkOld = await pbkdf2HashHex(currentPassword, user.password_salt);
  if (!timingSafeEqualHex(checkOld, String(user.password_hash || "").toLowerCase())) {
    return jsonResponse({ ok: false, error: "Current password is incorrect." }, 401);
  }

  const newSaltBytes = new Uint8Array(16);
  crypto.getRandomValues(newSaltBytes);
  const newSaltHex = bytesToHex(newSaltBytes);
  const newHashHex = await pbkdf2HashHex(newPassword, newSaltHex);
  const nowIso = new Date().toISOString();

  try {
    await env.DB.prepare(
      "UPDATE admin_users SET email = ?, password_hash = ?, password_salt = ?, must_change_password = 0, updated_at = ? WHERE id = ?"
    ).bind(newEmail, newHashHex, newSaltHex, nowIso, user.id).run();
  } catch {
    return jsonResponse({ ok: false, error: "That email address is already assigned to another account." }, 409);
  }

  // Revoke all other sessions for security while keeping current tab signed in
  await env.DB.prepare("DELETE FROM admin_sessions WHERE admin_id = ? AND token_hash != ?").bind(user.id, auth.user.token_hash).run();
  return jsonResponse({
    ok: true,
    message: "Email login ID and new password saved. You can now sign in with your email address or username.",
    user: {
      username: auth.user.username,
      email: newEmail,
      must_change_password: false,
      role: auth.user.role,
    },
  });
}

function renderDynamicSchoolHtml(row, regionSlug) {
  const safeWeb = isSafePublicUrl(row.website || "") ? row.website : "";
  const safeImg = isSafePublicUrl(row.image_url || "") ? row.image_url : "/assets/images/hero-campus.webp";
  const curricula = JSON.parse(row.curriculum_json || "[]");
  const canonicalUrl = `https://schoolopedia.com/countries/${regionSlug}/${row.country}/${row.city_slug}/${row.slug}/`;
  const schema = JSON.stringify({
    "@context": "https://schema.org",
    "@type": "School",
    name: row.name,
    url: canonicalUrl,
    sameAs: safeWeb ? [safeWeb] : undefined,
    telephone: row.phone || undefined,
    email: row.email || undefined,
    address: { "@type": "PostalAddress", streetAddress: row.address || undefined, addressLocality: row.city, addressRegion: row.state, addressCountry: row.country },
    description: row.summary,
  }).replaceAll("<", "\\u003c");
  const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${escXml(row.name)} — ${escXml(row.city)} | Schoolopedia</title>
  <meta name="description" content="${escXml(String(row.summary || "").slice(0, 155))}">
  <link rel="canonical" href="${escXml(canonicalUrl)}">
  <link rel="stylesheet" href="/assets/bundle.css">
  <script type="application/ld+json">${schema}</script>
</head>
<body>
  <header class="site-header"><div class="container nav-inner"><a class="brand" href="/"><span>Schoolopedia<span class="brand-sub">Verified School Listing</span></span></a><nav class="site-nav"><a href="/">Top 100</a><a href="/cities/">Cities</a><a href="/schools/">All Schools</a><a href="/articles/">Articles</a><a class="nav-cta" href="/submit-school/">List School Free</a></nav></div></header>
  <main>
    <section class="profile-hero">
      <div class="container">
        <span class="eyebrow">Community Verified Listing · Approved by Editorial Desk</span>
        <h1>${escXml(row.name)}</h1>
        <p class="hero-lead">${escXml(row.city)}, ${escXml(row.state)} (${escXml(row.country)}) · ${escXml(row.school_type)}${row.founded ? ` · Est. ${escXml(row.founded)}` : ""}</p>
        <div class="tag-list mt-2">${curricula.map((c) => `<span class="tag">${escXml(c)}</span>`).join("")}</div>
      </div>
    </section>
    <section class="band band-canvas">
      <div class="container editorial-split">
        <article>
          <h2>About ${escXml(row.name)}</h2>
          <p>${escXml(row.summary)}</p>
          <div class="hero-media-frame mt-3" style="max-width:560px;"><img src="${escXml(safeImg)}" alt="${escXml(row.name)} campus" width="560" height="360"></div>
        </article>
        <aside class="fact-card">
          <h3>School Fact Sheet</h3>
          <dl class="fact-dl mt-2">
            ${safeWeb ? `<dt>Website</dt><dd><a class="inline-link" href="${escXml(safeWeb)}" target="_blank" rel="noopener noreferrer">${escXml(safeWeb)}</a></dd>` : ""}
            ${row.phone ? `<dt>Phone</dt><dd>${escXml(row.phone)}</dd>` : ""}
            ${row.email ? `<dt>Email</dt><dd><a class="inline-link" href="mailto:${escXml(row.email)}">${escXml(row.email)}</a></dd>` : ""}
            ${row.address ? `<dt>Address</dt><dd>${escXml(row.address)}</dd>` : ""}
            <dt>Status</dt><dd><span class="badge badge-pinnacle">Verified Live</span></dd>
          </dl>
        </aside>
      </div>
    </section>
  </main>
  <script src="/assets/app.js" defer></script>
</body>
</html>`;
  return withSecurityHeaders(new Response(html, {
    status: 200,
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=300", "X-Content-Type-Options": "nosniff" },
  }));
}

const RANK_POSITIVE_TERMS = [
  "award", "scholarship", "olympiad", "top-ranked", "ranked #1", "ranked first",
  "innovation", "grant", "sustainability", "accredited", "expansion", "new campus",
  "research", "championship", "winner", "fellowship", "breakthrough", "milestone",
  "record results", "honored", "celebrates", "distinction", "excellence",
];

const RANK_NEGATIVE_TERMS = [
  "scandal", "investigation", "lawsuit", "sued", "closure", "suspended", "suspension",
  "fined", "regulatory penalty", "violation", "safety concern", "bullying", "fraud", "misconduct",
  "arrest", "resigns", "resigned", "revoked", "abuse", "sanctioned", "teachers strike", "staff strike",
];

function scoreHeadlineSentiment(headline) {
  const low = String(headline || "").toLowerCase().replace(/\s+/g, " ");
  const posHits = RANK_POSITIVE_TERMS.filter((t) => low.includes(t)).length;
  const negHits = RANK_NEGATIVE_TERMS.filter((t) => low.includes(t)).length;
  if (negHits > posHits && negHits >= 1) return { sentiment: "negative", delta: -0.75 };
  if (posHits > negHits && posHits >= 1) return { sentiment: "positive", delta: 0.5 };
  return { sentiment: "neutral", delta: 0.0 };
}

function nextMonthlyRerankIso(ref = new Date()) {
  const y = ref.getUTCMonth() === 11 ? ref.getUTCFullYear() + 1 : ref.getUTCFullYear();
  const m = ref.getUTCMonth() === 11 ? 1 : ref.getUTCMonth() + 2;
  return `${y}-${String(m).padStart(2, "0")}-01`;
}

function decodeXmlEntities(str) {
  return String(str || "")
    .replace(/<!\[CDATA\[|\]\]>/g, "")
    .replaceAll("&amp;", "&")
    .replaceAll("&lt;", "<")
    .replaceAll("&gt;", ">")
    .replaceAll("&quot;", '"')
    .replaceAll("&#39;", "'")
    .trim();
}

async function fetchGoogleNewsSignalsEdge(schoolName, city, limit = 2) {
  const q = encodeURIComponent(`"${schoolName}" "${city}" when:180d`);
  const rssUrl = `https://news.google.com/rss/search?q=${q}&hl=en-US&gl=US&ceid=US:en`;
  const blockedSources = new Set(["facebook", "instagram", "tiktok", "reddit", "youtube", "pinterest", "x"]);
  const nowMs = Date.now();
  try {
    const resp = await fetch(rssUrl, { headers: { "User-Agent": "Mozilla/5.0 (compatible; SchoolopediaRankBot/1.0)" } });
    if (!resp.ok) return [];
    const xml = await resp.text();
    const stopWords = new Set(["school", "college", "international", "academy", "high", "public"]);
    const nameToks = (schoolName.toLowerCase().match(/[a-z]{4,}/g) || []).filter((w) => !stopWords.has(w));
    const blocks = xml.match(/<item>[\s\S]*?<\/item>/g) || [];
    const hits = [];
    for (const block of blocks) {
      const mt = block.match(/<title>([\s\S]*?)<\/title>/);
      const ml = block.match(/<link>([\s\S]*?)<\/link>/);
      const md = block.match(/<pubDate>([\s\S]*?)<\/pubDate>/);
      const ms = block.match(/<source[^>]*>([\s\S]*?)<\/source>/);
      if (!mt || !ml) continue;
      const sourceName = ms ? decodeXmlEntities(ms[1]) : "Google News";
      if (blockedSources.has(sourceName.toLowerCase())) continue;
      const pubRaw = md ? decodeXmlEntities(md[1]) : "";
      if (pubRaw) {
        const pubMs = Date.parse(pubRaw);
        if (!Number.isFinite(pubMs) || (nowMs - pubMs) > 180 * 86400000) continue;
      }
      const headline = decodeXmlEntities(mt[1]).slice(0, 220);
      const link = decodeXmlEntities(ml[1]);
      if (!link.startsWith("https://")) continue;
      if (nameToks.length && !nameToks.some((t) => headline.toLowerCase().includes(t))) continue;
      const { sentiment, delta } = scoreHeadlineSentiment(headline);
      if (sentiment === "neutral") continue;
      hits.push({
        headline,
        article_url: link,
        source_name: sourceName,
        published_at: pubRaw,
        sentiment,
        delta,
      });
      if (hits.length >= limit) break;
    }
    return hits;
  } catch {
    return [];
  }
}

async function handleLiveRankings(request, env) {
  let seed = {
    edition_month: new Date().toISOString().slice(0, 7),
    last_daily_scan: new Date().toISOString().slice(0, 10),
    next_monthly_rerank: nextMonthlyRerankIso(),
    schedule: "Daily news signals at 04:00 UTC · Full monthly re-rank on the 1st at 05:00 UTC",
    total_schools: 0,
    signals_count: 0,
    recent_signals: [],
    top_movers: [],
    top_30: [],
  };
  try {
    const assetSeed = await fetchJsonAsset(request, env, "/api/v1/rankings.json");
    if (assetSeed) seed = { ...seed, ...assetSeed };
  } catch {
    // Keep default seed fallback
  }

  let recentSignals = seed.recent_signals || [];
  let latestRun = null;
  let snapshots = [];
  if (env.DB) {
    try {
      const [sigRows, runRow, snapRows] = await Promise.all([
        env.DB.prepare("SELECT school_country, school_slug, headline, source_name, article_url, published_at, sentiment, delta, scanned_at FROM school_news_signals ORDER BY scanned_at DESC, id DESC LIMIT 30").all(),
        env.DB.prepare("SELECT run_type, schools_scanned, signals_found, ran_at, notes FROM ranking_runs ORDER BY id DESC LIMIT 1").first(),
        env.DB.prepare("SELECT school_country, school_slug, base_score, news_delta, freshness_delta, community_delta, effective_score, previous_rank, current_rank, rank_change, latest_headline, latest_headline_url, latest_sentiment, updated_at FROM ranking_snapshots ORDER BY effective_score DESC LIMIT 50").all(),
      ]);
      if ((sigRows?.results || []).length > 0) recentSignals = sigRows.results;
      latestRun = runRow || null;
      snapshots = snapRows?.results || [];
    } catch {
      // D1 tables may not yet be migrated in dev environments
    }
  }

  return new Response(JSON.stringify({
    ok: true,
    ...seed,
    next_monthly_rerank: nextMonthlyRerankIso(),
    latest_run: latestRun,
    recent_signals: recentSignals,
    snapshots_count: snapshots.length,
    snapshots: snapshots.slice(0, 30),
  }), {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "public, max-age=120",
      "Access-Control-Allow-Origin": "*",
      "X-Content-Type-Options": "nosniff",
    },
  });
}

async function runDailyNewsCron(env) {
  if (!env.DB || !env.ASSETS) return;
  const res = await env.ASSETS.fetch(new Request("https://schoolopedia.com/api/v1/schools.json"));
  if (!res.ok) return;
  const data = await res.json();
  const schools = data?.schools || [];
  if (!schools.length) return;
  const topPool = schools.slice(0, 120);
  const now = new Date();
  const dayOfYear = Math.floor((now - new Date(Date.UTC(now.getUTCFullYear(), 0, 0))) / 86400000);
  const batchSize = 12;
  const startIdx = (dayOfYear * batchSize) % Math.max(1, topPool.length);
  const batch = [];
  for (let i = 0; i < Math.min(batchSize, topPool.length); i += 1) {
    batch.push(topPool[(startIdx + i) % topPool.length]);
  }
  const nowIso = now.toISOString();
  const month = nowIso.slice(0, 7);
  let signalsFound = 0;

  for (const s of batch) {
    const hits = await fetchGoogleNewsSignalsEdge(s.name, s.city, 2);
    for (const h of hits) {
      await env.DB.prepare(
        `INSERT OR IGNORE INTO school_news_signals
         (school_country, school_slug, headline, source_name, article_url, published_at, sentiment, delta, scanned_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`
      ).bind(s.country, s.slug, h.headline, h.source_name, h.article_url, h.published_at, h.sentiment, h.delta, nowIso).run();
      signalsFound += 1;
    }
    const sigSum = await env.DB.prepare(
      "SELECT COALESCE(SUM(delta), 0) AS total_delta, COUNT(*) AS cnt FROM school_news_signals WHERE school_country = ? AND school_slug = ?"
    ).bind(s.country, s.slug).first();
    const vouchRow = await env.DB.prepare(
      "SELECT total_vouches FROM school_endorsements WHERE school_country = ? AND school_slug = ?"
    ).bind(s.country, s.slug).first();
    const newsDelta = Math.max(-3.0, Math.min(3.0, Number(sigSum?.total_delta || 0)));
    const freshDelta = Math.max(0.0, Math.min(1.5, Number(s.freshness_delta || 0)));
    const commDelta = Math.max(0.0, Math.min(0.5, Number(vouchRow?.total_vouches || 0) * 0.05));
    const baseScore = Number(s.base_score ?? s.total_score ?? 0);
    const effScore = Math.round(Math.max(0, Math.min(100, baseScore + freshDelta + newsDelta + commDelta)) * 100) / 100;
    const latestSig = hits[0] || null;
    await env.DB.prepare(
      `INSERT INTO ranking_snapshots
       (school_country, school_slug, snapshot_month, base_score, news_delta, freshness_delta, community_delta, effective_score, previous_rank, current_rank, rank_change, latest_headline, latest_headline_url, latest_sentiment, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?)
       ON CONFLICT(school_country, school_slug) DO UPDATE SET
         snapshot_month = excluded.snapshot_month,
         base_score = excluded.base_score,
         news_delta = excluded.news_delta,
         freshness_delta = excluded.freshness_delta,
         community_delta = excluded.community_delta,
         effective_score = excluded.effective_score,
         latest_headline = COALESCE(excluded.latest_headline, ranking_snapshots.latest_headline),
         latest_headline_url = COALESCE(excluded.latest_headline_url, ranking_snapshots.latest_headline_url),
         latest_sentiment = COALESCE(excluded.latest_sentiment, ranking_snapshots.latest_sentiment),
         updated_at = excluded.updated_at`
    ).bind(
      s.country, s.slug, month, baseScore, newsDelta, freshDelta, commDelta, effScore,
      s.world_rank, s.world_rank,
      latestSig?.headline || null, latestSig?.article_url || null, latestSig?.sentiment || null, nowIso
    ).run();
  }

  await env.DB.prepare(
    "INSERT INTO ranking_runs (run_type, schools_scanned, signals_found, ran_at, notes) VALUES ('daily_news', ?, ?, ?, ?)"
  ).bind(batch.length, signalsFound, nowIso, `Rotated batch starting at index ${startIdx}`).run();
}

async function runMonthlyRerankCron(env) {
  if (!env.DB) return;
  const nowIso = new Date().toISOString();
  const month = nowIso.slice(0, 7);
  const rows = await env.DB.prepare(
    "SELECT school_country, school_slug, effective_score, base_score, current_rank FROM ranking_snapshots ORDER BY effective_score DESC, base_score DESC"
  ).all();
  const items = rows?.results || [];
  let rank = 1;
  for (const row of items) {
    const prevRank = Number(row.current_rank || rank);
    const chg = prevRank - rank;
    await env.DB.prepare(
      "UPDATE ranking_snapshots SET snapshot_month = ?, previous_rank = ?, current_rank = ?, rank_change = ?, updated_at = ? WHERE school_country = ? AND school_slug = ?"
    ).bind(month, prevRank, rank, chg, nowIso, row.school_country, row.school_slug).run();
    rank += 1;
  }
  await env.DB.prepare(
    "INSERT INTO ranking_runs (run_type, schools_scanned, signals_found, ran_at, notes) VALUES ('monthly_rerank', ?, 0, ?, ?)"
  ).bind(items.length, nowIso, `Monthly snapshot completed for ${month}`).run();
}

export default {
  async scheduled(event, env, ctx) {
    if (event.cron === "0 5 1 * *") {
      ctx.waitUntil(runMonthlyRerankCron(env));
    } else {
      ctx.waitUntil(runDailyNewsCron(env));
    }
  },
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "www.schoolopedia.com") {
      return Response.redirect(`https://schoolopedia.com${url.pathname}${url.search}`, 301);
    }
    try {
      if (url.pathname === "/api/submissions" && request.method === "POST") {
        return await handleSubmission(request, env);
      }
      if (url.pathname === "/api/contact" && request.method === "POST") {
        return await handleContact(request, env);
      }
      if (url.pathname === "/api/v1/query" && request.method === "GET") {
        return await handleAiQuery(request, env, url);
      }
      if (url.pathname === "/api/v1/rankings/live" && request.method === "GET") {
        return await handleLiveRankings(request, env);
      }
      if (url.pathname === "/api/endorse/top" && request.method === "GET") {
        return await handleEndorseLeaderboard(request, env);
      }
      if (url.pathname === "/api/endorse" && request.method === "GET") {
        return await handleGetEndorse(request, env, url);
      }
      if (url.pathname === "/api/endorse" && request.method === "POST") {
        return await handlePostEndorse(request, env);
      }
      if (url.pathname === "/api/reviews/challenge" && request.method === "GET") {
        return await handleReviewChallenge(request, env);
      }
      if (url.pathname === "/api/reviews" && request.method === "GET") {
        return await handleGetReviews(request, env, url);
      }
      if (url.pathname === "/api/reviews" && request.method === "POST") {
        return await handlePostReview(request, env);
      }
      if (url.pathname === "/api/articles" && request.method === "GET") {
        return await handleGetArticles(request, env, url);
      }
      if (url.pathname === "/api/articles" && request.method === "POST") {
        return await handlePostArticle(request, env);
      }
      if (url.pathname === "/api/admin/login" && request.method === "POST") {
        return await handleAdminLogin(request, env);
      }
      if (url.pathname === "/api/admin/logout" && request.method === "POST") {
        return await handleAdminLogout(request, env);
      }
      if (url.pathname === "/api/admin/me" && request.method === "GET") {
        return await handleAdminMe(request, env);
      }
      if (url.pathname === "/api/admin/update-credentials" && request.method === "POST") {
        return await handleAdminUpdateCredentials(request, env);
      }
      if (url.pathname === "/api/v1/schools/community" && request.method === "GET") {
        if (!env.DB) return jsonResponse({ ok: true, schools: [] });
        const rows = await env.DB.prepare(
          "SELECT id, name, slug, country, city, city_slug, state, founded, school_type, curriculum_json, website, phone, email, address, image_url, summary, created_at FROM submissions WHERE decision_status = 'APPROVED' ORDER BY id DESC LIMIT 100"
        ).all();
        return jsonResponse({ ok: true, schools: rows?.results || [] });
      }
      if (url.pathname === "/api/moderation/articles" && request.method === "GET") {
        const auth = await checkAdminAuth(request, env);
        if (!auth.ok) return jsonResponse({ ok: false, error: auth.error }, auth.status);
        if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);
        const rows = await env.DB.prepare("SELECT * FROM article_submissions ORDER BY id DESC LIMIT 100").all();
        const arts = (rows?.results || []).map((r) => ({
          ...r,
          reasons: JSON.parse(r.reasons_json || "[]"),
        }));
        return jsonResponse({ ok: true, total: arts.length, articles: arts });
      }
      if (url.pathname === "/api/moderation/article-decide" && request.method === "POST") {
        const csrfErr = assertSameOriginOrSafePost(request);
        if (csrfErr) return csrfErr;
        const auth = await checkAdminAuth(request, env);
        if (!auth.ok) return jsonResponse({ ok: false, error: auth.error }, auth.status);
        if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);
        let body = null;
        try { body = await request.json(); } catch { return jsonResponse({ ok: false, error: "Invalid JSON body." }, 400); }
        const artId = Number(body?.article_id);
        if (!Number.isInteger(artId) || artId <= 0) return jsonResponse({ ok: false, error: "Valid article_id required." }, 400);
        const st = body.action === "accept" ? "APPROVED" : "REJECTED";
        await env.DB.prepare("UPDATE article_submissions SET decision_status = ? WHERE id = ?").bind(st, artId).run();
        return jsonResponse({ ok: true, decision_status: st });
      }
      if (url.pathname === "/api/moderation/submissions" && request.method === "GET") {
        const auth = await checkAdminAuth(request, env);
        if (!auth.ok) return jsonResponse({ ok: false, error: auth.error }, auth.status);
        if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);
        const rows = await env.DB.prepare("SELECT * FROM submissions ORDER BY id DESC LIMIT 100").all();
        const subs = (rows?.results || []).map((r) => ({
          ...r,
          curriculum: JSON.parse(r.curriculum_json || "[]"),
          checks: JSON.parse(r.checks_json || "{}"),
          reasons: JSON.parse(r.reasons_json || "[]"),
        }));
        return jsonResponse({ ok: true, total: subs.length, submissions: subs });
      }
      if (url.pathname === "/api/moderation/decide" && request.method === "POST") {
        const csrfErr = assertSameOriginOrSafePost(request);
        if (csrfErr) return csrfErr;
        const auth = await checkAdminAuth(request, env);
        if (!auth.ok) return jsonResponse({ ok: false, error: auth.error }, auth.status);
        if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);
        let body = null;
        try { body = await request.json(); } catch { return jsonResponse({ ok: false, error: "Invalid JSON body." }, 400); }
        const subId = Number(body?.submission_id);
        if (!Number.isInteger(subId) || subId <= 0) return jsonResponse({ ok: false, error: "Valid submission_id required." }, 400);
        const act = body.action === "accept" ? "APPROVED" : "REJECTED";
        await env.DB.prepare("UPDATE submissions SET decision_status = ? WHERE id = ?").bind(act, subId).run();
        return jsonResponse({ ok: true, decision_status: act });
      }
      if (url.pathname === "/api/moderation/reviews" && request.method === "GET") {
        const auth = await checkAdminAuth(request, env);
        if (!auth.ok) return jsonResponse({ ok: false, error: auth.error }, auth.status);
        if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);
        const rows = await env.DB.prepare("SELECT * FROM reviews ORDER BY id DESC LIMIT 100").all();
        return jsonResponse({ ok: true, reviews: rows?.results || [] });
      }
      if (url.pathname === "/api/moderation/review-decide" && request.method === "POST") {
        const csrfErr = assertSameOriginOrSafePost(request);
        if (csrfErr) return csrfErr;
        const auth = await checkAdminAuth(request, env);
        if (!auth.ok) return jsonResponse({ ok: false, error: auth.error }, auth.status);
        if (!env.DB) return jsonResponse({ ok: false, error: "Database unavailable." }, 503);
        let body = null;
        try { body = await request.json(); } catch { return jsonResponse({ ok: false, error: "Invalid JSON body." }, 400); }
        const revId = Number(body?.review_id);
        if (!Number.isInteger(revId) || revId <= 0) return jsonResponse({ ok: false, error: "Valid review_id required." }, 400);
        const st = body.action === "accept" ? "APPROVED" : "REJECTED";
        await env.DB.prepare("UPDATE reviews SET status = ? WHERE id = ?").bind(st, revId).run();
        return jsonResponse({ ok: true, status: st });
      }
      if (url.pathname === "/api/submissions/stats" && request.method === "GET") {
        if (!env.DB) return jsonResponse({ total_submissions: 0, pending_review: 0 });
        const row = await env.DB.prepare(
          "SELECT COUNT(*) AS total, SUM(CASE WHEN decision_status='PENDING' THEN 1 ELSE 0 END) AS pending FROM submissions"
        ).first();
        return jsonResponse({ total_submissions: row?.total || 0, pending_review: row?.pending || 0 });
      }
      if (url.pathname.startsWith("/badges/contributor/") && url.pathname.endsWith(".svg") && request.method === "GET") {
        return await handleContributorBadgeSvg(request, env, url.pathname);
      }
      if (url.pathname.startsWith("/badges/") && url.pathname.endsWith(".svg") && request.method === "GET") {
        return withSecurityHeaders(await handleBadgeSvg(request, env, url.pathname), true);
      }
      const accept = request.headers.get("Accept") || "";
      if (
        request.method === "GET" &&
        !url.pathname.startsWith("/api/") &&
        !url.pathname.startsWith("/assets/") &&
        (url.searchParams.get("format") === "md" || (accept.includes("text/markdown") && !accept.includes("text/html")))
      ) {
        return await handleMarkdownNegotiation(request, env, url);
      }
      const assetRes = await env.ASSETS.fetch(request);
      if (assetRes.status === 404 && request.method === "GET" && url.pathname.startsWith("/articles/") && env.DB) {
        const artSlug = url.pathname.replace(/^\/articles\//, "").replace(/\/+$/, "").toLowerCase();
        if (artSlug && !artSlug.includes("/")) {
          const row = await env.DB.prepare(
            "SELECT * FROM article_submissions WHERE slug = ? AND decision_status = 'APPROVED' LIMIT 1"
          ).bind(artSlug).first();
          if (row) return renderDynamicArticleHtml(row);
        }
      }
      if (assetRes.status === 404 && request.method === "GET" && url.pathname.startsWith("/countries/") && env.DB) {
        const parts = url.pathname.split("/").filter(Boolean);
        if (parts.length === 5 && parts[0] === "countries") {
          const [, regSlug, cSlug, citySlug, sSlug] = parts;
          const row = await env.DB.prepare(
            "SELECT * FROM submissions WHERE country = ? AND city_slug = ? AND slug = ? AND decision_status = 'APPROVED' LIMIT 1"
          ).bind(cSlug.toLowerCase(), citySlug.toLowerCase(), sSlug.toLowerCase()).first();
          if (row) return renderDynamicSchoolHtml(row, regSlug.toLowerCase());
        }
      }
      return withSecurityHeaders(assetRes);
    } catch {
      if (url.pathname.startsWith("/api/")) {
        return jsonResponse({ ok: false, error: "Service temporarily unavailable." }, 500);
      }
      return withSecurityHeaders(new Response("Internal error", { status: 500, headers: { "X-Content-Type-Options": "nosniff" } }));
    }
  },
};
