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


@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialize_rag()
    yield


app = FastAPI(
    title="Upnishad.ai — Citation-Verified Vedanta Study Companion",
    version="2.0.0",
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
    mode: str = Field(default="practical")
    language: str = Field(default="en")
    focus: str = Field(default="daily_verse")
    corpus_filter: str = Field(default="both")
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
        "version": "2.0.0",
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
    }


@app.get("/api/me")
async def get_me(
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
            "quota": {"used": 0, "limit": cfg.guest_daily_quota},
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
            "streak_days": doc.get("streak_days", 1),
            "last_verse": doc.get("last_verse", ""),
            "active_track": doc.get("active_track", {}),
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
    return {"last_verse": doc["last_verse"], "active_track": doc["active_track"]}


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

    # For guests, verify Turnstile token if configured (protects against bots without breaking CGNAT)
    if user is None:
        token = body.turnstile_token or request.headers.get("x-turnstile-token")
        client_ip = request.client.host if request.client else "unknown"
        if not verify_turnstile_token(token, remote_ip=client_ip, settings=cfg):
            raise HTTPException(status_code=403, detail="Bot verification failed. Please retry.")

    # Resolve preferences from signed-in profile if not explicitly overridden
    mode = body.mode
    language = normalize_lang(body.language)
    focus = body.focus
    corpus_filter = body.corpus_filter

    if user is not None:
        doc = store.get_or_create_user(user.uid, first_name=user.first_name, email=user.email)
        prefs = doc.get("preferences", {})
        if not body.language:
            language = normalize_lang(prefs.get("language", "en"))
        if body.focus == "daily_verse" and prefs.get("focus"):
            focus = prefs["focus"]
        if body.corpus_filter == "both" and prefs.get("corpus"):
            corpus_filter = prefs["corpus"]

    # Check per-UID (or guest) daily quota
    guest_key = f"guest_{(request.client.host if request.client else 'local')}"
    allowed, quota = store.check_and_consume_quota(user.uid if user else None, guest_key=guest_key)
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={
                "error": "daily_quota_exceeded",
                "message": (
                    "Daily AI question limit reached. You can still browse verified verses, "
                    "study tracks, and Shloka of the Day without limits."
                ),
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


# Serve static frontend (including pre-rendered /verses/*.html SEO pages if generated)
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="static")
