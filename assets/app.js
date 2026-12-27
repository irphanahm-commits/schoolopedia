/* Schoolopedia.com — Interactive UI, Multilingual Country Switcher, Live Verification API & WebMCP */
(() => {
  document.documentElement.classList.add("js-ready");

  const escapeHtml = (str) =>
    String(str ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");

  const safeHttpUrl = (raw) => {
    try {
      const u = new URL(String(raw || "").trim(), window.location.origin);
      return u.protocol === "https:" || u.protocol === "http:" ? u.href : "#";
    } catch {
      return "#";
    }
  };

  const slugify = (s) =>
    String(s || "")
      .toLowerCase()
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, 80);

  // 1. Mobile Navigation Toggle
  const navToggle = document.querySelector("[data-nav-toggle]");
  const siteNav = document.querySelector("[data-site-nav]");
  if (navToggle && siteNav) {
    const closeNav = () => {
      siteNav.classList.remove("is-open");
      navToggle.setAttribute("aria-expanded", "false");
    };
    navToggle.addEventListener("click", () => {
      const open = siteNav.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeNav();
    });
  }

  // 2. Pointer-Origin Button Ripple
  document.addEventListener("click", (e) => {
    const btn = e.target.closest(".btn");
    if (!btn) return;
    const rect = btn.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const ripple = document.createElement("span");
    ripple.className = "ripple";
    ripple.style.width = ripple.style.height = `${size}px`;
    ripple.style.left = `${e.clientX - rect.left - size / 2}px`;
    ripple.style.top = `${e.clientY - rect.top - size / 2}px`;
    btn.appendChild(ripple);
    window.setTimeout(() => ripple.remove(), 550);
  });

  // 3. Progressive Reveal (below-the-fold only; instant SSR hero numbers with zero layout churn)
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && reveals.length > 0 && !reducedMotion) {
    const io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        }
      },
      { threshold: 0.08, rootMargin: "0px 0px -30px 0px" }
    );
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("is-visible"));
  }

  // 4. Country-Adaptive Multilingual Engine (EN, AR RTL, ES, FR, DE)
  const langSelect = document.querySelector("[data-lang-switcher]");
  const localeBanner = document.querySelector("[data-locale-banner]");
  const pageFixedLang = document.documentElement.getAttribute("data-fixed-lang");
  const countryDefaultLang = document.body.getAttribute("data-country-lang");
  const i18nUrl = document.documentElement.getAttribute("data-i18n-url") || "/assets/i18n.json";
  const initialDocTitle = document.title;

  const initLocalization = async () => {
    let i18n = null;
    const loadI18n = async () => {
      if (i18n) return i18n;
      try {
        const res = await fetch(i18nUrl);
        if (res.ok) i18n = await res.json();
      } catch {
        return null;
      }
      return i18n;
    };

    const applyLang = (code, reason = "") => {
      const langMeta = i18n.languages[code] || i18n.languages.en;
      const dict = i18n.strings[code] || i18n.strings.en;
      const enDict = i18n.strings.en || {};
      document.documentElement.setAttribute("lang", langMeta.code);
      document.documentElement.setAttribute("dir", langMeta.dir);
      if (langSelect) langSelect.value = langMeta.code;

      document.querySelectorAll("[data-i18n]").forEach((node) => {
        const key = node.getAttribute("data-i18n");
        if (!("i18nDefault" in node.dataset)) node.dataset.i18nDefault = node.textContent;
        const next = dict[key] ?? enDict[key] ?? node.dataset.i18nDefault;
        if (next !== undefined) node.textContent = next;
      });
      document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
        const key = node.getAttribute("data-i18n-placeholder");
        if (!("i18nDefaultPlaceholder" in node.dataset)) node.dataset.i18nDefaultPlaceholder = node.getAttribute("placeholder") || "";
        const next = dict[key] ?? enDict[key] ?? node.dataset.i18nDefaultPlaceholder;
        if (next !== undefined) node.setAttribute("placeholder", next);
      });

      if (document.querySelector('[data-i18n="hero_h1"]')) {
        document.title =
          langMeta.code === "en"
            ? "Top 100 Schoolopedia Schools (2026) — Global School Ranking & Free Directory"
            : `${dict.hero_h1 || enDict.hero_h1} (2026 Edition) | Schoolopedia (${langMeta.code.toUpperCase()})`;
      } else if (langMeta.code === "en" && initialDocTitle && !pageFixedLang) {
        document.title = initialDocTitle;
      }

      const currentSaved = localStorage.getItem("schoolopedia_lang");
      if (localeBanner && reason && langMeta.code !== "en") {
        localeBanner.innerHTML = `<div class="container d-flex flex-wrap justify-content-between align-items-center gap-2"><span><strong><bdi dir="${escapeHtml(langMeta.dir)}">${escapeHtml(langMeta.native)}</bdi></strong> — ${escapeHtml(dict.lang_country_hint || "Country locale active")} (${escapeHtml(reason)})</span><div class="d-flex gap-2 align-items-center"><a class="btn btn-sm btn-primary py-1 px-2" href="/${escapeHtml(langMeta.code)}/">${escapeHtml(dict.open_locale_hub || `Open ${langMeta.native} Hub`)}</a><button type="button" class="btn btn-sm btn-outline py-1 px-2" data-reset-en>${escapeHtml(dict.switch_en || "Switch to English")}</button></div></div>`;
        localeBanner.style.display = "block";
        localeBanner.querySelector("[data-reset-en]")?.addEventListener("click", () => {
          localStorage.setItem("schoolopedia_lang", "en");
          applyLang("en", "Selected");
        });
      } else if (
        localeBanner &&
        countryDefaultLang &&
        countryDefaultLang !== "en" &&
        langMeta.code === "en" &&
        currentSaved !== "en" &&
        reason !== "Selected"
      ) {
        const cMeta = i18n.languages[countryDefaultLang] || i18n.languages.en;
        const cDict = i18n.strings[countryDefaultLang] || i18n.strings.en;
        localeBanner.innerHTML = `<div class="container d-flex flex-wrap justify-content-between align-items-center gap-2"><span><strong dir="${escapeHtml(cMeta.dir)}">${escapeHtml(cMeta.native)}</strong> — <bdi dir="${escapeHtml(cMeta.dir)}">${escapeHtml(cDict.lang_country_hint || "Localized edition available")}</bdi></span><div class="d-flex gap-2 align-items-center"><a class="btn btn-sm btn-primary py-1 px-2" href="/${escapeHtml(cMeta.code)}/"><bdi dir="${escapeHtml(cMeta.dir)}">${escapeHtml(cDict.open_locale_hub || cMeta.native)}</bdi></a><button type="button" class="btn btn-sm btn-outline py-1 px-2" data-apply-country-lang>${escapeHtml(cDict.preview_ui_lang || `Translate UI (${cMeta.native})`)}</button><button type="button" class="btn btn-sm btn-outline py-1 px-2" data-dismiss-locale>English</button></div></div>`;
        localeBanner.style.display = "block";
        localeBanner.querySelector("[data-apply-country-lang]")?.addEventListener("click", () => {
          localStorage.setItem("schoolopedia_lang", cMeta.code);
          applyLang(cMeta.code, "Country default");
        });
        localeBanner.querySelector("[data-dismiss-locale]")?.addEventListener("click", () => {
          localStorage.setItem("schoolopedia_lang", "en");
          localeBanner.style.display = "none";
          localeBanner.innerHTML = "";
        });
      } else if (localeBanner) {
        localeBanner.style.display = "none";
        localeBanner.innerHTML = "";
      }
    };

    const urlLang = new URLSearchParams(window.location.search).get("lang");
    const saved = localStorage.getItem("schoolopedia_lang");
    const navLang = (navigator.language || "en").slice(0, 2).toLowerCase();

    let chosen = "en";
    let reason = "";
    if (pageFixedLang) {
      chosen = pageFixedLang;
    } else if (urlLang && ["en", "ar", "es", "fr", "de"].includes(urlLang)) {
      chosen = urlLang;
      localStorage.setItem("schoolopedia_lang", chosen);
    } else if (saved && ["en", "ar", "es", "fr", "de"].includes(saved)) {
      chosen = saved;
    } else if (!countryDefaultLang && ["ar", "es", "fr", "de"].includes(navLang)) {
      chosen = navLang;
      reason = "Browser locale";
    }

    if (chosen !== "en" || pageFixedLang || (countryDefaultLang && countryDefaultLang !== "en")) {
      if (await loadI18n()) {
        if (chosen !== "en" || pageFixedLang) applyLang(chosen, reason);
        else applyLang("en", "");
      }
    } else if (langSelect) {
      langSelect.value = "en";
    }

    langSelect?.addEventListener("change", async () => {
      const val = langSelect.value;
      localStorage.setItem("schoolopedia_lang", val);
      if (await loadI18n()) applyLang(val, "Selected");
    });
  };
  initLocalization();

  // 5. Global Instant Quick Finder
  const finderForm = document.querySelector("[data-quick-finder]");
  let searchIndexCache = null;
  const loadSearchIndex = async () => {
    if (searchIndexCache) return searchIndexCache;
    try {
      const res = await fetch("/api/v1/search-index.json");
      if (!res.ok) return [];
      searchIndexCache = await res.json();
      return searchIndexCache;
    } catch {
      return [];
    }
  };

  if (finderForm) {
    const input = finderForm.querySelector("input");
    const box = finderForm.querySelector("[data-finder-results]");
    const clearBtn = finderForm.querySelector("[data-finder-clear]");
    let activeIdx = -1;

    const highlightText = (text, tokens) => {
      let safe = escapeHtml(text);
      for (const tok of tokens) {
        if (tok.length < 2) continue;
        const escTok = tok.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        safe = safe.replace(new RegExp(`(${escTok})`, "ig"), '<mark class="finder-hit">$1</mark>');
      }
      return safe;
    };

    const setExpanded = (open) => {
      input?.setAttribute("aria-expanded", String(open));
      if (box) box.style.display = open ? "block" : "none";
      if (!open) activeIdx = -1;
    };

    const renderResults = (items, query) => {
      if (!box) return;
      if (clearBtn) clearBtn.style.display = query.length > 0 ? "inline-flex" : "none";
      if (!query || query.length < 2) {
        box.innerHTML = "";
        setExpanded(false);
        return;
      }
      const tokens = query.toLowerCase().split(/\s+/).filter(Boolean);
      if (items.length === 0) {
        box.innerHTML =
          `<div class="finder-header">No matches for "${escapeHtml(query)}"</div>` +
          `<div style="padding:0.9rem 1rem;font-size:0.9rem;color:#4E5652;">No school, city, or country matched yet. <a class="inline-link" href="/schools/?q=${encodeURIComponent(query)}">Browse all 2,000+ schools</a> or <a class="inline-link" href="/submit-school/">add this school for free</a>.</div>`;
        setExpanded(true);
        return;
      }
      const shown = items.slice(0, 7);
      const rowsHtml = shown
        .map(
          (item, i) =>
            `<a href="${escapeHtml(item.url)}" role="option" data-finder-opt data-idx="${i}"><span><strong>${highlightText(item.name, tokens)}</strong><br><span class="finder-meta">${highlightText(item.meta, tokens)}</span></span><span class="finder-badge">${escapeHtml(item.kind)}</span></a>`
        )
        .join("");
      const footerHtml = `<a class="finder-footer" href="/schools/?q=${encodeURIComponent(query)}" role="option" data-finder-opt data-idx="${shown.length}"><span>See all ${items.length} ${items.length === 1 ? "result" : "results"} for "${escapeHtml(query)}"</span><span>Directory &rarr;</span></a>`;
      box.innerHTML = `<div class="finder-header">${items.length} ${items.length === 1 ? "match" : "matches"} · Use &uarr;/&darr; &amp; Enter</div>${rowsHtml}${footerHtml}`;
      activeIdx = -1;
      setExpanded(true);
    };

    const runQuery = async () => {
      const raw = input.value.trim();
      const q = raw.toLowerCase();
      if (clearBtn) clearBtn.style.display = raw.length > 0 ? "inline-flex" : "none";
      if (q.length < 2) {
        renderResults([], raw);
        return [];
      }
      const data = await loadSearchIndex();
      const tokens = q.split(/\s+/).filter(Boolean);
      const matches = data
        .map((item) => {
          const nameLow = item.name.toLowerCase();
          const metaLow = item.meta.toLowerCase();
          const hay = `${nameLow} ${metaLow} ${item.terms || ""}`.toLowerCase();
          if (!tokens.every((t) => hay.includes(t))) return null;
          let score = 0;
          if (nameLow === q) score += 20;
          else if (nameLow.startsWith(q)) score += 12;
          else if (nameLow.includes(q)) score += 7;
          else if (tokens.every((t) => nameLow.includes(t))) score += 4;
          if (item.kind === "Network") score += 3;
          if (item.kind === "Country") score += 2;
          if (item.rank) score += Math.max(0, 101 - item.rank) * 0.015;
          return { item, score };
        })
        .filter(Boolean)
        .sort((a, b) => b.score - a.score)
        .map((m) => m.item);
      renderResults(matches, raw);
      return matches;
    };

    const updateActiveOption = () => {
      const opts = Array.from(box?.querySelectorAll("[data-finder-opt]") || []);
      opts.forEach((el, i) => {
        const active = i === activeIdx;
        el.classList.toggle("is-active", active);
        el.setAttribute("aria-selected", String(active));
        if (active) el.scrollIntoView({ block: "nearest" });
      });
    };

    input.addEventListener("input", runQuery);
    input.addEventListener("focus", () => {
      loadSearchIndex();
      if (input.value.trim().length >= 2) runQuery();
    });
    input.addEventListener("keydown", (e) => {
      const opts = Array.from(box?.querySelectorAll("[data-finder-opt]") || []);
      if (e.key === "ArrowDown" && opts.length > 0) {
        e.preventDefault();
        activeIdx = (activeIdx + 1) % opts.length;
        updateActiveOption();
      } else if (e.key === "ArrowUp" && opts.length > 0) {
        e.preventDefault();
        activeIdx = activeIdx <= 0 ? opts.length - 1 : activeIdx - 1;
        updateActiveOption();
      } else if (e.key === "Escape") {
        setExpanded(false);
      }
    });

    clearBtn?.addEventListener("click", () => {
      input.value = "";
      renderResults([], "");
      input.focus();
    });

    finderForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const raw = input.value.trim();
      if (!raw) {
        input.focus();
        return;
      }
      const opts = Array.from(box?.querySelectorAll("[data-finder-opt]") || []);
      if (activeIdx >= 0 && opts[activeIdx]) {
        window.location.href = opts[activeIdx].getAttribute("href");
        return;
      }
      const matches = await runQuery();
      if (matches.length === 1) {
        window.location.href = matches[0].url;
      } else {
        window.location.href = `/schools/?q=${encodeURIComponent(raw)}`;
      }
    });

    document.addEventListener("click", (e) => {
      if (!finderForm.contains(e.target)) setExpanded(false);
    });
  }

  // 6. Ranking / Directory Filtering & Table/Cards Switcher
  document.querySelectorAll("[data-filter-root]").forEach((root) => {
    const regionBtns = root.querySelectorAll("[data-region-btn]");
    const searchInput = root.querySelector("[data-filter-search]");
    const currSelect = root.querySelector("[data-filter-curriculum]");
    const tierSelect = root.querySelector("[data-filter-tier]");
    const countEl = root.querySelector("[data-results-count]");
    const tableRows = Array.from(root.querySelectorAll("tbody tr[data-school-item]"));
    const rows = tableRows.length ? tableRows : Array.from(root.querySelectorAll("[data-school-item]"));
    const tableWrap = root.querySelector("[data-view-panel='table']");
    const cardWrap = root.querySelector("[data-view-panel='cards']");
    const viewBtns = root.querySelectorAll("[data-view-btn]");
    const emptyEl = root.querySelector("[data-empty-state]");
    const alumniToggle = root.querySelector("[data-filter-alumni]");
    const verifiedToggle = root.querySelector("[data-filter-verified]");
    const photoToggle = root.querySelector("[data-filter-photo]");
    const videoToggle = root.querySelector("[data-filter-video]");
    let onlyAlumni = false;
    let onlyVerified = false;
    let onlyPhoto = false;
    let onlyVideo = false;

    const ICONS = {
      globe: '<svg class="ui-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
      phone: '<svg class="ui-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
      mail: '<svg class="ui-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><polyline points="22,6 12,13 2,6"/></svg>',
      pin: '<svg class="ui-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
      shield: '<svg class="ui-icon" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>',
    };

    let activeView = root.getAttribute("data-default-view") || "table";
    const syncCardsFromRows = () => {
      if (!cardWrap || activeView !== "cards") return;
      const visible = rows.filter((r) => r.style.display !== "none").slice(0, 120);
      cardWrap.innerHTML = visible
        .map((tr) => {
          const rank = tr.cells[0]?.textContent?.trim() || "";
          const linkEl = tr.querySelector(".school-name-link");
          const name = linkEl?.textContent?.trim() || "";
          const href = linkEl?.getAttribute("href") || "#";
          const sType = tr.getAttribute("data-school-type") || "School";
          const sub = tr.querySelector(".school-sub")?.textContent?.trim() || "";
          const cityText = tr.cells[2]?.querySelector("a")?.textContent?.trim() || "";
          const countryText = tr.cells[2]?.querySelector(".school-sub a")?.textContent?.trim() || tr.cells[2]?.textContent?.trim() || "";
          const loc = cityText && countryText && cityText !== countryText ? `${cityText}, ${countryText}` : countryText;
          const tags = tr.querySelector(".tag-list")?.innerHTML || "";
          const score = tr.cells[4]?.textContent?.trim() || "";
          const badge = tr.cells[5]?.querySelector(".badge")?.outerHTML || "";
          const img = tr.getAttribute("data-thumb") || tr.getAttribute("data-img") || "/assets/images/hero-campus.webp";
          const imgAlt = tr.getAttribute("data-img-alt") || name;
          const web = tr.getAttribute("data-website") || "";
          const phone = tr.getAttribute("data-phone") || "";
          const email = tr.getAttribute("data-email") || "";
          const claim = tr.getAttribute("data-claim-url") || "/submit-school/";
          const hasAlum = tr.getAttribute("data-has-alumni") === "1";
          const verifyPill = web && phone ? `<span class="verify-pill is-verified">${ICONS.shield} Verified Profile</span>` : '<span class="verify-pill is-claim">Free Claim Open</span>';
          const siteHost = web.replace(/^https?:\/\//, "").replace(/\/$/, "");
          const contacts = [
            web ? `<a class="contact-chip" href="${escapeHtml(web)}" rel="noopener noreferrer">${ICONS.globe} ${escapeHtml(siteHost)}</a>` : `<a class="contact-chip is-missing" href="${escapeHtml(claim)}">${ICONS.globe} + Website</a>`,
            phone ? `<a class="contact-chip" href="tel:${escapeHtml(phone.replace(/\s+/g, ""))}">${ICONS.phone} ${escapeHtml(phone)}</a>` : `<a class="contact-chip is-missing" href="${escapeHtml(claim)}">${ICONS.phone} + Phone</a>`,
            email ? `<a class="contact-chip" href="mailto:${escapeHtml(email)}">${ICONS.mail} Email</a>` : `<a class="contact-chip is-missing" href="${escapeHtml(claim)}">${ICONS.mail} + Email</a>`,
          ].join("");
          const alumChip = hasAlum ? '<span class="mini-pill">Notable Alumni</span>' : "";
          return `<article class="school-card school-card-visual"><a class="school-card-media" href="${escapeHtml(href)}"><img src="${escapeHtml(img)}" alt="${escapeHtml(imgAlt)}" width="800" height="500" loading="lazy" decoding="async"><span class="rank-pill">${escapeHtml(rank)}</span>${verifyPill}<span class="card-type-pill">${escapeHtml(sType)}</span></a><div class="school-card-body"><div class="school-card-top">${badge}${alumChip}</div><h3><a href="${escapeHtml(href)}">${escapeHtml(name)}</a></h3><p>${escapeHtml(sub)}</p><div class="tag-list">${tags}</div><div class="card-contact-strip">${contacts}</div><div class="school-card-foot"><span>${ICONS.pin} ${escapeHtml(loc)}</span><div class="d-flex align-items-center gap-2"><button type="button" class="compare-btn" data-compare-btn data-c-slug="${escapeHtml(href.split("/").filter(Boolean).pop() || "")}" data-c-name="${escapeHtml(name)}" data-c-country="${escapeHtml(href.split("/").filter(Boolean)[2] || "")}" data-c-rank="${escapeHtml(rank.replace("#", ""))}">+ Compare</button><strong class="score-cell">${escapeHtml(score)}</strong></div></div></div></article>`;
        })
        .join("");
      syncCompareButtons();
    };

    let activeRegion = "all";
    const applyFilters = () => {
      const rawQ = (searchInput?.value || "").trim();
      const tokens = rawQ.toLowerCase().split(/\s+/).filter(Boolean);
      const curr = currSelect?.value || "all";
      const tier = tierSelect?.value || "all";
      let visibleRows = 0;

      for (const el of rows) {
        const reg = el.getAttribute("data-region") || "";
        const ctry = (el.getAttribute("data-search") || "").toLowerCase();
        const currs = (el.getAttribute("data-curriculum") || "").toLowerCase();
        const tr = el.getAttribute("data-tier") || "";

        const okRegion = activeRegion === "all" || reg === activeRegion;
        const okQuery = tokens.length === 0 || tokens.every((t) => ctry.includes(t));
        const okCurr = curr === "all" || currs.includes(curr.toLowerCase());
        const okTier = tier === "all" || tr === tier;
        const okAlumni = !onlyAlumni || el.getAttribute("data-has-alumni") === "1";
        const okVerified = !onlyVerified || el.getAttribute("data-has-verified") === "1";
        const okPhoto = !onlyPhoto || el.getAttribute("data-has-photo") === "1";
        const okVideo = !onlyVideo || el.getAttribute("data-has-video") === "1";
        const show = okRegion && okQuery && okCurr && okTier && okAlumni && okVerified && okPhoto && okVideo;

        el.style.display = show ? "" : "none";
        if (show && el.tagName === "TR") visibleRows++;
      }

      if (root.querySelectorAll("tr[data-school-item]").length === 0) {
        visibleRows = rows.filter((r) => r.style.display !== "none").length;
      }
      if (countEl) {
        countEl.textContent = rawQ
          ? `Showing ${visibleRows} ${visibleRows === 1 ? "school" : "schools"} matching "${rawQ}"`
          : `Showing ${visibleRows} ${visibleRows === 1 ? "school" : "schools"}`;
      }
      if (emptyEl) emptyEl.style.display = visibleRows === 0 ? "block" : "none";
      syncCardsFromRows();
    };

    // Hydrate ?q=, ?region=, ?curriculum=, ?view= on load (powers WebSite SearchAction & Find School submits)
    const urlParams = new URLSearchParams(window.location.search);
    const qParam = urlParams.get("q");
    const regParam = urlParams.get("region");
    const currParam = urlParams.get("curriculum");
    const viewParam = urlParams.get("view");
    if (qParam && searchInput) searchInput.value = qParam;
    if (regParam) {
      const matchBtn = Array.from(regionBtns).find((b) => b.getAttribute("data-region-btn") === regParam);
      if (matchBtn) {
        activeRegion = regParam;
        regionBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === matchBtn)));
      }
    }
    if (currParam && currSelect) currSelect.value = currParam;
    if (viewParam === "cards" && tableWrap && cardWrap) {
      activeView = "cards";
      viewBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.getAttribute("data-view-btn") === "cards")));
      tableWrap.classList.add("is-hidden-view");
      cardWrap.classList.remove("is-hidden-view");
    } else if (viewParam === "table" && tableWrap && cardWrap) {
      activeView = "table";
      viewBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.getAttribute("data-view-btn") === "table")));
      cardWrap.classList.add("is-hidden-view");
      tableWrap.classList.remove("is-hidden-view");
    }
    if (qParam || regParam || currParam || viewParam) applyFilters();

    regionBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeRegion = btn.getAttribute("data-region-btn") || "all";
        regionBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        applyFilters();
      });
    });

    let searchTimer = null;
    searchInput?.addEventListener("input", () => {
      if (rows.length > 150) {
        clearTimeout(searchTimer);
        searchTimer = setTimeout(applyFilters, 110);
      } else {
        applyFilters();
      }
    });
    currSelect?.addEventListener("change", applyFilters);
    tierSelect?.addEventListener("change", applyFilters);
    alumniToggle?.addEventListener("click", () => {
      onlyAlumni = !onlyAlumni;
      alumniToggle.setAttribute("aria-pressed", String(onlyAlumni));
      applyFilters();
    });
    verifiedToggle?.addEventListener("click", () => {
      onlyVerified = !onlyVerified;
      verifiedToggle.setAttribute("aria-pressed", String(onlyVerified));
      applyFilters();
    });
    photoToggle?.addEventListener("click", () => {
      onlyPhoto = !onlyPhoto;
      photoToggle.setAttribute("aria-pressed", String(onlyPhoto));
      applyFilters();
    });
    videoToggle?.addEventListener("click", () => {
      onlyVideo = !onlyVideo;
      videoToggle.setAttribute("aria-pressed", String(onlyVideo));
      applyFilters();
    });

    viewBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeView = btn.getAttribute("data-view-btn") || "table";
        viewBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        if (tableWrap && cardWrap) {
          tableWrap.classList.toggle("is-hidden-view", activeView === "cards");
          cardWrap.classList.toggle("is-hidden-view", activeView !== "cards");
          syncCardsFromRows();
        }
      });
    });
  });

  // 7. Live Full-Stack School Verification & Submission Form (POST /api/submissions)
  const submitForm = document.querySelector("[data-submit-school-form]");
  if (submitForm) {
    const slugPreview = document.querySelector("[data-slug-preview]");
    const statusEl = submitForm.querySelector("[data-form-status]");
    const fName = submitForm.querySelector("#s-name");
    const fCountry = submitForm.querySelector("#s-country");
    const fCity = submitForm.querySelector("#s-city");

    const updateSlug = () => {
      if (!slugPreview) return;
      const opt = fCountry?.selectedOptions?.[0];
      const region = opt?.getAttribute("data-region") || "{region}";
      const cSlug = fCountry?.value || "{country}";
      const citySlug = slugify(fCity?.value) || "{city}";
      const schoolSlug = slugify(fName?.value) || "{school-slug}";
      slugPreview.textContent = `https://schoolopedia.com/countries/${region}/${cSlug}/${citySlug}/${schoolSlug}/`;
    };

    [fName, fCountry, fCity].forEach((el) => el?.addEventListener("input", updateSlug));
    fCountry?.addEventListener("change", updateSlug);
    updateSlug();

    // Auto-fill when claiming or updating an existing school profile (?claim=slug&country=country)
    const params = new URLSearchParams(window.location.search);
    const claimSlug = params.get("claim");
    const claimCountry = params.get("country");
    if (claimSlug && claimCountry) {
      fetch("/api/v1/schools.json")
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => {
          const match = d?.schools?.find((s) => s.slug === claimSlug && s.country === claimCountry);
          if (!match) return;
          if (fName) fName.value = match.name || "";
          if (fCountry) fCountry.value = match.country || "";
          if (fCity) fCity.value = match.city || "";
          const fState = submitForm.querySelector("#s-state");
          const fFounded = submitForm.querySelector("#s-founded");
          const fCurr = submitForm.querySelector("#s-curriculum");
          const fWeb = submitForm.querySelector("#s-website");
          const fPhone = submitForm.querySelector("#s-phone");
          const fEmail = submitForm.querySelector("#s-email");
          const fAddr = submitForm.querySelector("#s-address");
          const fSum = submitForm.querySelector("#s-summary");
          const fKind = submitForm.querySelector("#s-kind");
          if (fState) fState.value = match.state || "";
          if (fFounded && match.founded) fFounded.value = String(match.founded);
          if (fCurr) fCurr.value = (match.curriculum || []).join(", ");
          if (fWeb && match.website) fWeb.value = match.website;
          if (fPhone && match.phone) fPhone.value = match.phone;
          if (fEmail && match.email) fEmail.value = match.email;
          if (fAddr && match.address) fAddr.value = match.address;
          if (fSum && match.summary) fSum.value = match.summary;
          if (fKind) fKind.value = "claim";
          updateSlug();
        })
        .catch(() => {});
    }

    submitForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (submitForm.querySelector('[name="website_hp"]')?.value) return;
      if (!submitForm.checkValidity()) {
        submitForm.reportValidity();
        return;
      }

      const submitBtn = submitForm.querySelector('button[type="submit"]');
      if (submitBtn) submitBtn.disabled = true;

      const payload = {
        submission_kind: submitForm.querySelector("#s-kind")?.value || "new",
        name: fName.value.trim(),
        country: fCountry.value,
        city: fCity.value.trim(),
        state: submitForm.querySelector("#s-state").value.trim(),
        founded: submitForm.querySelector("#s-founded").value.trim() || null,
        curriculum: submitForm.querySelector("#s-curriculum").value.split(",").map((x) => x.trim()).filter(Boolean),
        school_type: submitForm.querySelector("#s-type").value,
        website: submitForm.querySelector("#s-website").value.trim() || null,
        phone: submitForm.querySelector("#s-phone")?.value.trim() || null,
        address: submitForm.querySelector("#s-address")?.value.trim() || null,
        image_url: submitForm.querySelector("#s-image-url")?.value.trim() || null,
        youtube_url: submitForm.querySelector("#s-youtube-url")?.value.trim() || null,
        social_links: {
          instagram: submitForm.querySelector("#s-instagram-url")?.value.trim() || "",
          linkedin: submitForm.querySelector("#s-linkedin-url")?.value.trim() || "",
        },
        summary: submitForm.querySelector("#s-summary").value.trim(),
        email: submitForm.querySelector("#s-email").value.trim(),
        check_dns: Boolean(submitForm.querySelector("#s-dns-check")?.checked),
      };

      try {
        const res = await fetch("/api/submissions", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        const reasonsHtml = (data.reasons || []).map((r) => `<li>${escapeHtml(r)}</li>`).join("");
        const positivesHtml = (data.checks?.positives || []).map((p) => `<li>${escapeHtml(p)}</li>`).join("");

        if (data.verdict === "ACCEPTED" || data.verdict === "ACCEPTED_QUEUED") {
          statusEl.className = "form-status is-success";
          statusEl.innerHTML =
            `<strong>PASSED WORTHINESS SCREENING — QUEUED FOR EDITORIAL PUBLISH (Score: ${escapeHtml(data.worthiness_score)}/100 · Ticket #${escapeHtml(data.submission_id)})</strong>` +
            `<p class="mt-1 mb-1">Your school passed anti-spam and institutional quality screening. An editor will complete final publication via <code>/moderation/</code>.</p>` +
            (data.published_url ? `<a class="btn btn-primary mt-1" href="${escapeHtml(data.published_url)}">View Live School Profile &rarr;</a>` : "") +
            (positivesHtml ? `<ul class="mt-2 mb-0 small">${positivesHtml}</ul>` : "");
          submitForm.reset();
          updateSlug();
        } else if (data.verdict === "NEEDS_REVIEW") {
          statusEl.className = "form-status is-success";
          statusEl.innerHTML =
            `<strong>QUEUED FOR EDITORIAL REVIEW (Score: ${escapeHtml(data.worthiness_score)}/100 · Ticket #${escapeHtml(data.submission_id)})</strong>` +
            `<p class="mt-1 mb-1">Saved in our moderation queue for human verification before public publishing (<code>info@schoolopedia.com</code>).</p>` +
            (reasonsHtml ? `<ul class="mt-1 mb-0 small">${reasonsHtml}</ul>` : "");
        } else {
          statusEl.className = "form-status is-error";
          statusEl.innerHTML =
            `<strong>REJECTED AS SPAM OR UNWORTHY (Score: ${escapeHtml(data.worthiness_score ?? 0)}/100)</strong>` +
            `<ul class="mt-1 mb-0 small">${reasonsHtml || `<li>${escapeHtml(data.error || "Failed verification standards.")}</li>`}</ul>`;
        }
      } catch (err) {
        statusEl.className = "form-status is-error";
        statusEl.innerHTML = `<strong>Verification server unavailable.</strong> Start the full-stack server (<code>python scripts/serve.py</code>) or send institutional records to <code>info@schoolopedia.com</code>.`;
      } finally {
        if (submitBtn) submitBtn.disabled = false;
        statusEl.style.display = "block";
        statusEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    });
  }

  // 7b. Institutional Article Submission & Free Backlink Form (POST /api/articles)
  const articleForm = document.querySelector("[data-submit-article-form]");
  if (articleForm) {
    const statusEl = articleForm.querySelector("[data-article-form-status]");
    const wordCounter = articleForm.querySelector("[data-article-wordcount]");
    const contentEl = articleForm.querySelector("#a-content");
    const params = new URLSearchParams(window.location.search);
    const pSchool = params.get("school");
    const pCountry = params.get("country");

    if (pSchool && pCountry) {
      fetch("/api/v1/schools.json")
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => {
          const match = d?.schools?.find((s) => s.slug === pSchool && s.country === pCountry);
          if (!match) return;
          const setVal = (sel, val) => { const el = articleForm.querySelector(sel); if (el && val) el.value = val; };
          setVal("#a-inst", match.name);
          setVal("#a-school-slug", match.slug);
          setVal("#a-country", match.country);
          setVal("#a-city", match.city);
          if (match.website) {
            setVal("#a-url", match.website);
            setVal("#a-anchor", `${match.name} Official Website`);
          }
          if (match.email) setVal("#a-email", match.email);
        })
        .catch(() => {});
    }

    const updateWords = () => {
      if (!wordCounter || !contentEl) return;
      const chars = contentEl.value.trim().length;
      const words = contentEl.value.trim().split(/\s+/).filter(Boolean).length;
      wordCounter.textContent = `${words} words · ${chars} chars (min 45 words / 250 chars)`;
    };
    contentEl?.addEventListener("input", updateWords);
    updateWords();

    articleForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (articleForm.querySelector('[name="website_hp"]')?.value) return;
      if (!articleForm.checkValidity()) {
        articleForm.reportValidity();
        return;
      }
      const btn = articleForm.querySelector('button[type="submit"]');
      if (btn) btn.disabled = true;

      const payload = {
        institution_name: articleForm.querySelector("#a-inst").value.trim(),
        institution_kind: articleForm.querySelector("#a-kind").value,
        school_slug: articleForm.querySelector("#a-school-slug")?.value.trim() || "",
        country: articleForm.querySelector("#a-country").value,
        city: articleForm.querySelector("#a-city").value.trim(),
        category: articleForm.querySelector("#a-category").value,
        title: articleForm.querySelector("#a-title").value.trim(),
        summary: articleForm.querySelector("#a-summary").value.trim(),
        content: contentEl.value.trim(),
        target_url: articleForm.querySelector("#a-url").value.trim(),
        anchor_text: articleForm.querySelector("#a-anchor").value.trim(),
        author_name: articleForm.querySelector("#a-author").value.trim(),
        author_role: articleForm.querySelector("#a-role").value.trim(),
        contact_email: articleForm.querySelector("#a-email").value.trim(),
      };

      try {
        const res = await fetch("/api/articles", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        const reasonsHtml = (data.reasons || []).map((r) => `<li>${escapeHtml(r)}</li>`).join("");
        const positivesHtml = (data.checks?.positives || []).map((p) => `<li>${escapeHtml(p)}</li>`).join("");
        if (res.ok && data.ok) {
          statusEl.className = "form-status is-success";
          statusEl.innerHTML =
            `<strong>ARTICLE SCREENED &amp; QUEUED FOR FREE BACKLINK (Score: ${escapeHtml(data.worthiness_score)}/100 · Article #${escapeHtml(data.article_id ?? "Queued")})</strong>` +
            `<p class="mt-1 mb-1">${escapeHtml(data.backlink_status || "Queued for editorial verification.")}</p>` +
            `<p class="small text-muted mb-1">Assigned permalink after editorial approval: <code>https://schoolopedia.com/articles/${escapeHtml(data.slug)}/</code></p>` +
            (positivesHtml ? `<ul class="mt-1 mb-0 small">${positivesHtml}</ul>` : "");
          articleForm.reset();
          updateWords();
        } else {
          statusEl.className = "form-status is-error";
          statusEl.innerHTML =
            `<strong>SUBMISSION REJECTED (${escapeHtml(data.worthiness_score ?? 0)}/100)</strong>` +
            `<ul class="mt-1 mb-0 small">${reasonsHtml || `<li>${escapeHtml(data.error || "Failed editorial quality checks.")}</li>`}</ul>`;
        }
      } catch {
        statusEl.className = "form-status is-error";
        statusEl.innerHTML = `<strong>Article API unavailable.</strong> Please verify network access or contact <code>info@schoolopedia.com</code>.`;
      } finally {
        if (btn) btn.disabled = false;
        statusEl.style.display = "block";
        statusEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    });
  }

  // 7c. Articles Hub Filtering & Live Approved D1 Articles Hydration
  const articlesRoot = document.querySelector("[data-articles-root]");
  if (articlesRoot) {
    const grid = articlesRoot.querySelector("[data-articles-grid]");
    const countEl = articlesRoot.querySelector("[data-articles-count]");
    const searchEl = articlesRoot.querySelector("[data-articles-search]");
    const catBtns = [...articlesRoot.querySelectorAll("[data-art-cat]")];
    const kindBtns = [...articlesRoot.querySelectorAll("[data-art-kind]")];
    let activeCat = "all";
    let activeKind = "all";

    const applyArticleFilters = () => {
      const q = (searchEl?.value || "").trim().toLowerCase();
      const cards = [...articlesRoot.querySelectorAll("[data-article-card]")];
      let visible = 0;
      cards.forEach((card) => {
        const cCat = (card.dataset.category || "").toLowerCase();
        const cKind = (card.dataset.kind || "").toLowerCase();
        const hay = (card.dataset.search || "").toLowerCase();
        const ok =
          (activeCat === "all" || cCat === activeCat) &&
          (activeKind === "all" || cKind === activeKind) &&
          (!q || hay.includes(q));
        card.style.display = ok ? "" : "none";
        if (ok) visible += 1;
      });
      if (countEl) countEl.textContent = `Showing ${visible} verified institutional article${visible === 1 ? "" : "s"}`;
    };

    catBtns.forEach((b) => {
      b.addEventListener("click", () => {
        activeCat = (b.dataset.artCat || "all").toLowerCase();
        catBtns.forEach((x) => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
        applyArticleFilters();
      });
    });
    kindBtns.forEach((b) => {
      b.addEventListener("click", () => {
        activeKind = (b.dataset.artKind || "all").toLowerCase();
        kindBtns.forEach((x) => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
        applyArticleFilters();
      });
    });
    searchEl?.addEventListener("input", applyArticleFilters);

    fetch("/api/articles")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (!d?.ok || !Array.isArray(d.articles) || !grid) return;
        const existingSlugs = new Set([...grid.querySelectorAll("[data-article-card]")].map((el) => el.dataset.slug));
        d.articles
          .filter((a) => a.slug && !existingSlugs.has(a.slug))
          .forEach((a) => {
            let host = "";
            try { host = new URL(a.target_url).hostname.replace(/^www\./, ""); } catch {}
            const el = document.createElement("article");
            el.className = "article-card";
            el.dataset.articleCard = "1";
            el.dataset.slug = a.slug;
            el.dataset.category = a.category || "";
            el.dataset.kind = a.institution_kind || "";
            el.dataset.search = `${a.title} ${a.institution_name} ${a.institution_kind} ${a.city} ${a.country} ${a.category} ${a.summary}`;
            el.innerHTML = `
              <div class="card-foot-pills">
                <span class="mini-pill">${escapeHtml(a.institution_kind)}</span>
                <span class="mini-pill is-muted">${escapeHtml(a.category)}</span>
              </div>
              <h2><a href="/articles/${escapeHtml(a.slug)}/">${escapeHtml(a.title)}</a></h2>
              <p class="small text-muted mb-0">${escapeHtml(a.summary)}</p>
              <div class="article-card-foot">
                <span class="small"><strong>${escapeHtml(a.institution_name)}</strong> · ${escapeHtml(a.city)}</span>
                <div class="d-flex justify-content-between align-items-center gap-2 flex-wrap">
                  <a class="contact-chip" href="${escapeHtml(safeHttpUrl(a.target_url))}" target="_blank" rel="noopener">${escapeHtml(host || "Official Site")}</a>
                  <a class="inline-link small" href="/articles/${escapeHtml(a.slug)}/">Read Article &rarr;</a>
                </div>
              </div>`;
            grid.prepend(el);
          });
        applyArticleFilters();
      })
      .catch(() => {});
  }

  // 8. Real Backend Contact Form (POST /api/contact)
  const contactForm = document.querySelector("[data-contact-form]");
  if (contactForm) {
    const statusEl = contactForm.querySelector("[data-form-status]");
    contactForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (contactForm.querySelector('[name="website_hp"]')?.value) return;
      if (!contactForm.checkValidity()) {
        contactForm.reportValidity();
        return;
      }
      const payload = {
        name: contactForm.querySelector("#c-name").value.trim(),
        email: contactForm.querySelector("#c-email").value.trim(),
        topic: contactForm.querySelector("#c-topic").value,
        message: contactForm.querySelector("#c-msg").value.trim(),
      };
      try {
        const res = await fetch("/api/contact", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok || !data.ok) {
          statusEl.className = "form-status is-error";
          statusEl.textContent = data.error || "Unable to send inquiry.";
        } else {
          statusEl.className = "form-status is-success";
          statusEl.innerHTML = `<strong>Inquiry logged cleanly (Ticket ${escapeHtml(data.ticket_ref)}).</strong> Routed to <code>${escapeHtml(data.routed_to)}</code>.`;
          contactForm.reset();
        }
      } catch {
        statusEl.className = "form-status is-error";
        statusEl.innerHTML = `Server offline — reach our editorial desk directly at <code>info@schoolopedia.com</code>.`;
      }
      statusEl.style.display = "block";
    });
  }

  // 9. Owner Admin Login & Approval Dashboard (/moderation/)
  const modRoot = document.querySelector("[data-moderation-root]");
  if (modRoot) {
    const loginCard = modRoot.querySelector("[data-admin-login-card]");
    const loginForm = modRoot.querySelector("[data-admin-login-form]");
    const workspace = modRoot.querySelector("[data-admin-workspace]");
    const statusBox = modRoot.querySelector("[data-admin-status]");
    const userLabel = modRoot.querySelector("[data-admin-user-label]");
    const setupCard = modRoot.querySelector("[data-admin-setup-card]");
    const setupForm = modRoot.querySelector("[data-admin-setup-form]");
    const setupCancel = modRoot.querySelector("[data-admin-setup-cancel]");
    const setupNote = modRoot.querySelector("[data-admin-setup-note]");
    const tbody = modRoot.querySelector("[data-mod-tbody]");
    const artTbody = modRoot.querySelector("[data-mod-articles-tbody]");
    const revTbody = modRoot.querySelector("[data-mod-reviews-tbody]");

    let currentUser = null;
    let cache = { submissions: [], articles: [], reviews: [] };
    let activeTab = "schools";
    let statusFilter = "ALL";

    const showMsg = (kind, text) => {
      if (!statusBox) return;
      statusBox.innerHTML = `<div class="form-status ${kind === "error" ? "is-error" : "is-success"}" style="display:block;">${escapeHtml(text)}</div>`;
    };

    const clearMsg = () => { if (statusBox) statusBox.innerHTML = ""; };

    const updateKpis = () => {
      const setTxt = (sel, val) => { const el = modRoot.querySelector(sel); if (el) el.textContent = String(val); };
      setTxt("[data-kpi-schools-pending]", cache.submissions.filter((x) => x.decision_status === "PENDING").length);
      setTxt("[data-kpi-schools-approved]", cache.submissions.filter((x) => x.decision_status === "APPROVED").length);
      setTxt("[data-kpi-articles-pending]", cache.articles.filter((x) => x.decision_status === "PENDING").length);
      setTxt("[data-kpi-reviews-pending]", cache.reviews.filter((x) => x.status === "PENDING").length);
    };

    const renderQueues = () => {
      const matchStatus = (st) => statusFilter === "ALL" || String(st || "").toUpperCase() === statusFilter;

      const subs = cache.submissions.filter((s) => matchStatus(s.decision_status));
      if (tbody) {
        tbody.innerHTML = subs.map((s) => {
          const vCls = s.decision_status === "APPROVED" ? "verdict-accepted" : (s.decision_status === "REJECTED" ? "verdict-rejected" : "verdict-review");
          const reasons = (s.reasons || []).slice(0, 3).map(escapeHtml).join(" · ");
          const web = s.website ? `<div><a class="inline-link small" href="${escapeHtml(safeHttpUrl(s.website))}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.website)}</a></div>` : "";
          return `<tr>
            <td>#${s.id}</td>
            <td><strong>${escapeHtml(s.name)}</strong><br><small class="text-muted">${escapeHtml(s.city)}, ${escapeHtml(s.country)} · ${escapeHtml(s.email)}</small>${web}</td>
            <td><strong>${s.worthiness_score}/100</strong><br><span class="verdict-pill ${vCls}">${escapeHtml(s.decision_status)}</span></td>
            <td class="small">${reasons || "—"}</td>
            <td><div class="d-flex gap-2 flex-wrap">
              <button type="button" class="btn btn-sm btn-primary py-1 px-2" data-mod-act="accept" data-sub-id="${s.id}">Approve &amp; Publish</button>
              <button type="button" class="btn btn-sm btn-outline py-1 px-2" data-mod-act="reject" data-sub-id="${s.id}">Reject</button>
            </div></td>
          </tr>`;
        }).join("") || '<tr><td colspan="5" class="text-muted">No matching school submissions in this filter.</td></tr>';
      }

      const arts = cache.articles.filter((a) => matchStatus(a.decision_status));
      if (artTbody) {
        artTbody.innerHTML = arts.map((ar) => {
          const vCls = ar.decision_status === "APPROVED" ? "verdict-accepted" : (ar.decision_status === "REJECTED" ? "verdict-rejected" : "verdict-review");
          const liveLink = ar.decision_status === "APPROVED" ? ` · <a class="inline-link" href="/articles/${escapeHtml(ar.slug)}/" target="_blank">View Live</a>` : "";
          return `<tr>
            <td>#${ar.id}</td>
            <td><strong>${escapeHtml(ar.title)}</strong><br><small class="text-muted">${escapeHtml(ar.institution_name)} (${escapeHtml(ar.institution_kind)}) · ${escapeHtml(ar.contact_email)}${liveLink}</small></td>
            <td><strong>${ar.worthiness_score}/100</strong><br><span class="verdict-pill ${vCls}">${escapeHtml(ar.decision_status)}</span></td>
            <td class="small"><a class="inline-link" href="${escapeHtml(safeHttpUrl(ar.target_url))}" target="_blank" rel="noopener noreferrer">${escapeHtml(ar.anchor_text)}</a><br>${escapeHtml((ar.reasons || []).slice(0, 2).join(" · "))}</td>
            <td><div class="d-flex gap-2 flex-wrap">
              <button type="button" class="btn btn-sm btn-primary py-1 px-2" data-art-act="accept" data-art-id="${ar.id}">Approve Backlink</button>
              <button type="button" class="btn btn-sm btn-outline py-1 px-2" data-art-act="reject" data-art-id="${ar.id}">Reject</button>
            </div></td>
          </tr>`;
        }).join("") || '<tr><td colspan="5" class="text-muted">No matching institutional articles in this filter.</td></tr>';
      }

      const revs = cache.reviews.filter((r) => matchStatus(r.status));
      if (revTbody) {
        revTbody.innerHTML = revs.map((rv) => {
          const vCls = rv.status === "APPROVED" ? "verdict-accepted" : (rv.status === "REJECTED" ? "verdict-rejected" : "verdict-review");
          return `<tr>
            <td>#${rv.id}</td>
            <td><strong>${escapeHtml(rv.school_slug)}</strong><br><small class="text-muted">${escapeHtml(rv.school_country)} · ${escapeHtml(rv.reviewer_name)} (${escapeHtml(rv.reviewer_role)})</small></td>
            <td><strong>${rv.rating_overall}/5</strong> overall · ${rv.rating_academics}/5 acad<br><span class="verdict-pill ${vCls}">${escapeHtml(rv.status)}</span></td>
            <td class="small">${escapeHtml(rv.comment)}</td>
            <td><div class="d-flex gap-2 flex-wrap">
              <button type="button" class="btn btn-sm btn-primary py-1 px-2" data-rev-act="accept" data-rev-id="${rv.id}">Approve</button>
              <button type="button" class="btn btn-sm btn-outline py-1 px-2" data-rev-act="reject" data-rev-id="${rv.id}">Reject</button>
            </div></td>
          </tr>`;
        }).join("") || '<tr><td colspan="5" class="text-muted">No matching community reviews in this filter.</td></tr>';
      }
      updateKpis();
    };

    const loadQueues = async () => {
      try {
        const [sRes, aRes, rRes] = await Promise.all([
          fetch("/api/moderation/submissions", { credentials: "same-origin" }),
          fetch("/api/moderation/articles", { credentials: "same-origin" }),
          fetch("/api/moderation/reviews", { credentials: "same-origin" }),
        ]);
        if (sRes.status === 401) {
          showLoggedOut();
          return;
        }
        const [sd, ad, rd] = await Promise.all([sRes.json(), aRes.json(), rRes.json()]);
        cache = {
          submissions: sd.submissions || [],
          articles: ad.articles || [],
          reviews: rd.reviews || [],
        };
        renderQueues();
      } catch {
        showMsg("error", "Unable to load moderation queues right now.");
      }
    };

    const showLoggedOut = () => {
      currentUser = null;
      if (loginCard) loginCard.style.display = "block";
      if (workspace) workspace.style.display = "none";
    };

    const showLoggedIn = (user) => {
      currentUser = user;
      if (loginCard) loginCard.style.display = "none";
      if (workspace) workspace.style.display = "block";
      if (userLabel) userLabel.textContent = user.email ? `${user.username} (${user.email})` : `${user.username} (Setup required)`;
      const mustSetup = Boolean(user.must_change_password);
      if (setupCard) setupCard.style.display = mustSetup ? "block" : "none";
      if (setupCancel) setupCancel.style.display = mustSetup ? "none" : "inline-flex";
      if (setupNote) {
        setupNote.textContent = mustSetup
          ? "First-time login detected: please set your personal login email ID and choose a strong new password (min 10 chars, uppercase, lowercase, number)."
          : "Update your login email address or rotate your password anytime.";
      }
      const emailField = modRoot.querySelector("#setup-email");
      if (emailField && user.email) emailField.value = user.email;
      loadQueues();
    };

    modRoot.querySelectorAll("[data-admin-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeTab = btn.dataset.adminTab || "schools";
        modRoot.querySelectorAll("[data-admin-tab]").forEach((x) => x.setAttribute("aria-pressed", String(x === btn)));
        modRoot.querySelectorAll("[data-admin-panel]").forEach((p) => {
          p.style.display = p.dataset.adminPanel === activeTab ? "block" : "none";
        });
      });
    });

    modRoot.querySelectorAll("[data-admin-status-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        statusFilter = btn.dataset.adminStatusFilter || "ALL";
        modRoot.querySelectorAll("[data-admin-status-filter]").forEach((x) => x.setAttribute("aria-pressed", String(x === btn)));
        renderQueues();
      });
    });

    modRoot.querySelector("[data-admin-toggle-settings]")?.addEventListener("click", () => {
      if (!setupCard) return;
      setupCard.style.display = setupCard.style.display === "none" ? "block" : "none";
    });
    setupCancel?.addEventListener("click", () => { if (setupCard) setupCard.style.display = "none"; });
    modRoot.querySelector("[data-admin-refresh]")?.addEventListener("click", () => { clearMsg(); loadQueues(); });

    loginForm?.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearMsg();
      const identifier = modRoot.querySelector("#admin-identifier")?.value.trim() || "";
      const password = modRoot.querySelector("#admin-password")?.value || "";
      try {
        const res = await fetch("/api/admin/login", {
          method: "POST",
          credentials: "same-origin",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ identifier, password }),
        });
        const data = await res.json();
        if (!res.ok || !data.ok) {
          showMsg("error", data.error || "Sign in failed.");
          return;
        }
        loginForm.reset();
        showLoggedIn(data.user);
        showMsg("success", data.user.must_change_password ? "Signed in. Please complete your one-time email & new password setup below." : "Signed in to Schoolopedia Owner Dashboard.");
      } catch {
        showMsg("error", "Unable to reach login endpoint.");
      }
    });

    setupForm?.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearMsg();
      const current_password = modRoot.querySelector("#setup-current-pw")?.value || "";
      const email = modRoot.querySelector("#setup-email")?.value.trim() || "";
      const new_password = modRoot.querySelector("#setup-new-pw")?.value || "";
      const confirm_pw = modRoot.querySelector("#setup-confirm-pw")?.value || "";
      if (new_password !== confirm_pw) {
        showMsg("error", "New password and confirmation do not match.");
        return;
      }
      try {
        const res = await fetch("/api/admin/update-credentials", {
          method: "POST",
          credentials: "same-origin",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ current_password, email, new_password }),
        });
        const data = await res.json();
        if (!res.ok || !data.ok) {
          showMsg("error", data.error || "Could not update credentials.");
          return;
        }
        setupForm.reset();
        showLoggedIn(data.user);
        showMsg("success", data.message || "Email login ID and password updated!");
      } catch {
        showMsg("error", "Unable to update credentials.");
      }
    });

    modRoot.querySelector("[data-admin-logout]")?.addEventListener("click", async () => {
      await fetch("/api/admin/logout", { method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: "{}" }).catch(() => {});
      showLoggedOut();
      showMsg("success", "Signed out securely.");
    });

    const handleDecision = async (endpoint, payload, okMsg) => {
      try {
        const res = await fetch(endpoint, {
          method: "POST",
          credentials: "same-origin",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok || !data.ok) {
          showMsg("error", data.error || "Action failed.");
          return;
        }
        showMsg("success", okMsg);
        await loadQueues();
      } catch {
        showMsg("error", "Network error while saving decision.");
      }
    };

    tbody?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-mod-act]");
      if (!btn) return;
      handleDecision("/api/moderation/decide", { submission_id: Number(btn.dataset.subId), action: btn.dataset.modAct }, `School submission #${btn.dataset.subId} marked ${btn.dataset.modAct === "accept" ? "APPROVED (live!)" : "REJECTED"}.`);
    });
    artTbody?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-art-act]");
      if (!btn) return;
      handleDecision("/api/moderation/article-decide", { article_id: Number(btn.dataset.artId), action: btn.dataset.artAct }, `Article #${btn.dataset.artId} marked ${btn.dataset.artAct === "accept" ? "APPROVED (backlink live!)" : "REJECTED"}.`);
    });
    revTbody?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-rev-act]");
      if (!btn) return;
      handleDecision("/api/moderation/review-decide", { review_id: Number(btn.dataset.revId), action: btn.dataset.revAct }, `Review #${btn.dataset.revId} marked ${btn.dataset.revAct === "accept" ? "APPROVED" : "REJECTED"}.`);
    });

    fetch("/api/admin/me", { credentials: "same-origin" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d && d.authenticated && d.user) showLoggedIn(d.user); else showLoggedOut(); })
      .catch(() => showLoggedOut());
  }

  // 10. One-Click Copy & Native Web Share API
  document.addEventListener("click", async (e) => {
    const shareBtn = e.target.closest("[data-web-share]");
    if (shareBtn) {
      const title = shareBtn.getAttribute("data-share-title") || document.title;
      const text = shareBtn.getAttribute("data-share-text") || title;
      const url = shareBtn.getAttribute("data-share-url") || window.location.href;
      if (navigator.share) {
        try {
          await navigator.share({ title, text, url });
          return;
        } catch {}
      }
      try {
        await navigator.clipboard.writeText(`${text} ${url}`);
        const prev = shareBtn.textContent;
        shareBtn.textContent = "Share Text Copied!";
        window.setTimeout(() => { shareBtn.textContent = prev; }, 1800);
      } catch {}
      return;
    }
    const dlBtn = e.target.closest("[data-download-badge]");
    if (dlBtn) {
      const svgEl = dlBtn.closest(".badge-embed-box")?.querySelector("svg");
      if (svgEl) {
        const xml = svgEl.outerHTML.includes("xmlns=") ? svgEl.outerHTML : svgEl.outerHTML.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"');
        const blob = new Blob([xml], { type: "image/svg+xml;charset=utf-8" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = dlBtn.getAttribute("data-download-badge") || "schoolopedia-badge.svg";
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }
      return;
    }
    const copyBtn = e.target.closest("[data-copy-target], [data-copy-text]");
    if (!copyBtn) return;
    let text = copyBtn.getAttribute("data-copy-text") || "";
    const targetId = copyBtn.getAttribute("data-copy-target");
    if (!text && targetId) {
      const el = document.getElementById(targetId);
      text = el ? (el.value ?? el.textContent ?? "") : "";
    }
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      const prev = copyBtn.textContent;
      copyBtn.textContent = "Copied!";
      window.setTimeout(() => { copyBtn.textContent = prev; }, 1800);
    } catch {
      // Fallback: select textarea if present
      if (targetId) document.getElementById(targetId)?.select?.();
    }
  });

  // 11. Side-by-Side Compare Tray & Matrix (/compare/)
  const COMPARE_KEY = "schoolopedia_compare_v1";
  const tray = document.querySelector("[data-compare-tray]");
  const loadCompareList = () => {
    try { return JSON.parse(localStorage.getItem(COMPARE_KEY) || "[]").slice(0, 3); } catch { return []; }
  };
  const saveCompareList = (list) => {
    try { localStorage.setItem(COMPARE_KEY, JSON.stringify(list.slice(0, 3))); } catch {}
    renderCompareTray();
    syncCompareButtons();
  };
  const syncCompareButtons = () => {
    const slugs = new Set(loadCompareList().map((x) => x.slug));
    document.querySelectorAll("[data-compare-btn]").forEach((btn) => {
      const added = slugs.has(btn.getAttribute("data-c-slug"));
      btn.classList.toggle("is-added", added);
      btn.textContent = added
        ? (btn.classList.contains("btn") ? "✓ Added to Compare" : "✓ Comparing")
        : (btn.classList.contains("btn") ? "+ Add to Side-by-Side Compare" : "+ Compare");
    });
  };
  const renderCompareTray = () => {
    if (!tray) return;
    if (document.querySelector("[data-compare-page]")) {
      tray.style.display = "none";
      tray.innerHTML = "";
      return;
    }
    const list = loadCompareList();
    if (list.length === 0) {
      tray.style.display = "none";
      tray.innerHTML = "";
      return;
    }
    const pills = list.map((it) => `<span class="compare-pill"><span>#${escapeHtml(it.rank)} ${escapeHtml(it.name)}</span><button type="button" aria-label="Remove ${escapeHtml(it.name)}" data-compare-remove="${escapeHtml(it.slug)}">&times;</button></span>`).join("");
    const cmpHref = `/compare/?schools=${encodeURIComponent(list.map((x) => x.slug).join(","))}`;
    tray.innerHTML = `<div class="compare-tray-pills">${pills}</div><div class="d-flex gap-2 align-items-center"><a class="btn btn-mint btn-sm" href="${cmpHref}">Compare (${list.length}/3) &rarr;</a><button type="button" class="btn btn-outline-dark btn-sm" data-compare-clear>Clear</button></div>`;
    tray.style.display = "flex";
  };

  document.addEventListener("click", (e) => {
    const addBtn = e.target.closest("[data-compare-btn]");
    if (addBtn) {
      const slug = addBtn.getAttribute("data-c-slug");
      const name = addBtn.getAttribute("data-c-name");
      const country = addBtn.getAttribute("data-c-country");
      const rank = addBtn.getAttribute("data-c-rank");
      let list = loadCompareList();
      if (list.some((x) => x.slug === slug)) {
        list = list.filter((x) => x.slug !== slug);
      } else {
        if (list.length >= 3) list.shift();
        list.push({ slug, name, country, rank });
      }
      saveCompareList(list);
      return;
    }
    const remBtn = e.target.closest("[data-compare-remove]");
    if (remBtn) {
      const slug = remBtn.getAttribute("data-compare-remove");
      saveCompareList(loadCompareList().filter((x) => x.slug !== slug));
      return;
    }
    if (e.target.closest("[data-compare-clear]")) {
      saveCompareList([]);
    }
  });
  renderCompareTray();
  syncCompareButtons();

  const cmpPage = document.querySelector("[data-compare-page]");
  if (cmpPage) {
    const selects = Array.from(cmpPage.querySelectorAll("[data-compare-select]"));
    if (selects[0] && selects[0].options.length > 1) {
      for (let idx = 1; idx < selects.length; idx += 1) {
        if (selects[idx].options.length <= 1) selects[idx].innerHTML = selects[0].innerHTML;
      }
    }
    const out = cmpPage.querySelector("[data-compare-output]");
    const shareBtn = cmpPage.querySelector("[data-compare-share]");
    const waShare = cmpPage.querySelector("[data-compare-wa]");
    const xShare = cmpPage.querySelector("[data-compare-x]");
    Promise.all([fetch("/api/v1/schools.json").then((r) => r.json()), fetch("/api/v1/methodology.json").then((r) => r.json())])
      .then(([sData, mData]) => {
        const all = sData.schools || [];
        const pillars = mData.pillars || [];
        const bySlug = Object.fromEntries(all.map((s) => [s.slug, s]));
        const urlSlugs = (new URLSearchParams(window.location.search).get("schools") || "").split(",").map((x) => x.trim()).filter((x) => bySlug[x]);
        const storedSlugs = loadCompareList().map((x) => x.slug).filter((x) => bySlug[x]);
        const initial = urlSlugs.length ? urlSlugs : (storedSlugs.length ? storedSlugs : ["phillips-academy-andover", "eton-college", "the-doon-school"].filter((x) => bySlug[x]));
        selects.forEach((sel, i) => { sel.value = initial[i] || ""; });

        const renderMatrix = () => {
          const picked = selects.map((s) => bySlug[s.value]).filter(Boolean);
          const slugStr = picked.map((s) => s.slug).join(",");
          if (window.history?.replaceState) {
            window.history.replaceState(null, "", slugStr ? `/compare/?schools=${encodeURIComponent(slugStr)}` : "/compare/");
          }
          const shareUrl = `${window.location.origin}/compare/?schools=${encodeURIComponent(slugStr)}`;
          const cmpTitle = picked.map((s) => `${s.name} (#${s.world_rank})`).join(" vs ");
          if (waShare) waShare.href = `https://wa.me/?text=${encodeURIComponent(`${cmpTitle} — Side-by-Side on Schoolopedia: ${shareUrl}`)}`;
          if (xShare) xShare.href = `https://twitter.com/intent/tweet?text=${encodeURIComponent(`${cmpTitle} on @schoolopedia`)}&url=${encodeURIComponent(shareUrl)}`;
          if (picked.length === 0) {
            out.innerHTML = '<p class="p-4 text-muted mb-0">Select at least one school above to view the comparison matrix.</p>';
            return;
          }
          const headCells = picked.map((s) => `<th><img src="${escapeHtml(s.image)}" alt="${escapeHtml(s.name)}" width="240" height="150" style="width:100%;max-width:220px;height:110px;object-fit:cover;border-radius:8px;margin-bottom:0.5rem;"><br><a class="inline-link" href="${escapeHtml(s.path)}">${escapeHtml(s.name)}</a><br><span class="school-sub">${escapeHtml(s.city)}, ${escapeHtml(s.country_name)}</span></th>`).join("");
          const rows = [
            ["World Rank", (s) => `#${s.world_rank}`],
            ["Total Checklist Score", (s) => `<strong>${s.total_score}/100</strong>`],
            ["Tier", (s) => escapeHtml(s.tier_label)],
            ["Founded", (s) => escapeHtml(s.founded || "—")],
            ["School Type", (s) => escapeHtml(s.school_type)],
            ["Curricula", (s) => escapeHtml((s.curriculum || []).join(", "))],
            ["Estimated Annual Tuition", (s) => escapeHtml(s.fee_benchmark || "—")],
            ["Application / Deposit", (s) => escapeHtml(s.application_fee ? `${s.application_fee} / ${s.admission_deposit || "—"}` : "—")],
            ["Academic Calendar", (s) => escapeHtml(s.academic_calendar || "—")],
            ["Notable Alumni", (s) => (s.alumni && s.alumni.length) ? s.alumni.map((a) => `${escapeHtml(a.name)} <span class="text-muted">(${escapeHtml(a.attended)})</span>`).join("<br>") : "—"],
            ["Official Website", (s) => s.website ? `<a class="inline-link" href="${escapeHtml(s.website)}" rel="noopener">${escapeHtml(s.website.replace(/^https?:\/\//, ""))}</a>` : `<a class="inline-link" href="/submit-school/?claim=${escapeHtml(s.slug)}&country=${escapeHtml(s.country)}">Add Website</a>`],
            ["Phone No.", (s) => s.phone ? escapeHtml(s.phone) : "Pending verification"],
            ["Email ID", (s) => s.email ? escapeHtml(s.email) : "Pending verification"],
          ];
          const baseHtml = rows.map(([lbl, fn]) => `<tr><th>${lbl}</th>${picked.map((s) => `<td>${fn(s)}</td>`).join("")}</tr>`).join("");
          const pillarHtml = pillars.map((p) => {
            const vals = picked.map((s) => s.scores[p.key] || 0);
            const maxVal = Math.max(...vals);
            return `<tr><th>${escapeHtml(p.name)} <span class="text-muted">(${p.max_points})</span></th>${picked.map((s) => {
              const v = s.scores[p.key] || 0;
              const win = picked.length > 1 && v === maxVal ? ' class="compare-win"' : "";
              return `<td${win}>${v}/${p.max_points}</td>`;
            }).join("")}</tr>`;
          }).join("");
          out.innerHTML = `<table class="rank-table"><thead><tr><th>Metric</th>${headCells}</tr></thead><tbody>${baseHtml}${pillarHtml}</tbody></table>`;
        };
        selects.forEach((s) => s.addEventListener("change", renderMatrix));
        cmpPage.querySelectorAll("[data-compare-preset]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const ps = btn.getAttribute("data-compare-preset").split(",");
            selects.forEach((sel, i) => { sel.value = ps[i] || ""; });
            renderMatrix();
          });
        });
        shareBtn?.addEventListener("click", async () => {
          const slugs = selects.map((s) => s.value).filter(Boolean).join(",");
          const url = `${window.location.origin}/compare/?schools=${encodeURIComponent(slugs)}`;
          try { await navigator.clipboard.writeText(url); shareBtn.textContent = "Copied Link!"; setTimeout(() => { shareBtn.textContent = "Copy Shareable Compare Link"; }, 1800); } catch {}
        });
        renderMatrix();
      });
  }

  // 12. Global School Matchmaker Quiz (/finder/)
  const fqRoot = document.querySelector("[data-finder-quiz]");
  if (fqRoot) {
    const fReg = fqRoot.querySelector("#fq-region");
    const fCurr = fqRoot.querySelector("#fq-curr");
    const fType = fqRoot.querySelector("#fq-type");
    const fPrio = fqRoot.querySelector("#fq-priority");
    const fCount = fqRoot.querySelector("[data-fq-count]");
    const fRes = fqRoot.querySelector("[data-fq-results]");
    fetch("/api/v1/schools.json")
      .then((r) => r.json())
      .then((d) => {
        const all = d.schools || [];
        const runQuiz = () => {
          const reg = fReg.value;
          const curr = fCurr.value.toLowerCase();
          const typ = fType.value;
          const prio = fPrio.value;
          const scored = all
            .filter((s) => {
              if (reg !== "all" && s.region !== reg) return false;
              if (curr !== "all" && !s.curriculum.some((c) => c.toLowerCase().includes(curr))) return false;
              if (typ !== "all" && !s.school_type.toLowerCase().includes(typ)) return false;
              return true;
            })
            .map((s) => {
              const pBonus = (s.scores[prio] || 0) * 1.8;
              return { s, match: s.total_score + pBonus };
            })
            .sort((a, b) => b.match - a.match)
            .slice(0, 12);
          fCount.textContent = `Top ${scored.length} matching schools (${all.length} evaluated)`;
          if (scored.length === 0) {
            fRes.innerHTML = '<p class="text-muted">No schools match this exact combination—try broadening Region or Format.</p>';
            return;
          }
          fRes.innerHTML = scored.map(({ s }) => {
            const siteHost = (s.website || "").replace(/^https?:\/\//, "").replace(/\/$/, "");
            return `<article class="school-card school-card-visual"><a class="school-card-media" href="${escapeHtml(s.path)}"><img src="${escapeHtml(s.image)}" alt="${escapeHtml(s.image_alt)}" width="800" height="500" loading="lazy"><span class="rank-pill">#${s.world_rank}</span><span class="verify-pill ${s.website ? "is-verified" : "is-claim"}">${s.website ? "Verified Website" : "Open Claim"}</span></a><div class="school-card-body"><h3><a href="${escapeHtml(s.path)}">${escapeHtml(s.name)}</a></h3><p>${escapeHtml(s.summary.slice(0, 110))}…</p><div class="tag-list">${s.curriculum.slice(0, 3).map((c) => `<span class="tag">${escapeHtml(c)}</span>`).join("")}</div><div class="card-contact-strip">${siteHost ? `<a class="contact-chip" href="${escapeHtml(s.website)}" rel="noopener">${escapeHtml(siteHost)}</a>` : ""}${s.phone ? `<a class="contact-chip" href="tel:${escapeHtml(s.phone.replace(/\s+/g, ""))}">${escapeHtml(s.phone)}</a>` : ""}</div><div class="school-card-foot"><span>${escapeHtml(s.city)}, ${escapeHtml(s.country_name)}</span><div class="d-flex align-items-center gap-2"><button type="button" class="compare-btn" data-compare-btn data-c-slug="${escapeHtml(s.slug)}" data-c-name="${escapeHtml(s.name)}" data-c-country="${escapeHtml(s.country)}" data-c-rank="${s.world_rank}">+ Compare</button><strong class="score-cell">${s.total_score}/100</strong></div></div></div></article>`;
          }).join("");
          syncCompareButtons();
        };
        [fReg, fCurr, fType, fPrio].forEach((el) => el.addEventListener("change", runQuiz));
        runQuiz();
      });
  }

  // 13. Community & Alumni Reviews (Live D1 GET/POST /api/reviews)
  const revRoot = document.querySelector("[data-reviews-root]");
  if (revRoot) {
    const rCountry = revRoot.getAttribute("data-r-country");
    const rSlug = revRoot.getAttribute("data-r-slug");
    const listEl = revRoot.querySelector("[data-reviews-list]");
    const formEl = revRoot.querySelector("[data-review-form]");
    const statusEl = revRoot.querySelector("[data-review-status]");

    const loadReviews = async () => {
      try {
        const res = await fetch(`/api/reviews?country=${encodeURIComponent(rCountry)}&slug=${encodeURIComponent(rSlug)}`);
        if (!res.ok) throw new Error("offline");
        const d = await res.json();
        if (!d.reviews || d.reviews.length === 0) {
          listEl.innerHTML = '<div class="review-card"><p class="mb-0 text-muted small">No community reviews yet. Be the first parent, alumni, or educator to share verified feedback.</p></div>';
          return;
        }
        listEl.innerHTML = d.reviews.map((rv) => `<article class="review-card"><div class="d-flex justify-content-between align-items-center mb-1"><strong>${escapeHtml(rv.reviewer_name)} <span class="badge badge-leader">${escapeHtml(rv.reviewer_role)}</span></strong><span class="review-stars">${"★".repeat(rv.rating_overall)}${"☆".repeat(5 - rv.rating_overall)}</span></div><p class="mb-1 small">${escapeHtml(rv.comment)}</p><span class="text-muted" style="font-size:0.76rem;">Academics ${rv.rating_academics}/5 · ${escapeHtml((rv.created_at || "").slice(0, 10))}</span></article>`).join("");
      } catch {
        listEl.innerHTML = '<div class="review-card"><p class="mb-0 text-muted small">Community reviews load live on production (schoolopedia.com).</p></div>';
      }
    };
    loadReviews();

    let challengeToken = "";
    let formLoadedAt = Date.now();
    let keystrokes = 0;

    const ensureChallenge = async () => {
      if (challengeToken) return challengeToken;
      try {
        const res = await fetch("/api/reviews/challenge");
        const d = await res.json();
        if (res.ok && d.token) {
          challengeToken = d.token;
        }
      } catch {}
      return challengeToken;
    };

    formEl?.addEventListener("focusin", () => { ensureChallenge(); }, { once: true });
    formEl?.addEventListener("input", () => { keystrokes += 1; });

    formEl?.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (
        formEl.querySelector('[name="website_hp"]')?.value ||
        formEl.querySelector('[name="company_url"]')?.value ||
        formEl.querySelector('[name="fax_number"]')?.value
      ) return;
      if (!formEl.checkValidity()) { formEl.reportValidity(); return; }
      await ensureChallenge();
      const payload = {
        school_country: rCountry,
        school_slug: rSlug,
        reviewer_name: formEl.querySelector("#rv-name").value.trim(),
        reviewer_role: formEl.querySelector("#rv-role").value,
        rating_overall: Number(formEl.querySelector("#rv-overall").value),
        rating_academics: Number(formEl.querySelector("#rv-academics").value),
        comment: formEl.querySelector("#rv-comment").value.trim(),
        challenge_token: challengeToken,
        client_signals: {
          dwell_ms: Date.now() - formLoadedAt,
          keystrokes,
          webdriver: Boolean(navigator.webdriver),
        },
      };
      try {
        const res = await fetch("/api/reviews", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
        const d = await res.json();
        if (!res.ok || !d.ok) {
          statusEl.className = "form-status is-error";
          statusEl.textContent = d.error || "Review could not be submitted.";
        } else {
          statusEl.className = "form-status is-success";
          statusEl.textContent = d.message || "Review queued for moderation!";
          challengeToken = "";
          keystrokes = 0;
          formEl.reset();
        }
      } catch {
        statusEl.className = "form-status is-error";
        statusEl.textContent = "Reviews require live schoolopedia.com connectivity.";
      }
      statusEl.style.display = "block";
    });
  }

  // 13b. Live Community & Alumni Endorsements (GET/POST /api/endorse)
  const endRoot = document.querySelector("[data-endorse-root]");
  if (endRoot) {
    const eCountry = endRoot.getAttribute("data-e-country");
    const eSlug = endRoot.getAttribute("data-e-slug");
    const eName = endRoot.getAttribute("data-e-name") || "this school";
    const totalEl = endRoot.querySelector("[data-endorse-total]");
    const brkEl = endRoot.querySelector("[data-endorse-breakdown]");
    const msgEl = endRoot.querySelector("[data-endorse-msg]");
    const paintCounts = (d) => {
      const t = Number(d?.total_vouches || 0);
      if (totalEl) totalEl.textContent = `${t} ${t === 1 ? "vouch" : "vouches"}`;
      if (brkEl) {
        brkEl.textContent = t > 0
          ? `${d.alumni_vouches || 0} Alumni · ${d.parent_vouches || 0} Parents · ${d.student_vouches || 0} Students`
          : "Be the first alumni, parent, or supporter to vouch";
      }
    };
    fetch(`/api/endorse?country=${encodeURIComponent(eCountry)}&slug=${encodeURIComponent(eSlug)}`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d && d.ok) paintCounts(d); })
      .catch(() => {});

    endRoot.addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-endorse-btn]");
      if (!btn) return;
      const role = btn.getAttribute("data-endorse-btn");
      btn.disabled = true;
      try {
        const res = await fetch("/api/endorse", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ school_country: eCountry, school_slug: eSlug, role, webdriver: Boolean(navigator.webdriver) }),
        });
        const d = await res.json();
        if (res.ok && d.ok) {
          paintCounts(d);
          if (msgEl) {
            msgEl.style.display = "block";
            msgEl.style.color = "var(--brand)";
            const waText = encodeURIComponent(`I just vouched for ${eName} on Schoolopedia! Support our school's global profile: ${window.location.href}`);
            msgEl.innerHTML = `Vouch recorded! <a class="inline-link" target="_blank" rel="noopener noreferrer" href="https://wa.me/?text=${waText}">Share with alumni / parents &rarr;</a>`;
          }
        } else if (msgEl) {
          msgEl.style.display = "block";
          msgEl.style.color = "var(--ink-muted)";
          msgEl.textContent = d.error || "Unable to record vouch right now.";
        }
      } catch {
        if (msgEl) {
          msgEl.style.display = "block";
          msgEl.style.color = "var(--ink-muted)";
          msgEl.textContent = "Vouches work on live schoolopedia.com.";
        }
      } finally {
        btn.disabled = false;
      }
    });
  }

  // 13c. Live Campus Photo Preview on /submit-school/
  const imgUrlInput = document.querySelector("#s-image-url");
  const imgPrevWrap = document.querySelector("[data-img-preview]");
  if (imgUrlInput && imgPrevWrap) {
    const imgEl = imgPrevWrap.querySelector("img");
    imgUrlInput.addEventListener("input", () => {
      const val = imgUrlInput.value.trim();
      if (/^https:\/\/.+/i.test(val)) {
        imgEl.onload = () => { imgPrevWrap.style.display = "block"; };
        imgEl.onerror = () => { imgPrevWrap.style.display = "none"; };
        imgEl.src = val;
      } else {
        imgPrevWrap.style.display = "none";
      }
    });
  }

  // 13d. Live Community Pride Leaderboard (/)
  const vouchBoard = document.querySelector("[data-vouch-leaderboard]");
  if (vouchBoard) {
    Promise.all([
      fetch("/api/endorse/top").then((r) => (r.ok ? r.json() : { leaders: [] })).catch(() => ({ leaders: [] })),
      fetch("/api/v1/alumni.json").then((r) => (r.ok ? r.json() : { alumni: [] })).catch(() => ({ alumni: [] })),
      fetch("/api/v1/search-index.json").then((r) => (r.ok ? r.json() : [])).catch(() => []),
    ]).then(([vData, aData, sIndex]) => {
      const leaders = vData?.leaders || [];
      if (leaders.length > 0) {
        const bySlug = new Map();
        for (const item of (sIndex || [])) {
          if (item.url && String(item.kind || "").startsWith("#")) {
            const slug = item.url.split("/").filter(Boolean).pop();
            if (slug) bySlug.set(slug, item);
          }
        }
        vouchBoard.innerHTML = leaders.slice(0, 6).map((it, idx) => {
          const hit = bySlug.get(it.school_slug);
          const title = hit ? hit.name : it.school_slug.replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
          const href = hit ? hit.url : `/schools/?q=${encodeURIComponent(it.school_slug.replace(/-/g, " "))}`;
          return `<div class="campus-row"><div><strong>#${idx + 1} <a href="${escapeHtml(href)}">${escapeHtml(title)}</a></strong><div class="campus-loc">${escapeHtml(it.school_country.toUpperCase())} · ${it.alumni_vouches} Alumni · ${it.parent_vouches} Parents</div></div><span class="badge badge-pinnacle">${it.total_vouches} Vouches</span></div>`;
        }).join("");
      } else {
        const featured = (aData?.alumni || []).slice(0, 6);
        vouchBoard.innerHTML = featured.map((a) => `<div class="campus-row"><div class="alumni-person-cell"><img class="alumni-thumb" src="${escapeHtml(a.image)}" alt="${escapeHtml(a.person)}" width="40" height="40" loading="lazy"><div><strong><a href="${escapeHtml(a.url)}">${escapeHtml(a.school)}</a></strong><div class="campus-loc">Notable Alumni: ${escapeHtml(a.person)} (${escapeHtml(a.attended)})</div></div></div><a class="compare-btn" href="${escapeHtml(a.url)}">Vouch &rarr;</a></div>`).join("");
      }
    });
  }

  // 13e. Interactive Global Alumni Challenge Quiz (/alumni/)
  const quizRoot = document.querySelector("[data-alumni-quiz]");
  if (quizRoot) {
    const qBody = quizRoot.querySelector("[data-quiz-body]");
    const qProg = quizRoot.querySelector("[data-quiz-progress]");
    const rowItems = Array.from(document.querySelectorAll("tr[data-school-item]"));
    const pool = rowItems.map((tr) => ({
      person: tr.querySelector("strong")?.textContent?.trim() || "",
      attended: tr.cells[1]?.textContent?.trim() || "",
      school: tr.querySelector(".school-name-link")?.textContent?.trim() || "",
      url: tr.querySelector(".school-name-link")?.getAttribute("href") || "/",
    })).filter((x) => x.person && x.school);
    const schoolsPool = Array.from(new Set(pool.map((x) => x.school)));
    if (pool.length >= 5 && schoolsPool.length >= 4) {
      const qs = [...pool].sort(() => 0.5 - Math.random()).slice(0, 5);
      let idx = 0;
      let score = 0;
      const renderQ = () => {
        if (idx >= qs.length) {
          qProg.textContent = `Completed · Score ${score} / ${qs.length}`;
          const shareMsg = `I scored ${score}/${qs.length} on the Schoolopedia Global Alumni IQ Challenge! Test yourself: ${window.location.href}`;
          qBody.innerHTML = `<p class="mb-2">You matched <strong>${score} of ${qs.length}</strong> notable alumni to their schools.</p><div class="share-row"><button type="button" class="btn btn-primary btn-sm" data-quiz-restart>Play Again</button><a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" href="https://wa.me/?text=${encodeURIComponent(shareMsg)}">Share Score WhatsApp</a><a class="btn btn-outline btn-sm" target="_blank" rel="noopener noreferrer" href="https://twitter.com/intent/tweet?text=${encodeURIComponent(shareMsg)}">Share X</a></div>`;
          return;
        }
        const cur = qs[idx];
        qProg.textContent = `Question ${idx + 1} / ${qs.length} · Score ${score}`;
        const distractors = schoolsPool.filter((s) => s !== cur.school).sort(() => 0.5 - Math.random()).slice(0, 3);
        const choices = [cur.school, ...distractors].sort(() => 0.5 - Math.random());
        qBody.innerHTML = `<p class="fw-semibold mb-2">Which school did <strong>${escapeHtml(cur.person)}</strong> attend (${escapeHtml(cur.attended)})?</p><div class="quiz-choices">${choices.map((ch) => `<button type="button" class="quiz-choice" data-quiz-opt="${escapeHtml(ch)}">${escapeHtml(ch)}</button>`).join("")}</div><div class="small mt-2" data-quiz-feedback></div>`;
      };
      quizRoot.addEventListener("click", (e) => {
        if (e.target.closest("[data-quiz-restart]")) { idx = 0; score = 0; renderQ(); return; }
        const opt = e.target.closest("[data-quiz-opt]");
        if (!opt || qBody.dataset.locked === "1") return;
        qBody.dataset.locked = "1";
        const cur = qs[idx];
        const picked = opt.getAttribute("data-quiz-opt");
        const correct = picked === cur.school;
        if (correct) score += 1;
        opt.classList.add(correct ? "is-right" : "is-wrong");
        const fb = qBody.querySelector("[data-quiz-feedback]");
        if (fb) fb.innerHTML = `${correct ? "Correct!" : `Correct answer: <strong>${escapeHtml(cur.school)}</strong>.`} <a class="inline-link" href="${escapeHtml(cur.url)}">View profile &rarr;</a>`;
        setTimeout(() => { qBody.dataset.locked = "0"; idx += 1; renderQ(); }, 1350);
      });
      renderQ();
    }
  }

  // 14. Client-side Branded Social Share Card PNG Generator (1200x630 Canvas)
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-download-share-card]");
    if (!btn) return;
    const title = btn.getAttribute("data-sc-title") || "Schoolopedia";
    const sub = btn.getAttribute("data-sc-sub") || "";
    const badge = btn.getAttribute("data-sc-badge") || "SCHOOLOPEDIA · 2026";
    const score = btn.getAttribute("data-sc-score") || "";
    const urlLabel = btn.getAttribute("data-sc-url") || "schoolopedia.com";
    const fileName = btn.getAttribute("data-sc-file") || "schoolopedia-card.png";

    const canvas = document.createElement("canvas");
    canvas.width = 1200;
    canvas.height = 630;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const grad = ctx.createLinearGradient(0, 0, 1200, 630);
    grad.addColorStop(0, "#0B1815");
    grad.addColorStop(1, "#16352C");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 1200, 630);

    ctx.strokeStyle = "rgba(227, 184, 97, 0.55)";
    ctx.lineWidth = 4;
    ctx.strokeRect(28, 28, 1144, 574);
    ctx.strokeStyle = "rgba(76, 212, 160, 0.25)";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(42, 42, 1116, 546);

    ctx.fillStyle = "#4CD4A0";
    ctx.font = "700 22px system-ui, -apple-system, Segoe UI, sans-serif";
    ctx.fillText(badge, 84, 118);

    if (score) {
      ctx.fillStyle = "#E3B861";
      ctx.textAlign = "right";
      ctx.font = "700 42px Georgia, serif";
      ctx.fillText(score, 1116, 126);
      ctx.textAlign = "left";
    }

    ctx.fillStyle = "#F4F1EA";
    ctx.font = "600 54px Georgia, serif";
    const words = title.split(/\s+/);
    let line = "";
    let y = 240;
    let lines = 0;
    for (const w of words) {
      const test = line ? `${line} ${w}` : w;
      if (ctx.measureText(test).width > 1020 && line) {
        ctx.fillText(line, 84, y);
        line = w;
        y += 66;
        lines += 1;
        if (lines >= 2) break;
      } else {
        line = test;
      }
    }
    if (line && lines < 3) {
      ctx.fillText(line.slice(0, 52), 84, y);
      y += 62;
    }

    ctx.fillStyle = "#C9D5CF";
    ctx.font = "400 28px system-ui, -apple-system, Segoe UI, sans-serif";
    ctx.fillText(sub.slice(0, 72), 84, Math.max(y + 16, 370));

    ctx.strokeStyle = "rgba(244, 241, 234, 0.2)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(84, 495);
    ctx.lineTo(1116, 495);
    ctx.stroke();

    ctx.fillStyle = "#F4F1EA";
    ctx.font = "700 26px Georgia, serif";
    ctx.fillText("Schoolopedia", 84, 546);
    ctx.fillStyle = "#4CD4A0";
    ctx.font = "500 22px system-ui, -apple-system, Segoe UI, sans-serif";
    ctx.fillText(urlLabel.slice(0, 58), 280, 546);

    canvas.toBlob((blob) => {
      if (!blob) return;
      const dl = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = dl;
      a.download = fileName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.setTimeout(() => URL.revokeObjectURL(dl), 1500);
    }, "image/png");
  });

  // 15. Viral Head-to-Head School Rank Battle (/battle/)
  const battleRoot = document.querySelector("[data-battle-root]");
  if (battleRoot) {
    let pool = [];
    try { pool = JSON.parse(battleRoot.getAttribute("data-battle-seed") || "[]"); } catch {}
    const arena = battleRoot.querySelector("[data-battle-arena]");
    const fb = battleRoot.querySelector("[data-battle-feedback]");
    const nextBtn = battleRoot.querySelector("[data-battle-next]");
    const streakEl = battleRoot.querySelector("[data-battle-streak]");
    const bestEl = battleRoot.querySelector("[data-battle-best]");
    const roundEl = battleRoot.querySelector("[data-battle-round]");
    const waEl = battleRoot.querySelector("[data-battle-wa]");
    const xEl = battleRoot.querySelector("[data-battle-x]");
    const copyBtn = battleRoot.querySelector("[data-battle-share-copy]");

    let streak = 0;
    let round = 1;
    let best = Number(localStorage.getItem("schoolopedia_battle_best") || 0);
    let currentPair = [];

    const syncHud = () => {
      if (streakEl) streakEl.textContent = `Streak: ${streak}`;
      if (bestEl) bestEl.textContent = `Best: ${best}`;
      if (roundEl) roundEl.textContent = `Round ${round}`;
      const msg = `I reached a ${best}-school winning streak on the Schoolopedia Rank Battle! Can you beat me? https://schoolopedia.com/battle/`;
      if (waEl) waEl.href = `https://wa.me/?text=${encodeURIComponent(msg)}`;
      if (xEl) xEl.href = `https://twitter.com/intent/tweet?text=${encodeURIComponent(msg)}`;
    };

    const pickPair = () => {
      if (pool.length < 2) return [];
      const aIdx = Math.floor(Math.random() * pool.length);
      let bIdx = Math.floor(Math.random() * pool.length);
      let guard = 0;
      while ((bIdx === aIdx || pool[aIdx].rank === pool[bIdx].rank) && guard < 25) {
        bIdx = Math.floor(Math.random() * pool.length);
        guard += 1;
      }
      return [pool[aIdx], pool[bIdx]];
    };

    const renderRound = () => {
      if (!arena) return;
      currentPair = pickPair();
      if (currentPair.length < 2) return;
      if (fb) fb.style.display = "none";
      if (nextBtn) nextBtn.style.display = "none";
      arena.innerHTML = currentPair.map((s, idx) => `
        <button type="button" class="battle-card" data-battle-pick="${idx}">
          <img src="${escapeHtml(s.img)}" alt="${escapeHtml(s.name)}" width="400" height="220" loading="eager">
          <div class="battle-card-body">
            <span class="eyebrow mb-0">${escapeHtml(s.country)} · ${escapeHtml(s.type)}</span>
            <span class="battle-card-title">${escapeHtml(s.name)}</span>
            <span class="small text-muted">${escapeHtml(s.city)}</span>
            <span class="battle-score-reveal" data-battle-reveal="${idx}" style="display:none;"></span>
          </div>
        </button>
      `).join("");
      syncHud();
    };

    arena?.addEventListener("click", (e) => {
      const card = e.target.closest("[data-battle-pick]");
      if (!card || card.disabled) return;
      const picked = Number(card.getAttribute("data-battle-pick"));
      const winnerIdx = currentPair[0].rank < currentPair[1].rank ? 0 : 1;
      const cards = arena.querySelectorAll(".battle-card");
      cards.forEach((c, idx) => {
        c.disabled = true;
        c.classList.add(idx === winnerIdx ? "is-winner" : "is-loser");
        const rev = c.querySelector(`[data-battle-reveal="${idx}"]`);
        if (rev) {
          rev.style.display = "block";
          rev.textContent = `World Rank #${currentPair[idx].rank} · ${currentPair[idx].score}/100`;
        }
      });
      const won = picked === winnerIdx;
      if (won) {
        streak += 1;
        if (streak > best) {
          best = streak;
          localStorage.setItem("schoolopedia_battle_best", String(best));
        }
      } else {
        streak = 0;
      }
      if (fb) {
        fb.style.display = "block";
        const w = currentPair[winnerIdx];
        const l = currentPair[1 - winnerIdx];
        fb.innerHTML = `<strong>${won ? "Correct!" : "Close call!"}</strong> ${escapeHtml(w.name)} (#${w.rank}, ${w.score}/100) edges ${escapeHtml(l.name)} (#${l.rank}, ${l.score}/100). <div class="mt-2 d-flex justify-content-center gap-3 flex-wrap small"><a class="inline-link" href="${escapeHtml(w.path)}">Inspect ${escapeHtml(w.name)} &rarr;</a><a class="inline-link" href="${escapeHtml(l.path)}">Inspect ${escapeHtml(l.name)} &rarr;</a></div>`;
      }
      if (nextBtn) nextBtn.style.display = "inline-flex";
      syncHud();
    });

    nextBtn?.addEventListener("click", () => { round += 1; renderRound(); });
    copyBtn?.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText("https://schoolopedia.com/battle/");
        const prev = copyBtn.textContent;
        copyBtn.textContent = "Link Copied!";
        window.setTimeout(() => { copyBtn.textContent = prev; }, 1600);
      } catch {}
    });

    syncHud();
    renderRound();
  }

  // 16. Privacy-First Lite YouTube Facade (loads youtube-nocookie iframe only on click)
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-yt-id]");
    if (!btn) return;
    const ytId = (btn.getAttribute("data-yt-id") || "").trim();
    if (!/^[A-Za-z0-9_-]{11}$/.test(ytId)) return;
    const title = btn.getAttribute("data-yt-title") || "School campus video";
    const wrap = document.createElement("div");
    wrap.className = "yt-lite";
    const iframe = document.createElement("iframe");
    iframe.className = "yt-lite-iframe";
    iframe.src = `https://www.youtube-nocookie.com/embed/${ytId}?autoplay=1&rel=0`;
    iframe.title = title;
    iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
    iframe.allowFullscreen = true;
    wrap.appendChild(iframe);
    btn.replaceWith(wrap);
  });

  // 16b. Live Dynamic Rankings Hydration (/ranking-updates/ & homepage ribbon)
  const liveRankRoot = document.querySelector("[data-rankings-live-root]");
  const liveRankRibbon = document.querySelector("[data-rankings-ribbon]");
  if (liveRankRoot || liveRankRibbon) {
    fetch("/api/v1/rankings/live")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (!d || !d.ok) return;
        const statusEl = document.querySelector("[data-rankings-live-status]");
        if (statusEl) {
          const runNote = d.latest_run ? ` Last automated edge run: ${d.latest_run.run_type} (${d.latest_run.ran_at.slice(0, 10)}, ${d.latest_run.signals_found} signals).` : "";
          statusEl.textContent = `Live Cloudflare D1 feed active. Next monthly re-rank: ${d.next_monthly_rerank || "1st of next month"}.${runNote}`;
        }
        const sigWrap = document.querySelector("[data-rankings-signals]");
        if (sigWrap && Array.isArray(d.recent_signals) && d.recent_signals.length > 0) {
          sigWrap.innerHTML = d.recent_signals.slice(0, 18).map((sg) => {
            const isPos = sg.sentiment === "positive";
            const urlSafe = safeHttpUrl(sg.article_url || sg.url || "#");
            const schoolPath = safeHttpUrl(sg.path || "/");
            const deltaNum = Number(sg.delta || 0);
            return `<article class="news-signal-card">
              <div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-1">
                <span class="sentiment-chip ${isPos ? "is-pos" : "is-neg"}">${escapeHtml(isPos ? "Positive" : "Negative")} (${deltaNum >= 0 ? "+" : ""}${deltaNum.toFixed(2)})</span>
                <span class="small text-muted">${escapeHtml(sg.source_name || sg.source || "Google News")}</span>
              </div>
              <h3 style="font-size:1rem;margin:0.2rem 0 0.35rem;"><a class="inline-link" href="${escapeHtml(urlSafe)}" rel="noopener noreferrer">${escapeHtml(sg.headline || "")}</a></h3>
              <div class="small text-muted">School: <a class="inline-link" href="${escapeHtml(schoolPath)}">${escapeHtml(sg.school || sg.school_slug || "")}</a></div>
            </article>`;
          }).join("");
        }
      })
      .catch(() => {});
  }

  // 16c. /cities/ Search & Region Filter
  const citiesRoot = document.querySelector("[data-cities-root]");
  if (citiesRoot) {
    const cSearch = citiesRoot.querySelector("[data-cities-search]");
    const cBtns = [...citiesRoot.querySelectorAll("[data-city-region]")];
    const cCount = citiesRoot.querySelector("[data-cities-count]");
    let cFilter = "all";
    const applyCityFilters = () => {
      const q = (cSearch?.value || "").trim().toLowerCase();
      let shownRows = 0;
      citiesRoot.querySelectorAll("[data-city-card]").forEach((el) => {
        const regOk = cFilter === "all" || cFilter === "top10" || (cFilter === "top100" ? el.dataset.top100 === "1" : el.dataset.region === cFilter);
        const qOk = !q || (el.dataset.search || "").toLowerCase().includes(q);
        el.style.display = regOk && qOk ? "" : "none";
      });
      citiesRoot.querySelectorAll("[data-city-row]").forEach((el) => {
        const regOk = cFilter === "all" || (cFilter === "top10" ? el.dataset.top10 === "1" : (cFilter === "top100" ? el.dataset.top100 === "1" : el.dataset.region === cFilter));
        const qOk = !q || (el.dataset.search || "").toLowerCase().includes(q);
        const vis = regOk && qOk;
        el.style.display = vis ? "" : "none";
        if (vis) shownRows += 1;
      });
      if (cCount) cCount.textContent = `Showing ${shownRows} matching ${shownRows === 1 ? "city" : "cities"}`;
    };
    cBtns.forEach((b) => {
      b.addEventListener("click", () => {
        cFilter = b.dataset.cityRegion || "all";
        cBtns.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        applyCityFilters();
      });
    });
    cSearch?.addEventListener("input", applyCityFilters);
  }

  // 17. MotionSites.ai & ReactBits.dev Inspired Compositor-Only Polish
  const prefersReduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  // 17a. Scroll Progress Rail (transform: scaleX only; auto-created if HTML predates rebuild)
  let progressBar = document.querySelector(".scroll-progress-bar");
  if (!progressBar && !prefersReduced && document.body) {
    progressBar = document.createElement("div");
    progressBar.className = "scroll-progress-bar";
    progressBar.setAttribute("aria-hidden", "true");
    document.body.prepend(progressBar);
  }
  if (progressBar && !prefersReduced) {
    let rafId = 0;
    const updateProgress = () => {
      rafId = 0;
      const docH = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const pct = Math.max(0, Math.min(1, window.scrollY / docH));
      progressBar.style.transform = `scaleX(${pct.toFixed(4)})`;
    };
    window.addEventListener("scroll", () => {
      if (!rafId) rafId = window.requestAnimationFrame(updateProgress);
    }, { passive: true });
    updateProgress();
  }

  // 17b. Pause Aurora animation off-screen / hidden tab (GPU budget hygiene)
  const heroShowcase = document.querySelector(".hero-showcase");
  if (heroShowcase && !prefersReduced) {
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver((entries) => {
        heroShowcase.classList.toggle("is-paused", !entries[0].isIntersecting || document.hidden);
      }, { threshold: 0.01 });
      io.observe(heroShowcase);
    }
    document.addEventListener("visibilitychange", () => {
      heroShowcase.classList.toggle("is-paused", document.hidden);
    });
  }

  // 17c. Pointer Spotlight Tracking (--mx / --my) on Editorial Cards
  if (finePointer && !prefersReduced) {
    document.addEventListener("pointermove", (e) => {
      const card = e.target.closest(".showcase-card, .school-card-visual, .hub-feature-card, .guide-card, .region-panel, .hero-folio");
      if (!card) return;
      const r = card.getBoundingClientRect();
      card.style.setProperty("--mx", `${((e.clientX - r.left) / Math.max(1, r.width)) * 100}%`);
      card.style.setProperty("--my", `${((e.clientY - r.top) / Math.max(1, r.height)) * 100}%`);
    }, { passive: true });
  }

  // 17d. Hero Folio Interactive 3D Tilt (ReactBits-inspired, fine pointer only)
  const heroFolio = document.querySelector(".hero-showcase .hero-folio");
  if (heroFolio && finePointer && !prefersReduced) {
    heroFolio.addEventListener("pointermove", (e) => {
      const r = heroFolio.getBoundingClientRect();
      const px = (e.clientX - r.left) / Math.max(1, r.width) - 0.5;
      const py = (e.clientY - r.top) / Math.max(1, r.height) - 0.5;
      heroFolio.style.setProperty("--rx", `${(-py * 5).toFixed(2)}deg`);
      heroFolio.style.setProperty("--ry", `${(px * 6).toFixed(2)}deg`);
    }, { passive: true });
    heroFolio.addEventListener("pointerleave", () => {
      heroFolio.style.setProperty("--rx", "0deg");
      heroFolio.style.setProperty("--ry", "0deg");
    });
  }

  // 17e. Subtle Scroll-Linked Hero Backdrop Parallax (GPU-only transform)
  const heroBgImg = document.querySelector(".hero-bg-img");
  if (heroBgImg && heroShowcase && !prefersReduced) {
    let pTick = false;
    window.addEventListener("scroll", () => {
      if (pTick) return;
      pTick = true;
      requestAnimationFrame(() => {
        const y = Math.min(heroShowcase.offsetHeight, window.scrollY || 0);
        heroBgImg.style.transform = `translate3d(0, ${(y * 0.14).toFixed(1)}px, 0) scale(1.04)`;
        pTick = false;
      });
    }, { passive: true });
  }

  // 17f. Progressive-Enhancement Scroll Reveal (SSR remains opacity: 1 always)
  if (!prefersReduced && "IntersectionObserver" in window) {
    const revealEls = Array.from(document.querySelectorAll("[data-reveal]"));
    if (revealEls.length) {
      document.documentElement.classList.add("motion-ready");
      const vh = window.innerHeight || 800;
      const ro = new IntersectionObserver((entries) => {
        for (const en of entries) {
          if (en.isIntersecting) {
            en.target.classList.remove("will-reveal");
            en.target.classList.add("is-in");
            ro.unobserve(en.target);
          }
        }
      }, { threshold: 0.08, rootMargin: "0px 0px -30px 0px" });
      for (const el of revealEls) {
        if (el.getBoundingClientRect().top > vh * 0.94) {
          el.classList.add("will-reveal");
          ro.observe(el);
        } else {
          el.classList.add("is-in");
        }
      }
      // Safety net so nothing can ever stay hidden on weird mobile scroll jumps
      setTimeout(() => {
        for (const el of revealEls) {
          el.classList.remove("will-reveal");
          el.classList.add("is-in");
        }
      }, 2800);
    }
  }

  // 14. WebMCP Registration (Multi-Tool AI Browser Agent Discovery)
  if (navigator.modelContext && typeof navigator.modelContext.registerTool === "function") {
    const tools = [
      {
        name: "search_schools",
        description: "Search indexed schools, cities, countries, curricula, and multi-campus networks on Schoolopedia.",
        inputSchema: { type: "object", properties: { query: { type: "string" } }, required: ["query"] },
        execute: async ({ query }) => {
          const res = await fetch(`/api/v1/query?q=${encodeURIComponent(String(query || ""))}&limit=10`);
          if (res.ok) return res.json();
          const data = await loadSearchIndex();
          const q = String(query || "").toLowerCase();
          return { results: data.filter((x) => `${x.name} ${x.meta} ${x.terms || ""}`.toLowerCase().includes(q)).slice(0, 10) };
        },
      },
      {
        name: "get_school_profile",
        description: "Get complete ranked details, official website/phone/email, 10-pillar scores, and notable alumni for a specific school slug or name.",
        inputSchema: { type: "object", properties: { slug_or_name: { type: "string" } }, required: ["slug_or_name"] },
        execute: async ({ slug_or_name }) => {
          const q = String(slug_or_name || "").trim().toLowerCase();
          const res = await fetch(`/api/v1/query?q=${encodeURIComponent(q)}&limit=3`);
          if (res.ok) return res.json();
          return { ok: false, results: [] };
        },
      },
      {
        name: "find_alumni_school",
        description: "Find which school a famous personality or historical figure attended, including exact documented attendance years.",
        inputSchema: { type: "object", properties: { person: { type: "string" } }, required: ["person"] },
        execute: async ({ person }) => {
          const q = String(person || "").trim().toLowerCase();
          const d = await fetch("/api/v1/alumni.json").then((r) => r.json());
          return { matches: (d.alumni || []).filter((a) => `${a.person} ${a.known_for} ${a.school}`.toLowerCase().includes(q)).slice(0, 10) };
        },
      },
      {
        name: "compare_schools",
        description: "Compare 2 to 3 schools side-by-side by slug across total score, curriculum, contacts, and 10 checklist pillars.",
        inputSchema: { type: "object", properties: { slugs: { type: "array", items: { type: "string" } } }, required: ["slugs"] },
        execute: async ({ slugs }) => {
          const wanted = (Array.isArray(slugs) ? slugs : []).map((s) => String(s).toLowerCase()).slice(0, 3);
          const d = await fetch("/api/v1/schools.json").then((r) => r.json());
          return { schools: (d.schools || []).filter((s) => wanted.includes(s.slug)) };
        },
      },
    ];
    for (const tool of tools) {
      try { navigator.modelContext.registerTool(tool); } catch {}
    }
  }
})();
