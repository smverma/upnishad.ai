"""FastAPI application for Upnishad.ai — Citation-Verified Vedanta Study Companion."""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

from dotenv import load_dotenv
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv()

from app.auth import AuthUser, get_optional_user, verify_scheduler_oidc, verify_turnstile_token
from app.config import get_settings
from app.i18n import (
    FOCUS_LABELS,
    LANGUAGE_NAMES,
    SUPPORTED_LANGUAGES,
    build_contextual_welcome,
    get_starter_chips,
    normalize_lang,
)
from app.rag.engine import ask_question, get_corpus, get_store, initialize_rag
from app.whatsapp.handler import handle_whatsapp_message
from app.youtube.automation import generate_daily_story

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

QUOTA_LIMIT_MESSAGES: Dict[str, Dict[str, str]] = {
    "guest": {
        "en": "You've used all {limit} free guest AI questions today. Sign in with Google (free) to unlock {next_limit} daily questions, saved verses, and study streaks.",
        "hi": "आपने आज के {limit} नि:शुल्क अतिथि प्रश्न उपयोग कर लिए हैं। प्रतिदिन {next_limit} प्रश्न, सहेजे गए श्लोक और स्वाध्याय क्रम के लिए Google से नि:शुल्क साइन इन करें।",
        "mr": "तुम्ही आजचे {limit} मोफत अतिथी प्रश्न वापरले आहेत. दररोज {next_limit} प्रश्न, जतन केलेले श्लोक आणि अभ्यास मालिकेसाठी Google ने मोफत साइन इन करा.",
        "gu": "તમે આજના {limit} નિઃશુલ્ક અતિથિ પ્રશ્નો વાપરી લીધા છે. દરરોજ {next_limit} પ્રશ્નો, સાચવેલા શ્લોકો અને અભ્યાસ માટે Google થી નિઃશુલ્ક સાઇન ઇન કરો.",
    },
    "user": {
        "en": "You've reached today's {limit} AI synthesis limit. You can continue exploring verified verses, cross-links, and 7-day study tracks without limits.",
        "hi": "आप आज की {limit} AI प्रश्नों की सीमा तक पहुँच चुके हैं। आप बिना किसी सीमा के सभी सत्यापित श्लोक और 7-दिवसीय स्वाध्याय पढ़ना जारी रख सकते हैं।",
        "mr": "तुम्ही आजच्या {limit} AI प्रश्नांच्या मर्यादेपर्यंत पोहोचला आहात. तुम्ही अमर्यादपणे सर्व सत्यापित श्लोक व ७-दिवसीय अभ्यास वाचू शकता.",
        "gu": "તમે આજની {limit} AI પ્રશ્નોની મર્યાદા સુધી પહોંચી ગયા છો. તમે અમર્યાદિત રીતે બધા સત્યાપિત શ્લોકો અને ૭-દિવસીય અભ્યાસ વાંચી શકો છો.",
    },
}


def _extract_client_ip(request: Request) -> str:
    xff = request.headers.get("x-forwarded-for", "")
    if xff:
        first = xff.split(",")[0].strip()
        if first:
            return first
    return request.client.host if request.client else "local"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialize_rag()
    yield


app = FastAPI(
    title="Upnishad.ai — Citation-Verified Vedanta Study Companion",
    version="2.1.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Local-User", "X-Turnstile-Token"],
)


# ------------------------------------------------------------------
# Request Schemas
# ------------------------------------------------------------------
class HistoryTurn(BaseModel):
    question: str = Field(default="", max_length=300)
    answer: str = Field(default="", max_length=600)


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=300)
    mode: Optional[str] = None
    language: Optional[str] = None
    focus: Optional[str] = None
    corpus_filter: Optional[str] = None
    history: List[HistoryTurn] = Field(default_factory=list, max_length=3)
    turnstile_token: Optional[str] = None


class PreferencesRequest(BaseModel):
    language: Optional[str] = None
    focus: Optional[str] = None
    depth: Optional[str] = None
    corpus: Optional[str] = None
    show_devanagari: Optional[bool] = None
    onboarded: Optional[bool] = True


class StudyProgressRequest(BaseModel):
    verse_id: str = Field(..., min_length=2, max_length=40)
    track_id: Optional[str] = Field(default=None, max_length=40)
    day: Optional[int] = Field(default=None, ge=1, le=7)


class FeedbackRequest(BaseModel):
    kind: str = Field(..., pattern="^(helpful|flag_citation|waitlist|suggestion)$")
    verse_id: Optional[str] = Field(default=None, max_length=40)
    name: Optional[str] = Field(default=None, max_length=80)
    email: Optional[str] = Field(default=None, max_length=120)
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    note: Optional[str] = Field(default=None, max_length=1000)
    language: Optional[str] = Field(default="en", max_length=8)


