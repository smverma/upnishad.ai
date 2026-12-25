"""Firebase Auth (Google Sign-In) & Cloud Scheduler OIDC JWT verification.

- Production (FIREBASE_PROJECT_ID configured): verifies Firebase ID tokens locally using
  Google's cached public certificates via `google.oauth2.id_token.verify_firebase_token`
  (0 Firestore reads per request).
- Local / Unconfigured Mode: gracefully accepts an optional `X-Local-User` JSON/pipe header
  so the full personalized UX & backend tracking can be tested locally without GCP keys.
"""

from dataclasses import dataclass
from typing import Optional
from fastapi import Header, HTTPException, Request

from app.config import Settings, get_settings


@dataclass
class AuthUser:
    uid: str
    first_name: str
    email: str = ""
    picture: str = ""
    email_verified: bool = False
    is_authenticated: bool = True
    auth_mode: str = "firebase"


def _verify_firebase_jwt(token: str, project_id: str) -> Optional[AuthUser]:
    try:
        from google.auth.transport import requests as google_requests
        from google.oauth2 import id_token

        claims = id_token.verify_firebase_token(
            token,
            google_requests.Request(),
            audience=project_id,
        )
        if not claims or not claims.get("sub"):
            return None
        full_name = (claims.get("name") or claims.get("email") or "Seeker").strip()
        first_name = full_name.split()[0].split("@")[0][:40]
        return AuthUser(
            uid=claims["sub"],
            first_name=first_name,
            email=claims.get("email", ""),
            picture=claims.get("picture", ""),
            email_verified=bool(claims.get("email_verified", False)),
            is_authenticated=True,
            auth_mode="firebase",
        )
    except Exception as exc:
        print(f"Firebase JWT verification failed: {exc}")
        return None


def get_optional_user(
    authorization: Optional[str] = Header(default=None),
    x_local_user: Optional[str] = Header(default=None),
) -> Optional[AuthUser]:
    """Extracts an authenticated user if present; returns None for Guest traffic."""
    cfg = get_settings()

    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
        if cfg.firebase_project_id:
            user = _verify_firebase_jwt(token, cfg.firebase_project_id)
            if user:
                return user
            raise HTTPException(status_code=401, detail="Invalid or expired Firebase ID token.")

    # Local fallback mode ONLY when Firebase project is not configured
    if not cfg.firebase_project_id and x_local_user:
        from urllib.parse import unquote

        parts = [unquote(p.strip()) for p in x_local_user.split("|")]
        uid = parts[0] if parts and parts[0] else ""
        if uid:
            name = (parts[1] if len(parts) > 1 and parts[1] else "Seeker")[:40]
            email = parts[2] if len(parts) > 2 else ""
            return AuthUser(
                uid=f"local_{uid[:48]}",
                first_name=name,
                email=email,
                is_authenticated=True,
                auth_mode="local_demo",
            )

    return None


def verify_scheduler_oidc(request: Request, settings: Settings | None = None) -> None:
    """Protects scheduled endpoints even when Cloud Run allows unauthenticated web traffic."""
    cfg = settings or get_settings()
    if not cfg.scheduler_service_account:
        # Fail closed in production if no service account is configured
        raise HTTPException(
            status_code=403,
            detail="Scheduled trigger disabled: SCHEDULER_SERVICE_ACCOUNT is not configured.",
        )

    auth_header = request.headers.get("authorization", "")
    if not auth_header.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing OIDC Bearer token.")

    token = auth_header.split(" ", 1)[1].strip()
    try:
        from google.auth.transport import requests as google_requests
        from google.oauth2 import id_token

        claims = id_token.verify_oauth2_token(
            token,
            google_requests.Request(),
            audience=cfg.scheduler_audience or None,
        )
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"Invalid OIDC token: {exc}")

    email = (claims or {}).get("email", "")
    if email != cfg.scheduler_service_account or not claims.get("email_verified", False):
        raise HTTPException(status_code=403, detail="Unauthorized scheduler service account.")


def verify_turnstile_token(token: Optional[str], remote_ip: str = "", settings: Settings | None = None) -> bool:
    """Verifies Cloudflare Turnstile token for Guest requests when TURNSTILE_SECRET_KEY is set."""
    cfg = settings or get_settings()
    if not cfg.turnstile_secret_key:
        return True
    if not token:
        return False
    try:
        import urllib.parse
        import urllib.request
        import json

        data = urllib.parse.urlencode(
            {"secret": cfg.turnstile_secret_key, "response": token, "remoteip": remote_ip}
        ).encode("utf-8")
        req = urllib.request.Request(
            "https://challenges.cloudflare.com/turnstile/v0/siteverify",
            data=data,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=4) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            return bool(payload.get("success"))
    except Exception as exc:
        print(f"Turnstile verification error: {exc}")
        return False


def is_admin_user(user: Optional[AuthUser], settings: Settings | None = None) -> bool:
    """Strictly verifies that the caller is the single configured admin via verified Firebase Google login."""
    if user is None:
        return False
    cfg = settings or get_settings()
    if not cfg.admin_email:
        return False
    return (
        user.auth_mode == "firebase"
        and bool(user.email_verified)
        and (user.email or "").strip().lower() == cfg.admin_email
    )


def require_admin_user(user: Optional[AuthUser], settings: Settings | None = None) -> AuthUser:
    if not is_admin_user(user, settings=settings):
        raise HTTPException(status_code=403, detail="Admin access restricted.")
    assert user is not None
    return user


def verify_cron_auth(request: Request, settings: Settings | None = None) -> None:
    """Authenticates scheduled jobs via X-Cron-Secret (GitHub Actions) or Cloud Scheduler OIDC."""
    import hmac

    cfg = settings or get_settings()
    header_secret = (request.headers.get("x-cron-secret") or "").strip()
    if cfg.cron_secret and header_secret and hmac.compare_digest(header_secret, cfg.cron_secret):
        return
    verify_scheduler_oidc(request, settings=cfg)

