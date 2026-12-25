#!/usr/bin/env python3
"""Zero-cost GTM SEO Static Verse Page Generator for Upnishad.ai.

Improvements from Marketing & SEO critique:
- Guarantees ALL Upanishad mantras AND all cross-linked / landmark Gita verses are
  generated first (zero 404 cross-links!).
- Emits frontend/sitemap.xml and frontend/robots.txt automatically.
- Adds <link rel="canonical">, og:url, twitter:card, word-boundary meta descriptions,
  Article + BreadcrumbList JSON-LD structured data, WhatsApp share CTA, and
  EN / HI / MR / GU deep-link study buttons on every verse page.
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
SITE_URL = "https://upnishad.ai"


def slugify(verse_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", verse_id.lower()).strip("-")


def word_truncate(text: str, max_len: int = 152) -> str:
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if len(clean) <= max_len:
        return clean
    cut = clean[:max_len].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def render_verse_page(v: dict, cross_verses: list, rendered_ids: set) -> str:
    slug = slugify(v["id"])
    canonical_url = f"{SITE_URL}/verses/{slug}.html"
    title = f"{v['ref_display']} ({v['id']}) — Sanskrit, Meaning & Study | GitaSaar"
    desc = word_truncate(f"{v['ref_display']}: {v['en']}", 155)
    ask_q = quote(f"Explain {v['id']} in daily life")
    vid_q = quote(v["id"])
    deep_url_en = f"../index.html?verse={vid_q}&ask={ask_q}&lang=en"
    deep_url_hi = f"../index.html?verse={vid_q}&lang=hi"
    deep_url_mr = f"../index.html?verse={vid_q}&lang=mr"
    deep_url_gu = f"../index.html?verse={vid_q}&lang=gu"

    wa_text = quote(f"{v['ref_display']}\n\n{v['sanskrit']}\n\n{v['en']}\n\nStudy on GitaSaar: {canonical_url}")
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

    reg_blocks = []
    for code, label in [("hi", "हिन्दी (Hindi)"), ("mr", "मराठी (Marathi)"), ("gu", "ગુજરાતી (Gujarati)")]:
        if v.get(code):
            reg_blocks.append(f"<div class='lang-box'><h3>{label}</h3><p>{escape(v[code])}</p></div>")

    valid_cross = [cv for cv in cross_verses if cv["id"] in rendered_ids]
    cross_html = ""
    if valid_cross:
        items = "".join(
            f"<li><a href='{slugify(cv['id'])}.html'><strong>{escape(cv['ref_display'])}</strong></a><span>{escape(word_truncate(cv['en'], 125))}</span></li>"
            for cv in valid_cross
        )
        cross_html = f"<details class='card accordion'><summary>Related Verses ({len(valid_cross)})</summary><ul class='cross-list'>{items}</ul></details>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(desc)}" />
  <link rel="canonical" href="{canonical_url}" />
  <meta property="og:title" content="{escape(title)}" />
  <meta property="og:description" content="{escape(desc)}" />
  <meta property="og:url" content="{canonical_url}" />
  <meta property="og:type" content="article" />
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:title" content="{escape(title)}" />
  <meta name="twitter:description" content="{escape(desc)}" />
  <script type="application/ld+json">{json_ld}</script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,500;0,600;1,400&family=Noto+Sans+Devanagari:wght@400;500;600&family=Noto+Sans+Gujarati:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    body {{ font-family:'Plus Jakarta Sans','Noto Sans Devanagari','Noto Sans Gujarati',system-ui,sans-serif; background:#f8f5ef; color:#1f1a15; margin:0; padding:24px 18px 44px; line-height:1.68; }}
    .wrap {{ max-width:720px; margin:0 auto; display:flex; flex-direction:column; gap:20px; }}
    .nav {{ display:flex; justify-content:space-between; align-items:center; font-size:0.88rem; gap:12px; flex-wrap:wrap; }}
    a {{ color:#b85d19; text-decoration:none; font-weight:500; }} a:hover {{ text-decoration:underline; }}
    .card {{ background:#ffffff; border:1px solid rgba(42,32,20,0.09); border-radius:16px; padding:24px 26px; box-shadow:0 1px 3px rgba(32,24,14,0.04),0 6px 20px rgba(32,24,14,0.03); }}
    h1 {{ font-family:'Lora',Georgia,serif; font-size:1.55rem; font-weight:600; margin:0 0 14px; color:#1f1a15; line-height:1.3; }}
    .meaning-lead {{ font-family:'Lora',Georgia,serif; font-size:1.12rem; color:#1f1a15; margin:0 0 18px; }}
    .sanskrit {{ font-size:1.12rem; border-left:3px solid #b85d19; padding:14px 16px; background:#f8f5ef; border-radius:0 10px 10px 0; white-space:pre-line; }}
    .iast {{ font-style:italic; color:#6f655a; white-space:pre-line; margin-top:10px; font-size:0.92rem; }}
    .lang-box {{ margin-top:14px; padding-top:14px; border-top:1px solid rgba(42,32,20,0.08); }}
    .lang-box h3 {{ font-size:0.78rem; text-transform:uppercase; letter-spacing:0.05em; color:#b85d19; margin:0 0 4px; }}
    .lang-box p {{ margin:0; color:#3d342b; }}
    .actions {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:22px; align-items:center; }}
    .cta {{ display:inline-block; background:#b85d19; color:#fffaf3; font-weight:600; padding:10px 18px; border-radius:12px; font-size:0.9rem; }}
    .cta:hover {{ background:#9a4b11; text-decoration:none; }}
    .cta-ghost {{ display:inline-block; background:#f2ece1; color:#3d342b; border:1px solid rgba(42,32,20,0.09); padding:9px 15px; border-radius:12px; font-size:0.88rem; }}
    .cta-ghost:hover {{ background:#ebe2d3; text-decoration:none; }}
    .lang-pills {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:14px; font-size:0.84rem; color:#6f655a; }}
    .accordion summary {{ cursor:pointer; font-weight:600; font-size:0.95rem; color:#3d342b; list-style:none; display:flex; justify-content:space-between; }}
    .accordion summary::-webkit-details-marker {{ display:none; }}
    .accordion summary::after {{ content:"+"; color:#6f655a; }}
    .accordion[open] summary::after {{ content:"−"; }}
    .cross-list {{ list-style:none; padding:0; margin:14px 0 0; display:flex; flex-direction:column; gap:10px; }}
    .cross-list li {{ display:flex; flex-direction:column; gap:2px; padding:10px 12px; background:#f8f5ef; border-radius:10px; font-size:0.88rem; color:#5a5046; }}
    footer {{ text-align:center; font-size:0.82rem; color:#6f655a; margin-top:8px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <nav class="nav">
      <a href="../index.html">← GitaSaar</a>
      <a href="index.html">Browse all shlokas</a>
    </nav>
    <article class="card">
      <h1>{escape(v['ref_display'])}</h1>
      <p class="meaning-lead">{escape(v['en'])}</p>
      <div class="sanskrit">{escape(v['sanskrit'])}</div>
      <div class="iast">{escape(v['iast'])}</div>
      {''.join(reg_blocks)}
      <div class="actions">
        <a class="cta" href="{deep_url_en}">Ask about this shloka →</a>
        <a class="cta-ghost" href="{wa_url}" target="_blank" rel="noopener">Share on WhatsApp</a>
      </div>
      <div class="lang-pills">
        <span>Open in:</span>
        <a href="{deep_url_hi}">हिन्दी</a> ·
        <a href="{deep_url_mr}">मराठी</a> ·
        <a href="{deep_url_gu}">ગુજરાતી</a>
      </div>
    </article>
    {cross_html}
    <footer>GitaSaar — Bhagavad Gita, Famous Sanskrit Shlokas &amp; Upanishads Study Companion</footer>
  </div>
</body>
</html>
"""


