"""Daily Wisdom digest generator (zero-token deterministic daily verse + optional WhatsApp dispatch)."""

import os
from typing import Dict

from app.rag.engine import get_corpus
from app.whatsapp.handler import send_whatsapp_message


def generate_daily_story(lang: str = "en") -> Dict[str, str]:
    """Generates a deterministic, citation-verified daily wisdom digest (0 LLM tokens)."""
    corpus = get_corpus()
    verse = corpus.get_daily_verse(focus="daily_verse")
    meaning = verse.get(lang) or verse["en"]

    formatted = (
        f"Daily Vedanta Reflection — {verse['ref_display']}\n\n"
        f"{verse['sanskrit']}\n\n"
        f"{meaning}\n\n"
        f"Explore more at upnishad.ai"
    )

    to_numbers_str = os.getenv("WHATSAPP_TO_NUMBER", "")
    if to_numbers_str:
        recipients = [num.strip() for num in to_numbers_str.split(",") if num.strip()]
        for number in recipients:
            send_whatsapp_message(number, formatted)

    return {"verse_id": verse["id"], "message": formatted}
