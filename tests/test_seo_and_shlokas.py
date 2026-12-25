"""Integrity tests for shlokas.json, 7-day study tracks, static SEO pages, and JS syntax."""

import json
from pathlib import Path
import subprocess

from app.rag.corpus import ScriptureCorpus

ROOT = Path(__file__).resolve().parent.parent


def test_shlokas_json_isha_1_corrected():
    shlokas = json.loads((ROOT / "frontend" / "shlokas.json").read_text(encoding="utf-8"))
    isha_entries = [s for s in shlokas if "Isha Upanishad 1" in s.get("source", "")]
    assert len(isha_entries) == 1
    meaning = isha_entries[0]["meaning"].lower()
    assert "all this is full" not in meaning  # Old Shanti Mantra mistake must be gone!
    assert "covet" in meaning or "non-clinging" in meaning or "renunciation" in meaning


def test_study_tracks_reference_verified_corpus_verses():
    corpus = ScriptureCorpus()
    tracks = json.loads((ROOT / "frontend" / "tracks.json").read_text(encoding="utf-8"))
    assert len(tracks) >= 2
    for tr in tracks:
        for lang in ("en", "hi", "mr", "gu"):
            assert lang in tr["title"]
        assert len(tr["days"]) == 7
        for d in tr["days"]:
            assert corpus.get_verse(d["verse_id"]) is not None, f"Missing track verse {d['verse_id']}"


def test_seo_pages_generated_with_multilingual_content():
    verses_dir = ROOT / "frontend" / "verses"
    assert (verses_dir / "index.html").exists()
    assert (verses_dir / "bg-2-47.html").exists(), "Cross-linked Gita verse bg-2-47.html must exist (no 404!)"
    assert (ROOT / "frontend" / "sitemap.xml").exists()
    assert (ROOT / "frontend" / "robots.txt").exists()

    isha_html = (verses_dir / "isha-1.html").read_text(encoding="utf-8")
    assert "Isha Upanishad, Mantra 1" in isha_html
    assert "ईशावास्यमिदं" in isha_html
    assert "मराठी" in isha_html and "ગુજરાતી" in isha_html
    assert 'rel="canonical"' in isha_html
    assert "application/ld+json" in isha_html
    assert "wa.me/?text=" in isha_html


def test_frontend_js_syntax_valid():
    for js_file in ["frontend/i18n.js", "frontend/app.js"]:
        res = subprocess.run(["node", "--check", str(ROOT / js_file)], capture_output=True, text=True)
        assert res.returncode == 0, f"JS syntax error in {js_file}: {res.stderr}"
