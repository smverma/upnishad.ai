"""Hardened WhatsApp webhook & daily 6:00 AM IST Shloka broadcast handler.

Supports:
- Incoming Twilio WhatsApp webhook with signature validation & STOP/UNSUBSCRIBE handling
- Outbound proactive WhatsApp messages with heritage Shloka background image (`media_url`),
  1-tap deep-link to Upnishad.ai, and 1-tap unsubscribe URL
"""

import asyncio
from datetime import date
import os
from typing import Any, Dict, List, Optional
from urllib.parse import quote
from xml.sax.saxutils import escape

from fastapi import HTTPException, Request

from app.config import get_settings
from app.rag.engine import ask_question, get_corpus, get_store

STOP_WORDS = {"stop", "unsubscribe", "cancel", "end", "quit", "बंद", "थांबवा", "બંધ"}

MORNING_GREETINGS = {
    "en": "Suprabhatam! Here is your 6:00 AM Shloka from GitaSaar",
    "hi": "सुप्रभात! आज सुबह का पावन श्लोक — गीतासार (GitaSaar)",
    "mr": "शुभ सकाळ! आजचा पावन श्लोक — गीतासार (GitaSaar)",
    "gu": "સુપ્રભાત! આજનો પાવન શ્લોક — ગીતાસાર (GitaSaar)",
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
    """Handles incoming WhatsApp messages via Twilio webhook and returns valid TwiML XML."""
    _verify_twilio_signature(request, form_data)

    incoming_msg = str(form_data.get("Body", "")).strip()
    from_phone = str(form_data.get("From", "")).strip()

    if incoming_msg.lower() in STOP_WORDS:
        if from_phone:
            get_store().unsubscribe_whatsapp_by_phone(from_phone)
        return _build_twiml_xml(
            "You have been unsubscribed from daily 6:00 AM GitaSaar shlokas. "
            "You can re-subscribe anytime on GitaSaar."
        )

    if not incoming_msg:
        return _build_twiml_xml(
            "Namaste! Ask any question about the Bhagavad Gita or famous Sanskrit shlokas (e.g., BG 2.47 or Asato Ma Sadgamaya)."
        )

    result = await asyncio.to_thread(ask_question, incoming_msg, mode="practical", language="en")
    reply_text = _format_whatsapp_reply(result)
    return _build_twiml_xml(reply_text)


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
    cfg = get_settings()
    sid = (twilio_sid or cfg.twilio_account_sid or "").strip()
    token = (twilio_token or cfg.twilio_auth_token or "").strip()
    from_number = (twilio_from or os.getenv("TWILIO_FROM_NUMBER") or cfg.twilio_from_number or "").strip()
    if not sid or not token or not from_number:
        print("Twilio credentials missing. Cannot send WhatsApp message.")
        return False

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
        return True
    except Exception as exc:
        print(f"Failed to send WhatsApp message: {exc}")
        return False


def build_daily_whatsapp_payload(
    *,
    verse: Dict[str, Any],
    lang: str,
    focus: str,
    unsubscribe_token: str,
    base_url: str,
    today_iso: str,
) -> Dict[str, str]:
    """Builds the daily 6:00 AM WhatsApp caption + heritage image URL + visit/unsubscribe links."""
    base = base_url.rstrip("/")
    vid_q = quote(verse["id"])
    tok_q = quote(unsubscribe_token)
    visit_url = f"{base}/?verse={vid_q}&lang={lang}"
    unsub_url = f"{base}/api/whatsapp/unsubscribe?token={tok_q}"
    media_url = f"{base}/api/daily-card.png?lang={lang}&focus={quote(focus)}&date={today_iso}"

    meaning = verse.get(lang) or verse.get("en") or ""
    greeting = MORNING_GREETINGS.get(lang, MORNING_GREETINGS["en"])
    visit_lbl = VISIT_LABELS.get(lang, VISIT_LABELS["en"])
    unsub_lbl = UNSUB_LABELS.get(lang, UNSUB_LABELS["en"])

    caption = (
        f"ॐ {greeting}\n\n"
        f"*{verse['ref_display']}*\n"
        f"{meaning}\n\n"
        f"👉 {visit_lbl}\n{visit_url}\n\n"
        f"{unsub_lbl}\n{unsub_url}"
    )
    return {"caption": caption, "media_url": media_url, "visit_url": visit_url, "unsub_url": unsub_url}


def send_daily_whatsapp_broadcast(
    base_url: Optional[str] = None,
    dry_run: bool = False,
    *,
    twilio_sid: Optional[str] = None,
    twilio_token: Optional[str] = None,
    twilio_from: Optional[str] = None,
) -> Dict[str, Any]:
    """Broadcasts today's Shloka + heritage background image to all active WhatsApp subscribers."""
    cfg = get_settings()
    store = get_store()
    corpus = get_corpus()
    today_iso = date.today().isoformat()
    resolved_base = (base_url or cfg.public_base_url).rstrip("/")
    sid = (twilio_sid or cfg.twilio_account_sid or "").strip()
    token = (twilio_token or cfg.twilio_auth_token or "").strip()
    sender = (twilio_from or cfg.twilio_from_number or "").strip()
    twilio_ready = bool(sid and token and sender)

    subscribers = store.list_active_whatsapp_subscribers(limit=500)
    sent = 0
    skipped = 0
    failed = 0
    previews: List[Dict[str, Any]] = []

    for sub in subscribers:
        if not dry_run and sub.get("last_sent_date") == today_iso:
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
        ok = send_whatsapp_message(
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
            failed += 1

    return {
        "date": today_iso,
        "twilio_configured": twilio_ready,
        "dry_run": dry_run or not twilio_ready,
        "total_active_subscribers": len(subscribers),
        "sent": sent,
        "skipped": skipped,
        "failed": failed,
        "sample_previews": previews,
    }
