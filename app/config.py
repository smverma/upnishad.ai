"""Centralized typed configuration for Upnishad.ai (GCP Free Tier & Tokenomics aware)."""

import os
from dataclasses import dataclass, field
from typing import List


def _split_csv(val: str) -> List[str]:
    return [item.strip() for item in val.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    # Gemini API (Migrated off retired gemini-2.0-flash -> Dec 2026 GA Flash-Lite)
    gemini_api_key: str = field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    )
    model_fast: str = field(default_factory=lambda: os.getenv("MODEL_FAST", "gemini-3.5-flash-lite"))
    model_deep: str = field(default_factory=lambda: os.getenv("MODEL_DEEP", "gemini-3.5-flash-lite"))

    # Tokenomics & Abuse Guardrails
    max_question_chars: int = field(default_factory=lambda: int(os.getenv("MAX_QUESTION_CHARS", "300")))
    max_output_tokens_chat: int = field(default_factory=lambda: int(os.getenv("MAX_OUTPUT_TOKENS_CHAT", "450")))
    max_output_tokens_deep: int = field(default_factory=lambda: int(os.getenv("MAX_OUTPUT_TOKENS_DEEP", "750")))
    daily_global_llm_cap: int = field(default_factory=lambda: int(os.getenv("DAILY_GLOBAL_LLM_CAP", "1500")))
    guest_daily_quota: int = field(default_factory=lambda: int(os.getenv("GUEST_DAILY_QUOTA", "5")))
    user_daily_quota: int = field(default_factory=lambda: int(os.getenv("USER_DAILY_QUOTA", "20")))

    # Firebase Auth & Firestore (automatic local fallback when unset)
    firebase_project_id: str = field(default_factory=lambda: os.getenv("FIREBASE_PROJECT_ID", ""))
    firebase_web_api_key: str = field(default_factory=lambda: os.getenv("FIREBASE_WEB_API_KEY", ""))
    firebase_auth_domain: str = field(default_factory=lambda: os.getenv("FIREBASE_AUTH_DOMAIN", ""))
    firebase_app_id: str = field(default_factory=lambda: os.getenv("FIREBASE_APP_ID", ""))
    use_firestore: bool = field(
        default_factory=lambda: os.getenv("USE_FIRESTORE", "false").lower() in ("1", "true", "yes")
    )
    firestore_database: str = field(default_factory=lambda: os.getenv("FIRESTORE_DATABASE", "(default)"))
    local_state_db: str = field(default_factory=lambda: os.getenv("LOCAL_STATE_DB", "app/data/local_state.db"))

    # Security & CORS
    allowed_origins: List[str] = field(
        default_factory=lambda: _split_csv(os.getenv("ALLOWED_ORIGINS", "http://localhost:8000,http://localhost:8080,http://127.0.0.1:8000"))
    )
    scheduler_service_account: str = field(default_factory=lambda: os.getenv("SCHEDULER_SERVICE_ACCOUNT", ""))
    scheduler_audience: str = field(default_factory=lambda: os.getenv("SCHEDULER_AUDIENCE", ""))
    turnstile_secret_key: str = field(default_factory=lambda: os.getenv("TURNSTILE_SECRET_KEY", ""))
    turnstile_site_key: str = field(default_factory=lambda: os.getenv("TURNSTILE_SITE_KEY", ""))

    # WhatsApp / Twilio (optional)
    twilio_account_sid: str = field(default_factory=lambda: os.getenv("TWILIO_ACCOUNT_SID", ""))
    twilio_auth_token: str = field(default_factory=lambda: os.getenv("TWILIO_AUTH_TOKEN", ""))
    twilio_from_number: str = field(default_factory=lambda: os.getenv("TWILIO_FROM_NUMBER", ""))
    whatsapp_to_number: str = field(default_factory=lambda: os.getenv("WHATSAPP_TO_NUMBER", ""))
    validate_twilio_signature: bool = field(
        default_factory=lambda: os.getenv("VALIDATE_TWILIO_SIGNATURE", "true").lower() in ("1", "true", "yes")
    )

    # Developer Contact & Admin Analytics (strictly restricted to admin_email)
    admin_email: str = field(default_factory=lambda: os.getenv("ADMIN_EMAIL", "smverma@gmail.com").strip().lower())
    public_base_url: str = field(
        default_factory=lambda: os.getenv(
            "PUBLIC_BASE_URL", "https://upnishad-ai-492854326301.asia-south1.run.app"
        ).rstrip("/")
    )
    cron_secret: str = field(default_factory=lambda: os.getenv("CRON_SECRET", ""))
    developer_email: str = field(default_factory=lambda: os.getenv("DEVELOPER_EMAIL", "smverma@gmail.com"))
    smtp_host: str = field(default_factory=lambda: os.getenv("SMTP_HOST", ""))
    smtp_port: int = field(default_factory=lambda: int(os.getenv("SMTP_PORT", "587")))
    smtp_user: str = field(default_factory=lambda: os.getenv("SMTP_USER", ""))
    smtp_pass: str = field(default_factory=lambda: os.getenv("SMTP_PASS", ""))

    @property
    def firebase_web_config(self) -> dict:
        if not (self.firebase_web_api_key and self.firebase_project_id):
            return {"enabled": False}
        return {
            "enabled": True,
            "apiKey": self.firebase_web_api_key,
            "authDomain": self.firebase_auth_domain or f"{self.firebase_project_id}.firebaseapp.com",
            "projectId": self.firebase_project_id,
            "appId": self.firebase_app_id,
        }


def get_settings() -> Settings:
    return Settings()
