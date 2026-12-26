#!/usr/bin/env python3
"""Zero-cost GTM SEO Static Verse Page Generator for GitaSaar.

Features:
- Guarantees Famous Shlokas, Landmark Bhagavad Gita verses, ALL Upanishad mantras,
  and ALL cross-linked targets are generated (zero 404 cross-links).
- Full multilingual support (EN / HI / MR / GU) synced with main app's
  `localStorage["upnishad_prefs_v2"]` and `?lang=` query parameter + inline switcher.
- Complete, untruncated Sanskrit shloka displayed prominently first, followed by
  the user's chosen language meaning, with other languages neatly collapsible.
- Clean image-only card share (`navigator.share({ files: [file] })`) and live-origin
  WhatsApp link (never dumps redundant text or stale domains).
"""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.rag.corpus import ScriptureCorpus

OUT_DIR = ROOT / "frontend" / "verses"
FRONTEND_DIR = ROOT / "frontend"
SITE_URL = "https://gitasaar.cloud.run"

FAMOUS_SHLOKA_LOCALIZED = {
    "SHLOKA 1": {
        "en": "Asato Mā Sadgamaya",
        "hi": "असतो मा सद्गमय",
        "mr": "असतो मा सद्गमय",
        "gu": "અસતો મા સદ્ગમય",
    },
    "SHLOKA 2": {
        "en": "Sarve Bhavantu Sukhinaḥ",
        "hi": "सर्वे भवन्तु सुखिनः",
        "mr": "सर्वे भवन्तु सुखिनः",
        "gu": "સર્વે ભવન્તુ સુખિનઃ",
    },
    "SHLOKA 3": {
        "en": "Vasudhaiva Kuṭumbakam",
        "hi": "वसुधैव कुटुम्बकम्",
        "mr": "वसुधैव कुटुम्बकम्",
        "gu": "વસુધૈવ કુટુમ્બકમ્",
    },
    "SHLOKA 4": {
        "en": "Satyameva Jayate",
        "hi": "सत्यमेव जयते",
        "mr": "सत्यमेव जयते",
        "gu": "સત્યમેવ જયતે",
    },
    "SHLOKA 5": {
        "en": "Gāyatrī Mantra",
        "hi": "गायत्री मंत्र",
        "mr": "गायत्री मंत्र",
        "gu": "ગાયત્રી મંત્ર",
    },
    "SHLOKA 6": {
        "en": "Saha Nāvavatu",
        "hi": "सह नाववतु",
        "mr": "सह नाववतु",
        "gu": "સહ નાવવતુ",
    },
    "SHLOKA 7": {
        "en": "Vidyā Dadāti Vinayam",
        "hi": "विद्या ददाति विनयम्",
        "mr": "विद्या ददाति विनयम्",
        "gu": "વિદ્યા દદાતિ વિનયમ્",
    },
    "SHLOKA 8": {
        "en": "Ahiṁsā Paramo Dharmaḥ",
        "hi": "अहिंसा परमो धर्मः",
        "mr": "अहिंसा परमो धर्मः",
        "gu": "અહિંસા પરમો ધર્મઃ",
    },
}

LANDMARK_GITA_IDS = [
    "BG 2.47", "BG 2.14", "BG 6.5", "BG 2.22", "BG 4.7", "BG 4.8",
    "BG 12.13", "BG 18.66", "BG 2.20", "BG 2.56", "BG 2.62", "BG 6.26",
]


