/**
 * Upnishad.ai Frontend Controller (v2.3)
 * - Atmospheric 4-artwork rotating hero (idle-loaded WebP, 38s fade, focus auto-pause, reduced-motion safe)
 * - Prominent Shloka of the Day + 1-line first-time intro + Google profile picture avatar
 * - Interactive 7-step Guided Learning Path with path switcher & step preview
 * - Developer Contact & 1-5 Star Rating section (Firestore persistence + 1-click mailto to smverma@gmail.com)
 * - Slide-over Verse & Saved sheets + Safe HTML-escaped Markdown (Zero XSS)
 */
(() => {
  const LS_PREFS_KEY = "upnishad_prefs_v2";
  const LS_BOOKMARKS_KEY = "upnishad_bookmarks_v2";
  const LS_LOCAL_USER_KEY = "upnishad_local_user_v2";
  const LS_TRACKS_PROGRESS_KEY = "upnishad_tracks_progress_v2";
  const LS_ENTRY_SEEN_KEY = "upnishad_entry_seen_v1";

  const GOOGLE_G_SVG = `<svg class="google-g-icon" viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M23.49 12.27c0-.79-.07-1.54-.2-2.27H12v4.51h6.44a5.51 5.51 0 0 1-2.39 3.61v3h3.86c2.26-2.08 3.58-5.15 3.58-8.85z"/><path fill="#34A853" d="M12 24c3.24 0 5.95-1.07 7.93-2.91l-3.86-3c-1.07.72-2.45 1.15-4.07 1.15-3.13 0-5.78-2.11-6.73-4.96H1.28v3.09A12 12 0 0 0 12 24z"/><path fill="#FBBC05" d="M5.27 14.28A7.22 7.22 0 0 1 4.9 12c0-.79.14-1.56.37-2.28V6.63H1.28A12 12 0 0 0 0 12c0 1.94.46 3.77 1.28 5.37l3.99-3.09z"/><path fill="#EA4335" d="M12 4.75c1.76 0 3.34.61 4.59 1.79l3.44-3.44C17.95 1.19 15.24 0 12 0A12 12 0 0 0 1.28 6.63l3.99 3.09C6.22 6.86 8.87 4.75 12 4.75z"/></svg>`;

  const state = {
    config: {
      firebase: { enabled: false },
      guest_daily_quota: 5,
      user_daily_quota: 20,
      developer_email: "smverma@gmail.com",
    },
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
    selectedTrackId: null,
    selectedStepDay: null,
    tracksProgress: {},
    quota: { used: 0, limit: 5 },
    history: [],
    firebaseAuth: null,
    isSending: false,
    hasUserAsked: false,
    menuOpen: false,
    selectedRating: 0,
    heroPaused: false,
    heroSlideIndex: 0,
    sessionId: `s_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 9)}`,
    sessionStartedAt: Date.now(),
    sessionStartedSent: false,
    adminTab: "users",
    adminData: null,
  };

  let draftPrefs = { ...state.prefs };

  // ------------------------------------------------------------------
  // Helpers: Safe HTML Escaping, Avatar & Markdown (Zero XSS)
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

  const FAMOUS_SHLOKA_NAMES = {
    "SHLOKA 1": { en: "Asato Mā Sadgamaya", hi: "असतो मा सद्गमय", mr: "असतो मा सद्गमय", gu: "અસતો મા સદ્ગમય" },
    "SHLOKA 2": { en: "Sarve Bhavantu Sukhinaḥ", hi: "सर्वे भवन्तु सुखिनः", mr: "सर्वे भवन्तु सुखिनः", gu: "સર્વે ભવન્તુ સુખિનઃ" },
    "SHLOKA 3": { en: "Vasudhaiva Kuṭumbakam", hi: "वसुधैव कुटुम्बकम्", mr: "वसुधैव कुटुम्बकम्", gu: "વસુધૈવ કુટુમ્બકમ્" },
    "SHLOKA 4": { en: "Satyameva Jayate", hi: "सत्यमेव जयते", mr: "सत्यमेव जयते", gu: "સત્યમેવ જયતે" },
    "SHLOKA 5": { en: "Gāyatrī Mantra", hi: "गायत्री मंत्र", mr: "गायत्री मंत्र", gu: "ગાયત્રી મંત્ર" },
    "SHLOKA 6": { en: "Saha Nāvavatu", hi: "सह नाववतु", mr: "सह नाववतु", gu: "સહ નાવવતુ" },
    "SHLOKA 7": { en: "Vidyā Dadāti Vinayam", hi: "विद्या ददाति विनयम्", mr: "विद्या ददाति विनयम्", gu: "વિદ્યા દદાતિ વિનયમ્" },
    "SHLOKA 8": { en: "Ahiṁsā Paramo Dharmaḥ", hi: "अहिंसा परमो धर्मः", mr: "अहिंसा परमो धर्मः", gu: "અહિંસા પરમો ધર્મઃ" },
  };

  function formatFriendlyRef(verseOrId, lang = state.prefs.language || "en") {
    const id = (typeof verseOrId === "string" ? verseOrId : (verseOrId && verseOrId.id) || "").toUpperCase().trim();
    const fallback = (typeof verseOrId === "object" && verseOrId && verseOrId.ref_display) || id;
    if (FAMOUS_SHLOKA_NAMES[id]) {
      return FAMOUS_SHLOKA_NAMES[id][lang] || FAMOUS_SHLOKA_NAMES[id].en;
    }
    let m = id.match(/^BG\s+(\d+)\.(\d+)$/);
    if (m) {
      if (lang === "hi") return `श्रीमद्भगवद्गीता ${m[1]}.${m[2]}`;
      if (lang === "mr") return `श्रीमद्भगवद्गीता ${m[1]}.${m[2]}`;
      if (lang === "gu") return `શ્રીમદ્ભગવદ્ગીતા ${m[1]}.${m[2]}`;
      return `Bhagavad Gita ${m[1]}.${m[2]}`;
    }
    m = id.match(/^ISHA\s+(\d+)$/);
    if (m) {
      if (lang === "hi" || lang === "mr") return `ईश उपनिषद ${m[1]}`;
      if (lang === "gu") return `ઈશ ઉપનિષદ ${m[1]}`;
      return `Isha Upanishad ${m[1]}`;
    }
    m = id.match(/^MANDUKYA\s+(\d+)$/);
    if (m) {
      if (lang === "hi" || lang === "mr") return `माण्डूक्य उपनिषद ${m[1]}`;
      if (lang === "gu") return `માંડૂક્ય ઉપનિષદ ${m[1]}`;
      return `Mandukya Upanishad ${m[1]}`;
    }
    m = id.match(/^KATHA\s+(\d+\.\d+\.\d+)$/);
    if (m) {
      if (lang === "hi" || lang === "mr") return `कठ उपनिषद ${m[1]}`;
      if (lang === "gu") return `કઠ ઉપનિષદ ${m[1]}`;
      return `Katha Upanishad ${m[1]}`;
    }
    return fallback;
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
        .replace(/\[(BG\s+\d+\.\d+|SHLOKA\s+\d+|ISHA\s+\d+|MANDUKYA\s+\d+|KATHA\s+\d+\.\d+\.\d+)\]/gi, (m, cid) => {
          const upper = cid.toUpperCase().replace(/\s+/g, " ").trim();
          const friendly = formatFriendlyRef(upper, state.prefs.language);
          return `<button type="button" class="cite-inline" data-open-verse="${upper}" title="${escapeHtml(upper)}">(${escapeHtml(friendly)})</button>`;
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
    return dict[key] !== undefined ? dict[key] : window.UPNISHAD_I18N.en[key] || key;
  }

  function slugifyVerse(verseId) {
    return String(verseId || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  }

  function shortSlugForVerse(verseId) {
    const m = String(verseId || "").trim().match(/^BG\s+(\d+)\.(\d+)$/i);
    if (m) return `${Number(m[1])}-${Number(m[2])}`;
    return slugifyVerse(verseId) || "2-47";
  }

  function isInAppWebView() {
    const ua = navigator.userAgent || "";
    return /WhatsApp|FBAN|FBAV|Instagram|Line\/|;\s*wv\)/i.test(ua);
  }

  function getTodayIstIso() {
    try {
      return new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Kolkata",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
      }).format(new Date());
    } catch (_) {
      return new Date().toISOString().slice(0, 10);
    }
  }

  const LS_GUEST_STREAK_KEY = "upnishad_guest_streak_v1";
  const LS_FONT_LG_KEY = "upnishad_font_lg_v1";
  const LS_REFLECTION_DAY_KEY = "upnishad_reflection_day_v1";

  function touchGuestStreak() {
    try {
      const today = getTodayIstIso();
      const raw = JSON.parse(localStorage.getItem(LS_GUEST_STREAK_KEY) || "null");
      if (!raw || !raw.lastDate) {
        const next = { days: 1, lastDate: today };
        localStorage.setItem(LS_GUEST_STREAK_KEY, JSON.stringify(next));
        return 1;
      }
      if (raw.lastDate === today) return Math.max(1, Number(raw.days) || 1);
      const d1 = new Date(`${raw.lastDate}T00:00:00Z`);
      const d2 = new Date(`${today}T00:00:00Z`);
      const diffDays = Math.round((d2 - d1) / 86400000);
      const nextDays = diffDays === 1 ? (Number(raw.days) || 1) + 1 : 1;
      localStorage.setItem(LS_GUEST_STREAK_KEY, JSON.stringify({ days: nextDays, lastDate: today }));
      return nextDays;
    } catch (_) {
      return 1;
    }
  }

  function getDisplayStreakDays() {
    if (state.authenticated && state.user && state.user.streak_days) {
      return Math.max(1, Number(state.user.streak_days) || 1);
    }
    return touchGuestStreak();
  }

  function isReflectionCheckedToday(verseId) {
    try {
      const saved = JSON.parse(localStorage.getItem(LS_REFLECTION_DAY_KEY) || "null");
      return Boolean(saved && saved.date === getTodayIstIso() && saved.verseId === verseId);
    } catch (_) {
      return false;
    }
  }

  function markReflectionCheckedToday(verseId) {
    try {
      localStorage.setItem(
        LS_REFLECTION_DAY_KEY,
        JSON.stringify({ date: getTodayIstIso(), verseId })
      );
    } catch (_) {}
    touchGuestStreak();
    trackEvent("reflection_check");
  }

  function trackEvent(eventName) {
    try {
      const body = JSON.stringify({ event: eventName });
      if (navigator.sendBeacon) {
        navigator.sendBeacon("/api/event", new Blob([body], { type: "application/json" }));
        return;
      }
      fetch("/api/event", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body,
        keepalive: true,
      }).catch(() => {});
    } catch (_) {}
  }

  let gujaratiSerifLoaded = false;
  function ensureGujaratiSerifFont(lang) {
    if (lang !== "gu" || gujaratiSerifLoaded) return;
    gujaratiSerifLoaded = true;
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = "https://fonts.googleapis.com/css2?family=Noto+Serif+Gujarati:wght@500;600;700&display=swap";
    document.head.appendChild(link);
  }

  function initFontScaleToggle() {
    const btn = document.getElementById("font-scale-btn");
    const apply = (isLg) => {
      document.documentElement.classList.toggle("font-lg", isLg);
      if (btn) btn.setAttribute("aria-pressed", String(isLg));
    };
    let saved = false;
    try { saved = localStorage.getItem(LS_FONT_LG_KEY) === "1"; } catch (_) {}
    apply(saved);
    if (btn) {
      btn.addEventListener("click", () => {
        const next = !document.documentElement.classList.contains("font-lg");
        apply(next);
        try { localStorage.setItem(LS_FONT_LG_KEY, next ? "1" : "0"); } catch (_) {}
      });
    }
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.remove("hidden");
    setTimeout(() => el.classList.add("hidden"), 3000);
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
  // Rotating Hero Backdrop (4 Idle-Loaded WebP Scenes, 38s Fade)
  // ------------------------------------------------------------------
  function initHeroBackdropRotation() {
    const heroBand = document.getElementById("hero-band");
    const layers = Array.from(document.querySelectorAll(".hero-bg-layer"));
    const pauseBtn = document.getElementById("hero-pause-btn");
    if (!heroBand || layers.length < 2) return;

    const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reducedMotion) {
      state.heroPaused = true;
      if (pauseBtn) pauseBtn.textContent = "▶";
    }

    // Idle-load scenes 2..4 after initial paint so first load stays <40 KB
    const loadDeferredScenes = () => {
      layers.forEach((layer) => {
        const src = layer.getAttribute("data-bg");
        if (src && !layer.style.backgroundImage) {
          const img = new Image();
          img.onload = () => {
            layer.style.backgroundImage = `url('${src}')`;
          };
          img.src = src;
        }
      });
    };
    if (typeof window.requestIdleCallback === "function") {
      window.requestIdleCallback(loadDeferredScenes, { timeout: 2500 });
    } else {
      setTimeout(loadDeferredScenes, 1500);
    }

    const advanceSlide = () => {
      if (state.heroPaused || document.hidden) return;
      // Auto-pause while the user is focused inside the Ask input
      const askCard = heroBand.querySelector(".ask-card");
      if (askCard && askCard.contains(document.activeElement)) return;

      const nextIdx = (state.heroSlideIndex + 1) % layers.length;
      if (!layers[nextIdx].style.backgroundImage) return;
      layers[state.heroSlideIndex].classList.remove("active");
      layers[nextIdx].classList.add("active");
      state.heroSlideIndex = nextIdx;
    };

    setInterval(advanceSlide, 38000);

    if (pauseBtn) {
      pauseBtn.addEventListener("click", () => {
        state.heroPaused = !state.heroPaused;
        pauseBtn.textContent = state.heroPaused ? "▶" : "❚❚";
        pauseBtn.setAttribute("aria-label", state.heroPaused ? "Resume background rotation" : "Pause background rotation");
      });
    }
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
  // Overlays & Sheets
  // ------------------------------------------------------------------
  function closeAllOverlays() {
    [
      "verse-sheet-backdrop",
      "saved-sheet-backdrop",
      "prefs-modal",
      "local-auth-modal",
      "waitlist-modal",
      "welcome-gate-modal",
      "admin-modal",
    ].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.classList.add("hidden");
    });
    state.menuOpen = false;
    const dd = document.getElementById("user-dropdown");
    if (dd) dd.classList.add("hidden");
  }

  function formatDuration(sec) {
    const s = Math.max(0, Math.round(Number(sec || 0)));
    if (s < 60) return `${s}s`;
    const m = Math.floor(s / 60);
    const rem = s % 60;
    if (m < 60) return rem ? `${m}m ${rem}s` : `${m}m`;
    const h = Math.floor(m / 60);
    return `${h}h ${m % 60}m`;
  }

  function formatTimestamp(iso) {
    if (!iso) return "—";
    try {
      const d = new Date(iso);
      return d.toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
    } catch (_) {
      return iso.slice(0, 16);
    }
  }

  function sendSessionHeartbeat(isStart = false) {
    if (!state.authenticated) return;
    const durationSec = Math.max(0, Math.round((Date.now() - state.sessionStartedAt) / 1000));
    try {
      fetch("/api/session/heartbeat", {
        method: "POST",
        headers: authHeaders(),
        keepalive: true,
        body: JSON.stringify({
          session_id: state.sessionId,
          duration_sec: durationSec,
          language: state.prefs.language,
          is_start: Boolean(isStart),
        }),
      }).catch(() => {});
    } catch (_) {}
  }

  function refreshWhatsAppCardPreview() {
    const img = document.getElementById("wa-card-preview");
    const sel = document.getElementById("wa-lang-select");
    if (!img) return;
    const lang = (sel && sel.value) || state.prefs.language || "en";
    const focus = state.prefs.focus || "daily_verse";
    img.src = `/api/daily-card.png?lang=${encodeURIComponent(lang)}&focus=${encodeURIComponent(focus)}`;
  }

  function maybeShowWelcomeGate() {
    if (state.authenticated) return;
    try {
      if (localStorage.getItem(LS_ENTRY_SEEN_KEY) === "1") return;
    } catch (_) {
      return;
    }
    const btn = document.getElementById("gate-google-btn");
    const fbEnabled = state.config.firebase && state.config.firebase.enabled;
    if (btn) {
      btn.innerHTML = `${fbEnabled ? GOOGLE_G_SVG : ""}<span>${escapeHtml(
        fbEnabled ? t("gateGoogleBtn") : t("signInDemo")
      )}</span>`;
    }
    const wvNote = document.getElementById("gate-webview-note");
    if (wvNote) {
      if (fbEnabled && isInAppWebView()) {
        wvNote.textContent = t("webviewSigninTip");
        wvNote.classList.remove("hidden");
      } else {
        wvNote.classList.add("hidden");
      }
    }
    const modal = document.getElementById("welcome-gate-modal");
    if (modal) modal.classList.remove("hidden");
  }

  async function openAdminModal() {
    if (!(state.user && state.user.is_admin)) return;
    closeAllOverlays();
    const modal = document.getElementById("admin-modal");
    const body = document.getElementById("admin-dashboard-body");
    if (!modal || !body) return;
    modal.classList.remove("hidden");
    body.innerHTML = `<p class="muted-small">Loading live analytics...</p>`;
    try {
      await refreshTokenIfNeeded();
      const res = await fetch("/api/admin/overview", { headers: authHeaders() });
      if (!res.ok) {
        body.innerHTML = `<p class="muted-small">Unable to load admin dashboard (${res.status}).</p>`;
        return;
      }
      state.adminData = await res.json();
      renderAdminDashboard();
    } catch (_) {
      body.innerHTML = `<p class="muted-small">Network error loading analytics.</p>`;
    }
  }

  function renderAdminDashboard() {
    const body = document.getElementById("admin-dashboard-body");
    const data = state.adminData;
    if (!body || !data) return;
    const s = data.summary || {};

    const cacheLabel = s.cache_hit_pct != null ? `${s.cache_hit_pct}%` : "—";
    const expNote = s.sandbox_expired_count ? ` · ${s.sandbox_expired_count} expired (72h)` : "";
    const kpis = `
      <div class="admin-kpi-grid">
        <div class="admin-kpi">
          <div class="admin-kpi-label">Signed-In Users</div>
          <div class="admin-kpi-val">${s.total_users || 0}</div>
          <div class="muted-small">${s.active_today || 0} active today</div>
        </div>
        <div class="admin-kpi">
          <div class="admin-kpi-label">Avg Session</div>
          <div class="admin-kpi-val">${formatDuration(s.avg_session_sec || 0)}</div>
          <div class="muted-small">${s.total_sessions || 0} sessions tracked</div>
        </div>
        <div class="admin-kpi">
          <div class="admin-kpi-label">6 AM WhatsApp</div>
          <div class="admin-kpi-val">${s.active_whatsapp_subscribers || 0}</div>
          <div class="muted-small">${data.twilio_configured ? "Twilio live" : "Preview mode"}${expNote}</div>
        </div>
        <div class="admin-kpi">
          <div class="admin-kpi-label">Avg Rating</div>
          <div class="admin-kpi-val">${s.avg_rating ? `${s.avg_rating} ★` : "—"}</div>
          <div class="muted-small">${s.total_feedback || 0} feedback items</div>
        </div>
        <div class="admin-kpi">
          <div class="admin-kpi-label">Zero-LLM Cache Hit</div>
          <div class="admin-kpi-val">${cacheLabel}</div>
          <div class="muted-small">${s.ask_cached_today || 0} cached / ${s.ask_live_today || 0} LLM</div>
        </div>
        <div class="admin-kpi">
          <div class="admin-kpi-label">WA Clicks Today</div>
          <div class="admin-kpi-val">${s.wa_clicks_today || 0}</div>
          <div class="muted-small">Short /v/ deep-links</div>
        </div>
        <div class="admin-kpi">
          <div class="admin-kpi-label">Shares Today</div>
          <div class="admin-kpi-val">${s.shares_today || 0}</div>
          <div class="muted-small">Card &amp; WA shares</div>
        </div>
      </div>
    `;

    const tabs = `
      <div class="admin-tabs">
        <button type="button" class="admin-tab ${state.adminTab === "users" ? "active" : ""}" data-admin-tab="users">Users &amp; Duration (${(data.users || []).length})</button>
        <button type="button" class="admin-tab ${state.adminTab === "sessions" ? "active" : ""}" data-admin-tab="sessions">Recent Sessions (${(data.sessions || []).length})</button>
        <button type="button" class="admin-tab ${state.adminTab === "feedback" ? "active" : ""}" data-admin-tab="feedback">Ratings &amp; Suggestions (${(data.feedback || []).length})</button>
        <button type="button" class="admin-tab ${state.adminTab === "whatsapp" ? "active" : ""}" data-admin-tab="whatsapp">WhatsApp (${(data.whatsapp_subscribers || []).length})</button>
      </div>
    `;

    let panelHtml = "";
    if (state.adminTab === "users") {
      const rows = (data.users || [])
        .map((u) => {
          const pic = safeImageUrl(u.picture);
          const init = (String(u.first_name || "U").charAt(0) || "U").toUpperCase();
          const av = pic
            ? `<img class="user-avatar" src="${escapeHtml(pic)}" alt="" referrerpolicy="no-referrer" />`
            : `<span class="user-avatar-fallback">${escapeHtml(init)}</span>`;
          return `
            <tr>
              <td><div class="admin-user-cell">${av}<div><strong>${escapeHtml(u.first_name)}</strong><div class="muted-small">${escapeHtml(u.email)}</div></div></div></td>
              <td>${formatTimestamp(u.last_login_at)}</td>
              <td>${u.login_count || 1}</td>
              <td><strong>${formatDuration(u.last_session_duration_sec)}</strong></td>
              <td>${formatDuration(u.total_active_sec)}</td>
              <td><span class="admin-pill">${escapeHtml((u.language || "en").toUpperCase())}</span></td>
            </tr>
          `;
        })
        .join("");
      panelHtml = `
        <div class="admin-table-wrap">
          <table class="admin-table">
            <thead><tr><th>User</th><th>Last Login</th><th>Logins</th><th>Last Duration</th><th>Total Time</th><th>Lang</th></tr></thead>
            <tbody>${rows || `<tr><td colspan="6" class="muted-small">No signed-in users recorded yet.</td></tr>`}</tbody>
          </table>
        </div>
      `;
    } else if (state.adminTab === "sessions") {
      const rows = (data.sessions || [])
        .map(
          (sess) => `
            <tr>
              <td><strong>${escapeHtml(sess.first_name)}</strong><div class="muted-small">${escapeHtml(sess.email)}</div></td>
              <td>${formatTimestamp(sess.started_at)}</td>
              <td>${formatTimestamp(sess.last_ping_at)}</td>
              <td><strong>${formatDuration(sess.duration_sec)}</strong></td>
              <td><span class="admin-pill">${escapeHtml((sess.language || "en").toUpperCase())}</span></td>
            </tr>
          `
        )
        .join("");
      panelHtml = `
        <div class="admin-table-wrap">
          <table class="admin-table">
            <thead><tr><th>User</th><th>Started</th><th>Last Active</th><th>Duration</th><th>Lang</th></tr></thead>
            <tbody>${rows || `<tr><td colspan="5" class="muted-small">No sessions logged yet.</td></tr>`}</tbody>
          </table>
        </div>
      `;
    } else if (state.adminTab === "feedback") {
      const rows = (data.feedback || [])
        .map(
          (f) => `
            <tr>
              <td><span class="admin-pill">${escapeHtml(f.kind || "feedback")}</span></td>
              <td>${f.rating ? `<strong>${f.rating}/5 ★</strong>` : "—"}</td>
              <td>${escapeHtml(f.note || f.verse_id || "—")}</td>
              <td>${escapeHtml(f.name || "Guest")}<div class="muted-small">${escapeHtml(f.email || "")}</div></td>
              <td>${formatTimestamp(f.created_at)}</td>
            </tr>
          `
        )
        .join("");
      panelHtml = `
        <div class="admin-table-wrap">
          <table class="admin-table">
            <thead><tr><th>Type</th><th>Rating</th><th>Message / Verse</th><th>From</th><th>Date</th></tr></thead>
            <tbody>${rows || `<tr><td colspan="5" class="muted-small">No ratings or suggestions yet.</td></tr>`}</tbody>
          </table>
        </div>
      `;
    } else if (state.adminTab === "whatsapp") {
      const rows = (data.whatsapp_subscribers || [])
        .map((sub) => {
          const statusLabel = !sub.active
            ? "Unsubscribed"
            : sub.sandbox_expired
              ? "Expired (72h)"
              : "Active";
          return `
            <tr>
              <td class="mono">${escapeHtml(sub.phone_masked)}</td>
              <td><span class="admin-pill">${escapeHtml((sub.language || "en").toUpperCase())}</span></td>
              <td><span class="admin-pill ${sub.active && !sub.sandbox_expired ? "ok" : ""}">${statusLabel}</span></td>
              <td>${formatTimestamp(sub.subscribed_at)}</td>
              <td>${escapeHtml(sub.last_sent_date || "Not sent yet")}</td>
            </tr>
          `;
        })
        .join("");
      panelHtml = `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
          <span class="muted-small">Daily schedule: 06:00 AM IST via GitHub Actions cron</span>
          <button id="admin-preview-wa-btn" class="ghost-btn" type="button">Preview 6 AM Broadcast (Dry Run)</button>
        </div>
        <div id="admin-wa-preview-result" class="muted-small hidden"></div>
        <div class="admin-table-wrap">
          <table class="admin-table">
            <thead><tr><th>WhatsApp Number</th><th>Lang</th><th>Status</th><th>Subscribed</th><th>Last Sent</th></tr></thead>
            <tbody>${rows || `<tr><td colspan="5" class="muted-small">No WhatsApp subscribers yet.</td></tr>`}</tbody>
          </table>
        </div>
      `;
    }

    body.innerHTML = `${kpis}${tabs}${panelHtml}`;
    body.querySelectorAll("[data-admin-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.adminTab = btn.getAttribute("data-admin-tab");
        renderAdminDashboard();
      });
    });

    const prevWaBtn = document.getElementById("admin-preview-wa-btn");
    if (prevWaBtn) {
      prevWaBtn.addEventListener("click", async () => {
        prevWaBtn.disabled = true;
        const out = document.getElementById("admin-wa-preview-result");
        try {
          const res = await fetch("/api/admin/trigger-daily-whatsapp?dry_run=true", {
            method: "POST",
            headers: authHeaders(),
          });
          const d = await res.json();
          if (out) {
            out.classList.remove("hidden");
            out.textContent = `Dry run (${d.date}): ${d.total_active_subscribers} active subscriber(s), Twilio ${
              d.twilio_configured ? "configured" : "not configured yet"
            }.`;
          }
        } catch (_) {
          if (out) {
            out.classList.remove("hidden");
            out.textContent = "Preview failed.";
          }
        } finally {
          prevWaBtn.disabled = false;
        }
      });
    }
  }

  function pushOverlayHistory(name) {
    try {
      if (!window.history.state || window.history.state.gitaOverlay !== name) {
        window.history.pushState({ gitaOverlay: name }, "");
      }
    } catch (_) {}
  }

  function openSavedSheet() {
    closeAllOverlays();
    renderBookmarks();
    document.getElementById("saved-sheet-backdrop").classList.remove("hidden");
    pushOverlayHistory("saved");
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
            renderInlineSignInBanner();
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
      } catch (_) {
        showToast(isInAppWebView() ? t("webviewSigninTip") : t("signInCancelled"));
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
      if (res.ok) state.config = { ...state.config, ...(await res.json()) };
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

        const emailInput = document.getElementById("suggestion-email");
        if (emailInput && !emailInput.value && data.user.email) {
          emailInput.value = data.user.email;
        }

        if (wasGuest && state.bookmarks.length > 0) {
          state.bookmarks = await migrateGuestBookmarks(data.user.bookmarks || []);
        } else {
          state.bookmarks = data.user.bookmarks || [];
        }

        if (data.user.tracks_progress && typeof data.user.tracks_progress === "object") {
          state.tracksProgress = { ...state.tracksProgress, ...data.user.tracks_progress };
        }
        saveLocalState();
        if (!state.sessionStartedSent) {
          state.sessionStartedSent = true;
          state.sessionStartedAt = Date.now();
          sendSessionHeartbeat(true);
        }
      }
      renderAll();
      const waSel = document.getElementById("wa-lang-select");
      if (waSel && waSel.value !== state.prefs.language) {
        waSel.value = state.prefs.language;
      }
      refreshWhatsAppCardPreview();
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
        pushOverlayHistory("verse");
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

  async function sendFeedback(kind, verseId, email = "", extra = {}) {
    try {
      const res = await fetch("/api/feedback", {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({
          kind,
          verse_id: verseId || null,
          email: email || null,
          name: extra.name || null,
          rating: extra.rating || null,
          note: extra.note || null,
          language: state.prefs.language,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        if (kind === "waitlist") showToast(t("waitlistSuccess"));
        else if (kind !== "suggestion") showToast(t("feedbackThanks"));
        return data;
      }
    } catch (_) {
      showToast(t("saveFailed"));
    }
    return null;
  }

  async function sendQuestion(text) {
    const clean = (text || "").trim();
    if (!clean || state.isSending) return;

    state.isSending = true;
    const sendBtn = document.getElementById("send-btn");
    const loading = document.getElementById("loading-bar");
    const convSec = document.getElementById("conversation-section");
    if (sendBtn) sendBtn.disabled = true;
    convSec.classList.remove("hidden");
    loading.classList.remove("hidden");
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
    const sugNote = document.getElementById("suggestion-note");
    if (sugNote) sugNote.placeholder = t("suggestionPlaceholder");
    const sugEmail = document.getElementById("suggestion-email");
    if (sugEmail) sugEmail.placeholder = t("yourEmailOptional");
    const langSel = document.getElementById("lang-select");
    if (langSel) langSel.value = state.prefs.language;
    const mailAfter = document.getElementById("mailto-after-submit");
    if (mailAfter) mailAfter.textContent = t("sendCopyEmailBtn");
    document.querySelectorAll('a[href^="verses/index.html"]').forEach((a) => {
      a.setAttribute("href", `verses/index.html?lang=${encodeURIComponent(state.prefs.language)}`);
    });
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
          ${
            state.user.is_admin
              ? `<button id="menu-admin-btn" class="dropdown-item" type="button" role="menuitem">
                  <span>📊 Admin Dashboard</span>
                  <span class="admin-pill">Owner</span>
                </button>`
              : ""
          }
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
      const adminBtn = document.getElementById("menu-admin-btn");
      if (adminBtn) {
        adminBtn.addEventListener("click", () => {
          state.menuOpen = false;
          openAdminModal();
        });
      }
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
      const shortLbl = t("signInShort") || "Sign in";
      slot.innerHTML = `
        <button id="signin-btn" class="google-signin-btn" type="button">
          ${fbEnabled ? GOOGLE_G_SVG : ""}
          <span class="signin-label-full">${escapeHtml(lbl)}</span>
          <span class="signin-label-short">${escapeHtml(shortLbl)}</span>
        </button>
      `;
      document.getElementById("signin-btn").addEventListener("click", triggerSignIn);
    }
  }

  function renderInlineSignInBanner() {
    const banner = document.getElementById("inline-signin-banner");
    if (!banner) return;
    if (state.authenticated) {
      banner.classList.add("hidden");
      banner.innerHTML = "";
      return;
    }
    const fbEnabled = state.config.firebase && state.config.firebase.enabled;
    const btnLabel = fbEnabled ? t("inlineSigninBtn") : t("signInDemo");
    const wvTip =
      fbEnabled && isInAppWebView()
        ? `<div class="webview-hint">${escapeHtml(t("webviewSigninTip"))}</div>`
        : "";
    banner.innerHTML = `
      <div class="inline-signin-row">
        <p class="inline-signin-text">${escapeHtml(t("inlineSigninPrompt"))}</p>
        <button id="inline-google-signin-btn" type="button" class="inline-signin-cta">
          ${fbEnabled ? GOOGLE_G_SVG : ""}
          <span>${escapeHtml(btnLabel)}</span>
        </button>
      </div>
      ${wvTip}
    `;
    banner.classList.remove("hidden");
    const cta = document.getElementById("inline-google-signin-btn");
    if (cta) cta.addEventListener("click", triggerSignIn);
  }

  function renderWelcome() {
    const h = document.getElementById("welcome-headline");
    const oneLiner = document.getElementById("site-one-liner");
    const personalSub = document.getElementById("welcome-subtext");
    const avWrap = document.getElementById("hero-user-avatar");

    if (oneLiner) oneLiner.textContent = t("siteOneLiner");

    if (state.welcome) {
      h.textContent = state.welcome.headline;
    }

    if (state.authenticated && state.user) {
      avWrap.innerHTML = renderAvatarHtml(state.user.first_name || "Friend", true);
      avWrap.classList.remove("hidden");
      if (state.welcome && state.welcome.subtext) {
        personalSub.textContent = state.welcome.subtext;
        personalSub.classList.remove("hidden");
      }
    } else {
      avWrap.innerHTML = "";
      avWrap.classList.add("hidden");
      personalSub.classList.add("hidden");
    }
  }

  function renderDailyCard() {
    if (!state.dailyVerse) return;
    const lang = state.prefs.language || "en";
    ensureGujaratiSerifFont(lang);

    const lbl = document.getElementById("daily-card-label");
    lbl.textContent = t("dailyCardTitleGuest");

    const streakPill = document.getElementById("hero-streak-pill");
    if (streakPill) {
      const days = getDisplayStreakDays();
      streakPill.textContent = t("sankalpDay").replace("{n}", String(days));
      streakPill.classList.remove("hidden");
    }

    const refEl = document.getElementById("daily-verse-ref");
    const friendlyRef = formatFriendlyRef(state.dailyVerse, lang);
    refEl.textContent = `— ${friendlyRef}`;
    document.getElementById("daily-meaning").textContent = state.dailyVerse.meaning;

    const sa = document.getElementById("daily-sanskrit");
    sa.textContent = state.prefs.show_devanagari ? state.dailyVerse.sanskrit : state.dailyVerse.iast;

    document.getElementById("daily-verse-link").onclick = () => openVerseDrawer(state.dailyVerse.id, true, true);
    document.getElementById("daily-share-btn").onclick = () => shareOrDownloadCard(state.dailyVerse);

    const waBtn = document.getElementById("daily-wa-share-btn");
    if (waBtn) {
      const origin =
        window.location.origin && window.location.origin.startsWith("http")
          ? window.location.origin
          : "https://gitasaar.cloud.run";
      const slug = shortSlugForVerse(state.dailyVerse.id);
      const shortUrl = lang !== "en" ? `${origin}/v/${slug}?l=${encodeURIComponent(lang)}` : `${origin}/v/${slug}`;
      const waText = `${state.dailyVerse.sanskrit}\n\n${state.dailyVerse.meaning}\n— ${friendlyRef}\n\n${shortUrl}`;
      waBtn.href = `https://wa.me/?text=${encodeURIComponent(waText)}`;
      waBtn.onclick = () => trackEvent("share");
    }

    const bnavShlokas = document.getElementById("bnav-shlokas-link");
    if (bnavShlokas) {
      bnavShlokas.href = `verses/index.html?lang=${encodeURIComponent(lang)}`;
    }

    renderInlineSignInBanner();
  }

  function getActiveTrack() {
    if (!state.tracks.length) return null;
    if (state.selectedTrackId) {
      const explicit = state.tracks.find((tr) => tr.id === state.selectedTrackId);
      if (explicit) return explicit;
    }
    return state.tracks.find((tr) => tr.focus === state.prefs.focus) || state.tracks[0];
  }

  function renderTrackCard() {
    const track = getActiveTrack();
    if (!track) return;
    const lang = state.prefs.language;
    const completed = Array.isArray(state.tracksProgress[track.id]) ? state.tracksProgress[track.id] : [];
    const completedSet = new Set(completed);

    // Populate path switcher dropdown
    const sel = document.getElementById("track-select");
    if (sel) {
      sel.innerHTML = state.tracks
        .map(
          (tr) =>
            `<option value="${escapeHtml(tr.id)}" ${tr.id === track.id ? "selected" : ""}>${escapeHtml(
              tr.title[lang] || tr.title.en
            )}</option>`
        )
        .join("");
    }

    // Default selected step to the first incomplete step (or step 1)
    let activeDayNum = state.selectedStepDay;
    if (!activeDayNum || activeDayNum < 1 || activeDayNum > track.days.length) {
      const firstIncomplete = track.days.find((d) => !completedSet.has(d.day));
      activeDayNum = firstIncomplete ? firstIncomplete.day : 1;
      state.selectedStepDay = activeDayNum;
    }

    const dayObj = track.days[activeDayNum - 1] || track.days[0];
    const isCompleted = completedSet.has(dayObj.day);

    document.getElementById("track-title").textContent = track.title[lang] || track.title.en;
    document.getElementById("track-pct").textContent = `${completed.length}/7 ${t("completedWord")}`;
    const hubPathSub = document.getElementById("hub-path-sub");
    if (hubPathSub) hubPathSub.textContent = `${completed.length}/7 ${t("completedWord")}`;

    // Render 7-step horizontal milestone stepper
    const stepper = document.getElementById("path-stepper");
    stepper.innerHTML = track.days
      .map((d) => {
        const done = completedSet.has(d.day);
        const selCls = d.day === activeDayNum ? "selected" : "";
        const doneCls = done ? "completed" : "";
        const topic = d.topic[lang] || d.topic.en;
        return `
          <button type="button" class="step-node ${doneCls} ${selCls}" role="tab" aria-selected="${d.day === activeDayNum}" data-step-day="${d.day}">
            <span class="step-circle">${done && d.day !== activeDayNum ? "✓" : d.day}</span>
            <span class="step-caption">${escapeHtml(topic)}</span>
          </button>
        `;
      })
      .join("");

    stepper.querySelectorAll("[data-step-day]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedStepDay = Number(btn.getAttribute("data-step-day"));
        renderTrackCard();
      });
    });

    // Update Active Step Focus Card
    document.getElementById("active-step-badge").textContent = `${t("stepLabel")} ${dayObj.day} ${t("ofSeven")}`;
    document.getElementById("active-step-verse").textContent = formatFriendlyRef(dayObj.verse_id, lang);
    document.getElementById("track-next-topic").textContent = dayObj.topic[lang] || dayObj.topic.en;

    const ctaBtn = document.getElementById("track-resume-btn");
    const tpl = isCompleted ? t("reviewStepBtn") : completed.length > 0 ? t("continueStepBtn") : t("beginStepBtn");
    ctaBtn.textContent = tpl.replace("{n}", String(dayObj.day));
    ctaBtn.onclick = async () => {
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
      // Advance preview to next incomplete step for smooth momentum
      const nextStep = track.days.find((d) => !updatedSet.has(d.day));
      if (nextStep) state.selectedStepDay = nextStep.day;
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
    if (!el) return;
    const used = Number(state.quota.used || 0);
    const limit = Number(state.quota.limit || 5);
    const remaining = limit - used;
    if (remaining > 2) {
      el.classList.add("hidden");
      return;
    }
    const tpl = state.authenticated ? t("quotaUser") : t("quotaGuest");
    el.textContent = tpl
      .replace("{used}", String(used))
      .replace("{limit}", String(limit));
    el.classList.remove("hidden");
  }

  function buildDeveloperMailto() {
    const devEmail = state.config.developer_email || "smverma@gmail.com";
    const noteEl = document.getElementById("suggestion-note");
    const note = noteEl ? noteEl.value.trim() : "";
    const stars = state.selectedRating ? `${state.selectedRating}/5 stars` : "Feedback";
    const subject = `GitaSaar Feedback (${stars})`;
    const lines = [];
    if (state.selectedRating) lines.push(`Rating: ${state.selectedRating}/5`);
    if (note) lines.push(`\nSuggestion:\n${note}`);
    else lines.push("\nSuggestion:\n");
    return `mailto:${encodeURIComponent(devEmail)}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join("\n"))}`;
  }

  function updateStarUI(hoverVal = 0) {
    const activeVal = hoverVal || state.selectedRating;
    document.querySelectorAll("#star-rating .star-btn").forEach((btn) => {
      const v = Number(btn.dataset.star);
      btn.classList.toggle("active", v <= activeVal);
      btn.setAttribute("aria-checked", String(v === state.selectedRating));
    });
    const words = t("ratingWords");
    const statusEl = document.getElementById("rating-status-text");
    if (statusEl) {
      statusEl.textContent = activeVal && Array.isArray(words) ? `${activeVal}/5 · ${words[activeVal] || ""}` : "";
    }
    const mailtoHref = buildDeveloperMailto();
    const m1 = document.getElementById("mailto-suggestion-btn");
    const m2 = document.getElementById("mailto-after-submit");
    if (m1) m1.href = mailtoHref;
    if (m2) m2.href = mailtoHref;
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

    const lang = state.prefs.language || "en";
    const citations = data.citations || [];
    const primaryVid = citations.length ? citations[0].id : "";
    let citeFooter = "";
    if (citations.length > 0) {
      const pills = citations
        .map(
          (c) =>
            `<button type="button" class="cite-pill" data-open-verse="${escapeHtml(c.id)}">${escapeHtml(
              formatFriendlyRef(c, lang)
            )}</button>`
        )
        .join("");
      citeFooter = `<div class="msg-citations"><span class="muted-small">${escapeHtml(t("verifiedCitationsLabel"))}</span>${pills}</div>`;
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

    div.innerHTML = `${answerHtml}${appBox}${refBox}${citeFooter}${fbBar}`;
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

    const lang = state.prefs.language || "en";
    const friendlyTitle = formatFriendlyRef(v, lang);
    titleEl.textContent = friendlyTitle;
    const isSaved = state.bookmarks.includes(v.id);
    const origin = window.location.origin && window.location.origin.startsWith("http")
      ? window.location.origin
      : "https://gitasaar.cloud.run";
    const shortSlug = shortSlugForVerse(v.id);
    const verseUrl = lang !== "en" ? `${origin}/v/${shortSlug}?l=${encodeURIComponent(lang)}` : `${origin}/v/${shortSlug}`;
    const waHref = `https://wa.me/?text=${encodeURIComponent(`${v.sanskrit}\n\n${v.meaning}\n— ${friendlyTitle}\n\n${verseUrl}`)}`;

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
                      <span><strong>${escapeHtml(formatFriendlyRef(lk, lang))}</strong></span>
                      <span class="muted-small">→</span>
                    </button>`
                )
                .join("")}
            </div>
          </details>`
        : "";

    const commentaryHtml =
      v.commentary && v.commentary.trim() && v.commentary.trim() !== (v.meaning || "").trim()
        ? `<div class="msg-box">
             <div class="msg-box-title">${escapeHtml(t("explanationLabel"))}</div>
             <div>${renderSafeMarkdown(v.commentary)}</div>
           </div>`
        : "";

    const dailyLifeHtml = v.daily_life
      ? `<div class="msg-box">
           <div class="msg-box-title">${escapeHtml(t("practicalAppLabel"))}</div>
           <div>${escapeHtml(v.daily_life)}</div>
         </div>`
      : "";

    const checkedToday = isReflectionCheckedToday(v.id);
    const reflectionHtml = v.reflection
      ? `<div class="reflection-box">
           <div class="msg-box-title">${escapeHtml(t("reflectionLabel"))}</div>
           <div>${escapeHtml(v.reflection)}</div>
           <button id="drawer-reflection-btn" type="button" class="reflection-check-btn ${checkedToday ? "done" : ""}">${escapeHtml(
             checkedToday ? t("reflectionCheckedBtn") : t("reflectionCheckBtn")
           )}</button>
         </div>`
      : "";

    container.innerHTML = `
      <div class="drawer-actions">
        <button id="drawer-save-btn" class="ghost-btn" type="button">${escapeHtml(isSaved ? t("savedVerse") : t("saveVerse"))}</button>
        <button id="drawer-share-btn" class="ghost-btn" type="button">${escapeHtml(t("shareCard"))}</button>
        <a id="drawer-wa-btn" class="ghost-btn" href="${waHref}" target="_blank" rel="noopener">${escapeHtml(t("whatsappShare"))}</a>
      </div>
      ${state.prefs.show_devanagari ? `<div class="sanskrit-block">${escapeHtml(v.sanskrit)}</div>` : ""}
      <div class="meaning-block">${escapeHtml(v.meaning)}</div>
      <div class="iast-block">${escapeHtml(v.iast)}</div>
      ${commentaryHtml}
      ${dailyLifeHtml}
      ${reflectionHtml}
      ${glossHtml}
      ${crossHtml}
    `;

    document.getElementById("drawer-save-btn").addEventListener("click", () => toggleBookmark(v.id));
    document.getElementById("drawer-share-btn").addEventListener("click", () => shareOrDownloadCard(v));
    const dwa = document.getElementById("drawer-wa-btn");
    if (dwa) dwa.addEventListener("click", () => trackEvent("share"));
    const refBtn = document.getElementById("drawer-reflection-btn");
    if (refBtn) {
      refBtn.addEventListener("click", () => {
        markReflectionCheckedToday(v.id);
        refBtn.classList.add("done");
        refBtn.textContent = t("reflectionCheckedBtn");
        renderDailyCard();
        showToast(t("reflectionCheckedBtn"));
      });
    }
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
    const lang = state.prefs.language || "en";
    list.innerHTML = state.bookmarks
      .map(
        (bid) =>
          `<button type="button" class="list-row-btn" data-open-verse="${escapeHtml(bid)}">
            <span>${escapeHtml(formatFriendlyRef(bid, lang))}</span>
            <span class="muted-small">→</span>
          </button>`
      )
      .join("");
    list.querySelectorAll("[data-open-verse]").forEach((btn) => {
      btn.addEventListener("click", () => openVerseDrawer(btn.getAttribute("data-open-verse"), true, true));
    });
  }

  // Shareable Museum-Framed Shloka Image Card (Zero server CPU + dignified gitasaar.cloud.run attribution!)
  async function shareOrDownloadCard(v) {
    trackEvent("share");
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    const lang = state.prefs.language || "en";
    const slug = slugifyVerse(v.id);
    const friendlyRef = formatFriendlyRef(v, lang);
    const brandLabel = t("brandName") || "GitaSaar";
    const canvas = document.createElement("canvas");
    canvas.width = 1080;
    canvas.height = 1080;
    const ctx = canvas.getContext("2d");

    // Warm champagne-ivory museum parchment gradient
    const grad = ctx.createLinearGradient(0, 0, 0, 1080);
    grad.addColorStop(0, "#fbf4e6");
    grad.addColorStop(0.55, "#fdf8ee");
    grad.addColorStop(1, "#f2e4cc");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 1080, 1080);

    // Double antique-gold rounded museum border
    const drawRoundRect = (x, y, w, h, r) => {
      ctx.beginPath();
      ctx.moveTo(x + r, y);
      ctx.arcTo(x + w, y, x + w, y + h, r);
      ctx.arcTo(x + w, y + h, x, y + h, r);
      ctx.arcTo(x, y + h, x, y, r);
      ctx.arcTo(x, y, x + w, y, r);
      ctx.closePath();
    };
    drawRoundRect(30, 30, 1020, 1020, 36);
    ctx.strokeStyle = "rgba(184, 126, 44, 0.85)";
    ctx.lineWidth = 3;
    ctx.stroke();

    drawRoundRect(46, 46, 988, 988, 26);
    ctx.strokeStyle = "rgba(201, 152, 72, 0.45)";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Centered top masthead crest
    const omChar = lang === "gu" ? "ૐ" : "ॐ";
    ctx.fillStyle = "#a64b14";
    ctx.textAlign = "center";
    ctx.font = "700 32px 'Noto Serif Devanagari', 'Noto Sans Gujarati', Lora, serif";
    ctx.fillText(`${omChar}  ${brandLabel}`, 540, 118);

    // Flanking antique-gold rules
    ctx.strokeStyle = "rgba(184, 126, 44, 0.55)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(220, 108); ctx.lineTo(395, 108);
    ctx.moveTo(685, 108); ctx.lineTo(860, 108);
    ctx.stroke();

    // Localized scripture reference
    ctx.fillStyle = "#a64b14";
    ctx.font = "600 28px Lora, 'Noto Serif Devanagari', 'Noto Sans Gujarati', Georgia, serif";
    ctx.fillText(friendlyRef, 540, 194);

    // Auto-fit Sanskrit shloka
    let saFont = 42;
    let saLines = [];
    while (saFont >= 26) {
      ctx.font = `600 ${saFont}px 'Noto Serif Devanagari', 'Noto Sans Devanagari', serif`;
      saLines = wrapText(ctx, v.sanskrit, 880);
      if (saLines.length * (saFont + 20) <= 320) break;
      saFont -= 2;
    }

    ctx.fillStyle = "#321206";
    ctx.font = `600 ${saFont}px 'Noto Serif Devanagari', 'Noto Sans Devanagari', serif`;
    let y = 278;
    for (const line of saLines) {
      ctx.fillText(line, 540, y);
      y += saFont + 20;
    }

    // Center antique-gold diamond ornament
    y += 12;
    ctx.strokeStyle = "rgba(200, 146, 60, 0.65)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(420, y); ctx.lineTo(525, y);
    ctx.moveTo(555, y); ctx.lineTo(660, y);
    ctx.stroke();
    ctx.fillStyle = "#c8923c";
    ctx.beginPath();
    ctx.moveTo(540, y - 6); ctx.lineTo(546, y); ctx.lineTo(540, y + 6); ctx.lineTo(534, y);
    ctx.closePath();
    ctx.fill();
    y += 60;

    // Auto-fit localized meaning
    ctx.fillStyle = "#241a13";
    let fontSize = 33;
    let lines = [];
    const maxMeaningY = 930;
    while (fontSize >= 22) {
      ctx.font = `500 ${fontSize}px Lora, 'Noto Serif Devanagari', 'Noto Sans Gujarati', Georgia, serif`;
      lines = wrapText(ctx, v.meaning, 890);
      if (y + lines.length * (fontSize + 15) <= maxMeaningY) break;
      fontSize -= 2;
    }
    for (const line of lines) {
      if (y > maxMeaningY) break;
      ctx.fillText(line, 540, y);
      y += fontSize + 15;
    }

    // Dignified subtle watermark for word-of-mouth discovery
    ctx.fillStyle = "rgba(122, 74, 26, 0.85)";
    ctx.font = "600 22px 'Plus Jakarta Sans', 'Noto Sans Devanagari', sans-serif";
    ctx.fillText("Free 6 AM Shloka  •  gitasaar.cloud.run", 540, 1004);
    ctx.textAlign = "start";

    const filename = `${slug}-gitasaar.png`;
    canvas.toBlob(async (blob) => {
      if (blob && navigator.share && navigator.canShare) {
        const file = new File([blob], filename, { type: "image/png" });
        if (navigator.canShare({ files: [file] })) {
          try {
            await navigator.share({ files: [file] });
            return;
          } catch (err) {
            if (err && err.name === "AbortError") return;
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
    state.selectedTrackId = null;
    state.selectedStepDay = null;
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
    updateStarUI();
  }

  // ------------------------------------------------------------------
  // Event Binding & Boot
  // ------------------------------------------------------------------
  document.addEventListener("DOMContentLoaded", async () => {
    loadLocalState();
    initFontScaleToggle();
    if (window.innerWidth > 880) initHeroBackdropRotation();

    // Mobile Tabbed App Shell & Desktop Smooth Jump Controller
    const setActiveTab = (tabName, scrollDesktop = true) => {
      const valid = ["home", "path", "whatsapp", "feedback"].includes(tabName) ? tabName : "home";
      document.body.setAttribute("data-active-tab", valid);
      document.querySelectorAll("#mobile-bottom-nav .bnav-btn").forEach((b) => {
        b.classList.toggle("active", b.getAttribute("data-nav-tab") === valid);
      });
      if (window.innerWidth <= 880) {
        window.scrollTo({ top: 0, behavior: "auto" });
      } else if (scrollDesktop) {
        const map = {
          home: null,
          path: "path-section",
          whatsapp: "whatsapp-section",
          feedback: "feedback-section",
        };
        const targetId = map[valid];
        if (targetId) {
          const el = document.getElementById(targetId);
          if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
        } else {
          window.scrollTo({ top: 0, behavior: "smooth" });
        }
      }
    };
    setActiveTab("home", false);
    document.querySelectorAll("[data-nav-tab]").forEach((el) => {
      el.addEventListener("click", (e) => {
        const tab = el.getAttribute("data-nav-tab");
        if (!tab) return;
        e.preventDefault();
        setActiveTab(tab, true);
      });
    });

    const params = new URLSearchParams(window.location.search);
    if (params.get("mode") === "deep" || params.get("mode") === "deep_dive") state.prefs.depth = "deep";
    const urlLang = params.get("lang") || params.get("l");
    if (["en", "hi", "mr", "gu"].includes(urlLang)) {
      state.urlLangOverride = urlLang;
      state.prefs.language = state.urlLangOverride;
      saveLocalState();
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

    const trackSelect = document.getElementById("track-select");
    if (trackSelect) {
      trackSelect.addEventListener("change", (e) => {
        state.selectedTrackId = e.target.value;
        state.selectedStepDay = null;
        renderTrackCard();
      });
    }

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

    // Developer Contact: Interactive Star Rating & Suggestion Form
    document.querySelectorAll("#star-rating .star-btn").forEach((btn) => {
      btn.addEventListener("mouseenter", () => updateStarUI(Number(btn.dataset.star)));
      btn.addEventListener("mouseleave", () => updateStarUI(0));
      btn.addEventListener("click", () => {
        state.selectedRating = Number(btn.dataset.star);
        updateStarUI(0);
      });
    });

    const sugNoteEl = document.getElementById("suggestion-note");
    if (sugNoteEl) {
      sugNoteEl.addEventListener("input", () => updateStarUI(0));
    }

    const contactForm = document.getElementById("contact-feedback-form");
    if (contactForm) {
      contactForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const note = (document.getElementById("suggestion-note").value || "").trim();
        const email = (document.getElementById("suggestion-email").value || "").trim();
        if (!state.selectedRating && !note) {
          showToast(t("needRatingOrNote"));
          return;
        }
        const submitBtn = document.getElementById("suggestion-submit-btn");
        submitBtn.disabled = true;
        const mailtoBeforeClear = buildDeveloperMailto();
        const res = await sendFeedback("suggestion", "", email, {
          rating: state.selectedRating || null,
          note,
          name: (state.user && state.user.first_name) || "",
        });
        submitBtn.disabled = false;
        if (res && res.recorded) {
          const banner = document.getElementById("suggestion-success-banner");
          const afterLink = document.getElementById("mailto-after-submit");
          if (afterLink) afterLink.href = mailtoBeforeClear;
          if (banner) banner.classList.remove("hidden");
          document.getElementById("suggestion-note").value = "";
          showToast(t("suggestionSavedMsg"));
        }
      });
    }

    // First-Visit Google vs Guest Welcome Gate
    const gateGoogleBtn = document.getElementById("gate-google-btn");
    const gateGuestBtn = document.getElementById("gate-guest-btn");
    if (gateGoogleBtn) {
      gateGoogleBtn.addEventListener("click", () => {
        try { localStorage.setItem(LS_ENTRY_SEEN_KEY, "1"); } catch (_) {}
        closeAllOverlays();
        triggerSignIn();
      });
    }
    if (gateGuestBtn) {
      gateGuestBtn.addEventListener("click", () => {
        try { localStorage.setItem(LS_ENTRY_SEEN_KEY, "1"); } catch (_) {}
        closeAllOverlays();
      });
    }

    // Admin Dashboard Modal Controls
    const closeAdminBtn = document.getElementById("close-admin-btn");
    const refreshAdminBtn = document.getElementById("admin-refresh-btn");
    if (closeAdminBtn) closeAdminBtn.addEventListener("click", closeAllOverlays);
    if (refreshAdminBtn) refreshAdminBtn.addEventListener("click", openAdminModal);

    // Daily 6:00 AM WhatsApp Shloka Subscribe Form & Live Card Preview
    const waLangSel = document.getElementById("wa-lang-select");
    if (waLangSel) {
      waLangSel.addEventListener("change", refreshWhatsAppCardPreview);
    }
    const waForm = document.getElementById("wa-subscribe-form");
    if (waForm) {
      waForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const phoneInput = document.getElementById("wa-phone-input");
        const submitBtn = document.getElementById("wa-submit-btn");
        const banner = document.getElementById("wa-success-banner");
        const phone = (phoneInput.value || "").trim();
        if (!phone) return;
        submitBtn.disabled = true;
        try {
          const res = await fetch("/api/whatsapp/subscribe", {
            method: "POST",
            headers: authHeaders(),
            body: JSON.stringify({
              phone,
              language: (waLangSel && waLangSel.value) || state.prefs.language,
              focus: state.prefs.focus,
            }),
          });
          const data = await res.json();
          if (!res.ok) {
            showToast(data.detail || t("saveFailed"));
            return;
          }
          const isLive = Boolean(data.twilio_live);
          const msg = (isLive ? t("waSubscribedMsg") : t("waWaitlistMsg")).replace(
            "{phone}",
            data.phone_masked || phone
          );
          if (banner) {
            const v = state.dailyVerse;
            const langNow = (waLangSel && waLangSel.value) || state.prefs.language || "en";
            const refTxt = v ? formatFriendlyRef(v, langNow) : "GitaSaar";
            const origin = window.location.origin && window.location.origin.startsWith("http")
              ? window.location.origin
              : "https://gitasaar.cloud.run";
            const slug = v ? shortSlugForVerse(v.id) : "2-47";
            const shareUrl = langNow !== "en" ? `${origin}/v/${slug}?l=${langNow}` : `${origin}/v/${slug}`;
            const waNowText = v
              ? `${v.sanskrit}\n\n${v.meaning}\n— ${refTxt}\n\n${shareUrl}`
              : shareUrl;
            const waNowHref = `https://wa.me/?text=${encodeURIComponent(waNowText)}`;
            if (isLive) {
              banner.innerHTML = `<span>${escapeHtml(msg)}</span> <a class="text-link-btn" href="${waNowHref}" target="_blank" rel="noopener">${escapeHtml(
                t("shareTodayBtn")
              )}</a> · <a class="subtle-link" href="${escapeHtml(
                data.unsubscribe_url
              )}" target="_blank" rel="noopener">${escapeHtml(t("waUnsubLinkLabel"))}</a>`;
            } else {
              banner.innerHTML = `<span>${escapeHtml(msg)}</span><a class="text-link-btn" href="${waNowHref}" target="_blank" rel="noopener">${escapeHtml(
                t("waTryNowBtn")
              )}</a>`;
            }
            banner.classList.remove("hidden");
          }
          phoneInput.value = "";
          showToast(msg);
        } catch (_) {
          showToast(t("connectionErr"));
        } finally {
          submitBtn.disabled = false;
        }
      });
    }

    // Session Duration Beacons (free-tier safe: only on pagehide + max once every 30 min while active!)
    window.addEventListener("pagehide", () => sendSessionHeartbeat(false));
    setInterval(() => {
      if (document.visibilityState === "visible") sendSessionHeartbeat(false);
    }, 1800000);

    // Android hardware Back button cleanly closes open Verse / Saved sheets
    window.addEventListener("popstate", () => {
      const hasOpenOverlay = [
        "verse-sheet-backdrop",
        "saved-sheet-backdrop",
        "prefs-modal",
        "local-auth-modal",
        "admin-modal",
      ].some((id) => {
        const el = document.getElementById(id);
        return el && !el.classList.contains("hidden");
      });
      if (hasOpenOverlay) closeAllOverlays();
    });

    document.getElementById("open-saved-btn").addEventListener("click", openSavedSheet);
    document.getElementById("close-verse-sheet").addEventListener("click", closeAllOverlays);
    document.getElementById("close-saved-sheet").addEventListener("click", closeAllOverlays);

    [
      "verse-sheet-backdrop",
      "saved-sheet-backdrop",
      "prefs-modal",
      "local-auth-modal",
      "waitlist-modal",
      "welcome-gate-modal",
      "admin-modal",
    ].forEach((id) => {
      const el = document.getElementById(id);
      if (el) {
        el.addEventListener("click", (e) => {
          if (e.target.id === id) {
            if (id === "welcome-gate-modal") {
              try { localStorage.setItem(LS_ENTRY_SEEN_KEY, "1"); } catch (_) {}
            }
            closeAllOverlays();
          }
        });
      }
    });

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

    const closeLocalAuth = document.getElementById("close-local-auth");
    if (closeLocalAuth) closeLocalAuth.addEventListener("click", closeAllOverlays);
    const localAuthForm = document.getElementById("local-auth-form");
    if (localAuthForm) {
      localAuthForm.addEventListener("submit", async (e) => {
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
      });
    }

    const openWaitlistBtn = document.getElementById("open-waitlist-btn");
    const closeWaitlistBtn = document.getElementById("close-waitlist");
    const waitlistForm = document.getElementById("waitlist-form");
    if (openWaitlistBtn) {
      openWaitlistBtn.addEventListener("click", () => {
        closeAllOverlays();
        const wm = document.getElementById("waitlist-modal");
        if (wm) wm.classList.remove("hidden");
      });
    }
    if (closeWaitlistBtn) closeWaitlistBtn.addEventListener("click", closeAllOverlays);
    if (waitlistForm) {
      waitlistForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const email = document.getElementById("waitlist-email-input").value.trim();
        if (!email) return;
        await sendFeedback("waitlist", "", email);
        document.getElementById("waitlist-email-input").value = "";
        closeAllOverlays();
      });
    }

    await Promise.all([fetchConfig(), fetchTracks()]);
    const devPill = document.getElementById("dev-email-pill");
    if (devPill && state.config.developer_email) {
      devPill.href = `mailto:${encodeURIComponent(state.config.developer_email)}?subject=GitaSaar%20Feedback`;
      const span = devPill.querySelector("span:last-child");
      if (span) span.textContent = state.config.developer_email;
    }

    const firebaseHandledMe = await initFirebaseIfConfigured();
    if (!firebaseHandledMe) {
      await fetchMe();
    }

    if (params.get("verse")) {
      await openVerseDrawer(params.get("verse"), false, true);
    } else if (params.get("ask")) {
      sendQuestion(params.get("ask"));
    } else {
      maybeShowWelcomeGate();
    }
  });
})();