# ------------------------------------------------------------------
# Core API Endpoints
# ------------------------------------------------------------------
@app.get("/api/health")
async def health_check():
    cfg = get_settings()
    corpus = get_corpus()
    store = get_store()
    return {
        "status": "ok",
        "version": "2.1.0",
        "corpus": corpus.stats(),
        "state_backend": store.backend_name,
        "model_fast": cfg.model_fast,
        "firebase_auth_enabled": bool(cfg.firebase_project_id),
        "languages": list(SUPPORTED_LANGUAGES),
    }


@app.get("/api/config")
async def public_config():
    cfg = get_settings()
    return {
        "firebase": cfg.firebase_web_config,
        "turnstile_site_key": cfg.turnstile_site_key,
        "languages": [{"code": k, "label": LANGUAGE_NAMES[k]} for k in SUPPORTED_LANGUAGES],
        "focus_options": FOCUS_LABELS,
        "guest_daily_quota": cfg.guest_daily_quota,
        "user_daily_quota": cfg.user_daily_quota,
        "developer_email": cfg.developer_email,
    }


@app.get("/api/me")
async def get_me(
    request: Request,
    lang: str = Query(default="en"),
    focus: str = Query(default="daily_verse"),
    hour: Optional[int] = Query(default=None, ge=0, le=23),
    user: Optional[AuthUser] = Depends(get_optional_user),
):
    """Returns 1-read user profile (or Guest context) + 0-token contextual welcome & daily shloka."""
    cfg = get_settings()
    corpus = get_corpus()
    store = get_store()

    if user is None:
        lang_code = normalize_lang(lang)
        guest_key = f"guest_{_extract_client_ip(request)}"
        _, guest_quota = store.get_quota_status(None, guest_key=guest_key)
        welcome = build_contextual_welcome(
            is_authenticated=False,
            preferences={"language": lang_code, "focus": focus},
            hour_local=hour,
        )
        daily = corpus.get_daily_verse(focus=focus)
        return {
            "authenticated": False,
            "auth_mode": "guest",
            "welcome": welcome,
            "daily_verse": _localize_verse(daily, lang_code),
            "starter_chips": get_starter_chips(focus, lang_code),
            "quota": guest_quota,
        }

    doc = store.get_or_create_user(user.uid, first_name=user.first_name, email=user.email)
    prefs = doc["preferences"]
    eff_lang = normalize_lang(prefs.get("language", lang))
    eff_focus = prefs.get("focus", "mental_clarity")
    welcome = build_contextual_welcome(
        is_authenticated=True,
        first_name=doc.get("first_name", user.first_name),
        preferences=prefs,
        last_verse=doc.get("last_verse", ""),
        streak_days=doc.get("streak_days", 1),
        hour_local=hour,
    )
    daily = corpus.get_daily_verse(focus=eff_focus)
    return {
        "authenticated": True,
        "auth_mode": user.auth_mode,
        "user": {
            "uid": doc["uid"],
            "first_name": doc["first_name"],
            "email": doc.get("email", ""),
            "picture": user.picture or "",
            "streak_days": doc.get("streak_days", 1),
            "last_verse": doc.get("last_verse", ""),
            "active_track": doc.get("active_track", {}),
            "tracks_progress": doc.get("tracks_progress", {}),
            "bookmarks": doc.get("bookmarks", []),
        },
        "preferences": prefs,
        "welcome": welcome,
        "daily_verse": _localize_verse(daily, eff_lang),
        "starter_chips": get_starter_chips(eff_focus, eff_lang),
        "quota": doc.get("quota", {"used": 0, "limit": cfg.user_daily_quota}),
    }


@app.put("/api/preferences")
async def update_preferences(
    body: PreferencesRequest,
    hour: Optional[int] = Query(default=None, ge=0, le=23),
    user: Optional[AuthUser] = Depends(get_optional_user),
):
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in required to persist preferences on backend.")
    store = get_store()
    corpus = get_corpus()
    doc = store.update_preferences(
        user.uid,
        body.model_dump(exclude_none=True),
        first_name=user.first_name,
    )
    prefs = doc["preferences"]
    eff_lang = normalize_lang(prefs["language"])
    eff_focus = prefs["focus"]
    return {
        "preferences": prefs,
        "welcome": build_contextual_welcome(
            is_authenticated=True,
            first_name=doc["first_name"],
            preferences=prefs,
            last_verse=doc.get("last_verse", ""),
            streak_days=doc.get("streak_days", 1),
            hour_local=hour,
        ),
        "daily_verse": _localize_verse(corpus.get_daily_verse(focus=eff_focus), eff_lang),
        "starter_chips": get_starter_chips(eff_focus, eff_lang),
    }


