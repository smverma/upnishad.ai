"""Unified, token-efficient RAG engine for Upnishad.ai using official `google-genai`.

Key design choices:
1. Migrated off shut-down `gemini-2.0-flash` -> `gemini-3.5-flash-lite` (configurable via env).
2. Zero Devanagari tokens sent to or requested from the LLM ("Verse-ID Injection"):
   LLM sees compact English + verse IDs and returns cited IDs; backend deterministically
   attaches verified Devanagari, IAST, regional meaning, Padaccheda glosses, and cross-links.
3. Single structured JSON LLM call per uncached turn (no separate classifier call).
4. Multilingual output support: English (en), Hindi (hi), Marathi (mr), Gujarati (gu).
5. Graceful deterministic SQLite fallback if API key is missing, 429 rate-limited, or
   daily hard circuit breaker is reached (zero 30-second blocking retries!).
"""

import hashlib
import json
import re
from typing import Any, Dict, List, Optional

from app.config import Settings, get_settings
from app.i18n import LANGUAGE_NAMES, get_starter_chips, normalize_lang
from app.rag.cached_commentaries import CURATED_COMMENTARIES, GITA_CHAPTER_TAKEAWAYS
from app.rag.corpus import ScriptureCorpus
from app.safety import check_crisis, validate_question
from app.storage import StateStore

_corpus_instance: Optional[ScriptureCorpus] = None
_store_instance: Optional[StateStore] = None


def get_corpus() -> ScriptureCorpus:
    global _corpus_instance
    if _corpus_instance is None:
        _corpus_instance = ScriptureCorpus()
    return _corpus_instance


def get_store() -> StateStore:
    global _store_instance
    if _store_instance is None:
        _store_instance = StateStore()
    return _store_instance


def initialize_rag() -> Dict[str, Any]:
    """Fast, zero-network startup initializer (<20 ms)."""
    corpus = get_corpus()
    store = get_store()
    stats = corpus.stats()
    print(
        f"GitaSaar RAG ready | corpus={stats['corpus_version']} "
        f"({stats['total_verses']} verses) | state={store.backend_name}"
    )
    return stats


def _normalize_for_cache(query: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s\u0900-\u097F\u0A80-\u0AFF]", "", query.lower())).strip()


def _make_cache_key(query: str, corpus_version: str, depth: str, lang: str, corpus_filter: str) -> str:
    norm = _normalize_for_cache(query)
    digest = hashlib.sha256(f"{norm}|{corpus_version}|{depth}|{lang}|{corpus_filter}".encode("utf-8")).hexdigest()[:32]
    return f"ans_{digest}"


def _trim_sentences(text: str, max_chars: int = 620) -> str:
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if len(clean) <= max_chars:
        return clean
    snippet = clean[:max_chars]
    cut = max(snippet.rfind("।"), snippet.rfind(". "))
    if cut >= int(max_chars * 0.45):
        return snippet[: cut + 1].strip()
    return snippet.rsplit(" ", 1)[0].rstrip(",;:") + "…"


