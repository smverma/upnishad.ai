/**
 * Upnishad.ai Frontend Controller (v2.0)
 * - Multilingual UI & AI routing: EN / HI / MR / GU
 * - Progressive Google Sign-In (Firebase Auth when configured, seamless Local Profile fallback otherwise)
 * - 0-token Contextual Welcome & Daily Shloka + 7-Day Study Tracks
 * - Glass-Box Citation Drawer + Client-Side Canvas Shareable Shloka Card
 * - Safe HTML-escaped Markdown rendering (Zero XSS)
 */
(() => {
  const LS_PREFS_KEY = "upnishad_prefs_v2";
  const LS_BOOKMARKS_KEY = "upnishad_bookmarks_v2";
  const LS_LOCAL_USER_KEY = "upnishad_local_user_v2";
  const LS_TRACK_KEY = "upnishad_track_v2";

  const state = {
    config: { firebase: { enabled: false }, guest_daily_quota: 5, user_daily_quota: 20 },
    authenticated: false,
    authMode: "guest",
    idToken: null,
    localUser: null, // { uid, firstName, email }
    user: null,
    prefs: {
      language: "en",
      focus: "mental_clarity",
      depth: "practical",
      corpus: "both",
      show_devanagari: true,
      onboarded: false,
    },
    welcome: null,
    dailyVerse: null,
    currentVerse: null,
    starterChips: [],
    bookmarks: [],
    tracks: [],
    activeTrack: { id: "isha_7day", day: 1, completed_days: [] },
    quota: { used: 0, limit: 5 },
    history: [], // 3-turn sliding window sent to /api/ask
    firebaseAuth: null,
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

  function t(key) {
    const dict = (window.UPNISHAD_I18N && window.UPNISHAD_I18N[state.prefs.language]) || window.UPNISHAD_I18N.en;
    return dict[key] || window.UPNISHAD_I18N.en[key] || key;
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.remove("hidden");
    setTimeout(() => el.classList.add("hidden"), 2600);
  }

  function authHeaders() {
    const headers = { "Content-Type": "application/json" };
    if (state.idToken) {
      headers["Authorization"] = `Bearer ${state.idToken}`;
    } else if (state.localUser && state.localUser.uid) {
      headers["X-Local-User"] = `${state.localUser.uid}|${state.localUser.firstName}|${state.localUser.email || ""}`;
    }
    return headers;
  }

  // ------------------------------------------------------------------
  // Persistence (Local Storage for Guests; Backend API for Signed-In)
  // ------------------------------------------------------------------
  function loadLocalState() {
    try {
      const savedPrefs = JSON.parse(localStorage.getItem(LS_PREFS_KEY) || "null");
      if (savedPrefs) state.prefs = { ...state.prefs, ...savedPrefs };
      const savedBookmarks = JSON.parse(localStorage.getItem(LS_BOOKMARKS_KEY) || "null");
      if (Array.isArray(savedBookmarks)) state.bookmarks = savedBookmarks;
      const savedLocalUser = JSON.parse(localStorage.getItem(LS_LOCAL_USER_KEY) || "null");
      if (savedLocalUser && savedLocalUser.uid) state.localUser = savedLocalUser;
      const savedTrack = JSON.parse(localStorage.getItem(LS_TRACK_KEY) || "null");
      if (savedTrack && savedTrack.id) state.activeTrack = savedTrack;
    } catch (_) {
      // Ignore storage errors in private browsing
    }
  }

  function saveLocalState() {
    try {
      localStorage.setItem(LS_PREFS_KEY, JSON.stringify(state.prefs));
      localStorage.setItem(LS_BOOKMARKS_KEY, JSON.stringify(state.bookmarks));
      localStorage.setItem(LS_TRACK_KEY, JSON.stringify(state.activeTrack));
      if (state.localUser) localStorage.setItem(LS_LOCAL_USER_KEY, JSON.stringify(state.localUser));
      else localStorage.removeItem(LS_LOCAL_USER_KEY);
    } catch (_) {}
  }

  // ------------------------------------------------------------------
  // Dynamic Firebase Auth SDK Initialization (Zero overhead if unset)
  // ------------------------------------------------------------------
  async function initFirebaseIfConfigured() {
    const fb = state.config.firebase;
    if (!fb || !fb.enabled) return;
    try {
      const appMod = await import("https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js");
      const authMod = await import("https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js");
      const fbApp = appMod.initializeApp(fb);
      state.firebaseAuth = { auth: authMod.getAuth(fbApp), mod: authMod };
      authMod.onAuthStateChanged(state.firebaseAuth.auth, async (fbUser) => {
        if (fbUser) {
          state.idToken = await fbUser.getIdToken();
          await fetchMe();
        } else {
          state.idToken = null;
          state.authenticated = false;
          await fetchMe();
        }
      });
    } catch (err) {
      console.warn("Firebase Web SDK failed to load; falling back to guest/local mode:", err);
    }
  }

  async function triggerSignIn() {
    if (state.firebaseAuth) {
      const provider = new state.firebaseAuth.mod.GoogleAuthProvider();
      try {
        const res = await state.firebaseAuth.mod.signInWithPopup(state.firebaseAuth.auth, provider);
        state.idToken = await res.user.getIdToken();
        await fetchMe();
        if (!state.prefs.onboarded) openPrefsModal();
      } catch (err) {
        showToast("Google Sign-In cancelled.");
      }
      return;
    }
    // Seamless local profile modal when Firebase keys are not configured yet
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
      state.authenticated = Boolean(data.authenticated);
      state.authMode = data.auth_mode || "guest";
      state.welcome = data.welcome;
      state.dailyVerse = data.daily_verse;
      state.starterChips = data.starter_chips || [];
      state.quota = data.quota || state.quota;

      if (state.authenticated && data.user) {
        state.user = data.user;
        state.prefs = { ...state.prefs, ...(data.preferences || {}) };
        state.bookmarks = data.user.bookmarks || [];
        if (data.user.active_track && data.user.active_track.id) {
          state.activeTrack = data.user.active_track;
        }
        saveLocalState();
      }
      if (!state.currentVerse && state.dailyVerse) {
        await openVerseDrawer(state.dailyVerse.id, false);
      }
      renderAll();
    } catch (err) {
      console.error("Failed to fetch /api/me:", err);
    }
  }

  async function openVerseDrawer(verseId, recordProgress = true) {
    try {
      const res = await fetch(`/api/verse/${encodeURIComponent(verseId)}?lang=${state.prefs.language}`);
      if (!res.ok) return;
      state.currentVerse = await res.json();
      renderVerseDrawer();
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

  async function sendQuestion(text) {
    const clean = (text || "").trim();
    if (!clean) return;

    appendUserMessage(clean);
    const loading = document.getElementById("loading-bar");
    loading.classList.remove("hidden");

    try {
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
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        appendBotMessage({
          answer: data.message || data.detail || "Unable to process request right now.",
          citations: [],
          meta: { source: "error" },
        });
        if (data.quota) state.quota = data.quota;
        renderQuota();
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
        await openVerseDrawer(data.citations[0].id, true);
      }
      renderQuota();
    } catch (err) {
      appendBotMessage({ answer: "Connection error. Please retry.", citations: [], meta: { source: "error" } });
    } finally {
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
    vLink.onclick = () => openVerseDrawer(state.dailyVerse.id);

    const sa = document.getElementById("daily-sanskrit");
    sa.textContent = state.prefs.show_devanagari ? state.dailyVerse.sanskrit : state.dailyVerse.iast;
    document.getElementById("daily-meaning").textContent = state.dailyVerse.meaning;
  }

  function renderTrackCard() {
    if (!state.tracks.length) return;
    const lang = state.prefs.language;
    const track =
      state.tracks.find((tr) => tr.focus === state.prefs.focus) ||
      state.tracks.find((tr) => tr.id === state.activeTrack.id) ||
      state.tracks[0];
    const currentDay = Math.min(7, Math.max(1, state.activeTrack.day || 1));
    const dayObj = track.days[currentDay - 1] || track.days[0];
    const completedCount = (state.activeTrack.completed_days || []).length;

    document.getElementById("track-title").textContent = track.title[lang] || track.title.en;
    document.getElementById("track-pct").textContent = `${completedCount}/7`;
    document.getElementById("track-next-topic").textContent =
      `Day ${dayObj.day}: ${dayObj.topic[lang] || dayObj.topic.en} (${dayObj.verse_id})`;
    document.getElementById("track-progress-fill").style.width = `${Math.max(14, Math.round((completedCount / 7) * 100))}%`;

    document.getElementById("track-resume-btn").onclick = async () => {
      await openVerseDrawer(dayObj.verse_id, false);
      const completed = new Set(state.activeTrack.completed_days || []);
      completed.add(dayObj.day);
      state.activeTrack = {
        id: track.id,
        day: Math.min(7, dayObj.day + 1),
        completed_days: Array.from(completed),
      };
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

  function appendBotMessage(data) {
    const hist = document.getElementById("chat-history");
    const div = document.createElement("div");
    div.className = "msg msg-bot";

    const citations = data.citations || [];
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

    div.innerHTML = `${citeHeader}${answerHtml}${appBox}${refBox}`;
    div.querySelectorAll("[data-open-verse]").forEach((btn) => {
      btn.addEventListener("click", () => openVerseDrawer(btn.getAttribute("data-open-verse")));
    });
    hist.appendChild(div);
    div.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function renderVerseDrawer() {
    const container = document.getElementById("verse-drawer-body");
    const v = state.currentVerse;
    if (!v) return;
    const isSaved = state.bookmarks.includes(v.id);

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
        </div>
      </div>
      ${state.prefs.show_devanagari ? `<div class="sanskrit-block">${escapeHtml(v.sanskrit)}</div>` : ""}
      <div class="iast-block">${escapeHtml(v.iast)}</div>
      <div class="meaning-block">${escapeHtml(v.meaning)}</div>
      ${glossHtml}
      ${crossHtml}
    `;

    document.getElementById("drawer-save-btn").addEventListener("click", () => toggleBookmark(v.id));
    document.getElementById("drawer-share-btn").addEventListener("click", () => downloadShareCard(v));
    container.querySelectorAll("[data-open-verse]").forEach((btn) => {
      btn.addEventListener("click", () => openVerseDrawer(btn.getAttribute("data-open-verse")));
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
      btn.addEventListener("click", () => openVerseDrawer(btn.getAttribute("data-open-verse")));
    });
  }

  // Client-side Canvas Shareable Shloka Card (Zero Server Cost!)
  function downloadShareCard(v) {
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
    ctx.font = "600 32px Outfit, sans-serif";
    ctx.fillText("ॐ  UPNISHAD.AI  •  CITATION-VERIFIED VEDANTA", 96, 130);

    ctx.fillStyle = "#ffd08a";
    ctx.font = "600 38px Outfit, sans-serif";
    ctx.fillText(v.ref_display, 96, 210);

    ctx.fillStyle = "#ffffff";
    ctx.font = "500 40px 'Noto Sans Devanagari', sans-serif";
    let y = 310;
    for (const line of wrapText(ctx, v.sanskrit, 880)) {
      ctx.fillText(line, 96, y);
      y += 62;
    }

    y += 30;
    ctx.fillStyle = "#d4d8e4";
    ctx.font = "400 32px Outfit, 'Noto Sans Devanagari', 'Noto Sans Gujarati', sans-serif";
    for (const line of wrapText(ctx, v.meaning, 880).slice(0, 8)) {
      ctx.fillText(line, 96, y);
      y += 48;
    }

    ctx.fillStyle = "#9aa2b6";
    ctx.font = "500 26px Outfit, sans-serif";
    ctx.fillText("upnishad.ai  —  AI as Lamp, Not Guru", 96, 985);

    const a = document.createElement("a");
    a.download = `${v.id.toLowerCase().replace(/[^a-z0-9]+/g, "-")}-upnishad-ai.png`;
    a.href = canvas.toDataURL("image/png");
    a.click();
    showToast(t("cardDownloaded"));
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
  // Preference Onboarding Modal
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
          `<button type="button" class="opt-btn ${draftPrefs[key] === val ? "selected" : ""}" data-opt-val="${escapeHtml(String(val))}">${escapeHtml(lbl)}</button>`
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
    renderOptionGroup("pref-lang-grid", [
      ["en", "English"],
      ["hi", "हिन्दी"],
      ["mr", "मराठी"],
      ["gu", "ગુજરાતી"],
    ], "language");
    renderOptionGroup("pref-focus-grid", [
      ["mental_clarity", t("focusMental")],
      ["dharma_purpose", t("focusDharma")],
      ["advaita_philosophy", t("focusAdvaita")],
      ["daily_verse", t("focusDaily")],
    ], "focus");
    renderOptionGroup("pref-depth-grid", [
      ["practical", t("modePractical")],
      ["deep", t("modeDeep")],
    ], "depth");
    renderOptionGroup("pref-corpus-grid", [
      ["both", t("corpusBoth")],
      ["gita", t("corpusGita")],
      ["upanishads", t("corpusUpanishads")],
    ], "corpus");
    renderOptionGroup("pref-script-grid", [
      [true, t("scriptFull")],
      [false, t("scriptSimple")],
    ], "show_devanagari");
  }

  async function savePreferences() {
    state.prefs = { ...draftPrefs, onboarded: true };
    saveLocalState();
    document.getElementById("prefs-modal").classList.add("hidden");

    if (state.authenticated) {
      const hr = new Date().getHours();
      const res = await fetch(`/api/preferences?hour=${hr}`, {
        method: "PUT",
        headers: authHeaders(),
        body: JSON.stringify(state.prefs),
      });
      if (res.ok) {
        const data = await res.json();
        state.welcome = data.welcome;
        state.dailyVerse = data.daily_verse;
        state.starterChips = data.starter_chips || [];
      }
    } else {
      await fetchMe();
    }
    if (state.currentVerse) await openVerseDrawer(state.currentVerse.id, false);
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
    renderVerseDrawer();
    renderBookmarks();
  }

  // ------------------------------------------------------------------
  // Event Binding & Boot
  // ------------------------------------------------------------------
  document.addEventListener("DOMContentLoaded", async () => {
    loadLocalState();

    // Respect URL deep-link params (?mode=deep&verse=BG+2.47&lang=hi)
    const params = new URLSearchParams(window.location.search);
    if (params.get("mode") === "deep" || params.get("mode") === "deep_dive") state.prefs.depth = "deep";
    if (["en", "hi", "mr", "gu"].includes(params.get("lang"))) state.prefs.language = params.get("lang");

    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        state.prefs.language = btn.dataset.lang;
        saveLocalState();
        if (state.authenticated) {
          await fetch(`/api/preferences?hour=${new Date().getHours()}`, {
            method: "PUT",
            headers: authHeaders(),
            body: JSON.stringify({ language: state.prefs.language }),
          });
        }
        await fetchMe();
        if (state.currentVerse) await openVerseDrawer(state.currentVerse.id, false);
      });
    });

    document.getElementById("mode-practical").addEventListener("click", () => {
      state.prefs.depth = "practical";
      saveLocalState();
      renderModeToggle();
    });
    document.getElementById("mode-deep").addEventListener("click", () => {
      state.prefs.depth = "deep";
      saveLocalState();
      renderModeToggle();
    });

    document.getElementById("ask-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("user-input");
      const val = input.value.trim();
      if (!val) return;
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
      const slug = (email || name).toLowerCase().replace(/[^a-z0-9]/g, "").slice(0, 24) || "user";
      state.localUser = { uid: slug, firstName: name, email };
      saveLocalState();
      document.getElementById("local-auth-modal").classList.add("hidden");
      await fetchMe();
      if (!state.prefs.onboarded) openPrefsModal();
    });

    await Promise.all([fetchConfig(), fetchTracks()]);
    await initFirebaseIfConfigured();
    await fetchMe();

    if (params.get("verse")) {
      await openVerseDrawer(params.get("verse"), false);
    }
    if (params.get("ask")) {
      sendQuestion(params.get("ask"));
    }
  });
})();
