"""Deterministic non-LLM safety & abuse guardrails (EN + Hinglish + HI + MR + GU).

Runs BEFORE any LLM API call:
1. Detects acute self-harm / suicidal distress across English, Hinglish, Hindi, Marathi, and Gujarati
   and returns verified human crisis helplines immediately (0 LLM tokens).
2. Enforces input length bounds to prevent prompt-stuffing & ChatGPT-proxy abuse.
"""

import re
from typing import Optional, Tuple

from app.i18n import CRISIS_MESSAGES, normalize_lang

# Deterministic self-harm / crisis patterns (EN + Hinglish + Devanagari HI/MR + Gujarati)
CRISIS_PATTERNS = [
    # English
    r"\b(kill\s+myself|end\s+my\s+life|commit\s+suicide|suicidal|want\s+to\s+die|don'?t\s+want\s+to\s+live|hurt\s+myself|self[\s-]?harm|take\s+my\s+own\s+life)\b",
    # Hinglish / Romanized Hindi, Marathi, Gujarati
    r"\b(marna\s+chahta|marna\s+chahti|mar\s+jana\s+chahta|khudkushi|aatmahatya|atmahatya|sab\s+khatam\s+karna\s+hai|jeene\s+ka\s+mann\s+nahi|jine\s+ka\s+man\s+nahi|zindagi\s+khatam|jiv\s+dyaycha|maraycha\s+ahe|jeev\s+devu|marvu\s+che)\b",
    # Devanagari (Hindi & Marathi)
    r"(आत्महत्या|खुदकुशी|मरना\s*चाहता|मरना\s*चाहती|जीने\s*का\s*मन\s*नहीं|सब\s*खत्म\s*करना\s*है|जीव\s*द्यायचा|मरायचे\s*आहे|जगण्याचा\s*कंटाळा)",
    # Gujarati
    r"(આત્મહત્યા|મરવું\s*છે|જીવ\s*દેવો\s*છે|જીવવાનું\s*મન\s*નથી|બધું\s*પૂરું\s*કરવું\s*છે)",
]

_COMPILED_CRISIS = [re.compile(p, re.IGNORECASE | re.UNICODE) for p in CRISIS_PATTERNS]


def check_crisis(query: str, lang: str = "en") -> Optional[str]:
    """Returns a localized helpline response if acute self-harm cues are detected, else None."""
    if not query:
        return None
    for pat in _COMPILED_CRISIS:
        if pat.search(query):
            return CRISIS_MESSAGES[normalize_lang(lang)]
    return None


def validate_question(query: str, max_chars: int = 300) -> Tuple[bool, str]:
    cleaned = (query or "").strip()
    if not cleaned:
        return False, "Please enter a question."
    if len(cleaned) > max_chars:
        return False, f"Please keep your question under {max_chars} characters."
    return True, cleaned