@app.post("/api/bookmarks/{verse_id:path}")
async def toggle_bookmark(
    verse_id: str,
    user: Optional[AuthUser] = Depends(get_optional_user),
):
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in required to sync bookmarks.")
    corpus = get_corpus()
    verse = corpus.get_verse(verse_id)
    if not verse:
        raise HTTPException(status_code=404, detail=f"Verse '{verse_id}' not found.")
    store = get_store()
    doc = store.toggle_bookmark(user.uid, verse["id"], first_name=user.first_name)
    return {"bookmarks": doc["bookmarks"], "saved": verse["id"] in doc["bookmarks"], "verse_id": verse["id"]}


@app.post("/api/study-progress")
async def record_study_progress(
    body: StudyProgressRequest,
    user: Optional[AuthUser] = Depends(get_optional_user),
):
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in required to save study progress.")
    corpus = get_corpus()
    verse = corpus.get_verse(body.verse_id)
    if not verse:
        raise HTTPException(status_code=404, detail=f"Verse '{body.verse_id}' not found.")
    store = get_store()
    doc = store.record_verse_study(user.uid, verse["id"], track_id=body.track_id, day=body.day)
    return {
        "last_verse": doc["last_verse"],
        "active_track": doc["active_track"],
        "tracks_progress": doc.get("tracks_progress", {}),
    }


def _send_suggestion_email_if_configured(cfg, payload: Dict[str, Any]) -> None:
    """Optional background SMTP relay to developer_email when SMTP env vars are set."""
    if not (cfg.smtp_host and cfg.smtp_user and cfg.smtp_pass and cfg.developer_email):
        return
    try:
        from email.message import EmailMessage
        import smtplib

        msg = EmailMessage()
        stars = f"{payload.get('rating')}/5 ★" if payload.get("rating") else "No rating"
        msg["Subject"] = f"[Upnishad.ai Feedback] {stars} from {payload.get('name') or 'Visitor'}"
        msg["From"] = cfg.smtp_user
        msg["To"] = cfg.developer_email
        if payload.get("email"):
            msg["Reply-To"] = payload["email"]
        body_lines = [
            f"Rating: {stars}",
            f"Name: {payload.get('name') or 'Anonymous'}",
            f"Email: {payload.get('email') or 'Not provided'}",
            f"Language: {payload.get('language') or 'en'}",
            "",
            "Suggestion / Feedback:",
            payload.get("note") or "(No text provided)",
        ]
        msg.set_content("\n".join(body_lines))
        with smtplib.SMTP(cfg.smtp_host, cfg.smtp_port, timeout=10) as server:
            server.starttls()
            server.login(cfg.smtp_user, cfg.smtp_pass)
            server.send_message(msg)
    except Exception as exc:
        print(f"Optional SMTP suggestion email skipped/failed: {exc}")


@app.post("/api/feedback")
async def submit_feedback(
    body: FeedbackRequest,
    background_tasks: BackgroundTasks,
    user: Optional[AuthUser] = Depends(get_optional_user),
):
    """Citation feedback, star ratings, developer suggestions & waitlist capture."""
    cfg = get_settings()
    store = get_store()
    entry = {
        "kind": body.kind,
        "verse_id": body.verse_id,
        "name": (body.name or (user.first_name if user else "") or "")[:80],
        "email": (body.email or (user.email if user else "") or "")[:120],
        "rating": body.rating,
        "note": (body.note or "")[:1000],
        "language": normalize_lang(body.language or "en"),
        "uid": user.uid if user else "guest",
    }
    store.record_feedback(entry)
    smtp_ready = bool(cfg.smtp_host and cfg.smtp_user and cfg.smtp_pass and cfg.developer_email)
    if body.kind == "suggestion" and smtp_ready:
        background_tasks.add_task(_send_suggestion_email_if_configured, cfg, entry)
    return {
        "recorded": True,
        "kind": body.kind,
        "developer_email": cfg.developer_email,
        "emailed": body.kind == "suggestion" and smtp_ready,
    }


@app.delete("/api/me")
async def delete_my_data(user: Optional[AuthUser] = Depends(get_optional_user)):
    """DPDP Act 2023: 1-click deletion of all backend-stored user data."""
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in required.")
    store = get_store()
    store.delete_user(user.uid)
    return {"deleted": True}