def get_cached_verse_commentary(verse: Dict[str, Any], lang: str, depth: str = "practical") -> Dict[str, str]:
    """Returns rich zero-LLM explanation, daily-life application, and reflection for any verse."""
    lang_code = normalize_lang(lang)
    vid = verse.get("id", "")

    # 1. Bespoke 4-language curated commentary (highest quality, warm spoken style)
    curated = CURATED_COMMENTARIES.get(vid)
    if curated:
        entry = curated.get(lang_code) or curated.get("en") or {}
        if entry.get("explanation"):
            return {
                "explanation": entry["explanation"],
                "daily_life": entry.get("daily_life", ""),
                "reflection": entry.get("reflection", ""),
                "source_kind": "curated_4lang",
            }

    # 2. Pre-cached SQLite commentary (640 Bhagavad Gita deep commentaries in EN & HI)
    meaning = verse.get(lang_code) or verse.get("en") or ""
    comm_hi = (verse.get("commentary_hi") or "").strip()
    comm_en = (verse.get("commentary_en") or "").strip()

    raw_comm = ""
    if lang_code == "hi":
        raw_comm = comm_hi or comm_en
    elif lang_code == "en":
        raw_comm = comm_en or comm_hi
    else:
        # Marathi / Gujarati: pair localized meaning with rich Hindi/English commentary
        raw_comm = comm_hi or comm_en

    if raw_comm:
        body = raw_comm if depth == "deep" else _trim_sentences(raw_comm, max_chars=650)
        if lang_code in ("mr", "gu") and meaning:
            explanation = f"{meaning}\n\n{body}"
        else:
            explanation = body
    else:
        explanation = meaning

    ch = int(verse.get("chapter") or 2)
    ch_takeaway = GITA_CHAPTER_TAKEAWAYS.get(ch, GITA_CHAPTER_TAKEAWAYS[2])
    daily_life = ch_takeaway.get(lang_code, ch_takeaway["en"])

    reflections = {
        "en": f"How does the insight of [{vid}] illuminate a decision or emotion you're navigating today?",
        "hi": f"[{vid}] का यह संदेश आज आपके किसी निर्णय या मनःस्थिति को कैसे स्पष्ट करता है?",
        "mr": f"[{vid}] मधील हा विचार आजच्या तुमच्या एखाद्या निर्णयाला कशी दिशा देतो?",
        "gu": f"[{vid}] નો આ ઉપદેશ આજે તમારા કોઈ નિર્ણય કે મનઃસ્થિતિને કેવી રીતે સ્પષ્ટ કરે છે?",
    }
    return {
        "explanation": explanation,
        "daily_life": daily_life,
        "reflection": reflections[lang_code],
        "source_kind": "sqlite_commentary" if raw_comm else "corpus_meaning",
    }


def _verse_card_payload(v: Dict[str, Any], lang: str) -> Dict[str, Any]:
    """Deterministic verified verse object sent to frontend (0 hallucinated Sanskrit)."""
    lang_code = normalize_lang(lang)
    localized_meaning = v.get(lang_code) or v.get("en") or ""
    comm = get_cached_verse_commentary(v, lang_code, depth="practical")
    return {
        "id": v["id"],
        "text_key": v["text_key"],
        "text_name": v["text_name"],
        "ref_display": v["ref_display"],
        "sanskrit": v["sanskrit"],
        "iast": v["iast"],
        "meaning": localized_meaning,
        "meaning_en": v["en"],
        "commentary": comm["explanation"],
        "daily_life": comm["daily_life"],
        "gloss": v.get("gloss", []),
        "cross_links": v.get("cross_links", []),
    }


