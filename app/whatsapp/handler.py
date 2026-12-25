"""Hardened WhatsApp webhook handler (Twilio TwiML XML + signature validation + async threadpool)."""

import asyncio
import os
from typing import Any
from xml.sax.saxutils import escape

from fastapi import HTTPException, Request

from app.config import get_settings
from app.rag.engine import ask_question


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
    if not incoming_msg:
        return _build_twiml_xml("Namaste! Ask any question about the Bhagavad Gita or Upanishads (e.g., BG 2.47 or Isha 1).")

    # Run synchronous RAG lookup in worker thread so FastAPI event loop stays responsive
    result = await asyncio.to_thread(ask_question, incoming_msg, mode="practical", language="en")
    reply_text = _format_whatsapp_reply(result)
    return _build_twiml_xml(reply_text)


def send_whatsapp_message(to_number: str, body: str) -> None:
    """Sends a proactive WhatsApp message via Twilio."""
    client = get_twilio_client()
    from_number = os.getenv("TWILIO_FROM_NUMBER")
    if not client or not from_number:
        print("Twilio credentials missing. Cannot send WhatsApp message.")
        return
    try:
        message = client.messages.create(from_=from_number, body=body[:1500], to=to_number)
        print(f"Message sent to {to_number}: {message.sid}")
    except Exception as exc:
        print(f"Failed to send WhatsApp message: {exc}")
