"""Zero-dependency SQLite FTS5 scripture retrieval engine for Upnishad.ai.

Replaces PyTorch + SentenceTransformers + FAISS + Pinecone with:
1. Deterministic reference lookup (e.g., "BG 2.47", "Gita 6:26", "Isha 1", "Katha 1.3.3", "Mandukya 2")
2. Curated multilingual (EN/HI/MR/GU/Hinglish) philosophical synonym expansion
3. SQLite FTS5 BM25 ranking with corpus filtering (gita / upanishads / both)
4. Verified primary text + Padaccheda + bidirectional Gita<->Upanishad cross-links
"""

import hashlib
import json
import re
try:
    import sqlite3
except ImportError:
    from pysqlite3 import dbapi2 as sqlite3  # type: ignore
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "scriptures.db"

# Curated multilingual philosophical synonym map (EN + Hindi/Marathi/Gujarati + Hinglish)
SYNONYM_MAP: Dict[str, List[str]] = {
    # Mental clarity / Anxiety / Mind
    "anxiety": ["restless", "mind", "equanimity", "fear", "chariot", "steady", "anxiety"],
    "stress": ["restless", "equanimity", "action", "detachment", "burnout", "peace"],
    "overthinking": ["restless", "mind", "steady", "chariot", "meditation"],
    "worry": ["anxiety", "fear", "results", "detachment", "equanimity"],
    "depression": ["sorrow", "grief", "shoka", "mind", "friend", "equanimity"],
    "anger": ["anger", "krodha", "attachment", "delusion", "desire"],
    "mind": ["mind", "manas", "chariot", "buddhi", "restless", "senses", "meditation"],
    "focus": ["focus", "steady", "chariot", "senses", "yoga", "meditation"],
    "meditation": ["meditation", "dhyana", "stillness", "inward", "om", "yoga"],
    # Hindi / Marathi / Gujarati / Hinglish terms
    "chinta": ["anxiety", "worry", "restless", "equanimity", "peace"],
    "tanav": ["stress", "anxiety", "restless", "equanimity", "peace"],
    "man": ["mind", "restless", "chariot", "steady", "meditation"],
    "mann": ["mind", "restless", "chariot", "steady", "meditation"],
    "krodh": ["anger", "attachment", "delusion"],
    "gussa": ["anger", "attachment", "delusion"],
    "shanti": ["peace", "stillness", "equanimity", "turiya", "sukha"],
    "dukh": ["sorrow", "grief", "equanimity", "seasons"],
    "dukkha": ["sorrow", "grief", "equanimity", "seasons"],
    "चिंता": ["anxiety", "restless", "mind", "peace", "equanimity"],
    "तनाव": ["stress", "restless", "mind", "peace", "equanimity"],
    "मन": ["mind", "restless", "chariot", "steady", "meditation"],
    "क्रोध": ["anger", "attachment", "delusion"],
    "शांति": ["peace", "stillness", "equanimity", "turiya"],
    "कर्म": ["karma", "action", "duty", "detachment", "results"],
    "धर्म": ["dharma", "duty", "svadharma", "ethics", "purpose"],
    "आत्मा": ["atman", "soul", "self", "brahman", "immortal"],
    "मोक्ष": ["moksha", "liberation", "freedom", "desire", "turiya"],
    "ध्यान": ["meditation", "dhyana", "stillness", "yoga"],
    "ताण": ["stress", "anxiety", "restless", "peace"],
    "राग": ["anger", "attachment", "delusion"],
    "ચિંતા": ["anxiety", "restless", "mind", "peace"],
    "મન": ["mind", "restless", "chariot", "steady", "meditation"],
    "ક્રોધ": ["anger", "attachment", "delusion"],
    "શાંતિ": ["peace", "stillness", "equanimity", "turiya"],
    "કર્મ": ["karma", "action", "duty", "detachment"],
    "ધર્મ": ["dharma", "duty", "svadharma", "purpose"],
    "આત્મા": ["atman", "soul", "self", "brahman"],
    # Purpose / Karma / Dharma
    "career": ["karma", "duty", "svadharma", "action", "results", "excellence", "purpose"],
    "work": ["karma", "action", "duty", "burnout", "excellence", "isha"],
    "burnout": ["karma", "action", "results", "detachment", "isha", "equanimity"],
    "purpose": ["dharma", "svadharma", "shreyas", "purpose", "karma"],
    "failure": ["equanimity", "results", "detachment", "action", "karma"],
    "success": ["equanimity", "results", "detachment", "action"],
    "discipline": ["shreyas", "preyas", "chariot", "senses", "steady", "yoga"],
    "habits": ["shreyas", "preyas", "senses", "chariot", "mind"],
    # Core Vedanta / Advaita
    "soul": ["atman", "self", "eternal", "unborn", "death", "brahman"],
    "death": ["death", "mortality", "unborn", "eternal", "nachiketa", "atman"],
    "god": ["brahman", "ishvara", "atman", "consciousness", "isha", "oneness"],
    "consciousness": ["consciousness", "turiya", "atman", "brahman", "advaita", "mandukya"],
    "illusion": ["maya", "avidya", "truth", "golden", "delusion"],
    "maya": ["maya", "avidya", "truth", "illusion", "delusion"],
    "ego": ["ego", "ahankara", "humility", "attachment", "non-doership"],
    "happiness": ["happiness", "joy", "sukha", "peace", "contentment", "bliss"],
    "grief": ["grief", "sorrow", "shoka", "oneness", "death", "atman"],
    "om": ["om", "aum", "mandukya", "turiya", "silence"],
    "aum": ["om", "aum", "mandukya", "turiya", "silence"],
    "renunciation": ["renunciation", "tyaktena", "non-attachment", "detachment", "isha"],
    "compassion": ["compassion", "oneness", "equality", "friendliness", "isha", "sarve", "vasudhaiva"],
    "guru": ["guru", "teacher", "inquiry", "humility", "self-knowledge", "vidya"],
    "asato": ["asato", "sadgamaya", "truth", "light", "prayer"],
    "sarve": ["sarve", "bhavantu", "sukhinah", "peace", "blessing", "health"],
    "vasudhaiva": ["vasudhaiva", "kutumbakam", "family", "unity", "compassion"],
    "satyameva": ["satyameva", "jayate", "truth", "integrity", "dharma"],
    "gayatri": ["gayatri", "mantra", "intellect", "wisdom", "light"],
    "sahana": ["sahana", "vavatu", "shanti", "teamwork", "harmony"],
    "vidya": ["vidya", "vinayam", "humility", "learning", "education"],
    "ahimsa": ["ahimsa", "dharma", "mahabharata", "non-harming", "courage"],
    "karmanye": ["karma", "action", "results", "duty", "bg 2.47"],
    "yada": ["dharma", "renewal", "courage", "bg 4.7"],
    "vasamsi": ["change", "garments", "soul", "bg 2.22"],
}