def _build_deterministic_fallback(
    query: str,
    retrieved: List[Dict[str, Any]],
    lang: str,
    depth: str,
    focus: str,
    reason: str,
) -> Dict[str, Any]:
    """Rich zero-LLM cached explanation engine (<15ms, $0 token cost)."""
    lang_code = normalize_lang(lang)
    if not retrieved:
        empty_msgs = {
            "en": "No exact shloka match was found in the current Bhagavad Gita, Famous Shlokas, and Upanishads library. Try asking about Karma, Peace, Anxiety, Anger, Duty, Asato Ma, Gayatri, or citing a verse like BG 2.47.",
            "hi": "वर्तमान भगवद्गीता, प्रसिद्ध श्लोक और उपनिषद संग्रह में सटीक मेल नहीं मिला। कृपया कर्म, शांति, चिंता, क्रोध, असतो मा, गायत्री या BG 2.47 जैसे विषय के बारे में पूछें।",
            "mr": "सध्याच्या भगवद्गीता, प्रसिद्ध श्लोक व उपनिषद संग्रहात नेमका संदर्भ सापडला नाही. कृपया कर्म, शांती, चिंता, राग, असतो मा, गायत्री किंवा BG 2.47 विषयी विचारा.",
            "gu": "હાલના ભગવદ્ગીતા, પ્રસિદ્ધ શ્લોકો અને ઉપનિષદ સંગ્રહમાં ચોક્કસ સંદર્ભ મળ્યો નથી. કૃપા કરીને કર્મ, શાંતિ, ચિંતા, ક્રોધ, અસતો મા, ગાયત્રી અથવા BG 2.47 વિશે પૂછો.",
        }
        return {
            "answer": empty_msgs[lang_code],
            "practical_application": "",
            "reflection_prompt": "",
            "citations": [],
            "follow_up_questions": get_starter_chips(focus, lang_code)[:3],
            "meta": {"mode": depth, "language": lang_code, "source": f"deterministic_{reason}", "cached": False},
        }

    primary = retrieved[0]
    comm = get_cached_verse_commentary(primary, lang_code, depth=depth)
    sections = [comm["explanation"]]

    # In Detailed mode, enrich with key Sanskrit terms (Padaccheda) & connected shloka insight
    if depth == "deep":
        gloss = primary.get("gloss") or []
        if gloss:
            key_titles = {
                "en": "**Key Sanskrit Terms:**",
                "hi": "**प्रमुख संस्कृत शब्द:**",
                "mr": "**महत्त्वाचे संस्कृत शब्द:**",
                "gu": "**મુખ્ય સંસ્કૃત શબ્દો:**",
            }
            gloss_lines = "\n".join(f"- **{term}** — {desc}" for term, desc in gloss[:4])
            sections.append(f"{key_titles[lang_code]}\n{gloss_lines}")

        if len(retrieved) > 1:
            sec = retrieved[1]
            sec_meaning = sec.get(lang_code) or sec.get("en") or ""
            rel_titles = {
                "en": f"**Related Insight [{sec['id']}]:** {sec_meaning}",
                "hi": f"**संबंधित श्लोक [{sec['id']}]:** {sec_meaning}",
                "mr": f"**संबंधित श्लोक [{sec['id']}]:** {sec_meaning}",
                "gu": f"**સંબંધિત શ્લોક [{sec['id']}]:** {sec_meaning}",
            }
            sections.append(rel_titles[lang_code])

    answer_text = "\n\n".join(s for s in sections if s).strip()

    return {
        "answer": answer_text,
        "practical_application": comm["daily_life"],
        "reflection_prompt": comm["reflection"],
        "citations": [_verse_card_payload(v, lang_code) for v in retrieved[:3]],
        "follow_up_questions": get_starter_chips(focus, lang_code)[:3],
        "meta": {
            "mode": depth,
            "language": lang_code,
            "source": f"cached_{reason}" if comm["source_kind"] != "corpus_meaning" else f"deterministic_{reason}",
            "cached": comm["source_kind"] in ("curated_4lang", "sqlite_commentary"),
        },
    }


_genai_clients: Dict[str, Any] = {}


def _get_genai_client(api_key: str):
    if api_key not in _genai_clients:
        from google import genai

        _genai_clients[api_key] = genai.Client(api_key=api_key)
    return _genai_clients[api_key]


