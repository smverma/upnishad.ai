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
    title = f"{v['ref_display']} ({v['id']}) — Sanskrit, Meaning & Study | Upnishad.ai"
    desc = word_truncate(f"{v['ref_display']}: {v['en']}", 155)
    ask_q = quote(f"Explain {v['id']} in daily life")
    vid_q = quote(v["id"])
    deep_url_en = f"../index.html?verse={vid_q}&ask={ask_q}&lang=en"
    deep_url_hi = f"../index.html?verse={vid_q}&lang=hi"
    deep_url_mr = f"../index.html?verse={vid_q}&lang=mr"
    deep_url_gu = f"../index.html?verse={vid_q}&lang=gu"

    wa_text = quote(f"{v['ref_display']}\n\n{v['sanskrit']}\n\n{v['en']}\n\nStudy more: {canonical_url}")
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
                "publisher": {"@type": "Organization", "name": "Upnishad.ai", "url": SITE_URL},
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Upnishad.ai", "item": SITE_URL},
                    {"@type": "ListItem", "position": 2, "name": "Scripture Index", "item": f"{SITE_URL}/verses/index.html"},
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
            f"<li><a href='{slugify(cv['id'])}.html'><strong>{escape(cv['id'])}</strong> — {escape(cv['ref_display'])}</a>: {escape(word_truncate(cv['en'], 125))}</li>"
            for cv in valid_cross
        )
        cross_html = f"<section class='card'><h2>Gita ↔ Upanishad Cross-References</h2><ul>{items}</ul></section>"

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
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; background:#0c0d12; color:#eceef4; margin:0; padding:24px 16px; line-height:1.65; }}
    .wrap {{ max-width:780px; margin:0 auto; display:flex; flex-direction:column; gap:18px; }}
    .nav {{ display:flex; justify-content:space-between; align-items:center; font-size:0.9rem; gap:12px; flex-wrap:wrap; }}
    a {{ color:#ffd08a; text-decoration:none; }} a:hover {{ text-decoration:underline; }}
    .card {{ background:#14161f; border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:20px; }}
    .sanskrit {{ font-size:1.2rem; border-left:3px solid #f6a64d; padding:12px 14px; background:#0c0d12; border-radius:8px; white-space:pre-line; }}
    .iast {{ font-style:italic; color:#9aa2b6; white-space:pre-line; margin-top:10px; }}
    .lang-box {{ margin-top:12px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.08); }}
    .lang-box h3 {{ font-size:0.85rem; color:#f6a64d; margin:0 0 4px; }}
    .actions {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:16px; align-items:center; }}
    .cta {{ display:inline-block; background:#f6a64d; color:#17130d; font-weight:600; padding:10px 16px; border-radius:10px; }}
    .cta-ghost {{ display:inline-block; background:#1b1e2a; color:#eceef4; border:1px solid rgba(255,255,255,0.14); padding:9px 13px; border-radius:10px; font-size:0.88rem; }}
    .lang-pills {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; font-size:0.82rem; }}
    footer {{ text-align:center; font-size:0.8rem; color:#9aa2b6; }}
  </style>
</head>
<body>
  <div class="wrap">
    <nav class="nav">
      <a href="../index.html">← Upnishad.ai Study Companion</a>
      <a href="index.html">Explore All Verses</a>
    </nav>
    <article class="card">
      <h1>{escape(v['ref_display'])}</h1>
      <div class="sanskrit">{escape(v['sanskrit'])}</div>
      <div class="iast">{escape(v['iast'])}</div>
      <div class="lang-box"><h3>English</h3><p>{escape(v['en'])}</p></div>
      {''.join(reg_blocks)}
      <div class="actions">
        <a class="cta" href="{deep_url_en}">Ask a Deep Dive Question About {escape(v['id'])} →</a>
        <a class="cta-ghost" href="{wa_url}" target="_blank" rel="noopener">Share on WhatsApp</a>
      </div>
      <div class="lang-pills">
        <span>Study in:</span>
        <a href="{deep_url_hi}">हिन्दी</a> ·
        <a href="{deep_url_mr}">मराठी</a> ·
        <a href="{deep_url_gu}">ગુજરાતી</a>
      </div>
    </article>
    {cross_html}
    <footer>Upnishad.ai — Citation-Verified Vedanta Study Companion (AI as Lamp, Not Guru)</footer>
  </div>
</body>
</html>
"""


def generate(limit: int = 120) -> int:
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
              CASE text_key WHEN 'isha' THEN 1 WHEN 'mandukya' THEN 2 WHEN 'katha' THEN 3 ELSE 4 END,
              CASE WHEN cross_links_json != '[]' OR gloss_json != '[]' THEN 0 ELSE 1 END,
              chapter, verse
            """
        ).fetchall()

    # Build prioritized ordered list guaranteeing ALL Upanishads + ALL cross-linked targets are included!
    ordered_ids: list[str] = []
    seen: set[str] = set()

    def add_id(vid: str):
        if vid not in seen:
            seen.add(vid)
            ordered_ids.append(vid)

    # First pass: all Upanishads + every cross-link target they reference
    for r in all_rows:
        if r["text_key"] != "gita":
            add_id(r["id"])
            for target in json.loads(r["cross_links_json"] or "[]"):
                if corpus.get_verse(target):
                    add_id(target)

    # Second pass: enriched/landmark Gita verses, then remaining verses up to limit
    for r in all_rows:
        if limit > 0 and len(ordered_ids) >= limit:
            break
        add_id(r["id"])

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
        index_items.append(
            f"<li><a href='{slug}.html'><strong>{escape(v['id'])}</strong> — {escape(v['ref_display'])}</a></li>"
        )
        sitemap_urls.append(f"{SITE_URL}/verses/{slug}.html")

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Upnishad.ai — Verified Bhagavad Gita &amp; Upanishad Verse Index</title>
  <meta name="description" content="Browse citation-verified Sanskrit verses from Isha, Mandukya, Katha Upanishads and the Bhagavad Gita in English, Hindi, Marathi, and Gujarati." />
  <link rel="canonical" href="{SITE_URL}/verses/index.html" />
  <style>
    body {{ font-family: system-ui, sans-serif; background:#0c0d12; color:#eceef4; margin:0; padding:24px 16px; }}
    .wrap {{ max-width:860px; margin:0 auto; }}
    a {{ color:#ffd08a; text-decoration:none; }} a:hover {{ text-decoration:underline; }}
    ul {{ columns:2; column-gap:24px; padding-left:18px; line-height:1.9; }}
    @media (max-width:640px) {{ ul {{ columns:1; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <p><a href="../index.html">← Back to Upnishad.ai Study Companion</a></p>
    <h1>Verified Scripture Index ({len(index_items)} Verses)</h1>
    <p>Every verse is pre-rendered with verified Devanagari, IAST, English/Hindi/Marathi/Gujarati meanings, and Gita ↔ Upanishad cross-links.</p>
    <ul>{''.join(index_items)}</ul>
  </div>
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
