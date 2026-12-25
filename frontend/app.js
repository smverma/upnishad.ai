/**
 * Upnishad.ai Frontend Controller (v2.2 — Calm, Uncluttered Sanctuary + Google Avatar)
 * - Clean single-column reading experience with slide-over Verse & Saved sheets
 * - Google Sign-In profile picture avatar in topbar menu & personal greeting (with initial fallback)
 * - Multilingual EN / HI / MR / GU UI with beginner-friendly progressive disclosure
 * - Safe HTML-escaped Markdown rendering (Zero XSS)
 */
(() => {
  const LS_PREFS_KEY = "upnishad_prefs_v2";
  const LS_BOOKMARKS_KEY = "upnishad_bookmarks_v2";
  const LS_LOCAL_USER_KEY = "upnishad_local_user_v2";
  const LS_TRACKS_PROGRESS_KEY = "upnishad_tracks_progress_v2";

  const GOOGLE_G_SVG = `<svg class="google-g-icon" viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M23.49 12.27c0-.79-.07-1.54-.2-2.27H12v4.51h6.44a5.51 5.51 0 0 1-2.39 3.61v3h3.86c2.26-2.08 3.58-5.15 3.58-8.85z"/><path fill="#34A853" d="M12 24c3.24 0 5.95-1.07 7.93-2.91l-3.86-3c-1.07.72-2.45 1.15-4.07 1.15-3.13 0-5.78-2.11-6.73-4.96H1.28v3.09A12 12 0 0 0 12 24z"/><path fill="#FBBC05" d="M5.27 14.28A7.22 7.22 0 0 1 4.9 12c0-.79.14-1.56.37-2.28V6.63H1.28A12 12 0 0 0 0 12c0 1.94.46 3.77 1.28 5.37l3.99-3.09z"/><path fill="#EA4335" d="M12 4.75c1.76 0 3.34.61 4.59 1.79l3.44-3.44C17.95 1.19 15.24 0 12 0A12 12 0 0 0 1.28 6.63l3.99 3.09C6.22 6.86 8.87 4.75 12 4.75z"/></svg>`;

  const state = {
    config: { firebase: { enabled: false }, guest_daily_quota: 5, user_daily_quota: 20 },
    authenticated: false,
    authMode: "guest",
    idToken: null,
    firebasePhotoURL: "",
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
    tracksProgress: {},
    quota: { used: 0, limit: 5 },
    history: [],
    firebaseAuth: null,
    isSending: false,
    hasUserAsked: false,
    menuOpen: false,
  };

  let draftPrefs = { ...state.prefs };

  // ------------------------------------------------------------------
  // Helpers: Safe HTML Escaping & Safe Markdown Rendering (Zero XSS)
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

  function safeImageUrl(url) {
    const clean = String(url || "").trim();
    return /^https?:\/\//i.test(clean) ? clean : "";
  }

  function getUserAvatarUrl() {
    return safeImageUrl((state.user && state.user.picture) || state.firebasePhotoURL || "");
  }

  function renderAvatarHtml(name, large = false) {
    const url = getUserAvatarUrl();
    const initial = (String(name || "U").trim().charAt(0) || "U").toUpperCase();
    const imgCls = large ? "user-avatar-lg" : "user-avatar";
    const fbCls = large ? "user-avatar-fallback lg" : "user-avatar-fallback";
    if (url) {
      return (
        `<img class="${imgCls}" src="${escapeHtml(url)}" alt="${escapeHtml(name)}" referrerpolicy="no-referrer" ` +
        `onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.style.display='inline-flex';" />` +
        `<span class="${fbCls}" style="display:none">${escapeHtml(initial)}</span>`
      );
    }
    return `<span class="${fbCls}">${escapeHtml(initial)}</span>`;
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
          return `<button type="button" class="cite-pill" data-open-verse="${upper}">${upper}</button>`;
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

  function authHeaders() {
    const headers = { "Content-Type": "application/json" };
    if (state.idToken) {
      headers["Authorization"] = `Bearer ${state.idToken}`;
    } else if (state.localUser && state.localUser.uid) {
      headers["X-Local-User"] = [
        encodeURIComponent(state.localUser.uid),
        encodeURIComponent(state.localUser.firstName || "Friend"),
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
  // Slide-Over Sheet & Modal Helpers
  // ------------------------------------------------------------------
  function closeAllOverlays() {
    document.getElementById("verse-sheet-backdrop").classList.add("hidden");
    document.getElementById("saved-sheet-backdrop").classList.add("hidden");
    document.getElementById("prefs-modal").classList.add("hidden");
    document.getElementById("local-auth-modal").classList.add("hidden");
    document.getElementById("waitlist-modal").classList.add("hidden");
    state.menuOpen = false;
    const dd = document.getElementById("user-dropdown");
    if (dd) dd.classList.add("hidden");
  }

  function openSavedSheet() {
    closeAllOverlays();
    renderBookmarks();
    document.getElementById("saved-sheet-backdrop").classList.remove("hidden");
  }

  // ------------------------------------------------------------------
  // Firebase Auth SDK (Google Sign-In + Profile Photo + Auto Refresh)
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
          state.firebasePhotoURL = fbUser && fbUser.photoURL ? fbUser.photoURL : "";
          if (!fbUser) state.authenticated = false;
          if (!settled) {
            await fetchMe();
            settled = true;
            resolve(true);
          } else {
            renderAuthHeader();
            renderWelcome();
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
        state.firebasePhotoURL = (res.user && res.user.photoURL) || "";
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
    state.firebasePhotoURL = "";
    state.localUser = null;
    state.authenticated = false;
    state.user = null;
    state.menuOpen = false;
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
        if (data.user.picture) state.firebasePhotoURL = data.user.picture;
        const serverPrefs = data.preferences || {};
        state.prefs = { ...state.prefs, ...serverPrefs };
        if (state.urlLangOverride) state.prefs.language = state.urlLangOverride;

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
      renderAll();
    } catch (err) {
      console.error("Failed to fetch /api/me:", err);
    }
  }

  async function openVerseDrawer(verseId, recordProgress = true, openSheet = true) {
    try {
      const res = await fetch(`/api/verse/${encodeURIComponent(verseId)}?lang=${state.prefs.language}`);
      if (!res.ok) return;
      state.currentVerse = await res.json();
      renderVerseDrawer();
      if (openSheet) {
        document.getElementById("saved-sheet-backdrop").classList.add("hidden");
        document.getElementById("verse-sheet-backdrop").classList.remove("hidden");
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
    const hist = document.getElementById("chat-history");
    if (sendBtn) sendBtn.disabled = true;
    loading.classList.remove("hidden");
    hist.classList.remove("hidden");
    state.hasUserAsked = true;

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
    const langSel = document.getElementById("lang-select");
    if (langSel) langSel.value = state.prefs.language;
  }

  function renderAuthHeader() {
    const slot = document.getElementById("auth-slot");
    if (state.authenticated && state.user) {
      const name = state.user.first_name || "Friend";
      const email = state.user.email || "";
      const streak = state.user.streak_days || 1;
      slot.innerHTML = `
        <button id="user-menu-btn" class="user-menu-trigger" type="button" aria-haspopup="menu" aria-expanded="${state.menuOpen}">
          ${renderAvatarHtml(name, false)}
          <span class="hide-xs">${escapeHtml(name)}</span>
          <span aria-hidden="true" style="font-size:0.7rem;color:var(--muted);">▾</span>
        </button>
        <div id="user-dropdown" class="user-dropdown ${state.menuOpen ? "" : "hidden"}" role="menu">
          <div class="user-dropdown-head">
            ${renderAvatarHtml(name, true)}
            <div>
              <div class="user-dropdown-name">${escapeHtml(name)}</div>
              ${email ? `<div class="user-dropdown-meta">${escapeHtml(email)}</div>` : ""}
              <div class="user-dropdown-meta">🔥 ${streak}${escapeHtml(t("streakSuffix"))}</div>
            </div>
          </div>
          <button id="menu-prefs-btn" class="dropdown-item" type="button" role="menuitem">
            <span>${escapeHtml(t("preferences"))}</span>
          </button>
          <button id="menu-saved-btn" class="dropdown-item" type="button" role="menuitem">
            <span>${escapeHtml(t("savedVersesTitle"))}</span>
            <span class="muted-small">${state.bookmarks.length}</span>
          </button>
          <a href="verses/index.html" class="dropdown-item" role="menuitem">
            <span>${escapeHtml(t("exploreVerses"))}</span>
          </a>
          <button id="signout-btn" class="dropdown-item danger" type="button" role="menuitem">
            <span>${escapeHtml(t("signOut"))}</span>
          </button>
        </div>
      `;

      document.getElementById("user-menu-btn").addEventListener("click", (e) => {
        e.stopPropagation();
        state.menuOpen = !state.menuOpen;
        const dd = document.getElementById("user-dropdown");
        if (dd) dd.classList.toggle("hidden", !state.menuOpen);
        e.currentTarget.setAttribute("aria-expanded", String(state.menuOpen));
      });
      document.getElementById("menu-prefs-btn").addEventListener("click", () => {
        state.menuOpen = false;
        openPrefsModal();
      });
      document.getElementById("menu-saved-btn").addEventListener("click", () => {
        state.menuOpen = false;
        openSavedSheet();
      });
      document.getElementById("signout-btn").addEventListener("click", triggerSignOut);
    } else {
      const fbEnabled = state.config.firebase && state.config.firebase.enabled;
      const lbl = fbEnabled ? t("signInGoogle") : t("signInDemo");
      slot.innerHTML = `
        <button id="signin-btn" class="google-signin-btn" type="button">
          ${fbEnabled ? GOOGLE_G_SVG : ""}
          <span>${escapeHtml(lbl)}</span>
        </button>
      `;
      document.getElementById("signin-btn").addEventListener("click", triggerSignIn);
    }
  }

  function renderWelcome() {
    const h = document.getElementById("welcome-headline");
    const sub = document.getElementById("welcome-subtext");
    const avWrap = document.getElementById("hero-user-avatar");

    if (state.welcome) {
      h.textContent = state.welcome.headline;
      sub.textContent = state.welcome.subtext;
    }

    if (state.authenticated && state.user) {
      avWrap.innerHTML = renderAvatarHtml(state.user.first_name || "Friend", true);
      avWrap.classList.remove("hidden");
    } else {
      avWrap.innerHTML = "";
      avWrap.classList.add("hidden");
    }
  }

  function renderDailyCard() {
    if (!state.dailyVerse) return;
    const lbl = document.getElementById("daily-card-label");
    lbl.textContent = state.authenticated
      ? (state.welcome && state.welcome.focus_label) || t("dailyCardTitleAuth")
      : t("dailyCardTitleGuest");

    document.getElementById("daily-verse-ref").textContent = state.dailyVerse.ref_display || state.dailyVerse.id;
    document.getElementById("daily-meaning").textContent = state.dailyVerse.meaning;

    const sa = document.getElementById("daily-sanskrit");
    sa.textContent = state.prefs.show_devanagari ? state.dailyVerse.sanskrit : state.dailyVerse.iast;

    const vLink = document.getElementById("daily-verse-link");
    vLink.onclick = () => openVerseDrawer(state.dailyVerse.id, true, true);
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
      `${t("dayWord")} ${dayObj.day}: ${dayObj.topic[lang] || dayObj.topic.en}`;
    document.getElementById("track-progress-fill").style.width = `${pct}%`;

    const btn = document.getElementById("track-resume-btn");
    btn.textContent = completed.length > 0 ? t("continueTrack") : t("resumeTrack");
    btn.onclick = async () => {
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
    (state.starterChips || []).slice(0, 3).forEach((q) => {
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
      <div style="margin-top:12px;">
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
        .map((c) => `<button type="button" class="cite-pill" data-open-verse="${escapeHtml(c.id)}">${escapeHtml(c.id)}</button>`)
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
        ? `<div class="msg-feedback">
            <button type="button" class="subtle-link-btn" data-fb="helpful">${escapeHtml(t("helpfulBtn"))}</button>
            <button type="button" class="subtle-link-btn" data-fb="flag_citation">${escapeHtml(t("flagBtn"))}</button>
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
    const titleEl = document.getElementById("verse-sheet-title");
    const v = state.currentVerse;
    if (!v) return;

    titleEl.textContent = v.ref_display || v.id;
    const isSaved = state.bookmarks.includes(v.id);
    const verseUrl = `https://upnishad.ai/verses/${slugifyVerse(v.id)}.html`;
    const waHref = `https://wa.me/?text=${encodeURIComponent(`${v.ref_display}\n\n${v.sanskrit}\n\n${v.meaning}\n\n${verseUrl}`)}`;

    const glossHtml =
      v.gloss && v.gloss.length
        ? `<details class="detail-accordion">
            <summary>${escapeHtml(t("padacchedaTitle"))} (${v.gloss.length})</summary>
            <div class="detail-accordion-body">
              ${v.gloss
                .map(
                  ([term, desc]) =>
                    `<div class="gloss-item"><span class="gloss-term">${escapeHtml(term)}</span> — ${escapeHtml(desc)}</div>`
                )
                .join("")}
            </div>
          </details>`
        : "";

    const links = v.cross_link_details || [];
    const crossHtml =
      links.length
        ? `<details class="detail-accordion">
            <summary>${escapeHtml(t("crossLinksTitle"))} (${links.length})</summary>
            <div class="detail-accordion-body">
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
          </details>`
        : "";

    container.innerHTML = `
      <div class="drawer-actions">
        <button id="drawer-save-btn" class="ghost-btn" type="button">${escapeHtml(isSaved ? t("savedVerse") : t("saveVerse"))}</button>
        <button id="drawer-share-btn" class="ghost-btn" type="button">${escapeHtml(t("shareCard"))}</button>
        <a class="ghost-btn" href="${waHref}" target="_blank" rel="noopener">${escapeHtml(t("whatsappShare"))}</a>
      </div>
      <div class="meaning-block">${escapeHtml(v.meaning)}</div>
      ${state.prefs.show_devanagari ? `<div class="sanskrit-block">${escapeHtml(v.sanskrit)}</div>` : ""}
      <div class="iast-block">${escapeHtml(v.iast)}</div>
      ${glossHtml}
      ${crossHtml}
    `;

    document.getElementById("drawer-save-btn").addEventListener("click", () => toggleBookmark(v.id));
    document.getElementById("drawer-share-btn").addEventListener("click", () => shareOrDownloadCard(v));
    container.querySelectorAll("[data-open-verse]").forEach((btn) => {
      btn.addEventListener("click", () => openVerseDrawer(btn.getAttribute("data-open-verse"), true, true));
    });
  }

  function renderBookmarks() {
    const badge = document.getElementById("saved-count-badge");
    if (badge) {
      badge.textContent = String(state.bookmarks.length);
      badge.classList.toggle("hidden", state.bookmarks.length === 0);
    }
    const syncEl = document.getElementById("sync-status");
    if (syncEl) syncEl.textContent = state.authenticated ? t("syncAuth") : t("syncGuest");

    const list = document.getElementById("bookmarks-list");
    if (!list) return;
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

  // Shareable Shloka Image Card (Warm Parchment Aesthetic)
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
    grad.addColorStop(0, "#fbf8f2");
    grad.addColorStop(1, "#f2e9db");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 1080, 1080);

    ctx.strokeStyle = "#b85d19";
    ctx.lineWidth = 3;
    ctx.strokeRect(52, 52, 976, 976);

    ctx.fillStyle = "#b85d19";
    ctx.font = "600 28px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText("ॐ  UPNISHAD.AI", 96, 128);

    ctx.fillStyle = "#6f655a";
    ctx.font = "600 32px Lora, Georgia, serif";
    ctx.fillText(v.ref_display, 96, 198);

    ctx.fillStyle = "#1f1a15";
    ctx.font = "500 36px 'Noto Sans Devanagari', sans-serif";
    let y = 286;
    for (const line of wrapText(ctx, v.sanskrit, 888)) {
      ctx.fillText(line, 96, y);
      y += 56;
    }

    y += 30;
    ctx.fillStyle = "#3c342b";
    let fontSize = 31;
    let lines = [];
    while (fontSize >= 22) {
      ctx.font = `400 ${fontSize}px Lora, 'Noto Sans Devanagari', 'Noto Sans Gujarati', Georgia, serif`;
      lines = wrapText(ctx, v.meaning, 888);
      if (y + lines.length * (fontSize + 15) <= 920) break;
      fontSize -= 2;
    }
    for (const line of lines) {
      ctx.fillText(line, 96, y);
      y += fontSize + 15;
    }

    ctx.fillStyle = "#b85d19";
    ctx.font = "500 24px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText(`upnishad.ai/verses/${slug}.html`, 96, 982);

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
          } catch (_) {}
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
  // Preferences Modal
  // ------------------------------------------------------------------
  function openPrefsModal() {
    closeAllOverlays();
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
    renderStarterChips();
    renderQuota();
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

    document.getElementById("lang-select").addEventListener("change", async (e) => {
      state.urlLangOverride = null;
      state.prefs.language = e.target.value;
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

    document.getElementById("open-saved-btn").addEventListener("click", openSavedSheet);
    document.getElementById("close-verse-sheet").addEventListener("click", closeAllOverlays);
    document.getElementById("close-saved-sheet").addEventListener("click", closeAllOverlays);

    ["verse-sheet-backdrop", "saved-sheet-backdrop", "prefs-modal", "local-auth-modal", "waitlist-modal"].forEach(
      (id) => {
        document.getElementById(id).addEventListener("click", (e) => {
          if (e.target.id === id) closeAllOverlays();
        });
      }
    );

    document.addEventListener("click", (e) => {
      if (state.menuOpen && !e.target.closest("#auth-slot")) {
        state.menuOpen = false;
        const dd = document.getElementById("user-dropdown");
        if (dd) dd.classList.add("hidden");
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeAllOverlays();
    });

    document.getElementById("prefs-btn").addEventListener("click", openPrefsModal);
    document.getElementById("close-prefs-btn").addEventListener("click", closeAllOverlays);
    document.getElementById("save-prefs-btn").addEventListener("click", savePreferences);
    document.getElementById("delete-data-btn").addEventListener("click", async () => {
      if (!window.confirm(t("deleteConfirm"))) return;
      await fetch("/api/me", { method: "DELETE", headers: authHeaders() });
      clearAllLocalState();
      state.bookmarks = [];
      state.tracksProgress = {};
      await triggerSignOut();
      closeAllOverlays();
    });

    document.getElementById("close-local-auth").addEventListener("click", closeAllOverlays);
    document.getElementById("local-auth-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const name = document.getElementById("local-name-input").value.trim();
      const email = document.getElementById("local-email-input").value.trim();
      if (!name) return;
      const asciiSlug = (email || name).toLowerCase().replace(/[^a-z0-9]/g, "").slice(0, 20);
      const uniqueSuffix = Math.random().toString(36).slice(2, 8);
      const uid = asciiSlug ? `${asciiSlug}_${uniqueSuffix}` : `friend_${uniqueSuffix}`;
      state.localUser = { uid, firstName: name, email };
      saveLocalState();
      closeAllOverlays();
      await fetchMe();
      if (!state.prefs.onboarded) openPrefsModal();
    });

    document.getElementById("open-waitlist-btn").addEventListener("click", () => {
      closeAllOverlays();
      document.getElementById("waitlist-modal").classList.remove("hidden");
    });
    document.getElementById("close-waitlist").addEventListener("click", closeAllOverlays);
    document.getElementById("waitlist-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const email = document.getElementById("waitlist-email-input").value.trim();
      if (!email) return;
      await sendFeedback("waitlist", "", email);
      document.getElementById("waitlist-email-input").value = "";
      closeAllOverlays();
    });

    await Promise.all([fetchConfig(), fetchTracks()]);
    const firebaseHandledMe = await initFirebaseIfConfigured();
    if (!firebaseHandledMe) {
      await fetchMe();
    }

    if (params.get("verse")) {
      await openVerseDrawer(params.get("verse"), false, true);
    }
    if (params.get("ask")) {
      sendQuestion(params.get("ask"));
    }
  });
})();