@app.get("/api/daily")
async def get_daily_shloka(
    focus: str = Query(default="daily_verse"),
    lang: str = Query(default="en"),
):
    corpus = get_corpus()
    verse = corpus.get_daily_verse(focus=focus)
    return _localize_verse(verse, normalize_lang(lang))


@app.get("/api/verse/{verse_id:path}")
async def get_verse_detail(
    verse_id: str,
    lang: str = Query(default="en"),
):
    """Deterministic verified verse endpoint (0 LLM tokens)."""
    corpus = get_corpus()
    verse = corpus.get_verse(verse_id)
    if not verse:
        raise HTTPException(status_code=404, detail=f"Verse '{verse_id}' not found.")
    lang_code = normalize_lang(lang)
    hydrated = _localize_verse(verse, lang_code)
    hydrated["cross_link_details"] = [
        {"id": lv["id"], "ref_display": lv["ref_display"], "meaning": lv.get(lang_code) or lv["en"]}
        for lv in corpus.get_verses_by_ids(verse.get("cross_links", []))
    ]
    return hydrated


@app.post("/api/ask")
async def ask(
    body: AskRequest,
    request: Request,
    user: Optional[AuthUser] = Depends(get_optional_user),
):
    cfg = get_settings()
    store = get_store()
    client_ip = _extract_client_ip(request)

    if user is None:
        token = body.turnstile_token or request.headers.get("x-turnstile-token")
        if not verify_turnstile_token(token, remote_ip=client_ip, settings=cfg):
            raise HTTPException(status_code=403, detail="Bot verification failed. Please retry.")

    # Resolve defaults from signed-in profile cleanly when request omits optional fields
    prefs: Dict[str, Any] = {}
    if user is not None:
        doc = store.get_or_create_user(user.uid, first_name=user.first_name, email=user.email)
        prefs = doc.get("preferences", {})

    mode = body.mode or prefs.get("depth") or "practical"
    language = normalize_lang(body.language or prefs.get("language") or "en")
    focus = body.focus or prefs.get("focus") or "daily_verse"
    corpus_filter = body.corpus_filter or prefs.get("corpus") or "both"

    # Read-only quota check first (never burn quota on crisis, validation, cache hits, or fallbacks!)
    guest_key = f"guest_{client_ip}"
    uid = user.uid if user else None
    allowed, quota = store.get_quota_status(uid, guest_key=guest_key)
    if not allowed:
        bucket = "guest" if user is None else "user"
        next_limit = store.settings.user_daily_quota
        msg = QUOTA_LIMIT_MESSAGES[bucket][language].format(
            limit=quota["limit"], next_limit=next_limit
        )
        return JSONResponse(
            status_code=429,
            content={
                "error": "daily_quota_exceeded",
                "is_guest": user is None,
                "next_limit": next_limit,
                "message": msg,
                "quota": quota,
            },
        )

    history_dicts = [h.model_dump() for h in body.history]
    result = await asyncio.to_thread(
        ask_question,
        body.question,
        mode=mode,
        language=language,
        focus=focus,
        corpus_filter=corpus_filter,
        history=history_dicts,
    )

    # Consume quota ONLY when an uncached live LLM call actually ran
    meta = result.get("meta") or {}
    if meta.get("source") == "gemini_grounded" and not meta.get("cached"):
        quota = store.consume_quota(uid, guest_key=guest_key)

    result["quota"] = quota
    return result


# ------------------------------------------------------------------
# Fixed & Secured Integrations (WhatsApp & Scheduled Daily Wisdom)
# ------------------------------------------------------------------
@app.post("/api/whatsapp")
async def whatsapp_webhook(request: Request):
    form_data = await request.form()
    twiml_xml = await handle_whatsapp_message(request, form_data)
    return Response(content=twiml_xml, media_type="application/xml")


@app.post("/api/trigger-daily-story")
async def trigger_story(request: Request, background_tasks: BackgroundTasks):
    verify_scheduler_oidc(request)
    background_tasks.add_task(generate_daily_story)
    return {"message": "Daily wisdom digest scheduled."}


def _localize_verse(v: Dict[str, Any], lang: str) -> Dict[str, Any]:
    return {
        "id": v["id"],
        "text_key": v["text_key"],
        "text_name": v["text_name"],
        "ref_display": v["ref_display"],
        "sanskrit": v["sanskrit"],
        "iast": v["iast"],
        "meaning": v.get(lang) or v["en"],
        "meaning_en": v["en"],
        "gloss": v.get("gloss", []),
        "cross_links": v.get("cross_links", []),
    }


if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="static")
