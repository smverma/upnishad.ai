#!/usr/bin/env python3
"""Zero-cost GTM SEO Static Verse Page Generator for Upnishad.ai.

Pre-renders static HTML pages for Bhagavad Gita + Isha, Katha & Mandukya Upanishads
into frontend/verses/ so Firebase Hosting serves crawlable, fast, zero-LLM-token
landing pages with verified Devanagari, IAST, EN/HI/MR/GU meanings, Gita<->Upanishad
cross-links, and a direct CTA into the interactive AI study companion.
"""

import argparse
from html import escape
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.rag.corpus import ScriptureCorpus

OUT_DIR = ROOT / "frontend" / "verses"


def slugify(verse_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", verse_id.lower()).strip("-")


def render_verse_page(v: dict, cross_verses: list) -> str:
    title = f"{v['ref_display']} — Meaning, Sanskrit & Study | Upnishad.ai"
    desc = f"{v['ref_display']}: {v['en'][:155]}"
    ask_q = f"Explain {v['id']} in daily life"
    deep_url = f"../index.html?verse={v['id'].replace(' ', '+')}&ask={ask_q.replace(' ', '+')}"

    reg_blocks = []
    for code, label in [("hi", "हिन्दी (Hindi)"), ("mr", "मराठी (Marathi)"), ("gu", "ગુજરાતી (Gujarati)")]:
        if v.get(code):
            reg_blocks.append(f"<div class='lang-box'><h3>{label}</h3><p>{escape(v[code])}</p></div>")

    cross_html = ""
    if cross_verses:
        items = "".join(
            f"<li><a href='{slugify(cv['id'])}.html'><strong>{escape(cv['id'])}</strong> — {escape(cv['ref_display'])}</a>: {escape(cv['en'][:120])}</li>"
            for cv in cross_verses
        )
        cross_html = f"<section class='card'><h2>Gita ↔ Upanishad Cross-References</h2><ul>{items}</ul></section>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(desc)}" />
  <meta property="og:title" content="{escape(title)}" />
  <meta property="og:description" content="{escape(desc)}" />
  <meta property="og:type" content="article" />
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; background:#0c0d12; color:#eceef4; margin:0; padding:24px 16px; line-height:1.65; }}
    .wrap {{ max-width:780px; margin:0 auto; display:flex; flex-direction:column; gap:18px; }}
    .nav {{ display:flex; justify-content:space-between; align-items:center; font-size:0.9rem; }}
    a {{ color:#ffd08a; text-decoration:none; }} a:hover {{ text-decoration:underline; }}
    .card {{ background:#14161f; border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:20px; }}
    .sanskrit {{ font-size:1.2rem; border-left:3px solid #f6a64d; padding:12px 14px; background:#0c0d12; border-radius:8px; white-space:pre-line; }}
    .iast {{ font-style:italic; color:#9aa2b6; white-space:pre-line; margin-top:10px; }}
    .lang-box {{ margin-top:12px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.08); }}
    .lang-box h3 {{ font-size:0.85rem; color:#f6a64d; margin:0 0 4px; }}
    .cta {{ display:inline-block; background:#f6a64d; color:#17130d; font-weight:600; padding:11px 18px; border-radius:10px; margin-top:8px; }}
    footer {{ text-align:center; font-size:0.8rem; color:#9aa2b6; }}
  </style>
</head>
<body>
  <div class="wrap">
    <nav class="nav">
      <a href="../index.html">← Upnishad.ai Study Companion</a>
      <a href="index.html">All Verses Index</a>
    </nav>
    <article class="card">
      <h1>{escape(v['ref_display'])}</h1>
      <div class="sanskrit">{escape(v['sanskrit'])}</div>
      <div class="iast">{escape(v['iast'])}</div>
      <div class="lang-box"><h3>English</h3><p>{escape(v['en'])}</p></div>
      {''.join(reg_blocks)}
      <a class="cta" href="{deep_url}">Ask a Deep Dive Question About {escape(v['id'])} →</a>
    </article>
    {cross_html}
    <footer>Upnishad.ai — Citation-Verified Vedanta Study Companion (AI as Lamp, Not Guru)</footer>
  </div>
</body>
</html>
"""


def generate(limit: int = 0) -> int:
    corpus = ScriptureCorpus()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with corpus._connect() as conn:
        sql = "SELECT id FROM verses ORDER BY CASE text_key WHEN 'isha' THEN 1 WHEN 'mandukya' THEN 2 WHEN 'katha' THEN 3 ELSE 4 END, chapter, verse"
        if limit > 0:
            sql += f" LIMIT {int(limit)}"
        rows = conn.execute(sql).fetchall()

    index_items = []
    count = 0
    for r in rows:
        v = corpus.get_verse(r["id"])
        if not v:
            continue
        cross = corpus.get_verses_by_ids(v.get("cross_links", []))
        slug = slugify(v["id"])
        (OUT_DIR / f"{slug}.html").write_text(render_verse_page(v, cross), encoding="utf-8")
        index_items.append(
            f"<li><a href='{slug}.html'><strong>{escape(v['id'])}</strong> — {escape(v['ref_display'])}</a></li>"
        )
        count += 1

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Upnishad.ai — Verified Bhagavad Gita &amp; Upanishad Verse Index</title>
  <meta name="description" content="Browse citation-verified Sanskrit verses from Isha, Mandukya, Katha Upanishads and the Bhagavad Gita in English, Hindi, Marathi, and Gujarati." />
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
    <h1>Verified Scripture Index ({count} Verses)</h1>
    <p>Every verse is pre-rendered statically with verified Devanagari, IAST, multilingual translations, and Gita ↔ Upanishad cross-links.</p>
    <ul>{''.join(index_items)}</ul>
  </div>
</body>
</html>
"""
    (OUT_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"Generated {count} static SEO verse pages + index in {OUT_DIR}")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=80, help="Number of top verses to pre-render (0 = all)")
    args = parser.parse_args()
    generate(limit=args.limit)
