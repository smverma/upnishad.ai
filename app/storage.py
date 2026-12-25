"""1-Read Firestore user profile & L1 exact-hash cache store with automatic local SQLite fallback.

GCP Free Tier Discipline:
- Every signed-in user's preferences, bookmarks, study track progress, streak, and daily quota
  live in a SINGLE document: `users/{uid}` (1 Firestore read per session!).
- L1 answer cache uses an in-memory LRU (0 reads) backed by exact-hash documents in `cache/{key}`
  keyed by `(sha256(norm_query), corpus_version, depth, lang)`. No Firestore vector searches!
- Global daily LLM circuit breaker protects against runaway costs.
"""

from collections import OrderedDict
from datetime import date, datetime, timezone
import json
from pathlib import Path
try:
    import sqlite3
except ImportError:
    from pysqlite3 import dbapi2 as sqlite3  # type: ignore
import threading
from typing import Any, Dict, List, Optional, Tuple

from app.config import Settings, get_settings
from app.i18n import normalize_lang

DEFAULT_PREFERENCES: Dict[str, Any] = {
    "language": "en",
    "focus": "mental_clarity",
    "depth": "practical",
    "corpus": "both",
    "show_devanagari": True,
    "onboarded": False,
}


def default_user_doc(uid: str, first_name: str = "Seeker", email: str = "", daily_limit: int = 20) -> Dict[str, Any]:
    today = date.today().isoformat()
    return {
        "uid": uid,
        "first_name": first_name,
        "email": email,
        "preferences": dict(DEFAULT_PREFERENCES),
        "active_track": {"id": "isha_7day", "day": 1, "completed_days": []},
        "bookmarks": [],
        "last_verse": "",
        "streak_days": 1,
        "last_active_date": today,
        "quota": {"date": today, "used": 0, "limit": daily_limit},
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }


def _sanitize_preferences(incoming: Dict[str, Any], existing: Dict[str, Any]) -> Dict[str, Any]:
    merged = dict(DEFAULT_PREFERENCES)
    merged.update(existing or {})
    if "language" in incoming:
        merged["language"] = normalize_lang(str(incoming["language"]))
    if incoming.get("focus") in ("mental_clarity", "dharma_purpose", "advaita_philosophy", "daily_verse"):
        merged["focus"] = incoming["focus"]
    if incoming.get("depth") in ("practical", "deep"):
        merged["depth"] = incoming["depth"]
    if incoming.get("corpus") in ("both", "gita", "upanishads"):
        merged["corpus"] = incoming["corpus"]
    if "show_devanagari" in incoming:
        merged["show_devanagari"] = bool(incoming["show_devanagari"])
    if "onboarded" in incoming:
        merged["onboarded"] = bool(incoming["onboarded"])
    return merged


