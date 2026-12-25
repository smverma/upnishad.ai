/**
 * Upnishad.ai Frontend Controller (v2.1 — Post PO/Sales/Marketing Iteration)
 * - Multilingual EN / HI / MR / GU UI, AI routing, and non-Latin-safe auth headers
 * - Progressive Google Sign-In with guest bookmark migration (zero data loss)
 * - Fair-use 429 upgrade card, quiet 👍/⚑ citation feedback & Sadhaka Plus waitlist
 * - Track-scoped 7-day progress (0% baseline), mobile drawer scroll, Web Share + WhatsApp cards
 * - Safe HTML-escaped Markdown rendering (Zero XSS)
 */
(() => {
  const LS_PREFS_KEY = "upnishad_prefs_v2";
  const LS_BOOKMARKS_KEY = "upnishad_bookmarks_v2";
  const LS_LOCAL_USER_KEY = "upnishad_local_user_v2";
  const LS_TRACKS_PROGRESS_KEY = "upnishad_tracks_progress_v2";

  const state = {
    config: { firebase: { enabled: false }, guest_daily_quota: 5, user_daily_quota: 20 },
    authenticated: false,
    authMode: "guest",
    idToken: null,
    localUser: null,
    user: null,
    prefs: {
      language: "en",
      focus: "mental_clarity",
      depth: "practical",
      corpus: "both",
      show_devanagari: true,
      onboarded: false,
    },
    urlLangOverride: null,
    welcome: null,
    dailyVerse: null,
    currentVerse: null,
    starterChips: [],
    bookmarks: [],
    tracks: [],
    tracksProgress: {}, // { [trackId]: number[] of completed days }
    quota: { used: 0, limit: 5 },
    history: [],
    firebaseAuth: null,
    isSending: false,
    hasUserAsked: false,
  };

  let draftPrefs = { ...state.prefs };

  // ------------------------------------------------------------------
  // Helpers: Safe HTML Escaping & Safe Markdown Rendering (Zero XSS!)
  // ------------------------------------------------------------------
  function escapeHtml(str) {
    return String(str || "").replace(/[&<>"']/g, (ch) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    }[ch]));
  }

  function renderSafeMarkdown(rawText) {
    const escaped = escapeHtml(rawText);
    const lines = escaped.split(/\r?\n/);
    const out = [];
    let inUl = false;
    let inOl = false;

    const closeLists = () => {
      if (inUl) { out.push("</ul>"); inUl = false; }
      if (inOl) { out.push("</ol>"); inOl = false; }
    };

    const inlineFormat = (s) =>
      s
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/\*(.+?)\*/g, "<em>$1</em>")
        .replace(/`([^`]+)`/g, "<code>$1</code>")
        .replace(/\[(BG\s+\d+\.\d+|ISHA\s+\d+|MANDUKYA\s+\d+|KATHA\s+\d+\.\d+\.\d+)\]/gi, (m, cid) => {
          const upper = cid.toUpperCase();
          return `<button type="button" class="cite-pill" data-open-verse="${upper}">[${upper}]</button>`;
        });

    for (const line of lines) {
      const trimmed = line.trim();
      if (!trimmed) {
        closeLists();
        continue;
      }
      if (/^[-*]\s+/.test(trimmed)) {
        if (inOl) { out.push("</ol>"); inOl = false; }
        if (!inUl) { out.push("<ul>"); inUl = true; }
        out.push(`<li>${inlineFormat(trimmed.replace(/^[-*]\s+/, ""))}</li>`);
      } else if (/^\d+\.\s+/.test(trimmed)) {
        if (inUl) { out.push("</ul>"); inUl = false; }
        if (!inOl) { out.push("<ol>"); inOl = true; }
        out.push(`<li>${inlineFormat(trimmed.replace(/^\d+\.\s+/, ""))}</li>`);
      } else if (/^#{1,3}\s+/.test(trimmed)) {
        closeLists();
        out.push(`<p><strong>${inlineFormat(trimmed.replace(/^#{1,3}\s+/, ""))}</strong></p>`);
      } else {
        closeLists();
        out.push(`<p>${inlineFormat(trimmed)}</p>`);
      }
    }
    closeLists();
    return out.join("");
  }

  function t(key, langOverride) {
    const code = langOverride || state.prefs.language || "en";
    const dict = (window.UPNISHAD_I18N && window.UPNISHAD_I18N[code]) || window.UPNISHAD_I18N.en;
    return dict[key] || window.UPNISHAD_I18N.en[key] || key;
  }

  function slugifyVerse(verseId) {
    return String(verseId || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.remove("hidden");
    setTimeout(() => el.classList.add("hidden"), 2800);
  }

  // Safe ISO-8859-1 header encoding so Hindi/Marathi/Gujarati names never crash fetch()
  function authHeaders() {
    const headers = { "Content-Type": "application/json" };
    if (state.idToken) {
      headers["Authorization"] = `Bearer ${state.idToken}`;
    } else if (state.localUser && state.localUser.uid) {
      headers["X-Local-User"] = [
        encodeURIComponent(state.localUser.uid),
        encodeURIComponent(state.localUser.firstName || "Seeker"),
        encodeURIComponent(state.localUser.email || ""),
      ].join("|");
    }
    return headers;
  }

  // ------------------------------------------------------------------
  // Persistence & Guest -> Auth Migration
  // ------------------------------------------------------------------
  function loadLocalState() {
    try {
      const savedPrefs = JSON.parse(localStorage.getItem(LS_PREFS_KEY) || "null");
      if (savedPrefs) state.prefs = { ...state.prefs, ...savedPrefs };
      const savedBookmarks = JSON.parse(localStorage.getItem(LS_BOOKMARKS_KEY) || "null");
      if (Array.isArray(savedBookmarks)) state.bookmarks = savedBookmarks;
      const savedLocalUser = JSON.parse(localStorage.getItem(LS_LOCAL_USER_KEY) || "null");
      if (savedLocalUser && savedLocalUser.uid) state.localUser = savedLocalUser;
      const savedTracks = JSON.parse(localStorage.getItem(LS_TRACKS_PROGRESS_KEY) || "null");
      if (savedTracks && typeof savedTracks === "object") state.tracksProgress = savedTracks;
    } catch (_) {}
  }

  function saveLocalState() {
    try {
      localStorage.setItem(LS_PREFS_KEY, JSON.stringify(state.prefs));
      localStorage.setItem(LS_BOOKMARKS_KEY, JSON.stringify(state.bookmarks));
      localStorage.setItem(LS_TRACKS_PROGRESS_KEY, JSON.stringify(state.tracksProgress));
      if (state.localUser) localStorage.setItem(LS_LOCAL_USER_KEY, JSON.stringify(state.localUser));
      else localStorage.removeItem(LS_LOCAL_USER_KEY);
    } catch (_) {}
  }

  function clearAllLocalState() {
    try {
      [LS_PREFS_KEY, LS_BOOKMARKS_KEY, LS_LOCAL_USER_KEY, LS_TRACKS_PROGRESS_KEY].forEach((k) =>
        localStorage.removeItem(k)
      );
    } catch (_) {}
  }

  // ------------------------------------------------------------------
  // Firebase Auth SDK (Dynamic Load + Auto 1-Hour JWT Token Refresh)
  // ------------------------------------------------------------------
  async function initFirebaseIfConfigured() {
    const fb = state.config.firebase;
    if (!fb || !fb.enabled) return false;
    try {
      const appMod = await import("https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js");
      const authMod = await import("https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js");
      const fbApp = appMod.initializeApp(fb);
      state.firebaseAuth = { auth: authMod.getAuth(fbApp), mod: authMod };
      return new Promise((resolve) => {
        let settled = false;
        authMod.onIdTokenChanged(state.firebaseAuth.auth, async (fbUser) => {
          state.idToken = fbUser ? await fbUser.getIdToken() : null;
          if (!fbUser) state.authenticated = false;
          if (!settled) {
            await fetchMe();
            settled = true;
            resolve(true);
          }
        });
      });
    } catch (err) {
      console.warn("Firebase Web SDK unavailable; using guest/local mode:", err);
      return false;
    }
  }

  async function refreshTokenIfNeeded() {
    if (state.firebaseAuth && state.firebaseAuth.auth.currentUser) {
      try {
        state.idToken = await state.firebaseAuth.auth.currentUser.getIdToken();
      } catch (_) {}
    }
  }

  // Lazy Cloudflare Turnstile support when TURNSTILE_SITE_KEY is configured on GCP
  let turnstileLoaded = false;
  async function getTurnstileTokenIfEnabled() {
    const siteKey = state.config.turnstile_site_key;
    if (!siteKey || state.authenticated) return null;
    if (!turnstileLoaded) {
      await new Promise((resolve) => {
        const s = document.createElement("script");
        s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
        s.async = true;
        s.onload = () => { turnstileLoaded = true; resolve(); };
        s.onerror = () => resolve();
        document.head.appendChild(s);
      });
    }
    if (!window.turnstile) return null;
    return new Promise((resolve) => {
      const host = document.createElement("div");
      host.style.display = "none";
      document.body.appendChild(host);
      const timer = setTimeout(() => { host.remove(); resolve(null); }, 4000);
      window.turnstile.render(host, {
        sitekey: siteKey,
        execution: "execute",
        callback: (token) => { clearTimeout(timer); host.remove(); resolve(token); },
        "error-callback": () => { clearTimeout(timer); host.remove(); resolve(null); },
      });
    });
  }

  async function triggerSignIn() {
    if (state.firebaseAuth) {
      const provider = new state.firebaseAuth.mod.GoogleAuthProvider();
      try {
        const res = await state.firebaseAuth.mod.signInWithPopup(state.firebaseAuth.auth, provider);
        state.idToken = await res.user.getIdToken();
        await fetchMe();
        if (!state.prefs.onboarded) openPrefsModal();
      } catch (_) {
        showToast(t("signInCancelled"));
      }
      return;
    }
    document.getElementById("local-auth-modal").classList.remove("hidden");
  }

  async function triggerSignOut() {
    if (state.firebaseAuth) {
      await state.firebaseAuth.mod.signOut(state.firebaseAuth.auth);
    }
    state.idToken = null;
    state.localUser = null;
    state.authenticated = false;
    state.user = null;
    saveLocalState();
    await fetchMe();
  }

  // ------------------------------------------------------------------
  // Backend API Calls
  // ------------------------------------------------------------------
  async function fetchConfig() {
    try {
      const res = await fetch("/api/config");
      if (res.ok) state.config = await res.json();
    } catch (_) {}
  }

  async function fetchTracks() {
    try {
      const res = await fetch("tracks.json");
      if (res.ok) state.tracks = await res.json();
    } catch (_) {}
  }

  async function migrateGuestBookmarks(serverBookmarks) {
    const serverSet = new Set(serverBookmarks || []);
    const toSync = (state.bookmarks || []).filter((id) => !serverSet.has(id));
    if (!toSync.length) return serverBookmarks || [];
    let latest = serverBookmarks || [];
    for (const vid of toSync.slice(0, 20)) {
      try {
        const res = await fetch(`/api/bookmarks/${encodeURIComponent(vid)}`, {
          method: "POST",
          headers: authHeaders(),
        });
        if (res.ok) {
          const d = await res.json();
          latest = d.bookmarks || latest;
        }
      } catch (_) {}
    }
    return latest;
  }

  async function fetchMe() {
    const hr = new Date().getHours();
    const qs = new URLSearchParams({
      lang: state.prefs.language,
      focus: state.prefs.focus,
      hour: String(hr),
    });
    try {
      const res = await fetch(`/api/me?${qs.toString()}`, { headers: authHeaders() });
      if (!res.ok) return;
      const data = await res.json();
      const wasGuest = !state.authenticated;
      state.authenticated = Boolean(data.authenticated);
      state.authMode = data.auth_mode || "guest";
      state.welcome = data.welcome;
      state.dailyVerse = data.daily_verse;
      state.starterChips = data.starter_chips || [];
      state.quota = data.quota || state.quota;

      if (state.authenticated && data.user) {
        state.user = data.user;
        const serverPrefs = data.preferences || {};
        state.prefs = { ...state.prefs, ...serverPrefs };
        if (state.urlLangOverride) state.prefs.language = state.urlLangOverride;

        // Preserve guest bookmarks on first sign-in instead of silently erasing them!
        if (wasGuest && state.bookmarks.length > 0) {
          state.bookmarks = await migrateGuestBookmarks(data.user.bookmarks || []);
        } else {
          state.bookmarks = data.user.bookmarks || [];
        }

        if (data.user.tracks_progress && typeof data.user.tracks_progress === "object") {
          state.tracksProgress = { ...state.tracksProgress, ...data.user.tracks_progress };
        }
        saveLocalState();
      }
      if (!state.currentVerse && state.dailyVerse) {
        await openVerseDrawer(state.dailyVerse.id, false, false);
      }
      renderAll();
    } catch (err) {
      console.error("Failed to fetch /api/me:", err);
    }
  }

  async function openVerseDrawer(verseId, recordProgress = true, scrollOnMobile = false) {
    try {
      const res = await fetch(`/api/verse/${encodeURIComponent(verseId)}?lang=${state.prefs.language}`);
      if (!res.ok) return;
      state.currentVerse = await res.json();
      renderVerseDrawer();
      if (scrollOnMobile && window.innerWidth <= 920) {
        const card = document.getElementById("verse-drawer-card");
        if (card) card.scrollIntoView({ behavior: "smooth", block: "start" });
      }
      if (recordProgress && state.authenticated) {
        fetch("/api/study-progress", {
          method: "POST",
          headers: authHeaders(),
          body: JSON.stringify({ verse_id: state.currentVerse.id }),
        }).catch(() => {});
      }
    } catch (_) {}
  }

  async function toggleBookmark(verseId) {
    if (state.authenticated) {
      const res = await fetch(`/api/bookmarks/${encodeURIComponent(verseId)}`, {
        method: "POST",
        headers: authHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        state.bookmarks = data.bookmarks || [];
      }
    } else {
      const idx = state.bookmarks.indexOf(verseId);
      if (idx >= 0) state.bookmarks.splice(idx, 1);
      else state.bookmarks.unshift(verseId);
      saveLocalState();
    }
    renderVerseDrawer();
    renderBookmarks();
  }

  async function sendFeedback(kind, verseId, email = "") {
    try {
      const res = await fetch("/api/feedback", {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({ kind, verse_id: verseId || null, email: email || null, language: state.prefs.language }),
      });
      if (res.ok) {
        showToast(kind === "waitlist" ? t("waitlistSuccess") : t("feedbackThanks"));
      }
    } catch (_) {
      showToast(t("saveFailed"));
    }
  }

  async function sendQuestion(text) {
    const clean = (text || "").trim();
    if (!clean || state.isSending) return;

    state.isSending = true;
    const sendBtn = document.getElementById("send-btn");
    const loading = document.getElementById("loading-bar");
    if (sendBtn) sendBtn.disabled = true;
    loading.classList.remove("hidden");

    if (!state.hasUserAsked) {
      document.getElementById("chat-history").innerHTML = "";
      state.hasUserAsked = true;
    }
    appendUserMessage(clean);

    try {
      await refreshTokenIfNeeded();
      const turnstileToken = await getTurnstileTokenIfEnabled();
      const res = await fetch("/api/ask", {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({
          question: clean,
          mode: state.prefs.depth,
          language: state.prefs.language,
          focus: state.prefs.focus,
          corpus_filter: state.prefs.corpus,
          history: state.history.slice(-2),
          turnstile_token: turnstileToken,
        }),
      });
      const data = await res.json();

      if (res.status === 429) {
        if (data.quota) state.quota = data.quota;
        appendQuotaUpgradeCard(data);
        renderQuota();
        return;
      }

      if (!res.ok) {
        appendBotMessage({
          answer: data.message || data.detail || t("connectionErr"),
          citations: [],
          meta: { source: "error" },
        });
        return;
      }

      if (data.quota) state.quota = data.quota;
      appendBotMessage(data);

      state.history.push({ question: clean, answer: (data.answer || "").slice(0, 400) });
      if (state.history.length > 3) state.history.shift();

      if (Array.isArray(data.follow_up_questions) && data.follow_up_questions.length > 0) {
        state.starterChips = data.follow_up_questions;
        renderStarterChips();
      }
      if (Array.isArray(data.citations) && data.citations.length > 0) {
        await openVerseDrawer(data.citations[0].id, true, false);
      }
      renderQuota();
    } catch (_) {
      appendBotMessage({ answer: t("connectionErr"), citations: [], meta: { source: "error" } });
    } finally {
      state.isSending = false;
      if (sendBtn) sendBtn.disabled = false;
      loading.classList.add("hidden");
    }
  }

  // ------------------------------------------------------------------
  // Rendering
  // ------------------------------------------------------------------
  function applyI18n() {
    document.documentElement.lang = state.prefs.language;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      el.textContent = t(key);
    });
    const input = document.getElementById("user-input");
    if (input) input.placeholder = t("inputPlaceholder");
    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.lang === state.prefs.language);
    });
  }

  function renderInitialChatState() {
    if (state.hasUserAsked) return;
    const hist = document.getElementById("chat-history");
    hist.innerHTML = `<div class="msg msg-bot"><p>${escapeHtml(t("chatEmptyGreeting"))}</p></div>`;
  }

  function renderAuthHeader() {
    const slot = document.getElementById("auth-slot");
    if (state.authenticated && state.user) {
      slot.innerHTML = `
        <div class="user-pill">
          <span class="streak-chip">🔥 ${state.user.streak_days || 1}${escapeHtml(t("streakSuffix"))}</span>
          <button id="signout-btn" class="ghost-btn" type="button">${escapeHtml(state.user.first_name)} · ${escapeHtml(t("signOut"))}</button>
        </div>
      `;
      document.getElementById("signout-btn").addEventListener("click", triggerSignOut);
    } else {
      const lbl = state.config.firebase && state.config.firebase.enabled ? t("signInGoogle") : t("signInDemo");
      slot.innerHTML = `<button id="signin-btn" class="primary-btn" type="button">${escapeHtml(lbl)}</button>`;
      document.getElementById("signin-btn").addEventListener("click", triggerSignIn);
    }
  }

  function renderWelcome() {
    const h = document.getElementById("welcome-headline");
    const sub = document.getElementById("welcome-subtext");
    const acts = document.getElementById("welcome-actions");
    if (state.welcome) {
      h.textContent = state.welcome.headline;
      sub.textContent = state.welcome.subtext;
    }
    if (!state.authenticated) {
      const lbl = state.config.firebase && state.config.firebase.enabled ? t("signInGoogle") : t("signInDemo");
      acts.innerHTML = `<button id="welcome-signin-btn" class="primary-btn" type="button">${escapeHtml(lbl)}</button>`;
      document.getElementById("welcome-signin-btn").addEventListener("click", triggerSignIn);
    } else {
      acts.innerHTML = "";
    }
  }

  function renderDailyCard() {
    if (!state.dailyVerse) return;
    const lbl = document.getElementById("daily-card-label");
    lbl.textContent = state.authenticated
      ? `${t("dailyCardTitleAuth")}: ${(state.welcome && state.welcome.focus_label) || ""}`
      : t("dailyCardTitleGuest");

    const vLink = document.getElementById("daily-verse-link");
    vLink.textContent = state.dailyVerse.id;
    vLink.onclick = () => openVerseDrawer(state.dailyVerse.id, true, true);

    const sa = document.getElementById("daily-sanskrit");
    sa.textContent = state.prefs.show_devanagari ? state.dailyVerse.sanskrit : state.dailyVerse.iast;
    document.getElementById("daily-meaning").textContent = state.dailyVerse.meaning;
  }

  function renderTrackCard() {
    if (!state.tracks.length) return;
    const lang = state.prefs.language;
    const track = state.tracks.find((tr) => tr.focus === state.prefs.focus) || state.tracks[0];
    const completed = Array.isArray(state.tracksProgress[track.id]) ? state.tracksProgress[track.id] : [];
    const nextDayNum = Math.min(7, (completed.length ? Math.max(...completed) : 0) + 1);
    const dayObj = track.days[nextDayNum - 1] || track.days[0];
    const pct = Math.round((completed.length / 7) * 100);

    document.getElementById("track-title").textContent = track.title[lang] || track.title.en;
    document.getElementById("track-pct").textContent = `${completed.length}/7`;
    document.getElementById("track-next-topic").textContent =
      `${t("dayWord")} ${dayObj.day}: ${dayObj.topic[lang] || dayObj.topic.en} (${dayObj.verse_id})`;
    document.getElementById("track-progress-fill").style.width = `${pct}%`;

    document.getElementById("track-resume-btn").onclick = async () => {
      await openVerseDrawer(dayObj.verse_id, false, true);
      const updatedSet = new Set(completed);
      updatedSet.add(dayObj.day);
      state.tracksProgress[track.id] = Array.from(updatedSet).sort((a, b) => a - b);
      saveLocalState();
      if (state.authenticated) {
        fetch("/api/study-progress", {
          method: "POST",
          headers: authHeaders(),
          body: JSON.stringify({ verse_id: dayObj.verse_id, track_id: track.id, day: dayObj.day }),
        }).catch(() => {});
      }
      renderTrackCard();
    };
  }

  function renderModeToggle() {
    document.getElementById("mode-practical").classList.toggle("active", state.prefs.depth === "practical");
    document.getElementById("mode-deep").classList.toggle("active", state.prefs.depth === "deep");
  }

  function renderStarterChips() {
    const el = document.getElementById("starter-chips");
    el.innerHTML = "";
    (state.starterChips || []).forEach((q) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip-btn";
      btn.textContent = q;
      btn.addEventListener("click", () => sendQuestion(q));
      el.appendChild(btn);
    });
  }

  function renderQuota() {
    const el = document.getElementById("quota-label");
    const tpl = state.authenticated ? t("quotaUser") : t("quotaGuest");
    el.textContent = tpl
      .replace("{used}", String(state.quota.used || 0))
      .replace("{limit}", String(state.quota.limit || 5));
  }

  function appendUserMessage(text) {
    const hist = document.getElementById("chat-history");
    const div = document.createElement("div");
    div.className = "msg msg-user";
    div.textContent = text;
    hist.appendChild(div);
    div.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function appendQuotaUpgradeCard(data) {
    const hist = document.getElementById("chat-history");
    const div = document.createElement("div");
    div.className = "msg msg-bot";
    const isGuest = Boolean(data.is_guest);
    const limit = (data.quota && data.quota.limit) || (isGuest ? 5 : 20);
    const nextLimit = data.next_limit || 20;
    const msgText = (isGuest ? t("quotaGuestHit") : t("quotaUserHit"))
      .replace("{limit}", String(limit))
      .replace("{next_limit}", String(nextLimit));
    const ctaLabel = isGuest ? t("unlock20Btn") : t("joinWaitlistBtn");

    div.innerHTML = `
      <p>${escapeHtml(msgText)}</p>
      <div style="margin-top:10px;">
        <button type="button" class="primary-btn" data-quota-cta="1">${escapeHtml(ctaLabel)}</button>
      </div>
    `;
    div.querySelector("[data-quota-cta]").addEventListener("click", () => {
      if (isGuest) triggerSignIn();
      else document.getElementById("waitlist-modal").classList.remove("hidden");
    });
    hist.appendChild(div);
    div.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function appendBotMessage(data) {
    const hist = document.getElementById("chat-history");
    const div = document.createElement("div");
    div.className = "msg msg-bot";

    const citations = data.citations || [];
    const primaryVid = citations.length ? citations[0].id : "";
    let citeHeader = "";
    if (citations.length > 0 || (data.meta && (data.meta.cached || (data.meta.source || "").startsWith("deterministic")))) {
      const pills = citations
        .map((c) => `<button type="button" class="cite-pill" data-open-verse="${escapeHtml(c.id)}">[${escapeHtml(c.id)}]</button>`)
        .join("");
      let badge = "";
      if (data.meta && data.meta.cached) badge = `<span class="meta-pill">${escapeHtml(t("cachedBadge"))}</span>`;
      else if (data.meta && (data.meta.source || "").startsWith("deterministic")) {
        badge = `<span class="meta-pill">${escapeHtml(t("deterministicBadge"))}</span>`;
      }
      citeHeader = `<div class="msg-citations"><span class="muted-small">${escapeHtml(t("verifiedCitationsLabel"))}</span>${pills}${badge}</div>`;
    }

    const answerHtml = renderSafeMarkdown(data.answer || "");
    const appBox = data.practical_application
      ? `<div class="msg-box"><div class="msg-box-title">${escapeHtml(t("practicalAppLabel"))}</div><div>${renderSafeMarkdown(data.practical_application)}</div></div>`
      : "";
    const refBox = data.reflection_prompt
      ? `<div class="msg-reflection"><strong>${escapeHtml(t("reflectionLabel"))}:</strong> ${escapeHtml(data.reflection_prompt)}</div>`
      : "";
    const fbBar =
      data.meta && data.meta.source !== "error" && data.meta.source !== "safety_crisis_guardrail"
        ? `<div style="display:flex;gap:10px;margin-top:10px;padding-top:8px;border-top:1px solid var(--border);">
            <button type="button" class="link-btn muted-small" data-fb="helpful">${escapeHtml(t("helpfulBtn"))}</button>
            <button type="button" class="link-btn muted-small" data-fb="flag_citation">${escapeHtml(t("flagBtn"))}</button>
           </div>`
        : "";

    div.innerHTML = `${citeHeader}${answerHtml}${appBox}${refBox}${fbBar}`;
    div.querySelectorAll("[data-open-verse]").forEach((btn) => {
      btn.addEventListener("click", () => openVerseDrawer(btn.getAttribute("data-open-verse"), true, true));
    });
    div.querySelectorAll("[data-fb]").forEach((btn) => {
      btn.addEventListener("click", () => {
        btn.disabled = true;
        sendFeedback(btn.getAttribute("data-fb"), primaryVid);
      });
    });
    hist.appendChild(div);
    div.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function renderVerseDrawer() {
    const container = document.getElementById("verse-drawer-body");
    const v = state.currentVerse;
    if (!v) return;
    const isSaved = state.bookmarks.includes(v.id);
    const verseUrl = `https://upnishad.ai/verses/${slugifyVerse(v.id)}.html`;
    const waHref = `https://wa.me/?text=${encodeURIComponent(`${v.ref_display}\n\n${v.sanskrit}\n\n${v.meaning}\n\n${verseUrl}`)}`;

    const glossHtml =
      v.gloss && v.gloss.length
        ? `<div>
            <div class="section-subhead">${escapeHtml(t("padacchedaTitle"))}</div>
            <div class="gloss-grid">
              ${v.gloss
                .map(
                  ([term, desc]) =>
                    `<div class="gloss-item"><span class="gloss-term">${escapeHtml(term)}</span> — ${escapeHtml(desc)}</div>`
                )
                .join("")}
            </div>
          </div>`
        : "";

    const links = v.cross_link_details || [];
    const crossHtml =
      links.length
        ? `<div>
            <div class="section-subhead">${escapeHtml(t("crossLinksTitle"))}</div>
            <div class="cross-links-list">
              ${links
                .map(
                  (lk) =>
                    `<button type="button" class="list-row-btn" data-open-verse="${escapeHtml(lk.id)}">
                      <span><strong>${escapeHtml(lk.id)}</strong> · ${escapeHtml(lk.ref_display)}</span>
                      <span class="muted-small">→</span>
                    </button>`
                )
                .join("")}
            </div>
          </div>`
        : "";

    container.innerHTML = `
      <div class="drawer-verse-head">
        <div class="drawer-verse-title">${escapeHtml(v.ref_display)}</div>
        <div class="drawer-actions">
          <button id="drawer-save-btn" class="ghost-btn" type="button">${escapeHtml(isSaved ? t("savedVerse") : t("saveVerse"))}</button>
          <button id="drawer-share-btn" class="ghost-btn" type="button">${escapeHtml(t("shareCard"))}</button>
          <a class="ghost-btn" href="${waHref}" target="_blank" rel="noopener">${escapeHtml(t("whatsappShare"))}</a>
        </div>
      </div>
      ${state.prefs.show_devanagari ? `<div class="sanskrit-block">${escapeHtml(v.sanskrit)}</div>` : ""}
      <div class="iast-block">${escapeHtml(v.iast)}</div>
      <div class="meaning-block">${escapeHtml(v.meaning)}</div>
      ${glossHtml}
      ${crossHtml}
    `;

    document.getElementById("drawer-save-btn").addEventListener("click", () => toggleBookmark(v.id));
    document.getElementById("drawer-share-btn").addEventListener("click", () => shareOrDownloadCard(v));
    container.querySelectorAll("[data-open-verse]").forEach((btn) => {
      btn.addEventListener("click", () => openVerseDrawer(btn.getAttribute("data-open-verse"), true, false));
    });
  }

  function renderBookmarks() {
    document.getElementById("sync-status").textContent = state.authenticated ? t("syncAuth") : t("syncGuest");
    const list = document.getElementById("bookmarks-list");
    if (!state.bookmarks.length) {
      list.innerHTML = `<p class="muted-small">${escapeHtml(t("noBookmarks"))}</p>`;
      return;
    }
    list.innerHTML = state.bookmarks
      .map(
        (bid) =>
          `<button type="button" class="list-row-btn" data-open-verse="${escapeHtml(bid)}">
            <span class="mono">${escapeHtml(bid)}</span>
            <span class="muted-small">→</span>
          </button>`
      )
      .join("");
    list.querySelectorAll("[data-open-verse]").forEach((btn) => {
      btn.addEventListener("click", () => openVerseDrawer(btn.getAttribute("data-open-verse"), true, true));
    });
  }

  // Client-side Canvas Shareable Card with Web Share API + Font Readiness + Direct Verse URL
  async function shareOrDownloadCard(v) {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    const slug = slugifyVerse(v.id);
    const verseUrl = `https://upnishad.ai/verses/${slug}.html`;
    const canvas = document.createElement("canvas");
    canvas.width = 1080;
    canvas.height = 1080;
    const ctx = canvas.getContext("2d");

    const grad = ctx.createLinearGradient(0, 0, 1080, 1080);
    grad.addColorStop(0, "#12131c");
    grad.addColorStop(1, "#221a14");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 1080, 1080);

    ctx.strokeStyle = "#f6a64d";
    ctx.lineWidth = 4;
    ctx.strokeRect(48, 48, 984, 984);

    ctx.fillStyle = "#f6a64d";
    ctx.font = "600 30px Outfit, sans-serif";
    ctx.fillText(`ॐ  UPNISHAD.AI  •  ${t("badgeLamp").toUpperCase()}`, 92, 126);

    ctx.fillStyle = "#ffd08a";
    ctx.font = "600 36px Outfit, sans-serif";
    ctx.fillText(v.ref_display, 92, 200);

    ctx.fillStyle = "#ffffff";
    ctx.font = "500 38px 'Noto Sans Devanagari', sans-serif";
    let y = 290;
    for (const line of wrapText(ctx, v.sanskrit, 890)) {
      ctx.fillText(line, 92, y);
      y += 58;
    }

    y += 28;
    ctx.fillStyle = "#d4d8e4";
    // Dynamically shrink meaning font size if long so nothing gets clipped!
    let fontSize = 31;
    let lines = [];
    while (fontSize >= 22) {
      ctx.font = `400 ${fontSize}px Outfit, 'Noto Sans Devanagari', 'Noto Sans Gujarati', sans-serif`;
      lines = wrapText(ctx, v.meaning, 890);
      if (y + lines.length * (fontSize + 14) <= 920) break;
      fontSize -= 2;
    }
    for (const line of lines) {
      ctx.fillText(line, 92, y);
      y += fontSize + 14;
    }

    ctx.fillStyle = "#ffd08a";
    ctx.font = "500 24px Outfit, sans-serif";
    ctx.fillText(`upnishad.ai/verses/${slug}.html`, 92, 985);

    const filename = `${slug}-upnishad-ai.png`;
    canvas.toBlob(async (blob) => {
      if (blob && navigator.share && navigator.canShare) {
        const file = new File([blob], filename, { type: "image/png" });
        if (navigator.canShare({ files: [file] })) {
          try {
            await navigator.share({
              files: [file],
              title: v.ref_display,
              text: `${v.ref_display} — ${v.meaning}`,
              url: verseUrl,
            });
            return;
          } catch (_) {
            // Fall through to direct download
          }
        }
      }
      const a = document.createElement("a");
      a.download = filename;
      a.href = canvas.toDataURL("image/png");
      a.click();
      showToast(t("cardDownloaded"));
    }, "image/png");
  }

  function wrapText(ctx, text, maxWidth) {
    const paragraphs = String(text || "").split(/\n/);
    const lines = [];
    for (const p of paragraphs) {
      const words = p.split(/\s+/);
      let current = "";
      for (const word of words) {
        const test = current ? `${current} ${word}` : word;
        if (ctx.measureText(test).width > maxWidth && current) {
          lines.push(current);
          current = word;
        } else {
          current = test;
        }
      }
      if (current) lines.push(current);
    }
    return lines;
  }

  // ------------------------------------------------------------------
  // Preference Modal (Live Language Preview inside modal!)
  // ------------------------------------------------------------------
  function openPrefsModal() {
    draftPrefs = { ...state.prefs };
    renderPrefsModal();
    document.getElementById("delete-data-btn").classList.toggle("hidden", !state.authenticated);
    document.getElementById("prefs-modal").classList.remove("hidden");
  }

  function renderOptionGroup(containerId, options, key) {
    const el = document.getElementById(containerId);
    el.innerHTML = options
      .map(
        ([val, lbl]) =>
          `<button type="button" class="opt-btn ${draftPrefs[key] === val ? "selected" : ""}">${escapeHtml(lbl)}</button>`
      )
      .join("");
    el.querySelectorAll(".opt-btn").forEach((btn, idx) => {
      btn.addEventListener("click", () => {
        draftPrefs[key] = options[idx][0];
        renderPrefsModal();
      });
    });
  }

  function renderPrefsModal() {
    const previewLang = draftPrefs.language;
    renderOptionGroup("pref-lang-grid", [
      ["en", "English"],
      ["hi", "हिन्दी"],
      ["mr", "मराठी"],
      ["gu", "ગુજરાતી"],
    ], "language");
    renderOptionGroup("pref-focus-grid", [
      ["mental_clarity", t("focusMental", previewLang)],
      ["dharma_purpose", t("focusDharma", previewLang)],
      ["advaita_philosophy", t("focusAdvaita", previewLang)],
      ["daily_verse", t("focusDaily", previewLang)],
    ], "focus");
    renderOptionGroup("pref-depth-grid", [
      ["practical", t("modePractical", previewLang)],
      ["deep", t("modeDeep", previewLang)],
    ], "depth");
    renderOptionGroup("pref-corpus-grid", [
      ["both", t("corpusBoth", previewLang)],
      ["gita", t("corpusGita", previewLang)],
      ["upanishads", t("corpusUpanishads", previewLang)],
    ], "corpus");
    renderOptionGroup("pref-script-grid", [
      [true, t("scriptFull", previewLang)],
      [false, t("scriptSimple", previewLang)],
    ], "show_devanagari");
  }

  async function savePreferences() {
    state.urlLangOverride = null;
    state.prefs = { ...draftPrefs, onboarded: true };
    saveLocalState();

    if (state.authenticated) {
      const hr = new Date().getHours();
      try {
        const res = await fetch(`/api/preferences?hour=${hr}`, {
          method: "PUT",
          headers: authHeaders(),
          body: JSON.stringify(state.prefs),
        });
        if (!res.ok) {
          showToast(t("saveFailed"));
          return;
        }
        const data = await res.json();
        state.welcome = data.welcome;
        state.dailyVerse = data.daily_verse;
        state.starterChips = data.starter_chips || [];
      } catch (_) {
        showToast(t("saveFailed"));
        return;
      }
    } else {
      await fetchMe();
    }
    document.getElementById("prefs-modal").classList.add("hidden");
    if (state.currentVerse) await openVerseDrawer(state.currentVerse.id, false, false);
    renderAll();
  }

  function renderAll() {
    applyI18n();
    renderAuthHeader();
    renderWelcome();
    renderDailyCard();
    renderTrackCard();
    renderModeToggle();
    renderInitialChatState();
    renderStarterChips();
    renderQuota();
    renderVerseDrawer();
    renderBookmarks();
  }

  // ------------------------------------------------------------------
  // Event Binding & Boot
  // ------------------------------------------------------------------
  document.addEventListener("DOMContentLoaded", async () => {
    loadLocalState();

    const params = new URLSearchParams(window.location.search);
    if (params.get("mode") === "deep" || params.get("mode") === "deep_dive") state.prefs.depth = "deep";
    if (["en", "hi", "mr", "gu"].includes(params.get("lang"))) {
      state.urlLangOverride = params.get("lang");
      state.prefs.language = state.urlLangOverride;
    }

    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        state.urlLangOverride = null;
        state.prefs.language = btn.dataset.lang;
        saveLocalState();
        if (state.authenticated) {
          await fetch(`/api/preferences?hour=${new Date().getHours()}`, {
            method: "PUT",
            headers: authHeaders(),
            body: JSON.stringify({ language: state.prefs.language }),
          }).catch(() => {});
        }
        await fetchMe();
        if (state.currentVerse) await openVerseDrawer(state.currentVerse.id, false, false);
      });
    });

    const switchDepth = async (newDepth) => {
      state.prefs.depth = newDepth;
      saveLocalState();
      renderModeToggle();
      if (state.authenticated) {
        fetch(`/api/preferences?hour=${new Date().getHours()}`, {
          method: "PUT",
          headers: authHeaders(),
          body: JSON.stringify({ depth: newDepth }),
        }).catch(() => {});
      }
    };
    document.getElementById("mode-practical").addEventListener("click", () => switchDepth("practical"));
    document.getElementById("mode-deep").addEventListener("click", () => switchDepth("deep"));

    document.getElementById("ask-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("user-input");
      const val = input.value.trim();
      if (!val || state.isSending) return;
      input.value = "";
      sendQuestion(val);
    });

    document.getElementById("prefs-btn").addEventListener("click", openPrefsModal);
    document.getElementById("close-prefs-btn").addEventListener("click", () => {
      document.getElementById("prefs-modal").classList.add("hidden");
    });
    document.getElementById("save-prefs-btn").addEventListener("click", savePreferences);
    document.getElementById("delete-data-btn").addEventListener("click", async () => {
      if (!window.confirm(t("deleteConfirm"))) return;
      await fetch("/api/me", { method: "DELETE", headers: authHeaders() });
      clearAllLocalState();
      state.bookmarks = [];
      state.tracksProgress = {};
      await triggerSignOut();
      document.getElementById("prefs-modal").classList.add("hidden");
    });

    document.getElementById("close-local-auth").addEventListener("click", () => {
      document.getElementById("local-auth-modal").classList.add("hidden");
    });
    document.getElementById("local-auth-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const name = document.getElementById("local-name-input").value.trim();
      const email = document.getElementById("local-email-input").value.trim();
      if (!name) return;
      // Non-ASCII safe deterministic/unique UID (never collapses Indic names to "user")
      const asciiSlug = (email || name).toLowerCase().replace(/[^a-z0-9]/g, "").slice(0, 20);
      const uniqueSuffix = Math.random().toString(36).slice(2, 8);
      const uid = asciiSlug ? `${asciiSlug}_${uniqueSuffix}` : `seeker_${uniqueSuffix}`;
      state.localUser = { uid, firstName: name, email };
      saveLocalState();
      document.getElementById("local-auth-modal").classList.add("hidden");
      await fetchMe();
      if (!state.prefs.onboarded) openPrefsModal();
    });

    document.getElementById("open-waitlist-btn").addEventListener("click", () => {
      document.getElementById("waitlist-modal").classList.remove("hidden");
    });
    document.getElementById("close-waitlist").addEventListener("click", () => {
      document.getElementById("waitlist-modal").classList.add("hidden");
    });
    document.getElementById("waitlist-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const email = document.getElementById("waitlist-email-input").value.trim();
      if (!email) return;
      await sendFeedback("waitlist", "", email);
      document.getElementById("waitlist-email-input").value = "";
      document.getElementById("waitlist-modal").classList.add("hidden");
    });

    await Promise.all([fetchConfig(), fetchTracks()]);
    const firebaseHandledMe = await initFirebaseIfConfigured();
    if (!firebaseHandledMe) {
      await fetchMe();
    }

    if (params.get("verse")) {
      await openVerseDrawer(params.get("verse"), false, false);
    }
    if (params.get("ask")) {
      sendQuestion(params.get("ask"));
    }
  });
})();
