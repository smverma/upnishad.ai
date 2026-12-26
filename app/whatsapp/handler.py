"""Hardened WhatsApp webhook, Twilio Sandbox auto-subscriber & daily 6:00 AM IST Shloka broadcast handler.

Supports:
- Automatic discovery & subscription of anyone who joins the Twilio WhatsApp Sandbox
  (`join <sandbox-word>`) via Twilio inbound message log sync (respecting STOP opt-outs!)
- Incoming Twilio WhatsApp webhook with signature validation, instant auto-subscription,
  in-chat language switching (English / Hindi / Marathi / Gujarati), & STOP/UNSUBSCRIBE handling
- Outbound proactive WhatsApp messages with heritage Shloka background image (`media_url`),
  1-tap deep-link to GitaSaar, and 1-tap unsubscribe URL
"""

import asyncio
from datetime import date, datetime, timezone
import os
import re
from typing import Any, Dict, List, Optional
from urllib.parse import quote
from xml.sax.saxutils import escape

from fastapi import HTTPException, Request

from app.config import get_settings
from app.rag.engine import ask_question, get_corpus, get_store

STOP_WORDS = {"stop", "unsubscribe", "cancel", "end", "quit", "बंद", "थांबवा", "બંધ"}

GREETING_WORDS = {
    "hi", "hello", "hey", "namaste", "namaskar", "om", "aum", "ॐ", "नमस्ते", "नमस्कार",
    "start", "subscribe", "shloka", "gita", "geeta", "gitasaar", "गीतासार", "ગીતાસાર",
}

LANGUAGE_COMMANDS = {
    "en": "en",
    "english": "en",
    "eng": "en",
    "hi": "hi",
    "hindi": "hi",
    "हिन्दी": "hi",
    "हिंदी": "hi",
    "mr": "mr",
    "marathi": "mr",
    "मराठी": "mr",
    "gu": "gu",
    "gujarati": "gu",
    "gujrati": "gu",
    "ગુજરાતી": "gu",
}

MORNING_GREETINGS = {
    "en": "Suprabhatam! Here is your 6:00 AM Shloka from GitaSaar",
    "hi": "सुप्रभात! आज सुबह का पावन श्लोक — गीतासार (GitaSaar)",
    "mr": "शुभ सकाळ! आजचा पावन श्लोक — गीतासार (GitaSaar)",
    "gu": "સુપ્રભાત! આજનો પાવન શ્લોક — ગીતાસાર (GitaSaar)",
}

WELCOME_SUBSCRIBED = {
    "en": (
        "ॐ Namaste! You're now subscribed to daily 6:00 AM IST GitaSaar shlokas.\n"
        "Reply *Hindi*, *Marathi*, *Gujarati*, or *English* anytime to switch language, "
        "or ask any Bhagavad Gita question right here! (Reply STOP anytime to unsubscribe.)"
    ),
    "hi": (
        "ॐ नमस्ते! अब आपको प्रतिदिन सुबह 6:00 बजे गीतासार (GitaSaar) से पावन श्लोक मिलेगा।\n"
        "भाषा बदलने के लिए *Hindi*, *Marathi*, *Gujarati* या *English* लिखें, या कोई भी गीता प्रश्न यहीं पूछें! (बंद करने के लिए STOP लिखें।)"
    ),
    "mr": (
        "ॐ नमस्कार! आता तुम्हाला दररोज सकाळी ६:०० वाजता गीतासार (GitaSaar) कडून पावन श्लोक मिळेल.\n"
        "भाषा बदलण्यासाठी *Marathi*, *Hindi*, *Gujarati* किंवा *English* पाठवा, किंवा कोणताही गीता प्रश्न येथे विचारा! (बंद करण्यासाठी STOP पाठवा.)"
    ),
    "gu": (
        "ॐ નમસ્તે! હવે તમને દરરોજ સવારે ૬:૦૦ વાગ્યે ગીતાસાર (GitaSaar) તરફથી પાવન શ્લોક મળશે.\n"
        "ભાષા બદલવા *Gujarati*, *Hindi*, *Marathi* અથવા *English* લખો, અથવા કોઈપણ ગીતા પ્રશ્ન અહીં પૂછો! (બંધ કરવા STOP લખો.)"
    ),
}