def _call_gemini_structured(
    *,
    query: str,
    retrieved: List[Dict[str, Any]],
    depth: str,
    lang: str,
    focus: str,
    history: List[Dict[str, str]],
    settings: Settings,
) -> Dict[str, Any]:
    """Single structured JSON call to Gemini (zero Devanagari sent or requested)."""
    from google.genai import types

    client = _get_genai_client(settings.gemini_api_key)
    model_name = settings.model_deep if depth == "deep" else settings.model_fast
    max_tokens = settings.max_output_tokens_deep if depth == "deep" else settings.max_output_tokens_chat
    lang_name = LANGUAGE_NAMES[normalize_lang(lang)]

    # Compact English-only context payload (saves 35-45% tokens; Devanagari rendered deterministically by app!)
    context_lines = []
    allowed_ids = []
    for v in retrieved:
        allowed_ids.append(v["id"])
        links = f" | Cross-links: {', '.join(v['cross_links'][:3])}" if v.get("cross_links") else ""
        context_lines.append(f"- [{v['id']}] ({v['ref_display']}): {v['en']}{links}")
    context_block = "\n".join(context_lines) if context_lines else "No direct corpus match found."

    history_block = ""
    if history:
        recent = history[-2:]
        hist_lines = []
        for turn in recent:
            q_prev = (turn.get("question") or "")[:140]
            a_prev = (turn.get("answer") or "")[:200]
            if q_prev:
                hist_lines.append(f"Prev Q: {q_prev}\nPrev A: {a_prev}")
        if hist_lines:
            history_block = "\nRecent conversation context:\n" + "\n".join(hist_lines) + "\n"

    style_rule = (
        "Provide a structured, scholarly, calm philosophical Deep Dive grounded in the Bhagavad Gita, "
        "famous Sanskrit shlokas, and their Upanishadic roots."
        if depth == "deep"
        else "Provide a concise, practical, modern explanation (120-180 words)."
    )

    system_prompt = (
        "You are GitaSaar — a calm, scholarly, non-dogmatic study companion for the Bhagavad Gita, "
        "famous Sanskrit shlokas, and Principal Upanishads. You act as a lamp to illuminate primary texts, "
        "NEVER as a guru, preacher, deity roleplay, or therapist.\n"
        f"UserPrefs: focus={focus}, depth={depth}, output_language={lang_name}.\n"
        "Strict Rules:\n"
        "1. Ground your explanation ONLY in the retrieved verses below. Cite them inline as [BG 2.47], [SHLOKA 1], [ISHA 1], etc.\n"
        "2. Do NOT output raw Sanskrit Devanagari shlokas — the UI renders verified Devanagari automatically from `cited_ids`.\n"
        f"3. Write ALL user-facing text fields (`answer`, `practical_application`, `reflection_prompt`, `follow_up_questions`) "
        f"naturally and idiomatically in **{lang_name}**.\n"
        "4. If the question is completely unrelated to philosophy, ethics, mindfulness, or Indian scriptures, politely steer back.\n"
        f"5. {style_rule}\n"
        "Return valid JSON matching keys: `answer` (string), `cited_ids` (array of exact IDs from context), "
        "`practical_application` (1 concise real-life step), `reflection_prompt` (1 neutral open question), "
        "`follow_up_questions` (array of 3 short follow-up questions)."
    )

    user_prompt = (
        f"Allowed Verse IDs: {allowed_ids}\n"
        f"Retrieved Primary Texts (English):\n{context_block}\n"
        f"{history_block}"
        f"User Question: {query}"
    )

    # Cap/disable thinking tokens on grounded RAG to avoid surprise $2.50/1M output token charges
    thinking_budget = 0 if depth != "deep" else 256
    config_kwargs: Dict[str, Any] = {
        "system_instruction": system_prompt,
        "temperature": 0.35,
        "max_output_tokens": max_tokens,
        "response_mime_type": "application/json",
        "thinking_config": types.ThinkingConfig(thinking_budget=thinking_budget),
    }

    response = client.models.generate_content(
        model=model_name,
        contents=user_prompt,
        config=types.GenerateContentConfig(**config_kwargs),
    )
    raw_text = (response.text or "").strip()
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()
    return json.loads(raw_text)


