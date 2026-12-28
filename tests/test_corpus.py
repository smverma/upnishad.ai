"""Tests for SQLite FTS5 scripture corpus, exact reference lookup, cross-links, and multilingual search."""

from datetime import date
from app.rag.corpus import ScriptureCorpus


def test_corpus_contains_gita_and_three_upanishads():
    corpus = ScriptureCorpus()
    stats = corpus.stats()
    assert stats["texts"]["gita"]["count"] >= 630
    assert stats["texts"]["isha"]["count"] == 18
    assert stats["texts"]["mandukya"]["count"] == 12
    assert stats["texts"]["katha"]["count"] >= 20


def test_exact_reference_normalization_and_cross_links():
    corpus = ScriptureCorpus()
    assert corpus.normalize_verse_id("bg 2:47") == "BG 2.47"
    assert corpus.normalize_verse_id("Gita Chapter 6, Verse 26") == "BG 6.26"
    assert corpus.normalize_verse_id("Isha Upanishad 1") == "ISHA 1"
    assert corpus.normalize_verse_id("Katha 1.3.3") == "KATHA 1.3.3"
    assert corpus.normalize_verse_id("Mandukya Mantra 2") == "MANDUKYA 2"

    hits = corpus.search("BG 2.47", top_k=3)
    assert hits[0]["id"] == "BG 2.47"
    assert hits[0]["match_type"] == "exact_ref"
    linked_ids = {h["id"] for h in hits[1:]}
    assert "ISHA 1" in linked_ids or "ISHA 2" in linked_ids


def test_multilingual_search_en_hi_mr_gu():
    corpus = ScriptureCorpus()
    for q in [
        "How do I calm an anxious mind?",
        "मन शांत कैसे करें",
        "चंचल मन शांत कसे करावे",
        "આત્મા અને બ્રહ્મ",
    ]:
        hits = corpus.search(q, top_k=3)
        assert len(hits) >= 1, f"Expected hits for query: {q}"
        assert hits[0]["sanskrit"].strip() != ""


def test_daily_verse_is_deterministic_by_date_and_focus():
    corpus = ScriptureCorpus()
    d = date(2026, 12, 25)
    v1 = corpus.get_daily_verse(focus="mental_clarity", target_date=d)
    v2 = corpus.get_daily_verse(focus="mental_clarity", target_date=d)
    assert v1["id"] == v2["id"]
    assert v1["sanskrit"].strip() != ""


def test_famous_shlokas_searchable_and_present():
    corpus = ScriptureCorpus()
    assert corpus.normalize_verse_id("Shloka 1") == "SHLOKA 1"
    s1 = corpus.get_verse("SHLOKA 1")
    s2 = corpus.get_verse("SHLOKA 2")
    assert s1 is not None and "असतो मा सद्गमय" in s1["sanskrit"]
    assert s2 is not None and "सर्वे भवन्तु सुखिनः" in s2["sanskrit"]
    hits = corpus.search("Asato Ma Sadgamaya", top_k=3)
    assert any(h["id"] == "SHLOKA 1" for h in hits)


def test_daily_verse_has_zero_repeats_for_full_year():
    from datetime import timedelta

    corpus = ScriptureCorpus()
    start = date(2026, 12, 28)
    for focus in ("daily_verse", "mental_clarity", "dharma_purpose", "advaita_philosophy"):
        seen = [
            corpus.get_daily_verse(focus=focus, target_date=start + timedelta(days=i))["id"]
            for i in range(365)
        ]
        assert len(set(seen)) == 365, f"Repeat found within 365 days for focus={focus}"