VISIT_LABELS = {
    "en": "Read full meaning & ask a question:",
    "hi": "पूरा अर्थ पढ़ें और प्रश्न पूछें:",
    "mr": "संपूर्ण अर्थ वाचा व प्रश्न विचारा:",
    "gu": "સંપૂર્ણ અર્થ વાંચો અને પ્રશ્ન પૂછો:",
}

UNSUB_LABELS = {
    "en": "Unsubscribe anytime (or reply STOP):",
    "hi": "सदस्यता बंद करें (या STOP लिखें):",
    "mr": "सदस्यता बंद करा (किंवा STOP पाठवा):",
    "gu": "સબસ્ક્રિપ્શન બંધ કરો (અથવા STOP લખો):",
}


def _detect_language_from_message(msg: str, default: str = "en") -> str:
    clean = (msg or "").strip().lower()
    if clean in LANGUAGE_COMMANDS:
        return LANGUAGE_COMMANDS[clean]
    if re.search(r"[\u0A80-\u0AFF]", msg or ""):
        return "gu"
    if re.search(r"[\u0900-\u097F]", msg or ""):
        return "hi"
    return default


def get_twilio_client():
    cfg = get_settings()
    if cfg.twilio_account_sid and cfg.twilio_auth_token:
        from twilio.rest import Client

        return Client(cfg.twilio_account_sid, cfg.twilio_auth_token)
    return None


def _verify_twilio_signature(request: Request, form_data: Any) -> None:
    cfg = get_settings()
    if not cfg.validate_twilio_signature or not cfg.twilio_auth_token:
        return
    signature = request.headers.get("X-Twilio-Signature", "")
    if not signature:
        raise HTTPException(status_code=403, detail="Missing Twilio signature.")
    from twilio.request_validator import RequestValidator

    validator = RequestValidator(cfg.twilio_auth_token)
    url = str(request.url)
    params = {k: str(v) for k, v in form_data.items()}
    if not validator.validate(url, params, signature):
        raise HTTPException(status_code=403, detail="Invalid Twilio webhook signature.")


def _format_whatsapp_reply(result: dict) -> str:
    """Converts structured RAG dict into clean, concise WhatsApp plain text (<1,500 chars)."""
    answer = (result.get("answer") or "").strip()
    citations = result.get("citations") or []
    lines = [answer]
    if citations:
        top = citations[0]
        lines.append(f"\n— {top['ref_display']} [{top['id']}]")
        if top.get("sanskrit"):
            lines.append(top["sanskrit"])
    if result.get("reflection_prompt"):
        lines.append(f"\nReflection: {result['reflection_prompt']}")
    text = "\n".join(lines).strip()
    return text[:1500]


def _build_twiml_xml(body_text: str) -> str:
    return f'<?xml version="1.0" encoding="UTF-8"?><Response><Message>{escape(body_text)}</Message></Response>'


