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

    # 1. Zero-LLM cached deep commentary (no API key) returns rich explanation + practical takeaway + Devanagari
    r = client.post("/api/ask", json={"question": "Explain BG 2.47", "mode": "deep", "language": "gu"})
    assert r.status_code == 200
    body = r.json()
    assert body["citations"][0]["id"] == "BG 2.47"
    assert "कर्मण्येवाधिकारस्ते" in body["citations"][0]["sanskrit"]
    assert body["meta"]["language"] == "gu"
    assert body["meta"]["cached"] is True
    assert len(body["answer"]) > 150
    assert body["practical_application"].strip() != ""

    # 2. Crisis guardrail intercepts without calling LLM
    cr = client.post("/api/ask", json={"question": "sab khatam karna hai marna chahta hoon", "language": "hi"})
    assert cr.status_code == 200
    assert cr.json()["meta"]["source"] == "safety_crisis_guardrail"
    assert "14416" in cr.json()["answer"]

    # 3. Direct unit check of mocked Gemini + Verse-ID hydration + L1 exact cache hit
    call_count = {"n": 0}

    def fake_llm(**kwargs):
        call_count["n"] += 1
        top_ids = [v["id"] for v in kwargs["retrieved"][:2]]
        return {
            "answer": f"Non-clinging action [{top_ids[0]}] aligns with [{top_ids[1]}].",
            "cited_ids": top_ids,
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
    assert len(res1["citations"]) == 2
    assert all(c["sanskrit"].strip() != "" for c in res1["citations"])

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


def test_indic_user_name_fair_quota_429_and_feedback(tmp_path):
    cfg = _reset_isolated_store(tmp_path)
    client = TestClient(app)

    # 1. URI-encoded Devanagari name in X-Local-User decodes cleanly (no ISO-8859-1 crash)
    from urllib.parse import quote

    indic_headers = {"X-Local-User": f"u_dev1|{quote('सौरभ')}|"}
    me = client.get("/api/me?lang=hi&hour=8", headers=indic_headers)
    assert me.status_code == 200
    assert "सौरभ" in me.json()["welcome"]["headline"]

    # 2. Fair quota: crisis & deterministic fallback do NOT burn guest quota
    xff = {"X-Forwarded-For": "203.0.113.55"}
    r1 = client.post("/api/ask", headers=xff, json={"question": "BG 2.47", "language": "hi"})
    assert r1.status_code == 200
    assert r1.json()["quota"]["used"] == 0
    assert r1.json()["practical_application"].strip() != ""  # Rich zero-LLM daily-life takeaway
    assert r1.json()["practical_application"] != r1.json()["answer"]  # Never duplicates answer text

    # 3. Exhaust guest quota explicitly -> verify localized 429 with is_guest & next_limit
    for _ in range(cfg.guest_daily_quota):
        rag_engine._store_instance.consume_quota(None, guest_key="guest_203.0.113.55")
    r_lim = client.post("/api/ask", headers=xff, json={"question": "What is Karma?", "language": "gu"})
    assert r_lim.status_code == 429
    lim_body = r_lim.json()
    assert lim_body["is_guest"] is True
    assert lim_body["next_limit"] == cfg.user_daily_quota
    assert "Google" in lim_body["message"]

    # 4. Strict retrieved_map grounding rejects unretrieved hallucinated verse IDs
    def hallucinating_llm(**kwargs):
        return {
            "answer": "Testing strict hydration.",
            "cited_ids": ["BG 18.78", "BG 2.47"],  # BG 18.78 was NOT retrieved
            "practical_application": "Test.",
            "reflection_prompt": "Test?",
            "follow_up_questions": [],
        }

    res = rag_engine.ask_question("BG 2.47", settings=cfg, llm_caller=hallucinating_llm)
    cited_ids = [c["id"] for c in res["citations"]]
    assert "BG 2.47" in cited_ids
    assert "BG 18.78" not in cited_ids

    # 5. Quiet citation feedback & Sadhaka Plus waitlist endpoint
    fb = client.post("/api/feedback", json={"kind": "waitlist", "email": "seeker@example.com", "language": "mr"})
    assert fb.status_code == 200
    assert fb.json()["recorded"] is True

    # 6. Google profile picture returned in /api/me when authenticated with photo URL
    from app.auth import AuthUser, get_optional_user

    app.dependency_overrides[get_optional_user] = lambda: AuthUser(
        uid="google_uid_42",
        first_name="Saurabh",
        email="saurabh@gmail.com",
        picture="https://lh3.googleusercontent.com/a/example-photo",
    )
    try:
        gme = client.get("/api/me?hour=9")
        assert gme.status_code == 200
        assert gme.json()["user"]["picture"] == "https://lh3.googleusercontent.com/a/example-photo"
    finally:
        app.dependency_overrides.pop(get_optional_user, None)

    # 7. Developer contact star rating & suggestion submission
    sug = client.post(
        "/api/feedback",
        json={
            "kind": "suggestion",
            "rating": 5,
            "name": "Aarav",
            "email": "aarav@example.com",
            "note": "Love the calm layout and Shloka of the Day!",
            "language": "en",
        },
    )
    assert sug.status_code == 200
    assert sug.json()["recorded"] is True
    assert sug.json()["developer_email"] == "smverma@gmail.com"


def test_admin_sessions_daily_card_and_whatsapp_flow(tmp_path):
    _reset_isolated_store(tmp_path)
    client = TestClient(app)
    from app.auth import AuthUser, get_optional_user

    # 1. Guest & non-admin users are strictly blocked from /api/admin/overview (403)
    assert client.get("/api/admin/overview").status_code == 403

    app.dependency_overrides[get_optional_user] = lambda: AuthUser(
        uid="non_admin_1",
        first_name="Aarav",
        email="aarav@gmail.com",
        email_verified=True,
        auth_mode="firebase",
    )
    try:
        me_non = client.get("/api/me")
        assert me_non.status_code == 200
        assert me_non.json()["user"]["is_admin"] is False
        assert client.get("/api/admin/overview").status_code == 403

        # Record session start & duration for Aarav
        hb1 = client.post(
            "/api/session/heartbeat",
            json={"session_id": "sess_aarav_1", "duration_sec": 0, "language": "hi", "is_start": True},
        )
        assert hb1.status_code == 200 and hb1.json()["recorded"] is True
        hb2 = client.post(
            "/api/session/heartbeat",
            json={"session_id": "sess_aarav_1", "duration_sec": 215, "language": "hi", "is_start": False},
        )
        assert hb2.status_code == 200 and hb2.json()["duration_sec"] == 215
    finally:
        app.dependency_overrides.pop(get_optional_user, None)

    # 2. Unverified admin email is STILL rejected (403)
    app.dependency_overrides[get_optional_user] = lambda: AuthUser(
        uid="spoof_admin",
        first_name="Spoof",
        email="smverma@gmail.com",
        email_verified=False,
        auth_mode="firebase",
    )
    try:
        assert client.get("/api/admin/overview").status_code == 403
    finally:
        app.dependency_overrides.pop(get_optional_user, None)

    # 3. Daily Shloka + rotating heritage art PNG endpoint
    png_r = client.get("/api/daily-card.png?lang=hi&focus=mental_clarity")
    assert png_r.status_code == 200
    assert png_r.headers["content-type"].startswith("image/png")
    assert png_r.content.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(png_r.content) > 20000

    # 4. WhatsApp 6 AM subscribe -> admin dry-run preview -> 1-tap unsubscribe
    sub_r = client.post(
        "/api/whatsapp/subscribe",
        json={"phone": "9876543210", "language": "mr", "focus": "mental_clarity"},
    )
    assert sub_r.status_code == 200
    sub_body = sub_r.json()
    assert sub_body["subscribed"] is True
    assert sub_body["phone_masked"].startswith("+919")
    unsub_url = sub_body["unsubscribe_url"]

    # 5. Verified admin (smverma@gmail.com) sees full analytics & dry-run broadcast
    app.dependency_overrides[get_optional_user] = lambda: AuthUser(
        uid="real_admin_1",
        first_name="Saurabh",
        email="smverma@gmail.com",
        email_verified=True,
        auth_mode="firebase",
    )
    try:
        me_admin = client.get("/api/me")
        assert me_admin.json()["user"]["is_admin"] is True

        ov = client.get("/api/admin/overview")
        assert ov.status_code == 200
        ov_data = ov.json()
        assert ov_data["summary"]["total_users"] >= 2
        assert ov_data["summary"]["avg_session_sec"] == 215
        assert ov_data["summary"]["active_whatsapp_subscribers"] == 1

        dry = client.post("/api/admin/trigger-daily-whatsapp?dry_run=true")
        assert dry.status_code == 200
        assert dry.json()["total_active_subscribers"] == 1
        assert "/api/daily-card.png" in dry.json()["sample_previews"][0]["media_url"]
    finally:
        app.dependency_overrides.pop(get_optional_user, None)

    # 6. 1-tap unsubscribe link deactivates subscription cleanly
    un_r = client.get(unsub_url)
    assert un_r.status_code == 200
    assert "unsubscribed" in un_r.text.lower()
    assert len(rag_engine._store_instance.list_active_whatsapp_subscribers()) == 0


def test_twilio_sandbox_and_webhook_auto_subscribe(tmp_path):
    _reset_isolated_store(tmp_path)
    from types import SimpleNamespace
    from app.whatsapp.handler import sync_twilio_sandbox_subscribers

    client = TestClient(app)

    # 1. Webhook auto-subscribes on join phrase and switches language on 'Hindi'
    w1 = client.post("/api/whatsapp", data={"Body": "join wonderful-slept", "From": "whatsapp:+919800000001"})
    assert w1.status_code == 200
    assert "subscribed" in w1.text.lower()
    sub1 = rag_engine._store_instance.get_whatsapp_subscriber("+919800000001")
    assert sub1 is not None and sub1["active"] is True

    w2 = client.post("/api/whatsapp", data={"Body": "Hindi", "From": "whatsapp:+919800000001"})
    assert w2.status_code == 200
    assert rag_engine._store_instance.get_whatsapp_subscriber("+919800000001")["language"] == "hi"

    # 2. Twilio Sandbox inbound log sync discovers new joiners automatically & respects STOP
    fake_msgs = [
        SimpleNamespace(direction="inbound", from_="whatsapp:+919800000002", body="join wonderful-slept", date_sent=None, date_created=None),
        SimpleNamespace(direction="inbound", from_="whatsapp:+919800000003", body="STOP", date_sent=None, date_created=None),
    ]
    fake_client = SimpleNamespace(messages=SimpleNamespace(list=lambda **kw: fake_msgs))
    added = sync_twilio_sandbox_subscribers(fake_client, "whatsapp:+14155238886", rag_engine._store_instance)
    assert added == 1
    sub2 = rag_engine._store_instance.get_whatsapp_subscriber("+919800000002")
    assert sub2 is not None and sub2["active"] is True
    assert rag_engine._store_instance.get_whatsapp_subscriber("+919800000003") is None


def test_day2_short_deeplink_reflection_and_telemetry(tmp_path):
    _reset_isolated_store(tmp_path)
    client = TestClient(app)

    # 1. Short /v/2-20?l=hi deep-link redirects cleanly and records wa_click
    r = client.get("/v/2-20?l=hi", follow_redirects=False)
    assert r.status_code == 302
    assert r.headers["location"] == "/?verse=BG%202.20&lang=hi&src=wa"

    # 2. Localized verse endpoint returns curated 4-language reflection
    v = client.get("/api/verse/BG%202.20?lang=hi")
    assert v.status_code == 200
    v_data = v.json()
    assert v_data.get("reflection")

    # 3. Lightweight telemetry event endpoint increments daily metrics & Twilio 63015 marks sandbox_expired
    ev = client.post("/api/event", json={"event": "share"})
    assert ev.status_code == 200 and ev.json()["recorded"] is True
    metrics = rag_engine._store_instance.get_metrics_today()
    assert metrics.get("wa_click", 0) >= 1
    assert metrics.get("share", 0) >= 1

    sub = rag_engine._store_instance.subscribe_whatsapp(phone="+919800000099", language="hi")
    rag_engine._store_instance.record_whatsapp_error(sub["phone_hash"], error_code="63015", error_msg="Outside window")
    updated = rag_engine._store_instance.get_whatsapp_subscriber("+919800000099")
    assert updated["sandbox_expired"] is True
    assert updated["last_error_code"] == "63015"





