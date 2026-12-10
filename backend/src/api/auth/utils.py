import time
import uuid
import threading

from flask_jwt_extended import (
    create_access_token,
    create_refresh_token
)

# ---------------------------------------------------------------------------
# One-time exchange code store
#
# In-memory + thread-lock is fine for a single-process dev server or a single
# gunicorn worker. For multi-worker/multi-instance deployments, swap this for
# Redis (SETEX code -> payload, then GETDEL on exchange) so every worker sees
# the same codes.
# ---------------------------------------------------------------------------


class _ExchangeCodeStore:
    def __init__(self):
        self._store: dict[str, tuple[float, dict]] = {}
        self._lock = threading.Lock()

    def create(self, payload: dict, ttl_seconds: int) -> str:
        code = uuid.uuid4().hex
        expires_at = time.time() + ttl_seconds
        with self._lock:
            self._purge_expired()
            self._store[code] = (expires_at, payload)
        print("Store A: ", self._store)
        return code

    def consume(self, code: str) -> dict | None:
        """Fetch and delete in one step so a code can only be used once."""
        with self._lock:
            entry = self._store.pop(code, None)
        print("Store B: ", self._store)
        if entry is None:
            return None
        expires_at, payload = entry
        if expires_at < time.time():
            return None
        return payload

    def _purge_expired(self):
        now = time.time()
        expired = [c for c, (exp, _) in self._store.items() if exp < now]
        for c in expired:
            self._store.pop(c, None)


exchange_codes = _ExchangeCodeStore()


# ---------------------------------------------------------------------------
# JWT issuing / verification
# ---------------------------------------------------------------------------
def issue_tokens(user: dict) -> dict:
    access_token = create_access_token(identity=user["id"])
    refresh_token = create_refresh_token(identity=user["id"])
    return {"access_token": access_token, "refresh_token": refresh_token}


# ---------------------------------------------------------------------------
# Provider profile normalization
# ---------------------------------------------------------------------------
def normalize_google_profile(userinfo: dict) -> dict:
    return {
        "provider": "google",
        "provider_user_id": userinfo["sub"],
        "email": userinfo.get("email"),
        "email_verified": bool(userinfo.get("email_verified", False)),
        "name": userinfo.get("name"),
        "avatar_url": userinfo.get("picture"),
    }


def normalize_linkedin_profile(userinfo: dict) -> dict:
    return {
        "provider": "linkedin",
        "provider_user_id": userinfo["sub"],
        "email": userinfo.get("email"),
        "email_verified": bool(userinfo.get("email_verified", False)),
        "name": userinfo.get("name"),
        "avatar_url": userinfo.get("picture"),
    }


def normalize_github_profile(profile: dict, emails: list[dict]) -> dict:
    primary = next((e for e in emails if e.get("primary")), None)
    verified = next((e for e in emails if e.get("verified")), None)

    chosen = None
    if primary and primary.get("verified"):
        chosen = primary
    elif verified:
        chosen = verified
    elif primary:
        chosen = primary

    email = chosen["email"] if chosen else profile.get("email")
    email_verified = bool(chosen["verified"]) if chosen else False

    return {
        "provider": "github",
        "provider_user_id": str(profile["id"]),
        "email": email,
        "email_verified": email_verified,
        "name": profile.get("name") or profile.get("login"),
        "avatar_url": profile.get("avatar_url"),
    }