async def handle_whatsapp_message(request: Request, form_data: Any) -> str:
    """Handles incoming WhatsApp messages via Twilio webhook with auto-subscribe & language switching."""
    _verify_twilio_signature(request, form_data)

    incoming_msg = str(form_data.get("Body", "")).strip()
    from_phone = str(form_data.get("From", "")).strip()
    lower_msg = incoming_msg.lower()
    store = get_store()

    if lower_msg in STOP_WORDS:
        if from_phone:
            store.unsubscribe_whatsapp_by_phone(from_phone)
        return _build_twiml_xml(
            "You have been unsubscribed from daily 6:00 AM GitaSaar shlokas. "
            "You can re-subscribe anytime by replying START or visiting GitaSaar."
        )

    existing = store.get_whatsapp_subscriber(from_phone) if from_phone else None
    current_lang = (existing or {}).get("language") or _detect_language_from_message(incoming_msg, default="en")

    # 1. Explicit language switch (e.g. "Hindi", "Marathi", "Gujarati", "English")
    if lower_msg in LANGUAGE_COMMANDS:
        new_lang = LANGUAGE_COMMANDS[lower_msg]
        if from_phone:
            store.subscribe_whatsapp(
                phone=from_phone,
                language=new_lang,
                focus=(existing or {}).get("focus") or "daily_verse",
                uid=(existing or {}).get("uid") or "whatsapp_auto",
            )
        verse = get_corpus().get_daily_verse(focus="daily_verse")
        meaning = verse.get(new_lang) or verse.get("en") or ""
        reply = f"{WELCOME_SUBSCRIBED[new_lang]}\n\n{verse['sanskrit']}\n\n{meaning}"
        return _build_twiml_xml(reply[:1500])

    # 2. Sandbox join / greeting / empty message -> auto-subscribe & welcome!
    is_join_or_greeting = (
        not incoming_msg
        or lower_msg.startswith("join ")
        or lower_msg in GREETING_WORDS
    )
    if is_join_or_greeting:
        if from_phone:
            store.subscribe_whatsapp(
                phone=from_phone,
                language=current_lang,
                focus=(existing or {}).get("focus") or "daily_verse",
                uid=(existing or {}).get("uid") or "whatsapp_auto",
            )
        verse = get_corpus().get_daily_verse(focus="daily_verse")
        meaning = verse.get(current_lang) or verse.get("en") or ""
        reply = f"{WELCOME_SUBSCRIBED[current_lang]}\n\n{verse['sanskrit']}\n\n{meaning}"
        return _build_twiml_xml(reply[:1500])

    # 3. Normal Gita question -> silently auto-subscribe brand-new users (respecting prior STOP opt-outs)
    if from_phone and existing is None:
        store.subscribe_whatsapp(phone=from_phone, language=current_lang, focus="daily_verse", uid="whatsapp_auto")

    result = await asyncio.to_thread(ask_question, incoming_msg, mode="practical", language=current_lang)
    reply_text = _format_whatsapp_reply(result)
    return _build_twiml_xml(reply_text)


def sync_twilio_sandbox_subscribers(client: Any, from_fmt: str, store: Any) -> int:
    """Auto-subscribes anyone who joined the Twilio WhatsApp Sandbox (`join ...`) via inbound log sync."""
    auto_added = 0
    try:
        recent = client.messages.list(to=from_fmt, limit=100)
    except Exception as exc:
        print(f"Twilio inbound sync skipped: {exc}")
        return 0

    # Messages are returned newest-first; track the most recent inbound message per sender
    latest_by_phone: Dict[str, Any] = {}
    for msg in recent:
        direction = (getattr(msg, "direction", "") or "").lower()
        sender = (getattr(msg, "from_", "") or "").strip()
        if direction != "inbound" or not sender or sender == from_fmt:
            continue
        if sender not in latest_by_phone:
            latest_by_phone[sender] = msg

    for sender, msg in latest_by_phone.items():
        body = (getattr(msg, "body", "") or "").strip()
        lower = body.lower()
        existing = store.get_whatsapp_subscriber(sender)

        if lower in STOP_WORDS:
            if existing and existing.get("active"):
                store.unsubscribe_whatsapp_by_phone(sender)
            continue

        msg_dt = getattr(msg, "date_sent", None) or getattr(msg, "date_created", None)
        if existing is None:
            lang = _detect_language_from_message(body, default="en")
            store.subscribe_whatsapp(phone=sender, language=lang, focus="daily_verse", uid="twilio_sandbox_auto")
            auto_added += 1
        elif not existing.get("active"):
            # Respect prior unsubscribe unless user explicitly re-joined AFTER unsubscribing
            unsub_iso = existing.get("unsubscribed_at") or ""
            rejoined_after = False
            if (lower.startswith("join ") or lower in ("start", "subscribe")) and msg_dt and unsub_iso:
                try:
                    unsub_dt = datetime.fromisoformat(unsub_iso.replace("Z", "+00:00"))
                    if msg_dt.tzinfo is None:
                        msg_dt = msg_dt.replace(tzinfo=timezone.utc)
                    rejoined_after = msg_dt > unsub_dt
                except Exception:
                    rejoined_after = False
            if rejoined_after:
                lang = existing.get("language") or _detect_language_from_message(body, default="en")
                store.subscribe_whatsapp(phone=sender, language=lang, focus=existing.get("focus") or "daily_verse", uid=existing.get("uid") or "twilio_sandbox_auto")
                auto_added += 1
        elif lower in LANGUAGE_COMMANDS:
            new_lang = LANGUAGE_COMMANDS[lower]
            if existing.get("language") != new_lang:
                store.subscribe_whatsapp(phone=sender, language=new_lang, focus=existing.get("focus") or "daily_verse", uid=existing.get("uid") or "twilio_sandbox_auto")

    return auto_added


