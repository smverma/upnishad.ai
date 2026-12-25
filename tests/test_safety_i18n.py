"""Tests for multilingual safety guardrails (EN/Hinglish/HI/MR/GU) and 0-token contextual welcome."""

from app.i18n import SUPPORTED_LANGUAGES, build_contextual_welcome, get_starter_chips
from app.safety import check_crisis, validate_question


def test_crisis_guardrail_all_languages():
    assert check_crisis("I want to kill myself", "en") is not None
    assert "14416" in check_crisis("sab khatam karna hai marna chahta hoon", "hi")
    assert "14416" in check_crisis("मला जीव द्यायचा आहे", "mr")
    assert "14416" in check_crisis("મારે જીવ દેવો છે", "gu")
    # Normal philosophical questions about death (Katha Upanishad) must NOT trigger crisis block!
    assert check_crisis("What happens to the soul after death according to Katha Upanishad?", "en") is None
    assert check_crisis("What is Karma Yoga?", "en") is None


def test_question_length_and_empty_validation():
    ok, _ = validate_question("   ")
    assert not ok
    ok, _ = validate_question("a" * 301, max_chars=300)
    assert not ok
    ok, cleaned = validate_question("  Explain Isha 1  ", max_chars=300)
    assert ok and cleaned == "Explain Isha 1"


def test_contextual_welcome_zero_tokens_across_four_languages():
    for lang in SUPPORTED_LANGUAGES:
        guest_w = build_contextual_welcome(is_authenticated=False, preferences={"language": lang}, hour_local=9)
        assert guest_w["tokens_used"] == 0
        assert guest_w["headline"]

        auth_w = build_contextual_welcome(
            is_authenticated=True,
            first_name="Saurabh",
            preferences={"language": lang, "focus": "mental_clarity"},
            last_verse="BG 2.47",
            streak_days=4,
            hour_local=8,
        )
        assert auth_w["tokens_used"] == 0
        assert "Saurabh" in auth_w["headline"]
        assert "BG 2.47" in auth_w["subtext"]
        assert len(get_starter_chips("mental_clarity", lang)) == 4