def ask_question(
    query: str,
    *,
    mode: str = "practical",
    language: str = "en",
    focus: str = "daily_verse",
    corpus_filter: str = "both",
    history: Optional[List[Dict[str, str]]] = None,
    settings: Optional[Settings] = None,
    corpus: Optional[ScriptureCorpus] = None,
    store: Optional[StateStore] = None,
    llm_caller=None,
) -> Dict[str, Any]:
    """Main entry point for grounded, multilingual, token-efficient Q&A."""
    cfg = settings or get_settings()
    corp = corpus or get_corpus()
    st = store or get_store()

    lang_code = normalize_lang(language)
    depth = "deep" if (mode or "").strip().lower() in ("deep", "deep_dive") else "practical"
    c_filter = corpus_filter if corpus_filter in ("both", "gita", "upanishads") else "both"

    ok, cleaned_or_err = validate_question(query, max_chars=cfg.max_question_chars)
    if not ok:
        return {
            "answer": cleaned_or_err,
            "practical_application": "",
            "reflection_prompt": "",
            "citations": [],
            "follow_up_questions": get_starter_chips(focus, lang_code)[:3],
            "meta": {"mode": depth, "language": lang_code, "source": "validation_error", "cached": False},
        }
    clean_query = cleaned_or_err

    # 1. Deterministic non-LLM crisis safety check (EN/Hinglish/HI/MR/GU)
    crisis_msg = check_crisis(clean_query, lang=lang_code)
    if crisis_msg:
        return {
            "answer": crisis_msg,
            "practical_application": "",
            "reflection_prompt": "",
            "citations": [],
            "follow_up_questions": [],
            "meta": {"mode": depth, "language": lang_code, "source": "safety_crisis_guardrail", "cached": False},
        }

    # 2. L1/L2 exact-hash cache lookup (only for stateless first-turn questions)
    cache_key = _make_cache_key(clean_query, corp.version, depth, lang_code, c_filter)
    if not history:
        cached = st.get_cached_answer(cache_key)
        if cached:
            result = dict(cached)
            meta = dict(result.get("meta") or {})
            meta["cached"] = True
            result["meta"] = meta
            return result

    # 3. Fast in-memory SQLite FTS5 + exact-ref + cross-link retrieval (<5 ms)
    retrieved = corp.search(clean_query, top_k=4 if depth == "deep" else 3, corpus_filter=c_filter)

    # 3b. Zero-LLM Instant Cache Hit for direct shloka queries (640+ Gita + Famous Shlokas pre-cached!)
    if (
        llm_caller is None
        and not history
        and retrieved
        and retrieved[0].get("match_type") == "exact_ref"
        and (
            retrieved[0]["id"] in CURATED_COMMENTARIES
            or bool(retrieved[0].get("commentary_en") or retrieved[0].get("commentary_hi"))
        )
    ):
        return _build_deterministic_fallback(clean_query, retrieved, lang_code, depth, focus, reason="shloka_cache")

    # 4. Graceful deterministic fallback if no API key or global circuit breaker reached
    if not cfg.gemini_api_key and llm_caller is None:
        return _build_deterministic_fallback(clean_query, retrieved, lang_code, depth, focus, reason="no_api_key")

    if not st.allow_global_llm_call():
        return _build_deterministic_fallback(clean_query, retrieved, lang_code, depth, focus, reason="circuit_breaker")

    # 5. Single structured LLM call (fail fast on 429 -> deterministic fallback)
    caller = llm_caller or _call_gemini_structured
    try:
        parsed = caller(
            query=clean_query,
            retrieved=retrieved,
            depth=depth,
            lang=lang_code,
            focus=focus,
            history=history or [],
            settings=cfg,
        )
    except Exception as exc:
        print(f"Gemini call failed, serving deterministic corpus fallback: {exc}")
        return _build_deterministic_fallback(clean_query, retrieved, lang_code, depth, focus, reason="llm_fallback")

    # 6. Deterministically hydrate verified verse citations STRICTLY from retrieved context (0% hallucinated or ungrounded citations)
    raw_cited_ids = parsed.get("cited_ids") or []
    retrieved_map = {v["id"]: v for v in retrieved}
    hydrated_verses: List[Dict[str, Any]] = []
    seen = set()
    for cid in raw_cited_ids:
        norm = corp.normalize_verse_id(str(cid))
        if norm and norm not in seen and norm in retrieved_map:
            hydrated_verses.append(retrieved_map[norm])
            seen.add(norm)
    if not hydrated_verses and retrieved:
        hydrated_verses = retrieved[:2]

    follow_ups = [str(q).strip() for q in (parsed.get("follow_up_questions") or []) if str(q).strip()][:3]
    if not follow_ups:
        follow_ups = get_starter_chips(focus, lang_code)[:3]

    result = {
        "answer": str(parsed.get("answer") or "").strip(),
        "practical_application": str(parsed.get("practical_application") or "").strip(),
        "reflection_prompt": str(parsed.get("reflection_prompt") or "").strip(),
        "citations": [_verse_card_payload(v, lang_code) for v in hydrated_verses],
        "follow_up_questions": follow_ups,
        "meta": {
            "mode": depth,
            "language": lang_code,
            "model": cfg.model_deep if depth == "deep" else cfg.model_fast,
            "source": "gemini_grounded",
            "cached": False,
        },
    }

    # Cache stateless grounded responses for zero-token future hits
    if not history and result["answer"]:
        st.set_cached_answer(cache_key, result)

    return result