def _verse_to_short_slug(verse_id: str) -> str:
    """Converts 'BG 2.20' -> '2-20', 'SHLOKA 1' -> 'shloka-1', 'KATHA 1.3.3' -> 'katha-1-3-3'."""
    raw = (verse_id or "BG 2.47").strip()
    m_bg = re.match(r"^BG\s+(\d+)\.(\d+)$", raw, re.IGNORECASE)
    if m_bg:
        return f"{int(m_bg.group(1))}-{int(m_bg.group(2))}"
    return re.sub(r"[^a-z0-9]+", "-", raw.lower()).strip("-") or "2-47"


def _send_whatsapp_with_status(
    to_number: str,
    body: str,
    media_url: Optional[str] = None,
    *,
    twilio_sid: Optional[str] = None,
    twilio_token: Optional[str] = None,
    twilio_from: Optional[str] = None,
) -> tuple[bool, str, str]:
    """Sends a proactive WhatsApp message via Twilio and returns (ok, error_code, error_message)."""
    cfg = get_settings()
    sid = (twilio_sid or cfg.twilio_account_sid or "").strip()
    token = (twilio_token or cfg.twilio_auth_token or "").strip()
    from_number = (twilio_from or os.getenv("TWILIO_FROM_NUMBER") or cfg.twilio_from_number or "").strip()
    if not sid or not token or not from_number:
        print("Twilio credentials missing. Cannot send WhatsApp message.")
        return False, "missing_creds", "Twilio credentials missing"

    from twilio.rest import Client

    client = Client(sid, token)
    to_fmt = to_number if to_number.startswith("whatsapp:") else f"whatsapp:{to_number}"
    from_fmt = from_number if from_number.startswith("whatsapp:") else f"whatsapp:{from_number}"
    kwargs: Dict[str, Any] = {"from_": from_fmt, "body": body[:1500], "to": to_fmt}
    if media_url:
        kwargs["media_url"] = [media_url]
    try:
        message = client.messages.create(**kwargs)
        print(f"WhatsApp sent to {to_fmt}: {message.sid}")
        return True, "", ""
    except Exception as exc:
        err_code = str(getattr(exc, "code", "") or "")
        err_msg = str(exc)
        print(f"Failed to send WhatsApp message ({err_code}): {err_msg}")
        return False, err_code, err_msg


def send_whatsapp_message(
    to_number: str,
    body: str,
    media_url: Optional[str] = None,
    *,
    twilio_sid: Optional[str] = None,
    twilio_token: Optional[str] = None,
    twilio_from: Optional[str] = None,
) -> bool:
    """Sends a proactive WhatsApp message (with optional Shloka background image) via Twilio."""
    ok, _, _ = _send_whatsapp_with_status(
        to_number,
        body,
        media_url=media_url,
        twilio_sid=twilio_sid,
        twilio_token=twilio_token,
        twilio_from=twilio_from,
    )
    return ok


