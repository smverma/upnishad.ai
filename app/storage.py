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
from zoneinfo import ZoneInfo

from app.config import Settings, get_settings
from app.i18n import normalize_lang

IST_TZ = ZoneInfo("Asia/Kolkata")


def _today_ist() -> str:
    return datetime.now(IST_TZ).date().isoformat()


DEFAULT_PREFERENCES: Dict[str, Any] = {
    "language": "en",
    "focus": "mental_clarity",
    "depth": "practical",
    "corpus": "both",
    "show_devanagari": True,
    "onboarded": False,
}


def default_user_doc(uid: str, first_name: str = "Seeker", email: str = "", daily_limit: int = 20) -> Dict[str, Any]:
    today = _today_ist()
    now_iso = datetime.now(timezone.utc).isoformat()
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
        "created_at": now_iso,
        "quota": {"date": today, "used": 0, "limit": daily_limit},
        "updated_at": now_iso,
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
        self._global_llm_count: Tuple[str, int] = (_today_ist(), 0)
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
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    uid TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS whatsapp_subscribers (
                    phone_hash TEXT PRIMARY KEY,
                    unsubscribe_token TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS daily_metrics (
                    metric_date TEXT PRIMARY KEY,
                    payload_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                """
            )

    def _local_conn(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.settings.local_state_db), check_same_thread=False)

    # ------------------------------------------------------------------
    # Single-document User Profile Operations (1 read / 1 write)
    # ------------------------------------------------------------------
    def get_or_create_user(self, uid: str, first_name: str = "Seeker", email: str = "") -> Dict[str, Any]:
        today = _today_ist()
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
    def get_quota_status(
        self,
        uid: Optional[str],
        guest_key: str = "guest",
        user_doc: Optional[Dict[str, Any]] = None,
    ) -> Tuple[bool, Dict[str, int]]:
        today = _today_ist()
        if uid:
            doc = user_doc if user_doc is not None else self.get_or_create_user(uid)
            quota = doc["quota"]
            return quota["used"] < quota["limit"], {"used": quota["used"], "limit": quota["limit"]}

        with self._lock:
            used = self._guest_buckets.get((today, guest_key), 0)
            limit = self.settings.guest_daily_quota
            return used < limit, {"used": used, "limit": limit}

    def consume_quota(
        self,
        uid: Optional[str],
        guest_key: str = "guest",
        user_doc: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, int]:
        today = _today_ist()
        if uid:
            doc = user_doc if user_doc is not None else self.get_or_create_user(uid)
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
        today = _today_ist()
        with self._lock:
            day, count = self._global_llm_count
            if day != today:
                day, count = today, 0
            if count >= self.settings.daily_global_llm_cap:
                return False
            self._global_llm_count = (day, count + 1)
            return True

    # ------------------------------------------------------------------
    # Lightweight Daily North-Star Telemetry (Single Doc / Day in IST)
    # ------------------------------------------------------------------
    def record_metric(self, metric_name: str, amount: int = 1) -> None:
        clean = "".join(ch for ch in (metric_name or "") if ch.isalnum() or ch == "_")[:40]
        if not clean or amount <= 0:
            return
        today = _today_ist()
        now_iso = datetime.now(timezone.utc).isoformat()
        try:
            if self._firestore_client is not None:
                from google.cloud import firestore

                self._firestore_client.collection("daily_metrics").document(today).set(
                    {
                        "date": today,
                        clean: firestore.Increment(int(amount)),
                        "updated_at": now_iso,
                    },
                    merge=True,
                )
            else:
                with self._local_conn() as conn:
                    row = conn.execute(
                        "SELECT payload_json FROM daily_metrics WHERE metric_date = ?", (today,)
                    ).fetchone()
                    data = json.loads(row[0]) if row else {"date": today}
                    data[clean] = int(data.get(clean) or 0) + int(amount)
                    data["updated_at"] = now_iso
                    conn.execute(
                        "INSERT OR REPLACE INTO daily_metrics (metric_date, payload_json, updated_at) VALUES (?, ?, ?)",
                        (today, json.dumps(data, ensure_ascii=False), now_iso),
                    )
        except Exception as exc:
            print(f"Metric write skipped ({clean}): {exc}")

    def get_metrics_today(self) -> Dict[str, Any]:
        today = _today_ist()
        try:
            if self._firestore_client is not None:
                snap = self._firestore_client.collection("daily_metrics").document(today).get()
                return snap.to_dict() if snap.exists else {"date": today}
            with self._local_conn() as conn:
                row = conn.execute(
                    "SELECT payload_json FROM daily_metrics WHERE metric_date = ?", (today,)
                ).fetchone()
                return json.loads(row[0]) if row else {"date": today}
        except Exception:
            return {"date": today}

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

    # ------------------------------------------------------------------
    # Session & Duration Tracking (Admin Analytics)
    # ------------------------------------------------------------------
    def record_session_heartbeat(
        self,
        *,
        uid: str,
        first_name: str,
        email: str,
        picture: str,
        session_id: str,
        duration_sec: int,
        language: str = "en",
        is_start: bool = False,
    ) -> Dict[str, Any]:
        """Tracks login count and session duration without double-counting across heartbeats."""
        now = datetime.now(timezone.utc).isoformat()
        clean_sid = "".join(ch for ch in session_id if ch.isalnum() or ch in ("-", "_"))[:64]
        if not clean_sid:
            clean_sid = f"s_{uid[:16]}"
        dur = max(0, min(int(duration_sec or 0), 86400))

        existing_sess: Optional[Dict[str, Any]] = None
        if self._firestore_client is not None:
            snap = self._firestore_client.collection("sessions").document(clean_sid).get()
            if snap.exists:
                existing_sess = snap.to_dict()
        else:
            with self._local_conn() as conn:
                row = conn.execute(
                    "SELECT payload_json FROM sessions WHERE session_id = ?", (clean_sid,)
                ).fetchone()
                if row:
                    existing_sess = json.loads(row[0])

        prev_dur = int((existing_sess or {}).get("duration_sec") or 0)
        new_dur = max(prev_dur, dur)
        delta_sec = max(0, new_dur - prev_dur)
        is_new_session = existing_sess is None

        sess_doc = {
            "session_id": clean_sid,
            "uid": uid,
            "first_name": (first_name or "Friend")[:60],
            "email": (email or "")[:120],
            "picture": (picture or "")[:320],
            "language": normalize_lang(language),
            "started_at": (existing_sess or {}).get("started_at") or now,
            "last_ping_at": now,
            "duration_sec": new_dur,
        }

        if self._firestore_client is not None:
            self._firestore_client.collection("sessions").document(clean_sid).set(sess_doc)
        else:
            with self._local_conn() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO sessions (session_id, uid, payload_json, updated_at) VALUES (?, ?, ?, ?)",
                    (clean_sid, uid, json.dumps(sess_doc, ensure_ascii=False), now),
                )

        # Roll up lightweight summary onto users/{uid} (0 extra reads on normal usage)
        user_doc = self.get_or_create_user(uid, first_name=first_name, email=email)
        if picture:
            user_doc["picture"] = picture[:320]
        if is_new_session or is_start:
            if is_new_session:
                user_doc["login_count"] = int(user_doc.get("login_count") or 0) + 1
                user_doc["last_login_at"] = now
        user_doc["last_seen_at"] = now
        user_doc["last_session_duration_sec"] = new_dur
        user_doc["total_active_sec"] = int(user_doc.get("total_active_sec") or 0) + delta_sec
        self._save_user_doc(uid, user_doc)
        return sess_doc

    # ------------------------------------------------------------------
    # Daily 6:00 AM WhatsApp Shloka Subscriptions
    # ------------------------------------------------------------------
    @staticmethod
    def normalize_phone(raw: str) -> str:
        """Normalizes Indian 10-digit or international E.164 phone numbers."""
        cleaned = "".join(ch for ch in (raw or "").strip() if ch.isdigit() or ch == "+")
        if cleaned.startswith("whatsapp:"):
            cleaned = cleaned.split(":", 1)[1]
        digits = "".join(ch for ch in cleaned if ch.isdigit())
        if len(digits) == 10:
            return f"+91{digits}"
        if 11 <= len(digits) <= 15:
            return f"+{digits}"
        raise ValueError("Please enter a valid WhatsApp number (e.g., +919876543210).")

    @staticmethod
    def mask_phone(phone: str) -> str:
        if len(phone) <= 6:
            return phone
        return f"{phone[:4]}••••{phone[-3:]}"

    @staticmethod
    def _phone_hash(phone: str) -> str:
        import hashlib

        return hashlib.sha256(phone.encode("utf-8")).hexdigest()[:32]

    def get_whatsapp_subscriber(self, raw_phone: str) -> Optional[Dict[str, Any]]:
        try:
            norm_phone = self.normalize_phone(raw_phone)
        except ValueError:
            return None
        p_hash = self._phone_hash(norm_phone)
        if self._firestore_client is not None:
            snap = self._firestore_client.collection("whatsapp_subscribers").document(p_hash).get()
            return snap.to_dict() if snap.exists else None
        with self._local_conn() as conn:
            row = conn.execute(
                "SELECT payload_json FROM whatsapp_subscribers WHERE phone_hash = ?", (p_hash,)
            ).fetchone()
            return json.loads(row[0]) if row else None

    def subscribe_whatsapp(
        self,
        *,
        phone: str,
        language: str = "en",
        focus: str = "daily_verse",
        uid: str = "guest",
    ) -> Dict[str, Any]:
        import secrets

        norm_phone = self.normalize_phone(phone)
        p_hash = self._phone_hash(norm_phone)
        now = datetime.now(timezone.utc).isoformat()
        existing: Optional[Dict[str, Any]] = None

        if self._firestore_client is not None:
            snap = self._firestore_client.collection("whatsapp_subscribers").document(p_hash).get()
            if snap.exists:
                existing = snap.to_dict()
        else:
            with self._local_conn() as conn:
                row = conn.execute(
                    "SELECT payload_json FROM whatsapp_subscribers WHERE phone_hash = ?", (p_hash,)
                ).fetchone()
                if row:
                    existing = json.loads(row[0])

        token = (existing or {}).get("unsubscribe_token") or secrets.token_urlsafe(20)
        doc = {
            "phone_hash": p_hash,
            "phone": norm_phone,
            "phone_masked": self.mask_phone(norm_phone),
            "language": normalize_lang(language),
            "focus": focus if focus in ("mental_clarity", "dharma_purpose", "advaita_philosophy", "daily_verse") else "daily_verse",
            "uid": uid,
            "active": True,
            "unsubscribe_token": token,
            "subscribed_at": (existing or {}).get("subscribed_at") or now,
            "updated_at": now,
            "unsubscribed_at": "",
            "last_sent_date": (existing or {}).get("last_sent_date") or "",
        }

        if self._firestore_client is not None:
            self._firestore_client.collection("whatsapp_subscribers").document(p_hash).set(doc)
        else:
            with self._local_conn() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO whatsapp_subscribers (phone_hash, unsubscribe_token, payload_json, updated_at) VALUES (?, ?, ?, ?)",
                    (p_hash, token, json.dumps(doc, ensure_ascii=False), now),
                )
        return doc

    def unsubscribe_whatsapp_by_token(self, token: str) -> bool:
        clean_tok = (token or "").strip()
        if not clean_tok:
            return False
        now = datetime.now(timezone.utc).isoformat()
        if self._firestore_client is not None:
            docs = (
                self._firestore_client.collection("whatsapp_subscribers")
                .where("unsubscribe_token", "==", clean_tok)
                .limit(1)
                .stream()
            )
            found = False
            for snap in docs:
                data = snap.to_dict() or {}
                data["active"] = False
                data["unsubscribed_at"] = now
                data["updated_at"] = now
                snap.reference.set(data)
                found = True
            return found

        with self._local_conn() as conn:
            row = conn.execute(
                "SELECT phone_hash, payload_json FROM whatsapp_subscribers WHERE unsubscribe_token = ?",
                (clean_tok,),
            ).fetchone()
            if not row:
                return False
            data = json.loads(row[1])
            data["active"] = False
            data["unsubscribed_at"] = now
            data["updated_at"] = now
            conn.execute(
                "UPDATE whatsapp_subscribers SET payload_json = ?, updated_at = ? WHERE phone_hash = ?",
                (json.dumps(data, ensure_ascii=False), now, row[0]),
            )
            return True

    def unsubscribe_whatsapp_by_phone(self, raw_phone: str) -> bool:
        try:
            norm = self.normalize_phone(raw_phone)
        except ValueError:
            return False
        p_hash = self._phone_hash(norm)
        now = datetime.now(timezone.utc).isoformat()
        if self._firestore_client is not None:
            ref = self._firestore_client.collection("whatsapp_subscribers").document(p_hash)
            snap = ref.get()
            if not snap.exists:
                return False
            data = snap.to_dict() or {}
            data["active"] = False
            data["unsubscribed_at"] = now
            data["updated_at"] = now
            ref.set(data)
            return True

        with self._local_conn() as conn:
            row = conn.execute(
                "SELECT payload_json FROM whatsapp_subscribers WHERE phone_hash = ?", (p_hash,)
            ).fetchone()
            if not row:
                return False
            data = json.loads(row[0])
            data["active"] = False
            data["unsubscribed_at"] = now
            data["updated_at"] = now
            conn.execute(
                "UPDATE whatsapp_subscribers SET payload_json = ?, updated_at = ? WHERE phone_hash = ?",
                (json.dumps(data, ensure_ascii=False), now, p_hash),
            )
            return True

    def list_active_whatsapp_subscribers(self, limit: int = 500) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        if self._firestore_client is not None:
            docs = (
                self._firestore_client.collection("whatsapp_subscribers")
                .where("active", "==", True)
                .limit(limit)
                .stream()
            )
            for snap in docs:
                d = snap.to_dict()
                if d:
                    results.append(d)
            return results

        with self._local_conn() as conn:
            rows = conn.execute(
                "SELECT payload_json FROM whatsapp_subscribers ORDER BY updated_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            for r in rows:
                d = json.loads(r[0])
                if d.get("active"):
                    results.append(d)
            return results

    def mark_whatsapp_sent(self, phone_hash: str, sent_date: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        if self._firestore_client is not None:
            ref = self._firestore_client.collection("whatsapp_subscribers").document(phone_hash)
            snap = ref.get()
            if snap.exists:
                data = snap.to_dict() or {}
                data["last_sent_date"] = sent_date
                data["last_error_code"] = ""
                data["sandbox_expired"] = False
                data["updated_at"] = now
                ref.set(data)
            return
        with self._local_conn() as conn:
            row = conn.execute(
                "SELECT payload_json FROM whatsapp_subscribers WHERE phone_hash = ?", (phone_hash,)
            ).fetchone()
            if row:
                data = json.loads(row[0])
                data["last_sent_date"] = sent_date
                data["last_error_code"] = ""
                data["sandbox_expired"] = False
                data["updated_at"] = now
                conn.execute(
                    "UPDATE whatsapp_subscribers SET payload_json = ?, updated_at = ? WHERE phone_hash = ?",
                    (json.dumps(data, ensure_ascii=False), now, phone_hash),
                )

    def record_whatsapp_error(self, phone_hash: str, error_code: str = "", error_msg: str = "") -> None:
        """Tracks Twilio delivery failures (notably 63015/63016 = 72h sandbox session expiry)."""
        now = datetime.now(timezone.utc).isoformat()
        code_str = str(error_code or "").strip()[:24]
        is_sandbox_expired = code_str in ("63015", "63016") or "outside the allowed window" in (error_msg or "").lower()
        if self._firestore_client is not None:
            ref = self._firestore_client.collection("whatsapp_subscribers").document(phone_hash)
            snap = ref.get()
            if snap.exists:
                data = snap.to_dict() or {}
                data["last_error_code"] = code_str
                data["last_error_at"] = now
                data["sandbox_expired"] = is_sandbox_expired
                data["updated_at"] = now
                ref.set(data)
            return
        with self._local_conn() as conn:
            row = conn.execute(
                "SELECT payload_json FROM whatsapp_subscribers WHERE phone_hash = ?", (phone_hash,)
            ).fetchone()
            if row:
                data = json.loads(row[0])
                data["last_error_code"] = code_str
                data["last_error_at"] = now
                data["sandbox_expired"] = is_sandbox_expired
                data["updated_at"] = now
                conn.execute(
                    "UPDATE whatsapp_subscribers SET payload_json = ?, updated_at = ? WHERE phone_hash = ?",
                    (json.dumps(data, ensure_ascii=False), now, phone_hash),
                )

    # ------------------------------------------------------------------
    # Admin-Only Analytics Overview (Bounded Reads + North-Star KPIs)
    # ------------------------------------------------------------------
    def _stream_ordered(self, collection_name: str, order_field: str, limit: int) -> List[Dict[str, Any]]:
        """Streams latest docs ordered descending in Firestore with safe fallback if index/field absent."""
        col = self._firestore_client.collection(collection_name)
        try:
            from google.cloud import firestore

            docs = col.order_by(order_field, direction=firestore.Query.DESCENDING).limit(limit).stream()
            out = [snap.to_dict() for snap in docs if snap.exists]
            if out:
                return [d for d in out if d]
        except Exception:
            pass
        return [d for snap in col.limit(limit).stream() if (d := snap.to_dict())]

    def get_admin_overview(self, limit: int = 100) -> Dict[str, Any]:
        today = _today_ist()
        users: List[Dict[str, Any]] = []
        sessions: List[Dict[str, Any]] = []
        feedback: List[Dict[str, Any]] = []
        subscribers: List[Dict[str, Any]] = []

        if self._firestore_client is not None:
            users = self._stream_ordered("users", "updated_at", limit)
            sessions = self._stream_ordered("sessions", "last_ping_at", limit)
            feedback = self._stream_ordered("feedback", "created_at", limit)
            subscribers = self._stream_ordered("whatsapp_subscribers", "updated_at", limit)
        else:
            with self._local_conn() as conn:
                for (raw,) in conn.execute("SELECT doc_json FROM users LIMIT ?", (limit,)).fetchall():
                    users.append(json.loads(raw))
                for (raw,) in conn.execute(
                    "SELECT payload_json FROM sessions ORDER BY updated_at DESC LIMIT ?", (limit,)
                ).fetchall():
                    sessions.append(json.loads(raw))
                for (raw,) in conn.execute(
                    "SELECT payload_json FROM feedback ORDER BY created_at DESC LIMIT ?", (limit,)
                ).fetchall():
                    feedback.append(json.loads(raw))
                for (raw,) in conn.execute(
                    "SELECT payload_json FROM whatsapp_subscribers ORDER BY updated_at DESC LIMIT ?", (limit,)
                ).fetchall():
                    subscribers.append(json.loads(raw))

        users.sort(key=lambda u: u.get("last_seen_at") or u.get("updated_at") or "", reverse=True)
        sessions.sort(key=lambda s: s.get("last_ping_at") or s.get("started_at") or "", reverse=True)
        feedback.sort(key=lambda f: f.get("created_at") or "", reverse=True)
        subscribers.sort(key=lambda s: s.get("updated_at") or "", reverse=True)

        active_today = sum(1 for u in users if u.get("last_active_date") == today)
        durations = [int(s.get("duration_sec") or 0) for s in sessions if int(s.get("duration_sec") or 0) > 0]
        avg_session_sec = round(sum(durations) / len(durations)) if durations else 0
        ratings = [int(f["rating"]) for f in feedback if f.get("rating")]
        avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else None
        active_subs = [s for s in subscribers if s.get("active")]
        sandbox_expired_count = sum(1 for s in active_subs if s.get("sandbox_expired"))

        m_today = self.get_metrics_today()
        ask_live = int(m_today.get("ask_live_llm") or 0)
        ask_cached = int(m_today.get("ask_answer_cache") or 0) + int(m_today.get("ask_shloka_cache") or 0)
        ask_total = ask_live + ask_cached + int(m_today.get("ask_fallback") or 0)
        cache_hit_pct = round((ask_cached / ask_total) * 100) if ask_total > 0 else None

        safe_users = [
            {
                "uid": u.get("uid", ""),
                "first_name": u.get("first_name", "Friend"),
                "email": u.get("email", ""),
                "picture": u.get("picture", ""),
                "language": (u.get("preferences") or {}).get("language", "en"),
                "focus": (u.get("preferences") or {}).get("focus", "daily_verse"),
                "streak_days": int(u.get("streak_days") or 1),
                "login_count": int(u.get("login_count") or 1),
                "last_login_at": u.get("last_login_at") or u.get("updated_at") or "",
                "last_seen_at": u.get("last_seen_at") or u.get("updated_at") or "",
                "last_session_duration_sec": int(u.get("last_session_duration_sec") or 0),
                "total_active_sec": int(u.get("total_active_sec") or 0),
                "bookmarks_count": len(u.get("bookmarks") or []),
            }
            for u in users
        ]
        safe_subs = [
            {
                "phone_masked": s.get("phone_masked") or self.mask_phone(s.get("phone", "")),
                "language": s.get("language", "en"),
                "focus": s.get("focus", "daily_verse"),
                "active": bool(s.get("active")),
                "sandbox_expired": bool(s.get("sandbox_expired")),
                "last_error_code": s.get("last_error_code", ""),
                "subscribed_at": s.get("subscribed_at", ""),
                "last_sent_date": s.get("last_sent_date", ""),
            }
            for s in subscribers
        ]

        return {
            "summary": {
                "total_users": len(users),
                "active_today": active_today,
                "total_sessions": len(sessions),
                "avg_session_sec": avg_session_sec,
                "active_whatsapp_subscribers": len(active_subs),
                "sandbox_expired_count": sandbox_expired_count,
                "total_feedback": len(feedback),
                "avg_rating": avg_rating,
                "wa_clicks_today": int(m_today.get("wa_click") or 0),
                "shares_today": int(m_today.get("share") or 0),
                "cache_hit_pct": cache_hit_pct,
                "ask_live_today": ask_live,
                "ask_cached_today": ask_cached,
            },
            "users": safe_users[:50],
            "sessions": sessions[:40],
            "feedback": feedback[:40],
            "whatsapp_subscribers": safe_subs[:50],
        }

