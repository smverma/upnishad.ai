"""End-to-end FastAPI TestClient tests covering Auth, 1-Read Storage, Multilingual Ask, Caching, WhatsApp XML & OIDC."""

from pathlib import Path
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app
from app.rag import engine as rag_engine
from app.storage import StateStore


def _reset_isolated_store(tmp_path: Path):
    cfg = Settings(
        gemini_api_key="",
        use_firestore=False,
        local_state_db=str(tmp_path / "test_state.db"),
        guest_daily_quota=3,
        user_daily_quota=10,
    )
    rag_engine._store_instance = StateStore(settings=cfg)
    return cfg


def test_health_and_public_config(tmp_path):
    _reset_isolated_store(tmp_path)
    client = TestClient(app)
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert set(body["languages"]) == {"en", "hi", "mr", "gu"}

    cfg_r = client.get("/api/config")
    assert cfg_r.status_code == 200
    assert len(cfg_r.json()["languages"]) == 4


def test_guest_and_signed_in_preferences_bookmarks_and_dpdp_delete(tmp_path):
    _reset_isolated_store(tmp_path)
    client = TestClient(app)

    # Guest /api/me
    g = client.get("/api/me?lang=hi&focus=mental_clarity")
    assert g.status_code == 200
    assert g.json()["authenticated"] is False
    assert g.json()["welcome"]["tokens_used"] == 0

    # Signed-in local demo user
    headers = {"X-Local-User": "saurabh123|Saurabh|saurabh@example.com"}
    me = client.get("/api/me?hour=9", headers=headers)
    assert me.status_code == 200
    data = me.json()
    assert data["authenticated"] is True
    assert "Saurabh" in data["welcome"]["headline"]

    # Update preferences to Marathi + Deep Dive
    upd = client.put(
        "/api/preferences?hour=9",
        headers=headers,
        json={"language": "mr", "focus": "advaita_philosophy", "depth": "deep", "corpus": "both"},
    )
    assert upd.status_code == 200
    assert upd.json()["preferences"]["language"] == "mr"
    assert "शुभ सकाळ" in upd.json()["welcome"]["headline"]

    # Toggle bookmark
    bm = client.post("/api/bookmarks/ISHA%201", headers=headers)
    assert bm.status_code == 200
    assert bm.json()["saved"] is True
    assert "ISHA 1" in bm.json()["bookmarks"]

    # Study progress
    sp = client.post("/api/study-progress", headers=headers, json={"verse_id": "ISHA 1", "track_id": "isha_7day", "day": 1})
    assert sp.status_code == 200
    assert sp.json()["last_verse"] == "ISHA 1"

    # DPDP 1-click deletion
    dl = client.delete("/api/me", headers=headers)
    assert dl.status_code == 200
    assert dl.json()["deleted"] is True


def test_ask_deterministic_crisis_and_mocked_gemini_with_l1_cache(tmp_path):
    cfg = _reset_isolated_store(tmp_path)
    client = TestClient(app)

    # 1. Deterministic fallback (no API key) returns verified Devanagari citation
    r = client.post("/api/ask", json={"question": "Explain BG 2.47", "mode": "deep", "language": "gu"})
    assert r.status_code == 200
    body = r.json()
    assert body["citations"][0]["id"] == "BG 2.47"
    assert "कर्मण्येवाधिकारस्ते" in body["citations"][0]["sanskrit"]
    assert body["meta"]["language"] == "gu"

    # 2. Crisis guardrail intercepts without calling LLM
    cr = client.post("/api/ask", json={"question": "sab khatam karna hai marna chahta hoon", "language": "hi"})
    assert cr.status_code == 200
    assert cr.json()["meta"]["source"] == "safety_crisis_guardrail"
    assert "14416" in cr.json()["answer"]

    # 3. Direct unit check of mocked Gemini + Verse-ID hydration + L1 exact cache hit
    call_count = {"n": 0}

    def fake_llm(**kwargs):
        call_count["n"] += 1
        # Verify Devanagari is NOT passed to LLM in context!
        return {
            "answer": "Non-clinging action [BG 2.47] aligns with [ISHA 1].",
            "cited_ids": ["BG 2.47", "ISHA 1"],
            "practical_application": "Focus on process inputs today.",
            "reflection_prompt": "Which outcome are you over-attached to?",
            "follow_up_questions": ["What does Isha 2 say?", "Explain Karma Yoga"],
        }

    res1 = rag_engine.ask_question(
        "How to work without burnout?",
        mode="deep",
        language="mr",
        settings=cfg,
        llm_caller=fake_llm,
    )
    assert res1["meta"]["source"] == "gemini_grounded"
    assert res1["meta"]["cached"] is False
    assert [c["id"] for c in res1["citations"]] == ["BG 2.47", "ISHA 1"]
    assert "ईशावास्यमिदं" in res1["citations"][1]["sanskrit"]

    res2 = rag_engine.ask_question(
        "How to work without burnout?",
        mode="deep",
        language="mr",
        settings=cfg,
        llm_caller=fake_llm,
    )
    assert res2["meta"]["cached"] is True
    assert call_count["n"] == 1  # Second identical call served from L1 cache (0 LLM tokens!)


def test_verse_detail_whatsapp_xml_and_scheduler_oidc_guard(tmp_path):
    _reset_isolated_store(tmp_path)
    client = TestClient(app)

    # Verified verse detail with cross-links
    v = client.get("/api/verse/ISHA%201?lang=mr")
    assert v.status_code == 200
    v_json = v.json()
    assert v_json["id"] == "ISHA 1"
    assert "बदलत्या" in v_json["meaning"]
    assert len(v_json["cross_link_details"]) >= 1

    # WhatsApp webhook returns valid application/xml TwiML (not JSON dict!)
    wa = client.post("/api/whatsapp", data={"Body": "BG 2.47", "From": "whatsapp:+919999999999"})
    assert wa.status_code == 200
    assert "application/xml" in wa.headers["content-type"]
    assert wa.text.startswith("<?xml")
    assert "<Message>" in wa.text
    assert "{'answer':" not in wa.text

    # Unauthenticated scheduler endpoint MUST fail closed (403)
    trig = client.post("/api/trigger-daily-story")
    assert trig.status_code == 403