LANDMARK_GITA_IDS = [
    "BG 2.47", "BG 2.14", "BG 6.5", "BG 2.22", "BG 4.7", "BG 4.8",
    "BG 12.13", "BG 18.66", "BG 2.20", "BG 2.56", "BG 2.62", "BG 6.26",
]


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
        preview = word_truncate(v.get("en", ""), 125)
        search_blob = f"{v['id']} {v['ref_display']} {preview}".lower()
        index_items.append(
            f"<a class='verse-item' data-book='{escape(book_key)}' data-q='{escape(search_blob)}' href='{slug}.html'>"
            f"<div class='v-head'><strong>{escape(v['ref_display'])}</strong><span>{escape(v['id'])}</span></div>"
            f"<p>{escape(preview)}</p></a>"
        )
        sitemap_urls.append(f"{SITE_URL}/verses/{slug}.html")

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Browse Bhagavad Gita &amp; Famous Shlokas — GitaSaar</title>
  <meta name="description" content="Explore plain-language meanings and verified Sanskrit shlokas from the Bhagavad Gita, iconic universal mantras, and Principal Upanishads." />
  <link rel="canonical" href="{SITE_URL}/verses/index.html" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Lora:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    body {{ font-family:'Plus Jakarta Sans',system-ui,sans-serif; background:#f8f5ef; color:#1f1a15; margin:0; padding:24px 18px 48px; line-height:1.6; }}
    .wrap {{ max-width:780px; margin:0 auto; display:flex; flex-direction:column; gap:18px; }}
    a {{ color:#b85d19; text-decoration:none; }} a:hover {{ text-decoration:underline; }}
    h1 {{ font-family:'Lora',Georgia,serif; font-size:1.75rem; margin:0; }}
    .sub {{ color:#6f655a; margin:4px 0 0; font-size:0.95rem; }}
    .controls {{ display:flex; flex-direction:column; gap:10px; }}
    .search {{ width:100%; box-sizing:border-box; padding:12px 16px; border-radius:14px; border:1px solid rgba(42,32,20,0.12); background:#fff; font-family:inherit; font-size:0.95rem; color:#1f1a15; }}
    .search:focus {{ outline:none; border-color:#b85d19; }}
    .pills {{ display:flex; flex-wrap:wrap; gap:8px; }}
    .pill {{ background:#fff; border:1px solid rgba(42,32,20,0.1); border-radius:999px; padding:6px 14px; font-family:inherit; font-size:0.84rem; color:#4b4137; cursor:pointer; }}
    .pill.active {{ background:#b85d19; color:#fffaf3; border-color:#b85d19; font-weight:600; }}
    .grid {{ display:grid; grid-template-columns:1fr; gap:10px; }}
    .verse-item {{ display:block; background:#fff; border:1px solid rgba(42,32,20,0.08); border-radius:14px; padding:15px 18px; color:#1f1a15; transition:border-color 0.15s ease; }}
    .verse-item:hover {{ border-color:rgba(184,93,25,0.4); text-decoration:none; }}
    .v-head {{ display:flex; justify-content:space-between; align-items:baseline; gap:10px; margin-bottom:4px; }}
    .v-head strong {{ font-family:'Lora',Georgia,serif; font-size:1rem; color:#1f1a15; }}
    .v-head span {{ font-size:0.78rem; color:#b85d19; font-weight:600; }}
    .verse-item p {{ margin:0; font-size:0.88rem; color:#5e5449; }}
    .hidden {{ display:none !important; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div><a href="../index.html">← Back to GitaSaar</a></div>
    <div>
      <h1>Bhagavad Gita &amp; Famous Shlokas</h1>
      <p class="sub">Read plain-language meanings and original Sanskrit from the Bhagavad Gita, iconic sacred shlokas &amp; Upanishads.</p>
    </div>
    <div class="controls">
      <input id="v-search" class="search" type="search" placeholder="Search by shloka or topic (e.g., karma, peace, Asato Ma, Gayatri, BG 2.47)..." />
      <div class="pills" role="group" aria-label="Filter by text">
        <button class="pill active" data-filter="all" type="button">All ({len(index_items)})</button>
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
      let activeBook = "all";
      const search = document.getElementById("v-search");
      const items = Array.from(document.querySelectorAll(".verse-item"));
      const pills = Array.from(document.querySelectorAll(".pill"));
      function apply() {{
        const q = (search.value || "").trim().toLowerCase();
        items.forEach((el) => {{
          const bookOk = activeBook === "all" || el.dataset.book === activeBook;
          const qOk = !q || (el.dataset.q || "").includes(q);
          el.classList.toggle("hidden", !(bookOk && qOk));
        }});
      }}
      search.addEventListener("input", apply);
      pills.forEach((p) => p.addEventListener("click", () => {{
        activeBook = p.dataset.filter;
        pills.forEach((x) => x.classList.toggle("active", x === p));
        apply();
      }}));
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

    print(f"Generated {len(index_items)} SEO verse pages + index + sitemap.xml + robots.txt")
    return len(index_items)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=120, help="Number of verses to pre-render (0 = all)")
    args = parser.parse_args()
    generate(limit=args.limit)