# Curated opening gems per focus (followed by a deterministic zero-repeat permutation of all 650+ wisdom verses)
_DAILY_EPOCH = date(2026, 12, 28)
_RECENTLY_SENT_DEFER = {"ISHA 1", "BG 18.66", "SHLOKA 2", "BG 2.20"}

FOCUS_DAILY_POOLS: Dict[str, List[str]] = {
    "mental_clarity": ["BG 6.5", "BG 2.14", "BG 6.26", "BG 2.56", "BG 2.47", "SHLOKA 1", "BG 12.13", "BG 2.62", "BG 6.35", "SHLOKA 6"],
    "dharma_purpose": ["BG 4.7", "BG 2.47", "BG 2.50", "BG 3.19", "BG 3.35", "SHLOKA 4", "SHLOKA 7", "BG 4.8", "BG 18.45", "SHLOKA 8"],
    "advaita_philosophy": ["BG 2.22", "BG 4.7", "BG 6.29", "KATHA 1.3.3", "MANDUKYA 2", "BG 2.14", "SHLOKA 1", "BG 13.28", "BG 9.22", "SHLOKA 3"],
    "daily_verse": ["BG 4.7", "BG 6.5", "BG 2.22", "BG 2.47", "BG 12.13", "SHLOKA 1", "BG 2.14", "BG 6.26", "SHLOKA 3", "SHLOKA 4"],
}


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    keys = row.keys()
    return {
        "id": row["id"],
        "text_key": row["text_key"],
        "text_name": row["text_name"],
        "chapter": row["chapter"],
        "verse": row["verse"],
        "ref_display": row["ref_display"],
        "sanskrit": row["sanskrit"],
        "iast": row["iast"],
        "en": row["en"],
        "hi": row["hi"],
        "mr": row["mr"] or "",
        "gu": row["gu"] or "",
        "themes": row["themes"],
        "gloss": json.loads(row["gloss_json"] or "[]"),
        "cross_links": json.loads(row["cross_links_json"] or "[]"),
        "commentary_en": row["commentary_en"] if "commentary_en" in keys else "",
        "commentary_hi": row["commentary_hi"] if "commentary_hi" in keys else "",
    }