def build_daily_whatsapp_payload(
    *,
    verse: Dict[str, Any],
    lang: str,
    focus: str,
    unsubscribe_token: str,
    base_url: str,
    today_iso: str,
) -> Dict[str, str]:
    """Builds the daily 6:00 AM WhatsApp heritage image + clean 2-line caption with short /v/ deep-link."""
    base = base_url.rstrip("/")
    tok_q = quote(unsubscribe_token)
    slug = _verse_to_short_slug(str(verse.get("id") or "BG 2.47"))
    visit_url = f"{base}/v/{slug}?l={lang}" if lang and lang != "en" else f"{base}/v/{slug}"
    unsub_url = f"{base}/api/whatsapp/unsubscribe?token={tok_q}"
    media_url = f"{base}/api/daily-card.png?lang={lang}&focus={quote(focus)}&date={today_iso}"

    lines_by_lang = {
        "en": f"ॐ Suprabhatam 🙏 • GitaSaar\n{visit_url}",
        "hi": f"ॐ सुप्रभात 🙏 • गीतासार\n{visit_url}",
        "mr": f"ॐ शुभ सकाळ 🙏 • गीतासार\n{visit_url}",
        "gu": f"ૐ સુપ્રભાત 🙏 • ગીતાસાર\n{visit_url}",
    }
    caption = lines_by_lang.get(lang, lines_by_lang["en"])
    return {"caption": caption, "media_url": media_url, "visit_url": visit_url, "unsub_url": unsub_url}


def send_daily_whatsapp_broadcast(
    base_url: Optional[str] = None,
    dry_run: bool = False,
    *,
    force: bool = False,
    twilio_sid: Optional[str] = None,
    twilio_token: Optional[str] = None,
    twilio_from: Optional[str] = None,
) -> Dict[str, Any]:
    """Syncs Twilio Sandbox joiners & broadcasts today's Shloka + heritage artwork to all active subscribers."""
    from zoneinfo import ZoneInfo

    cfg = get_settings()
    store = get_store()
    corpus = get_corpus()
    today_iso = datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
    resolved_base = (base_url or cfg.public_base_url).rstrip("/")
    sid = (twilio_sid or cfg.twilio_account_sid or "").strip()
    token = (twilio_token or cfg.twilio_auth_token or "").strip()
    sender = (twilio_from or cfg.twilio_from_number or "").strip()
    twilio_ready = bool(sid and token and sender)

    auto_subscribed = 0
    if twilio_ready and not dry_run:
        from twilio.rest import Client

        from_fmt = sender if sender.startswith("whatsapp:") else f"whatsapp:{sender}"
        auto_subscribed = sync_twilio_sandbox_subscribers(Client(sid, token), from_fmt, store)

    subscribers = store.list_active_whatsapp_subscribers(limit=500)
    sent = 0
    skipped = 0
    failed = 0
    previews: List[Dict[str, Any]] = []

    for sub in subscribers:
        if not dry_run and not force and sub.get("last_sent_date") == today_iso:
            skipped += 1
            continue
        lang = sub.get("language") or "en"
        focus = sub.get("focus") or "daily_verse"
        verse = corpus.get_daily_verse(focus=focus)
        payload = build_daily_whatsapp_payload(
            verse=verse,
            lang=lang,
            focus=focus,
            unsubscribe_token=sub.get("unsubscribe_token") or "",
            base_url=resolved_base,
            today_iso=today_iso,
        )
        if len(previews) < 3:
            previews.append(
                {
                    "phone_masked": sub.get("phone_masked", ""),
                    "language": lang,
                    "media_url": payload["media_url"],
                    "caption_preview": payload["caption"][:240],
                }
            )
        if dry_run or not twilio_ready:
            skipped += 1
            continue
        ok, err_code, err_msg = _send_whatsapp_with_status(
            sub["phone"],
            payload["caption"],
            media_url=payload["media_url"],
            twilio_sid=sid,
            twilio_token=token,
            twilio_from=sender,
        )
        if ok:
            store.mark_whatsapp_sent(sub["phone_hash"], today_iso)
            sent += 1
        else:
            store.record_whatsapp_error(sub["phone_hash"], error_code=err_code, error_msg=err_msg)
            failed += 1

    return {
        "date": today_iso,
        "twilio_configured": twilio_ready,
        "dry_run": dry_run or not twilio_ready,
        "auto_subscribed_from_twilio": auto_subscribed,
        "total_active_subscribers": len(subscribers),
        "sent": sent,
        "skipped": skipped,
        "failed": failed,
        "sample_previews": previews,
    }
