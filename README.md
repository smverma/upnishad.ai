# Upnishad.ai — Citation-Verified Vedanta Study Companion

> **AI as Lamp, Not Guru.** Calm, non-dogmatic, citation-verified study across the **Bhagavad Gita** and **Principal Upanishads (Isha, Katha, Mandukya)** — in **English, Hindi (हिन्दी), Marathi (मराठी), and Gujarati (ગુજરાતી)**, engineered for **Google Cloud Free Tier** and strict tokenomics.

## Key Capabilities

1. **Zero-Hallucination Glass-Box Citations ("Verse-ID Injection")**
   - All Sanskrit Devanagari, IAST transliteration, *Padaccheda* glosses, and **Bhagavad Gita ↔ Upanishad cross-links** are rendered deterministically from an embedded **SQLite FTS5** database (`app/data/scriptures.db`, ~2.2 MB).
   - The LLM (`gemini-3.5-flash-lite` via official `google-genai`) never receives or generates raw Devanagari tokens—cutting token cost by ~35–45% while eliminating Sanskrit hallucinations.
2. **4-Language Support (EN / हिन्दी / मराठी / ગુજરાતી)**
   - Full UI localization, contextual zero-token welcome banners, localized daily shlokas, guided 7-day study tracks, and multilingual AI synthesis & crisis helplines.
3. **Progressive Google Sign-In (Firebase Auth) + 1-Read Firestore Tracking**
   - Guests browse SEO verse pages and ask free questions immediately (zero login wall).
   - Signing in with Google unlocks a 15-second preference onboarding, personalized home & daily mantra, cross-device bookmarks, streak tracking, and UID-based fair-use quotas (solving Indian mobile CGNAT rate-limit issues).
   - **1 Firestore read per session** (`users/{uid}` single document) with automatic transparent local SQLite fallback when Firebase/GCP env vars are unset, plus 1-click DPDP Act 2023 data deletion (`DELETE /api/me`).
4. **GCP Free Tier Ready (<150 MB Container)**
   - Eliminated PyTorch (`sentence-transformers`), `faiss-cpu`, `pandas`, `langchain`, and `pinecone`.
   - Includes L1/L2 exact-hash caching, daily hard LLM circuit breaker, deterministic SQLite fallback on 429/offline, pre-rendered static SEO verse pages (`frontend/verses/`), and client-side Canvas shareable shloka cards.

## Quick Start (Local)

```bash
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env          # Optional: add GEMINI_API_KEY (works in deterministic corpus mode without it!)
python scripts/build_corpus.py
python scripts/generate_seo_pages.py --limit 80
uvicorn app.main:app --reload --port 8080
```

Run automated tests:
```bash
pytest -v
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for the complete **GCP Free Tier + Firebase Hosting + GitHub Actions** deployment guide.