class ScriptureCorpus:
    """Thread-safe, lightweight SQLite FTS5 scripture store."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        if not self.db_path.exists():
            raise FileNotFoundError(
                f"Scripture database not found at {self.db_path}. Run `python scripts/build_corpus.py`."
            )
        self._version = self._load_metadata("corpus_version", "v2.0")
        self._daily_cycles: Dict[str, List[str]] = {}

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _load_metadata(self, key: str, default: str = "") -> str:
        with self._connect() as conn:
            row = conn.execute("SELECT value FROM metadata WHERE key = ?", (key,)).fetchone()
            return row["value"] if row else default

    @property
    def version(self) -> str:
        return self._version

    def stats(self) -> Dict[str, Any]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT text_key, text_name, COUNT(*) as cnt FROM verses GROUP BY text_key, text_name"
            ).fetchall()
            return {
                "corpus_version": self._version,
                "total_verses": sum(r["cnt"] for r in rows),
                "texts": {r["text_key"]: {"name": r["text_name"], "count": r["cnt"]} for r in rows},
            }

    def get_verse(self, verse_id: str) -> Optional[Dict[str, Any]]:
        norm_id = self.normalize_verse_id(verse_id)
        if not norm_id:
            return None
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM verses WHERE id = ?", (norm_id,)).fetchone()
            return _row_to_dict(row) if row else None

    def get_verses_by_ids(self, verse_ids: List[str]) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        seen = set()
        for raw_id in verse_ids:
            norm = self.normalize_verse_id(raw_id)
            if norm and norm not in seen:
                v = self.get_verse(norm)
                if v:
                    results.append(v)
                    seen.add(norm)
        return results

    def _get_daily_cycle(self, focus: str) -> List[str]:
        """Builds a deterministic 650+ day zero-repeat cycle of card-ready wisdom shlokas per focus."""
        norm_focus = focus if focus in FOCUS_DAILY_POOLS else "daily_verse"
        if norm_focus in self._daily_cycles:
            return self._daily_cycles[norm_focus]

        import random

        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id FROM verses
                WHERE NOT (text_key = 'gita' AND chapter = 1)
                  AND length(trim(sanskrit)) BETWEEN 15 AND 280
                  AND length(trim(en)) BETWEEN 20 AND 450
                  AND length(trim(hi)) BETWEEN 20 AND 480
                ORDER BY id ASC
                """
            ).fetchall()
        all_ids = [r["id"] for r in rows]
        all_set = set(all_ids)

        opening: List[str] = []
        seen = set()
        for vid in FOCUS_DAILY_POOLS[norm_focus]:
            if vid in all_set and vid not in seen:
                opening.append(vid)
                seen.add(vid)

        deferred = [vid for vid in all_ids if vid in _RECENTLY_SENT_DEFER and vid not in seen]
        seen.update(deferred)
        remaining = [vid for vid in all_ids if vid not in seen]

        rng = random.Random(f"gitasaar-daily-cycle-v2:{norm_focus}")
        rng.shuffle(remaining)
        rng.shuffle(deferred)

        cycle = opening + remaining + deferred
        self._daily_cycles[norm_focus] = cycle
        return cycle

    def get_daily_verse(self, focus: str = "daily_verse", target_date: Optional[date] = None) -> Dict[str, Any]:
        """Deterministic Shloka of the Day with zero repeats for 650+ consecutive days (~1.8 years)."""
        from datetime import datetime
        from zoneinfo import ZoneInfo

        d = target_date or datetime.now(ZoneInfo("Asia/Kolkata")).date()
        cycle = self._get_daily_cycle(focus)
        if not cycle:
            return self.get_verse("BG 2.47")  # type: ignore[return-value]
        idx = (d.toordinal() - _DAILY_EPOCH.toordinal()) % len(cycle)
        verse = self.get_verse(cycle[idx])
        return verse or self.get_verse("BG 2.47")  # type: ignore[return-value]

    @staticmethod
    def normalize_verse_id(raw: str) -> Optional[str]:
        """Normalizes user, citation, or short-URL slug strings like 'bg-2-47', '2-47', 'Gita Chapter 2 Verse 47', 'Isha 1', 'katha-1-3-3'."""
        if not raw:
            return None
        s = raw.strip().strip("[]()").upper()
        # Normalize hyphenated short slugs: "BG-2-20" -> "BG 2.20", "KATHA-1-3-3" -> "KATHA 1.3.3", "SHLOKA-1" -> "SHLOKA 1"
        m_slug = re.match(r"^BG[-_ ](\d+)[-_ .:](\d+)$", s)
        if m_slug:
            return f"BG {int(m_slug.group(1))}.{int(m_slug.group(2))}"
        m_num = re.match(r"^(\d+)[-_ .:](\d+)$", s)
        if m_num:
            return f"BG {int(m_num.group(1))}.{int(m_num.group(2))}"
        m_kslug = re.match(r"^KATHA[-_ ](\d+)[-_ .](\d+)[-_ .](\d+)$", s)
        if m_kslug:
            return f"KATHA {int(m_kslug.group(1))}.{int(m_kslug.group(2))}.{int(m_kslug.group(3))}"
        m_sslug = re.match(r"^(ISHA|MANDUKYA|SHLOKA)[-_ ](\d+)$", s)
        if m_sslug:
            return f"{m_sslug.group(1)} {int(m_sslug.group(2))}"

        # Direct ID match
        if re.match(r"^BG\s+\d+\.\d+$", s):
            return re.sub(r"\s+", " ", s)
        if re.match(r"^(ISHA|MANDUKYA|SHLOKA)\s+\d+$", s):
            return re.sub(r"\s+", " ", s)
        if re.match(r"^KATHA\s+\d+\.\d+\.\d+$", s):
            return re.sub(r"\s+", " ", s)

        # Gita variants: "gita 2.47", "bg 2:47", "chapter 2 verse 47", "2.47"
        m = re.search(r"(?:BHAGAVAD\s+)?(?:GITA|GEETA|BG)\s*(?:CH(?:APTER)?\.?\s*)?(\d+)\s*[.,:\s]\s*(?:V(?:ERSE)?\.?\s*)?(\d+)", s)
        if m:
            return f"BG {int(m.group(1))}.{int(m.group(2))}"
        m = re.search(r"CHAPTER\s*(\d+)\s*,?\s*VERSE\s*(\d+)", s)
        if m:
            return f"BG {int(m.group(1))}.{int(m.group(2))}"

        # Isha / Mandukya / Famous Shloka variants
        m = re.search(r"(ISHA|ISAVASYA|ISHAVASYA|MANDUKYA|SHLOKA)\s*(?:UPANISHAD)?\s*(?:MANTRA|VERSE|SHLOKA)?\s*(\d+)", s)
        if m:
            raw_k = m.group(1)
            key = "ISHA" if raw_k.startswith("IS") else ("MANDUKYA" if raw_k == "MANDUKYA" else "SHLOKA")
            return f"{key} {int(m.group(2))}"

        # Katha variants: "katha 1.2.18", "katha upanishad 1.3.3"
        m = re.search(r"KATHA\s*(?:UPANISHAD)?\s*(\d+)\s*[.:]\s*(\d+)\s*[.:]\s*(\d+)", s)
        if m:
            return f"KATHA {int(m.group(1))}.{int(m.group(2))}.{int(m.group(3))}"
        return None

    def extract_explicit_references(self, query: str) -> List[Dict[str, Any]]:
        """Detects any explicit verse references inside a free-form question."""
        patterns = [
            r"(?:bhagavad\s+)?(?:gita|geeta|bg)\s*(?:ch(?:apter)?\.?\s*)?\d+\s*[.,:\s]\s*(?:v(?:erse)?\.?\s*)?\d+",
            r"chapter\s*\d+\s*,?\s*verse\s*\d+",
            r"(?:isha|isavasya|ishavasya|mandukya|shloka)\s*(?:upanishad)?\s*(?:mantra|verse|shloka)?\s*\d+",
            r"katha\s*(?:upanishad)?\s*\d+\s*[.:]\s*\d+\s*[.:]\s*\d+",
        ]
        found_ids: List[str] = []
        for pat in patterns:
            for match in re.finditer(pat, query, re.IGNORECASE):
                norm = self.normalize_verse_id(match.group(0))
                if norm and norm not in found_ids:
                    found_ids.append(norm)
        return self.get_verses_by_ids(found_ids)

    def _expand_query_terms(self, query: str) -> List[str]:
        raw_tokens = re.findall(r"[\w\u0900-\u097F\u0A80-\u0AFF]+", query.lower())
        stopwords = {
            "what", "is", "the", "a", "an", "to", "in", "of", "and", "or", "for", "on", "with",
            "how", "do", "i", "my", "me", "we", "you", "about", "explain", "tell", "does", "can",
            "are", "be", "by", "from", "this", "that", "it", "as", "at", "mean", "meaning",
            "kya", "hai", "kaise", "aur", "mein", "ka", "ki", "ke", "ko", "se", "par",
        }
        terms: List[str] = []
        for tok in raw_tokens:
            if len(tok) < 2 or tok in stopwords:
                continue
            terms.append(tok)
            if tok in SYNONYM_MAP:
                terms.extend(SYNONYM_MAP[tok])
        # Deduplicate while preserving order
        seen = set()
        unique: List[str] = []
        for t in terms:
            if t not in seen:
                seen.add(t)
                unique.append(t)
        return unique[:16]

    def search(
        self,
        query: str,
        top_k: int = 4,
        corpus_filter: str = "both",
    ) -> List[Dict[str, Any]]:
        """Hybrid deterministic reference lookup + FTS5 BM25 retrieval."""
        results: List[Dict[str, Any]] = []
        seen_ids = set()

        # 1. Exact reference matches always rank first (0 false positives)
        exact_hits = self.extract_explicit_references(query)
        for v in exact_hits:
            v_copy = dict(v)
            v_copy["match_type"] = "exact_ref"
            v_copy["score"] = 10.0
            results.append(v_copy)
            seen_ids.add(v["id"])

        # Pull verified Gita<->Upanishad cross-links of exact matches before generic FTS5
        for v in exact_hits:
            for link_id in v.get("cross_links", []):
                if len(results) >= top_k:
                    break
                if link_id not in seen_ids:
                    linked = self.get_verse(link_id)
                    if linked:
                        linked["match_type"] = "cross_link"
                        linked["score"] = 8.0
                        results.append(linked)
                        seen_ids.add(link_id)

        if len(results) >= top_k:
            return results[:top_k]

        # 2. Text-specific boost if user explicitly mentions an Upanishad name
        q_lower = query.lower()
        effective_filter = corpus_filter
        if any(k in q_lower for k in ("isha", "isavasya", "ishavasya", "katha", "nachiketa", "mandukya", "turiya", "upanishad")):
            if corpus_filter == "gita":
                effective_filter = "both"

        # 3. Build safe FTS5 OR query from expanded terms
        terms = self._expand_query_terms(query)
        if not terms:
            return results

        fts_query = " OR ".join(f'"{t}"' for t in terms)

        where_clause = ""
        params: List[Any] = [fts_query]
        if effective_filter == "gita":
            where_clause = "AND v.text_key IN ('gita', 'shloka')"
        elif effective_filter == "upanishads":
            where_clause = "AND v.text_key NOT IN ('gita', 'shloka')"

        sql = f"""
            SELECT v.*, bm25(verses_fts, 2.0, 2.0, 1.5, 1.2, 1.0, 1.0, 1.0, 3.0) AS rank_score
            FROM verses_fts
            JOIN verses v ON verses_fts.id = v.id
            WHERE verses_fts MATCH ?
            {where_clause}
            ORDER BY rank_score ASC
            LIMIT ?
        """
        params.append(top_k * 3)

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()

        # Lead with Bhagavad Gita + Famous Shlokas while preserving Upanishad depth
        gita_hits = []
        upanishad_hits = []
        for row in rows:
            if row["id"] in seen_ids:
                continue
            item = _row_to_dict(row)
            item["match_type"] = "fts5_bm25"
            item["score"] = round(-float(row["rank_score"]), 3)
            if item["text_key"] in ("gita", "shloka"):
                gita_hits.append(item)
            else:
                upanishad_hits.append(item)

        if effective_filter == "both" and gita_hits and upanishad_hits:
            combined: List[Dict[str, Any]] = []
            max_len = max(len(gita_hits), len(upanishad_hits))
            for i in range(max_len):
                if i < len(gita_hits):
                    combined.append(gita_hits[i])
                if i < len(upanishad_hits):
                    combined.append(upanishad_hits[i])
            candidates = combined
        else:
            candidates = gita_hits + upanishad_hits

        for item in candidates:
            if len(results) >= top_k:
                break
            results.append(item)
            seen_ids.add(item["id"])

        return results