class StateStore:
    """Unified state store: Firestore when enabled, transparent local SQLite otherwise."""

    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or get_settings()
        self._lock = threading.Lock()
        self._lru_cache: "OrderedDict[str, Dict[str, Any]]" = OrderedDict()
        self._lru_max = 512
        self._guest_buckets: Dict[Tuple[str, str], int] = {}
        self._global_llm_count: Tuple[str, int] = (date.today().isoformat(), 0)
        self._firestore_client = None

        if self.settings.use_firestore:
            try:
                from google.cloud import firestore

                self._firestore_client = firestore.Client(
                    project=self.settings.firebase_project_id or None,
                    database=self.settings.firestore_database,
                )
            except Exception as exc:
                print(f"Firestore unavailable, falling back to local SQLite state: {exc}")
                self._firestore_client = None

        if self._firestore_client is None:
            self._init_local_db()

    @property
    def backend_name(self) -> str:
        return "firestore" if self._firestore_client is not None else "local_sqlite"

    def _init_local_db(self) -> None:
        db_path = Path(self.settings.local_state_db)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(str(db_path)) as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    uid TEXT PRIMARY KEY,
                    doc_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS answer_cache (
                    cache_key TEXT PRIMARY KEY,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def _local_conn(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.settings.local_state_db), check_same_thread=False)

    # ------------------------------------------------------------------
    # Single-document User Profile Operations (1 read / 1 write)
    # ------------------------------------------------------------------
    def get_or_create_user(self, uid: str, first_name: str = "Seeker", email: str = "") -> Dict[str, Any]:
        today = date.today().isoformat()
        doc: Optional[Dict[str, Any]] = None

        if self._firestore_client is not None:
            snap = self._firestore_client.collection("users").document(uid).get()
            if snap.exists:
                doc = snap.to_dict()
        else:
            with self._local_conn() as conn:
                row = conn.execute("SELECT doc_json FROM users WHERE uid = ?", (uid,)).fetchone()
                if row:
                    doc = json.loads(row[0])

        if doc is None:
            doc = default_user_doc(uid, first_name=first_name, email=email, daily_limit=self.settings.user_daily_quota)
            self._save_user_doc(uid, doc)
            return doc

        # Refresh daily quota & streak if day rolled over
        changed = False
        if first_name and doc.get("first_name") != first_name and first_name != "Seeker":
            doc["first_name"] = first_name
            changed = True
        quota = doc.setdefault("quota", {"date": today, "used": 0, "limit": self.settings.user_daily_quota})
        if quota.get("date") != today:
            quota["date"] = today
            quota["used"] = 0
            quota["limit"] = self.settings.user_daily_quota
            changed = True
        last_date = doc.get("last_active_date")
        if last_date != today:
            try:
                delta = (date.fromisoformat(today) - date.fromisoformat(last_date)).days
                doc["streak_days"] = (doc.get("streak_days", 0) + 1) if delta == 1 else 1
            except Exception:
                doc["streak_days"] = 1
            doc["last_active_date"] = today
            changed = True

        if changed:
            self._save_user_doc(uid, doc)
        return doc

    def _save_user_doc(self, uid: str, doc: Dict[str, Any]) -> None:
        doc["updated_at"] = datetime.now(timezone.utc).isoformat()
        if self._firestore_client is not None:
            self._firestore_client.collection("users").document(uid).set(doc, merge=True)
        else:
            with self._local_conn() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO users (uid, doc_json) VALUES (?, ?)",
                    (uid, json.dumps(doc, ensure_ascii=False)),
                )

    def update_preferences(self, uid: str, incoming: Dict[str, Any], first_name: str = "Seeker") -> Dict[str, Any]:
        doc = self.get_or_create_user(uid, first_name=first_name)
        doc["preferences"] = _sanitize_preferences(incoming, doc.get("preferences", {}))
        doc["preferences"]["onboarded"] = True
        self._save_user_doc(uid, doc)
        return doc

    def toggle_bookmark(self, uid: str, verse_id: str, first_name: str = "Seeker") -> Dict[str, Any]:
        doc = self.get_or_create_user(uid, first_name=first_name)
        bookmarks: List[str] = list(doc.get("bookmarks") or [])
        if verse_id in bookmarks:
            bookmarks.remove(verse_id)
        else:
            bookmarks.insert(0, verse_id)
            bookmarks = bookmarks[:100]  # Bound single-doc size
        doc["bookmarks"] = bookmarks
        doc["last_verse"] = verse_id
        self._save_user_doc(uid, doc)
        return doc

    def record_verse_study(self, uid: str, verse_id: str, track_id: Optional[str] = None, day: Optional[int] = None) -> Dict[str, Any]:
        doc = self.get_or_create_user(uid)
        doc["last_verse"] = verse_id
        if track_id and day is not None:
            tracks_map = doc.setdefault("tracks_progress", {})
            completed = set(tracks_map.get(track_id) or [])
            completed.add(int(day))
            tracks_map[track_id] = sorted(completed)
            doc["active_track"] = {
                "id": track_id,
                "day": min(7, max(completed) + 1),
                "completed_days": tracks_map[track_id],
            }
        self._save_user_doc(uid, doc)
        return doc

    def delete_user(self, uid: str) -> bool:
        """DPDP Act 2023 compliance: 1-click full user data deletion."""
        if self._firestore_client is not None:
            self._firestore_client.collection("users").document(uid).delete()
        else:
            with self._local_conn() as conn:
                conn.execute("DELETE FROM users WHERE uid = ?", (uid,))
        return True

    def record_feedback(self, payload: Dict[str, Any]) -> None:
        """Stores lightweight citation feedback or Sadhaka Plus waitlist signups."""
        now = datetime.now(timezone.utc).isoformat()
        data = dict(payload)
        data["created_at"] = now
        if self._firestore_client is not None:
            self._firestore_client.collection("feedback").add(data)
        else:
            with self._local_conn() as conn:
                conn.execute(
                    "INSERT INTO feedback (payload_json, created_at) VALUES (?, ?)",
                    (json.dumps(data, ensure_ascii=False), now),
                )

    # ------------------------------------------------------------------
    # Fair Quota Check (read-only) + Consume (only on live LLM calls)
    # ------------------------------------------------------------------
    def get_quota_status(self, uid: Optional[str], guest_key: str = "guest") -> Tuple[bool, Dict[str, int]]:
        today = date.today().isoformat()
        if uid:
            doc = self.get_or_create_user(uid)
            quota = doc["quota"]
            return quota["used"] < quota["limit"], {"used": quota["used"], "limit": quota["limit"]}

        with self._lock:
            used = self._guest_buckets.get((today, guest_key), 0)
            limit = self.settings.guest_daily_quota
            return used < limit, {"used": used, "limit": limit}

    def consume_quota(self, uid: Optional[str], guest_key: str = "guest") -> Dict[str, int]:
        today = date.today().isoformat()
        if uid:
            doc = self.get_or_create_user(uid)
            quota = doc["quota"]
            quota["used"] += 1
            self._save_user_doc(uid, doc)
            return {"used": quota["used"], "limit": quota["limit"]}

        with self._lock:
            key = (today, guest_key)
            used = self._guest_buckets.get(key, 0) + 1
            self._guest_buckets[key] = used
            if len(self._guest_buckets) > 2000:
                self._guest_buckets = {k: v for k, v in self._guest_buckets.items() if k[0] == today}
            return {"used": used, "limit": self.settings.guest_daily_quota}

    def check_and_consume_quota(self, uid: Optional[str], guest_key: str = "guest") -> Tuple[bool, Dict[str, int]]:
        allowed, status = self.get_quota_status(uid, guest_key=guest_key)
        if not allowed:
            return False, status
        return True, self.consume_quota(uid, guest_key=guest_key)

    def allow_global_llm_call(self) -> bool:
        today = date.today().isoformat()
        with self._lock:
            day, count = self._global_llm_count
            if day != today:
                day, count = today, 0
            if count >= self.settings.daily_global_llm_cap:
                return False
            self._global_llm_count = (day, count + 1)
            return True

    # ------------------------------------------------------------------
    # L1 In-Memory + L2 Persistent Exact-Hash Answer Cache
    # ------------------------------------------------------------------
    def get_cached_answer(self, cache_key: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            if cache_key in self._lru_cache:
                self._lru_cache.move_to_end(cache_key)
                return dict(self._lru_cache[cache_key])

        payload: Optional[Dict[str, Any]] = None
        if self._firestore_client is not None:
            snap = self._firestore_client.collection("answer_cache").document(cache_key).get()
            if snap.exists:
                payload = snap.to_dict()
        else:
            with self._local_conn() as conn:
                row = conn.execute(
                    "SELECT payload_json FROM answer_cache WHERE cache_key = ?", (cache_key,)
                ).fetchone()
                if row:
                    payload = json.loads(row[0])

        if payload:
            self._put_lru(cache_key, payload)
        return payload

    def set_cached_answer(self, cache_key: str, payload: Dict[str, Any]) -> None:
        self._put_lru(cache_key, payload)
        now = datetime.now(timezone.utc).isoformat()
        if self._firestore_client is not None:
            data = dict(payload)
            data["cached_at"] = now
            self._firestore_client.collection("answer_cache").document(cache_key).set(data)
        else:
            with self._local_conn() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO answer_cache (cache_key, payload_json, created_at) VALUES (?, ?, ?)",
                    (cache_key, json.dumps(payload, ensure_ascii=False), now),
                )

    def _put_lru(self, key: str, value: Dict[str, Any]) -> None:
        with self._lock:
            self._lru_cache[key] = dict(value)
            self._lru_cache.move_to_end(key)
            while len(self._lru_cache) > self._lru_max:
                self._lru_cache.popitem(last=False)