def slugify(verse_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", verse_id.lower()).strip("-")


def format_sanskrit_poetry(text: str) -> str:
    s = (text or "").strip()
    s = re.sub(r"\s*\|\|\s*\d+\s*\|\|\s*", " ॥\n", s)
    s = re.sub(r"\s*\|\|\s*", " ॥", s)
    s = re.sub(r"\s*\|\s*", " ।\n", s)
    return "\n".join(line.strip() for line in s.splitlines() if line.strip())


def word_truncate(text: str, max_len: int = 152) -> str:
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if len(clean) <= max_len:
        return clean
    cut = clean[:max_len].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def localized_titles(v: dict) -> dict:
    vid = (v.get("id") or "").upper().strip()
    if vid in FAMOUS_SHLOKA_LOCALIZED:
        return dict(FAMOUS_SHLOKA_LOCALIZED[vid])
    m = re.match(r"^BG\s+(\d+)\.(\d+)$", vid)
    if m:
        ch, vs = m.group(1), m.group(2)
        return {
            "en": v.get("ref_display") or f"Bhagavad Gita {ch}.{vs}",
            "hi": f"श्रीमद्भगवद्गीता, अध्याय {ch}, श्लोक {vs}",
            "mr": f"श्रीमद्भगवद्गीता, अध्याय {ch}, श्लोक {vs}",
            "gu": f"શ્રીમદ્ભગવદ્ગીતા, અધ્યાય {ch}, શ્લોક {vs}",
        }
    m = re.match(r"^ISHA\s+(\d+)$", vid)
    if m:
        n = m.group(1)
        return {
            "en": v.get("ref_display") or f"Isha Upanishad, Mantra {n}",
            "hi": f"ईश उपनिषद, मंत्र {n}",
            "mr": f"ईश उपनिषद, मंत्र {n}",
            "gu": f"ઈશ ઉપનિષદ, મંત્ર {n}",
        }
    m = re.match(r"^MANDUKYA\s+(\d+)$", vid)
    if m:
        n = m.group(1)
        return {
            "en": v.get("ref_display") or f"Mandukya Upanishad, Mantra {n}",
            "hi": f"माण्डूक्य उपनिषद, मंत्र {n}",
            "mr": f"माण्डूक्य उपनिषद, मंत्र {n}",
            "gu": f"માંડૂક્ય ઉપનિષદ, મંત્ર {n}",
        }
    m = re.match(r"^KATHA\s+(\d+\.\d+\.\d+)$", vid)
    if m:
        n = m.group(1)
        return {
            "en": v.get("ref_display") or f"Katha Upanishad {n}",
            "hi": f"कठ उपनिषद {n}",
            "mr": f"कठ उपनिषद {n}",
            "gu": f"કઠ ઉપનિષદ {n}",
        }
    fb = v.get("ref_display") or vid
    return {"en": fb, "hi": fb, "mr": fb, "gu": fb}


def render_verse_page(v: dict, cross_verses: list, rendered_ids: set) -> str:
    slug = slugify(v["id"])
    canonical_url = f"{SITE_URL}/verses/{slug}.html"
    titles = localized_titles(v)
    title = f"{v['ref_display']} — Sanskrit, Meaning & Study | GitaSaar"
    desc = word_truncate(f"{v['ref_display']}: {v['en']}", 155)
    ask_q = quote(f"Explain {v['id']} in daily life")
    vid_q = quote(v["id"])
    deep_url_en = f"../index.html?verse={vid_q}&ask={ask_q}&lang=en"
    wa_text = quote(f"{v['sanskrit']}\n\n{v['en']}\n— {v['ref_display']}\n\n{canonical_url}")
    wa_url = f"https://wa.me/?text={wa_text}"

    json_ld = json.dumps(
        [
            {
                "@context": "https://schema.org",
                "@type": "Article",
                "headline": f"{v['ref_display']} — Sanskrit & Meaning",
                "description": desc,
                "inLanguage": ["en", "sa", "hi", "mr", "gu"],
                "mainEntityOfPage": canonical_url,
                "publisher": {"@type": "Organization", "name": "GitaSaar", "url": SITE_URL},
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "GitaSaar", "item": SITE_URL},
                    {"@type": "ListItem", "position": 2, "name": "Gita & Sacred Shlokas Index", "item": f"{SITE_URL}/verses/index.html"},
                    {"@type": "ListItem", "position": 3, "name": v["ref_display"], "item": canonical_url},
                ],
            },
        ],
        ensure_ascii=False,
    )

    verse_data_js = json.dumps(
        {
            "id": v["id"],
            "slug": slug,
            "titles": titles,
            "sanskrit": v.get("sanskrit") or "",
            "meanings": {
                "en": v.get("en") or "",
                "hi": v.get("hi") or v.get("en") or "",
                "mr": v.get("mr") or v.get("en") or "",
                "gu": v.get("gu") or v.get("en") or "",
            },
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    reg_blocks = []
    for code, label in [
        ("en", "English"),
        ("hi", "हिन्दी (Hindi)"),
        ("mr", "मराठी (Marathi)"),
        ("gu", "ગુજરાતી (Gujarati)"),
    ]:
        if v.get(code):
            reg_blocks.append(
                f"<div class='lang-box' data-lang-box='{code}'><h3>{label}</h3><p>{escape(v[code])}</p></div>"
            )

    valid_cross = [cv for cv in cross_verses if cv["id"] in rendered_ids]
    cross_html = ""
    if valid_cross:
        items = []
        for cv in valid_cross:
            ct = localized_titles(cv)
            items.append(
                f"<li><a class='cross-link' href='{slugify(cv['id'])}.html' "
                f"data-t-en='{escape(ct['en'])}' data-t-hi='{escape(ct['hi'])}' "
                f"data-t-mr='{escape(ct['mr'])}' data-t-gu='{escape(ct['gu'])}'>"
                f"<strong>{escape(cv['ref_display'])}</strong></a>"
                f"<span class='cross-prev' data-m-en='{escape(word_truncate(cv.get('en',''), 125))}' "
                f"data-m-hi='{escape(word_truncate(cv.get('hi') or cv.get('en',''), 125))}' "
                f"data-m-mr='{escape(word_truncate(cv.get('mr') or cv.get('en',''), 125))}' "
                f"data-m-gu='{escape(word_truncate(cv.get('gu') or cv.get('en',''), 125))}'>"
                f"{escape(word_truncate(cv.get('en',''), 125))}</span></li>"
            )
        cross_html = (
            f"<details class='card accordion'>"
            f"<summary id='cross-summary'>Related Verses ({len(valid_cross)})</summary>"
            f"<ul class='cross-list'>{''.join(items)}</ul></details>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#B85D19" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(desc)}" />
  <link rel="canonical" href="{canonical_url}" />
  <meta property="og:title" content="{escape(title)}" />
  <meta property="og:description" content="{escape(desc)}" />
  <meta property="og:url" content="{canonical_url}" />
  <meta property="og:type" content="article" />
  <meta property="og:image" content="{SITE_URL}/assets/og-card.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{escape(title)}" />
  <meta name="twitter:description" content="{escape(desc)}" />
  <meta name="twitter:image" content="{SITE_URL}/assets/og-card.jpg" />
  <script type="application/ld+json">{json_ld}</script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,500;0,600;1,400&family=Noto+Serif+Devanagari:wght@500;600&family=Noto+Sans+Devanagari:wght@400;500;600&family=Noto+Sans+Gujarati:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    *, *::before, *::after {{ box-sizing:border-box; }}
    html, body {{ overflow-x:clip; max-width:100%; }}
    body {{ font-family:'Plus Jakarta Sans','Noto Sans Devanagari','Noto Sans Gujarati',system-ui,sans-serif; background:#f8f5ef; color:#1f1a15; margin:0; padding:20px 16px 44px; line-height:1.68; }}
    .wrap {{ max-width:720px; width:100%; margin:0 auto; display:flex; flex-direction:column; gap:18px; }}
    .nav {{ display:flex; justify-content:space-between; align-items:center; font-size:0.88rem; gap:10px; flex-wrap:wrap; }}
    .nav-left {{ display:flex; align-items:center; gap:14px; flex-wrap:wrap; }}
    .lang-select {{ background:#fff; border:1px solid rgba(42,32,20,0.14); border-radius:999px; padding:6px 12px; font-family:inherit; font-size:16px; color:#1f1a15; cursor:pointer; }}
    a {{ color:#b85d19; text-decoration:none; font-weight:500; }} a:hover {{ text-decoration:underline; }}
    .card {{ background:#ffffff; border:1px solid rgba(42,32,20,0.09); border-radius:16px; padding:20px; box-shadow:0 1px 3px rgba(32,24,14,0.04),0 6px 20px rgba(32,24,14,0.03); max-width:100%; }}
    h1 {{ font-family:'Lora','Noto Serif Devanagari','Noto Sans Gujarati',Georgia,serif; font-size:1.45rem; font-weight:600; margin:0 0 16px; color:#1f1a15; line-height:1.35; }}
    .sanskrit {{ font-family:'Noto Serif Devanagari','Noto Sans Devanagari',Georgia,serif; font-size:1.18rem; line-height:1.85; font-weight:500; border-left:3px solid #b85d19; padding:14px 16px; background:#f8f5ef; border-radius:0 10px 10px 0; white-space:pre-line; overflow-wrap:anywhere; color:#1f1a15; margin-bottom:16px; }}
    .meaning-lead {{ font-family:'Lora','Noto Sans Devanagari','Noto Sans Gujarati',Georgia,serif; font-size:1.08rem; color:#2b241d; margin:0 0 14px; line-height:1.68; }}
    .iast {{ font-style:italic; color:#6f655a; white-space:pre-line; margin-top:6px; font-size:0.9rem; }}
    .lang-box {{ margin-top:12px; padding-top:12px; border-top:1px solid rgba(42,32,20,0.08); }}
    .lang-box:first-child {{ margin-top:10px; padding-top:10px; }}
    .lang-box h3 {{ font-size:0.78rem; text-transform:uppercase; letter-spacing:0.05em; color:#b85d19; margin:0 0 4px; }}
    .lang-box p {{ margin:0; color:#3d342b; }}
    .hidden {{ display:none !important; }}
    .actions {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:20px; align-items:center; }}
    .cta {{ display:inline-block; background:#b85d19; color:#fffaf3; font-weight:600; padding:10px 18px; border-radius:12px; font-size:0.9rem; border:none; cursor:pointer; font-family:inherit; }}
    .cta:hover {{ background:#9a4b11; text-decoration:none; }}
    .cta-ghost {{ display:inline-block; background:#f2ece1; color:#3d342b; border:1px solid rgba(42,32,20,0.09); padding:9px 15px; border-radius:12px; font-size:0.88rem; cursor:pointer; font-family:inherit; font-weight:500; }}
    .cta-ghost:hover {{ background:#ebe2d3; text-decoration:none; }}
    .accordion summary {{ cursor:pointer; font-weight:600; font-size:0.93rem; color:#3d342b; list-style:none; display:flex; justify-content:space-between; }}
    .accordion summary::-webkit-details-marker {{ display:none; }}
    .accordion summary::after {{ content:"+"; color:#6f655a; }}
    .accordion[open] summary::after {{ content:"−"; }}
    .cross-list {{ list-style:none; padding:0; margin:14px 0 0; display:flex; flex-direction:column; gap:10px; }}
    .cross-list li {{ display:flex; flex-direction:column; gap:2px; padding:10px 12px; background:#f8f5ef; border-radius:10px; font-size:0.88rem; color:#5a5046; }}
    footer {{ text-align:center; font-size:0.82rem; color:#6f655a; margin-top:6px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <nav class="nav">
      <div class="nav-left">
        <a id="nav-home" href="../index.html">← GitaSaar</a>
        <a id="nav-all" href="index.html">Browse all shlokas</a>
      </div>
      <select id="lang-select" class="lang-select" aria-label="Language">
        <option value="en">English</option>
        <option value="hi">हिन्दी</option>
        <option value="mr">मराठी</option>
        <option value="gu">ગુજરાતી</option>
      </select>
    </nav>
    <article class="card">
      <h1 id="verse-heading">{escape(v['ref_display'])}</h1>
      <div class="sanskrit">{escape(v['sanskrit'])}</div>
      <p id="meaning-lead" class="meaning-lead">{escape(v['en'])}</p>
      <div class="iast">{escape(v['iast'])}</div>
      <div class="actions">
        <a id="ask-cta" class="cta" href="{deep_url_en}">Ask about this shloka →</a>
        <button id="share-img-btn" class="cta-ghost" type="button">Share Image</button>
        <a id="wa-cta" class="cta-ghost" href="{wa_url}" target="_blank" rel="noopener">WhatsApp</a>
      </div>
    </article>
    <details class="card accordion">
      <summary id="other-langs-summary">Read in other languages</summary>
      <div>{''.join(reg_blocks)}</div>
    </details>
    {cross_html}
    <footer id="page-footer">GitaSaar — Bhagavad Gita, Famous Sanskrit Shlokas &amp; Upanishads</footer>
  </div>
  <script>
    (() => {{
      const VERSE = {verse_data_js};
      const UI = {{
        en: {{ brand:"GitaSaar", home:"← GitaSaar", all:"All shlokas", ask:"Ask about this shloka →", shareImg:"Share Image", wa:"WhatsApp", others:"Read in other languages", related:"Related Verses", footer:"GitaSaar — Bhagavad Gita, Famous Sanskrit Shlokas & Upanishads" }},
        hi: {{ brand:"गीतासार", home:"← गीतासार", all:"सभी श्लोक", ask:"इस श्लोक के बारे में पूछें →", shareImg:"छवि साझा करें", wa:"WhatsApp", others:"अन्य भाषाओं में पढ़ें", related:"संबंधित श्लोक", footer:"गीतासार — श्रीमद्भगवद्गीता, प्रसिद्ध संस्कृत श्लोक और उपनिषद" }},
        mr: {{ brand:"गीतासार", home:"← गीतासार", all:"सर्व श्लोक", ask:"या श्लोकाबद्दल विचारा →", shareImg:"इमेज शेअर करा", wa:"WhatsApp", others:"इतर भाषांमध्ये वाचा", related:"संबंधित श्लोक", footer:"गीतासार — श्रीमद्भगवद्गीता, प्रसिद्ध संस्कृत श्लोक व उपनिषदे" }},
        gu: {{ brand:"ગીતાસાર", home:"← ગીતાસાર", all:"બધા શ્લોકો", ask:"આ શ્લોક વિશે પૂછો →", shareImg:"છબી શેર કરો", wa:"WhatsApp", others:"અન્ય ભાષાઓમાં વાંચો", related:"સંબંધિત શ્લોકો", footer:"ગીતાસાર — શ્રીમદ્ભગવદ્ગીતા, પ્રસિદ્ધ સંસ્કૃત શ્લોકો અને ઉપનિષદ" }}
      }};
      const LS_KEY = "upnishad_prefs_v2";
      function readLang() {{
        const p = new URLSearchParams(window.location.search).get("lang");
        if (p && UI[p]) return p;
        try {{
          const saved = JSON.parse(localStorage.getItem(LS_KEY) || "{{}}");
          if (saved.language && UI[saved.language]) return saved.language;
        }} catch (_) {{}}
        return "en";
      }}
      function saveLang(lang) {{
        try {{
          const saved = JSON.parse(localStorage.getItem(LS_KEY) || "{{}}");
          saved.language = lang;
          localStorage.setItem(LS_KEY, JSON.stringify(saved));
        }} catch (_) {{}}
      }}
      let activeLang = readLang();
      const sel = document.getElementById("lang-select");
      function applyLang(lang) {{
        activeLang = UI[lang] ? lang : "en";
        const u = UI[activeLang];
        document.documentElement.lang = activeLang;
        sel.value = activeLang;
        const heading = VERSE.titles[activeLang] || VERSE.titles.en;
        const meaning = VERSE.meanings[activeLang] || VERSE.meanings.en;
        document.getElementById("verse-heading").textContent = heading;
        document.getElementById("meaning-lead").textContent = meaning;
        document.getElementById("nav-home").textContent = u.home;
        document.getElementById("nav-home").href = "../index.html?lang=" + activeLang;
        document.getElementById("nav-all").textContent = u.all;
        document.getElementById("nav-all").href = "index.html?lang=" + activeLang;
        const askEl = document.getElementById("ask-cta");
        askEl.textContent = u.ask;
        askEl.href = "../index.html?verse=" + encodeURIComponent(VERSE.id) + "&ask=" + encodeURIComponent("Explain " + VERSE.id + " in daily life") + "&lang=" + activeLang;
        document.getElementById("share-img-btn").textContent = u.shareImg;
        const waEl = document.getElementById("wa-cta");
        waEl.textContent = u.wa;
        const liveUrl = window.location.origin + window.location.pathname + "?lang=" + activeLang;
        waEl.href = "https://wa.me/?text=" + encodeURIComponent(VERSE.sanskrit + "\\n\\n" + meaning + "\\n— " + heading + "\\n\\n" + liveUrl);
        document.getElementById("other-langs-summary").textContent = u.others;
        document.getElementById("page-footer").textContent = u.footer;
        document.querySelectorAll("[data-lang-box]").forEach((el) => {{
          el.classList.toggle("hidden", el.getAttribute("data-lang-box") === activeLang);
        }});
        document.querySelectorAll(".cross-link").forEach((a) => {{
          const t = a.getAttribute("data-t-" + activeLang) || a.getAttribute("data-t-en");
          const strong = a.querySelector("strong");
          if (strong && t) strong.textContent = t;
          const baseHref = (a.getAttribute("href") || "").split("?")[0];
          a.setAttribute("href", baseHref + "?lang=" + activeLang);
        }});
        document.querySelectorAll(".cross-prev").forEach((sp) => {{
          const m = sp.getAttribute("data-m-" + activeLang) || sp.getAttribute("data-m-en");
          if (m) sp.textContent = m;
        }});
        const cs = document.getElementById("cross-summary");
        if (cs) {{
          const n = document.querySelectorAll(".cross-link").length;
          cs.textContent = u.related + " (" + n + ")";
        }}
      }}
      sel.addEventListener("change", () => {{
        saveLang(sel.value);
        applyLang(sel.value);
      }});
      function wrapText(ctx, text, maxW) {{
        const out = [];
        for (const p of String(text || "").split(/\\n/)) {{
          let cur = "";
          for (const w of p.split(/\\s+/)) {{
            const t = cur ? cur + " " + w : w;
            if (ctx.measureText(t).width > maxW && cur) {{ out.push(cur); cur = w; }} else {{ cur = t; }}
          }}
          if (cur) out.push(cur);
        }}
        return out;
      }}
      document.getElementById("share-img-btn").addEventListener("click", async () => {{
        if (document.fonts && document.fonts.ready) await document.fonts.ready;
        const u = UI[activeLang] || UI.en;
        const heading = VERSE.titles[activeLang] || VERSE.titles.en;
        const meaning = VERSE.meanings[activeLang] || VERSE.meanings.en;
        const canvas = document.createElement("canvas");
        canvas.width = 1080; canvas.height = 1080;
        const ctx = canvas.getContext("2d");
        const grad = ctx.createLinearGradient(0, 0, 1080, 1080);
        grad.addColorStop(0, "#fdf9f2"); grad.addColorStop(1, "#efe3cf");
        ctx.fillStyle = grad; ctx.fillRect(0, 0, 1080, 1080);
        ctx.strokeStyle = "rgba(184,93,25,0.85)"; ctx.lineWidth = 3; ctx.strokeRect(46, 46, 988, 988);
        ctx.strokeStyle = "rgba(184,93,25,0.25)"; ctx.lineWidth = 1.5; ctx.strokeRect(60, 60, 960, 960);
        ctx.fillStyle = "#b85d19"; ctx.font = "600 30px 'Plus Jakarta Sans','Noto Sans Devanagari','Noto Sans Gujarati',sans-serif";
        ctx.fillText("ॐ  " + u.brand, 96, 130);
        let saFont = 38, saLines = [];
        while (saFont >= 24) {{
          ctx.font = "600 " + saFont + "px 'Noto Sans Devanagari',sans-serif";
          saLines = wrapText(ctx, VERSE.sanskrit, 860);
          if (saLines.length * (saFont + 18) <= 320) break;
          saFont -= 2;
        }}
        const saStartY = 205;
        ctx.fillStyle = "#b85d19"; ctx.fillRect(96, saStartY - saFont + 4, 6, saLines.length * (saFont + 18) + 8);
        ctx.fillStyle = "#1f1a15"; ctx.font = "600 " + saFont + "px 'Noto Sans Devanagari',sans-serif";
        let y = saStartY;
        for (const l of saLines) {{ ctx.fillText(l, 122, y); y += saFont + 18; }}
        y += 22; ctx.fillStyle = "rgba(184,93,25,0.35)"; ctx.fillRect(96, y, 110, 3); y += 48;
        ctx.fillStyle = "#3a3128";
        let fz = 31, mLines = [];
        while (fz >= 20) {{
          ctx.font = "400 " + fz + "px Lora,'Noto Sans Devanagari','Noto Sans Gujarati',Georgia,serif";
          mLines = wrapText(ctx, meaning, 888);
          if (y + mLines.length * (fz + 14) <= 910) break;
          fz -= 2;
        }}
        for (const l of mLines) {{ if (y > 910) break; ctx.fillText(l, 96, y); y += fz + 14; }}
        ctx.fillStyle = "#8a4612"; ctx.font = "600 25px Lora,'Noto Sans Devanagari','Noto Sans Gujarati',Georgia,serif";
        ctx.fillText("— " + heading, 96, 980);
        const filename = VERSE.slug + "-gitasaar.png";
        canvas.toBlob(async (blob) => {{
          if (blob && navigator.share && navigator.canShare) {{
            const file = new File([blob], filename, {{ type: "image/png" }});
            if (navigator.canShare({{ files: [file] }})) {{
              try {{ await navigator.share({{ files: [file] }}); return; }} catch (e) {{ if (e && e.name === "AbortError") return; }}
            }}
          }}
          const a = document.createElement("a"); a.download = filename; a.href = canvas.toDataURL("image/png"); a.click();
        }}, "image/png");
      }});
      applyLang(activeLang);
    }})();
  </script>
</body>
</html>
"""


def generate(limit: int = 128) -> int:
    corpus = ScriptureCorpus()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Remove stale files from prior runs so sitemap matches disk 1:1
    for old_html in OUT_DIR.glob("*.html"):
        old_html.unlink()

    with corpus._connect() as conn:
        all_rows = conn.execute(
            """
            SELECT id, text_key, cross_links_json, gloss_json FROM verses
            ORDER BY
              CASE text_key WHEN 'shloka' THEN 1 WHEN 'gita' THEN 2 WHEN 'isha' THEN 3 WHEN 'katha' THEN 4 WHEN 'mandukya' THEN 5 ELSE 6 END,
              CASE WHEN cross_links_json != '[]' OR gloss_json != '[]' THEN 0 ELSE 1 END,
              chapter, verse
            """
        ).fetchall()

    # Build prioritized ordered list guaranteeing Famous Shlokas, Landmark Gita,
    # ALL Upanishads, and ALL cross-linked targets are included (zero 404 cross-links!)
    ordered_ids: list[str] = []
    seen: set[str] = set()

    def add_id(vid: str):
        if vid not in seen and corpus.get_verse(vid):
            seen.add(vid)
            ordered_ids.append(vid)

    # 1. Famous universal Sanskrit shlokas right at top
    for r in all_rows:
        if r["text_key"] == "shloka":
            add_id(r["id"])
            for target in json.loads(r["cross_links_json"] or "[]"):
                add_id(target)

    # 2. Iconic Bhagavad Gita shlokas
    for gid in LANDMARK_GITA_IDS:
        add_id(gid)

    # 3. Ensure all Upanishads and their cross-link targets are included
    upanishad_ids: list[str] = []
    for r in all_rows:
        if r["text_key"] not in ("gita", "shloka"):
            upanishad_ids.append(r["id"])
            for target in json.loads(r["cross_links_json"] or "[]"):
                add_id(target)

    # 4. Fill remaining Gita quota before appending Upanishads so Gita & Famous Shlokas lead the index!
    gita_target = max(0, limit - len(upanishad_ids)) if limit > 0 else 1000
    for r in all_rows:
        if r["text_key"] == "gita":
            if limit > 0 and len(ordered_ids) >= gita_target:
                break
            add_id(r["id"])

    # 5. Append Upanishad roots
    for uid in upanishad_ids:
        add_id(uid)

    rendered_set = set(ordered_ids)
    index_items = []
    sitemap_urls = [f"{SITE_URL}/", f"{SITE_URL}/verses/index.html"]
    today_iso = date.today().isoformat()

    for vid in ordered_ids:
        v = corpus.get_verse(vid)
        if not v:
            continue
        cross = corpus.get_verses_by_ids(v.get("cross_links", []))
        slug = slugify(v["id"])
        (OUT_DIR / f"{slug}.html").write_text(render_verse_page(v, cross, rendered_set), encoding="utf-8")
        book_key = v.get("text_key") or ("gita" if v["id"].startswith("BG") else v["id"].split()[0].lower())
        titles = localized_titles(v)
        p_en = word_truncate(v.get("en", ""), 140)
        p_hi = word_truncate(v.get("hi") or v.get("en", ""), 140)
        p_mr = word_truncate(v.get("mr") or v.get("en", ""), 140)
        p_gu = word_truncate(v.get("gu") or v.get("en", ""), 140)
        sanskrit_full = format_sanskrit_poetry(v.get("sanskrit") or "")
        search_blob = f"{v['id']} {titles['en']} {titles['hi']} {titles['gu']} {sanskrit_full} {p_en} {p_hi} {p_mr} {p_gu}".lower()
        index_items.append(
            f"<a class='verse-item' data-book='{escape(book_key)}' data-q='{escape(search_blob)}' "
            f"data-t-en='{escape(titles['en'])}' data-t-hi='{escape(titles['hi'])}' "
            f"data-t-mr='{escape(titles['mr'])}' data-t-gu='{escape(titles['gu'])}' "
            f"data-m-en='{escape(p_en)}' data-m-hi='{escape(p_hi)}' "
            f"data-m-mr='{escape(p_mr)}' data-m-gu='{escape(p_gu)}' "
            f"href='{slug}.html'>"
            f"<div class='v-head'><strong class='v-title'>{escape(titles['en'])}</strong></div>"
            f"<div class='v-sanskrit'>{escape(sanskrit_full)}</div>"
            f"<p class='v-meaning'>{escape(p_en)}</p></a>"
        )
        sitemap_urls.append(f"{SITE_URL}/verses/{slug}.html")

    total_n = len(index_items)
    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#B85D19" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <title>Browse Bhagavad Gita &amp; Famous Shlokas — GitaSaar</title>
  <meta name="description" content="Explore plain-language meanings and verified Sanskrit shlokas from the Bhagavad Gita, iconic universal mantras, and Principal Upanishads." />
  <link rel="canonical" href="{SITE_URL}/verses/index.html" />
  <meta property="og:title" content="Browse Bhagavad Gita &amp; Famous Shlokas — GitaSaar" />
  <meta property="og:description" content="Read complete Sanskrit shlokas and plain meanings in English, Hindi, Marathi, and Gujarati." />
  <meta property="og:url" content="{SITE_URL}/verses/index.html" />
  <meta property="og:image" content="{SITE_URL}/assets/og-card.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Lora:wght@500;600&family=Noto+Serif+Devanagari:wght@500;600&family=Noto+Sans+Devanagari:wght@400;500;600&family=Noto+Sans+Gujarati:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    *, *::before, *::after {{ box-sizing:border-box; }}
    html, body {{ overflow-x:clip; max-width:100%; }}
    body {{ font-family:'Plus Jakarta Sans','Noto Sans Devanagari','Noto Sans Gujarati',system-ui,sans-serif; background:#f8f5ef; color:#1f1a15; margin:0; padding:20px 14px 48px; line-height:1.6; }}
    .wrap {{ max-width:780px; width:100%; margin:0 auto; display:flex; flex-direction:column; gap:16px; }}
    .topbar {{ display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; }}
    .lang-select {{ background:#fff; border:1px solid rgba(42,32,20,0.14); border-radius:999px; padding:7px 12px; font-family:inherit; font-size:16px; color:#1f1a15; cursor:pointer; }}
    a {{ color:#b85d19; text-decoration:none; font-weight:500; }} a:hover {{ text-decoration:underline; }}
    h1 {{ font-family:'Lora','Noto Serif Devanagari','Noto Sans Gujarati',Georgia,serif; font-size:1.6rem; margin:0; }}
    .sub {{ color:#6f655a; margin:4px 0 0; font-size:0.95rem; }}
    .controls {{ display:flex; flex-direction:column; gap:10px; }}
    .search {{ width:100%; max-width:100%; padding:12px 16px; border-radius:14px; border:1px solid rgba(42,32,20,0.12); background:#fff; font-family:inherit; font-size:16px; color:#1f1a15; }}
    .search:focus {{ outline:none; border-color:#b85d19; }}
    .pills {{ display:flex; flex-wrap:wrap; gap:8px; }}
    .pill {{ background:#fff; border:1px solid rgba(42,32,20,0.1); border-radius:999px; padding:7px 14px; font-family:inherit; font-size:0.86rem; color:#4b4137; cursor:pointer; min-height:38px; }}
    .pill.active {{ background:#b85d19; color:#fffaf3; border-color:#b85d19; font-weight:600; }}
    .grid {{ display:grid; grid-template-columns:minmax(0, 1fr); gap:12px; width:100%; }}
    .verse-item {{ display:block; width:100%; max-width:100%; min-width:0; background:#fff; border:1px solid rgba(42,32,20,0.08); border-radius:14px; padding:16px; color:#1f1a15; transition:border-color 0.15s ease; overflow-wrap:anywhere; }}
    .verse-item:hover {{ border-color:rgba(184,93,25,0.45); text-decoration:none; }}
    .v-head {{ display:flex; justify-content:space-between; align-items:baseline; gap:10px; margin-bottom:8px; }}
    .v-title {{ font-family:'Lora','Noto Serif Devanagari','Noto Sans Gujarati',Georgia,serif; font-size:1rem; color:#b85d19; }}
    .v-sanskrit {{ font-family:'Noto Serif Devanagari','Noto Sans Devanagari',Georgia,serif; font-size:1.06rem; line-height:1.8; color:#1f1a15; font-weight:500; white-space:pre-line; overflow-wrap:anywhere; word-break:break-word; background:#faf6ef; border-left:2.5px solid #b85d19; padding:10px 12px; border-radius:0 8px 8px 0; margin-bottom:8px; }}
    .v-meaning {{ margin:0; font-size:0.98rem; color:#3d342c; line-height:1.6; overflow-wrap:anywhere; }}
    .hidden {{ display:none !important; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <a id="back-home" href="../index.html">← Back to GitaSaar</a>
      <select id="lang-select" class="lang-select" aria-label="Language">
        <option value="en">English</option>
        <option value="hi">हिन्दी</option>
        <option value="mr">मराठी</option>
        <option value="gu">ગુજરાતી</option>
      </select>
    </div>
    <div>
      <h1 id="idx-heading">Bhagavad Gita &amp; Famous Shlokas</h1>
      <p id="idx-sub" class="sub">Read complete Sanskrit shlokas and plain meanings in your chosen language.</p>
    </div>
    <div class="controls">
      <input id="v-search" class="search" type="search" placeholder="Search by shloka or topic (e.g., karma, peace, Asato Ma, Gayatri, BG 2.47)..." />
      <div class="pills" role="group" aria-label="Filter by text">
        <button class="pill active" data-filter="all" type="button">All ({total_n})</button>
        <button class="pill" data-filter="shloka" type="button">Famous Shlokas</button>
        <button class="pill" data-filter="gita" type="button">Bhagavad Gita</button>
        <button class="pill" data-filter="isha" type="button">Isha Upanishad</button>
        <button class="pill" data-filter="katha" type="button">Katha Upanishad</button>
        <button class="pill" data-filter="mandukya" type="button">Mandukya Upanishad</button>
      </div>
    </div>
    <div id="v-grid" class="grid">{''.join(index_items)}</div>
  </div>
  <script>
    (() => {{
      const TOTAL = {total_n};
      const UI = {{
        en: {{ back:"← Back to GitaSaar", h1:"Bhagavad Gita & Famous Shlokas", sub:"Read complete Sanskrit shlokas and plain meanings in your chosen language.", ph:"Search by shloka or topic (e.g., karma, peace, Asato Ma, Gayatri)...", all:"All (" + TOTAL + ")", shloka:"Famous Shlokas", gita:"Bhagavad Gita", isha:"Isha Upanishad", katha:"Katha Upanishad", mandukya:"Mandukya Upanishad" }},
        hi: {{ back:"← गीतासार पर वापस जाएँ", h1:"श्रीमद्भगवद्गीता व प्रसिद्ध श्लोक", sub:"अपनी चुनी भाषा में पूर्ण संस्कृत श्लोक और सरल अर्थ पढ़ें।", ph:"श्लोक या विषय खोजें (जैसे: कर्म, शांति, असतो मा, गायत्री)...", all:"सभी (" + TOTAL + ")", shloka:"प्रसिद्ध श्लोक", gita:"श्रीमद्भगवद्गीता", isha:"ईश उपनिषद", katha:"कठ उपनिषद", mandukya:"माण्डूक्य उपनिषद" }},
        mr: {{ back:"← गीतासार वर परत जा", h1:"श्रीमद्भगवद्गीता व प्रसिद्ध श्लोक", sub:"तुमच्या निवडलेल्या भाषेत संपूर्ण संस्कृत श्लोक आणि सोपा अर्थ वाचा.", ph:"श्लोक किंवा विषय शोधा (उदा. कर्म, शांती, असतो मा, गायत्री)...", all:"सर्व (" + TOTAL + ")", shloka:"प्रसिद्ध श्लोक", gita:"श्रीमद्भगवद्गीता", isha:"ईश उपनिषद", katha:"कठ उपनिषद", mandukya:"माण्डूक्य उपनिषद" }},
        gu: {{ back:"← ગીતાસાર પર પાછા જાઓ", h1:"શ્રીમદ્ભગવદ્ગીતા અને પ્રસિદ્ધ શ્લોકો", sub:"તમારી પસંદ કરેલી ભાષામાં સંપૂર્ણ સંસ્કૃત શ્લોકો અને સરળ અર્થ વાંચો.", ph:"શ્લોક કે વિષય શોધો (જેમ કે: કર્મ, શાંતિ, અસતો મા, ગાયત્રી)...", all:"બધા (" + TOTAL + ")", shloka:"પ્રસિદ્ધ શ્લોકો", gita:"શ્રીમદ્ભગવદ્ગીતા", isha:"ઈશ ઉપનિષદ", katha:"કઠ ઉપનિષદ", mandukya:"માંડૂક્ય ઉપનિષદ" }}
      }};
      const LS_KEY = "upnishad_prefs_v2";
      function readLang() {{
        const p = new URLSearchParams(window.location.search).get("lang");
        if (p && UI[p]) return p;
        try {{
          const saved = JSON.parse(localStorage.getItem(LS_KEY) || "{{}}");
          if (saved.language && UI[saved.language]) return saved.language;
        }} catch (_) {{}}
        return "en";
      }}
      function saveLang(lang) {{
        try {{
          const saved = JSON.parse(localStorage.getItem(LS_KEY) || "{{}}");
          saved.language = lang;
          localStorage.setItem(LS_KEY, JSON.stringify(saved));
        }} catch (_) {{}}
      }}
      let activeBook = "all";
      let activeLang = readLang();
      const search = document.getElementById("v-search");
      const langSel = document.getElementById("lang-select");
      const items = Array.from(document.querySelectorAll(".verse-item"));
      const pills = Array.from(document.querySelectorAll(".pill"));

      function applyLang(lang) {{
        activeLang = UI[lang] ? lang : "en";
        const u = UI[activeLang];
        document.documentElement.lang = activeLang;
        langSel.value = activeLang;
        const back = document.getElementById("back-home");
        back.textContent = u.back;
        back.href = "../index.html?lang=" + activeLang;
        document.getElementById("idx-heading").textContent = u.h1;
        document.getElementById("idx-sub").textContent = u.sub;
        search.placeholder = u.ph;
        pills.forEach((p) => {{
          const f = p.dataset.filter;
          if (u[f]) p.textContent = u[f];
        }});
        items.forEach((el) => {{
          const tEl = el.querySelector(".v-title");
          const mEl = el.querySelector(".v-meaning");
          if (tEl) tEl.textContent = el.getAttribute("data-t-" + activeLang) || el.getAttribute("data-t-en");
          if (mEl) mEl.textContent = el.getAttribute("data-m-" + activeLang) || el.getAttribute("data-m-en");
          const baseHref = (el.getAttribute("href") || "").split("?")[0];
          el.setAttribute("href", baseHref + "?lang=" + activeLang);
        }});
      }}
      function applyFilter() {{
        const q = (search.value || "").trim().toLowerCase();
        items.forEach((el) => {{
          const bookOk = activeBook === "all" || el.dataset.book === activeBook;
          const qOk = !q || (el.dataset.q || "").includes(q);
          el.classList.toggle("hidden", !(bookOk && qOk));
        }});
      }}
      langSel.addEventListener("change", () => {{
        saveLang(langSel.value);
        applyLang(langSel.value);
      }});
      search.addEventListener("input", applyFilter);
      pills.forEach((p) => p.addEventListener("click", () => {{
        activeBook = p.dataset.filter;
        pills.forEach((x) => x.classList.toggle("active", x === p));
        applyFilter();
      }}));
      applyLang(activeLang);
    }})();
  </script>
</body>
</html>
"""
    (OUT_DIR / "index.html").write_text(index_html, encoding="utf-8")

    # Emit sitemap.xml & robots.txt for zero-cost organic Google discovery
    sitemap_entries = "\n".join(
        f"  <url><loc>{u}</loc><lastmod>{today_iso}</lastmod></url>" for u in sitemap_urls
    )
    (FRONTEND_DIR / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap_entries}\n</urlset>\n',
        encoding="utf-8",
    )
    (FRONTEND_DIR / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )

    print(f"Generated {len(index_items)} multilingual SEO verse pages + index + sitemap.xml + robots.txt")
    return len(index_items)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=128, help="Number of verses to pre-render (0 = all)")
    args = parser.parse_args()
    generate(limit=args.limit)
