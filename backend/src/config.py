import os

TRUE_WORDS = {"1", "true", "yes", "on"}
FALSE_WORDS = {"0", "false", "no", "off"}


def env_bool(name: str, default: bool) -> bool:
    """A true/false setting from the environment (F28): unset or empty gives the
    default; anything other than 1/0, true/false, yes/no, on/off stops the app,
    so a typo cannot silently turn a protection on or off."""
    raw = os.environ.get(name, "").strip().lower()
    if not raw:
        return default
    if raw in TRUE_WORDS:
        return True
    if raw in FALSE_WORDS:
        return False
    raise ValueError(f"{name} must be true or false, not {raw!r}")


class Config:
    # Required outside tests; create_app refuses to start without them (F28)
    SECRET_KEY = os.environ.get('SECRET_KEY')

    # Handle SQLAlchemy PostgreSQL Dialect modification if necessary
    db_url = os.environ.get('DATABASE_URL', 'postgresql://localhost/agent_db')
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)

    SQLALCHEMY_DATABASE_URI = db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    HF_TOKEN = os.environ.get('HF_TOKEN')
    HF_URL = os.environ.get('HF_URL')

    # Which LLM backend handles generation: "hosted" (UTM, default) or "ollama"
    LLM_PROVIDER = os.environ.get('LLM_PROVIDER', 'hosted')

    LLM_HOST = os.environ.get('LLM_HOST', 'http://localhost')
    LLM_PORT = os.environ.get('LLM_PORT', 11434)
    # Seconds to wait for one LLM reply; unset = per-provider default
    # (hosted 30, ollama 600; DEFAULT_TIMEOUT_SECONDS in src/agent/llm_client.py)
    LLM_TIMEOUT_SECONDS = float(os.environ['LLM_TIMEOUT_SECONDS']) if os.environ.get('LLM_TIMEOUT_SECONDS') else None

    FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:4200")
    FRONTEND_CALLBACK_PATH = os.environ.get(
        "FRONTEND_CALLBACK_PATH", "/auth/callback")

    # JWT
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY")
    JWT_ALGORITHM = "HS512"
    JWT_ACCESS_TOKEN_EXPIRES = int(
        os.environ.get("JWT_ACCESS_TOKEN_EXPIRES", 60 * 15))
    JWT_REFRESH_TOKEN_EXPIRES = int(os.environ.get(
        "JWT_REFRESH_TOKEN_EXPIRES", 60 * 60 * 24 * 30))

    JWT_TOKEN_LOCATION = ["cookies"]
    JWT_COOKIE_CSRF_PROTECT = env_bool("JWT_COOKIE_CSRF_PROTECT", True)
    JWT_CSRF_IN_COOKIES = env_bool("JWT_CSRF_IN_COOKIES", True)
    JWT_ACCESS_COOKIE_PATH = os.environ.get("JWT_ACCESS_COOKIE_PATH", "/")
    JWT_REFRESH_COOKIE_PATH = os.environ.get(
        "JWT_REFRESH_COOKIE_PATH", "/")
    JWT_ACCESS_CSRF_HEADER_NAME = "X-CSRF-Token"
    JWT_REFRESH_CSRF_HEADER_NAME = "X-CSRF-Token"

    # Cookies (applied to the login cookies and the session cookie since F28;
    # before, these three were read but never used, so the cookies had no
    # SameSite and no Secure attribute).
    # In local dev, frontend (localhost:4200) and backend (localhost:5001)
    # are different ports but the same site, so SameSite=Lax cookies are sent
    # on cross-port fetches. In production, if the frontend and API are on
    # different sites, set COOKIE_SAMESITE=None and COOKIE_SECURE=true
    # (SameSite=None requires Secure; create_app refuses None without it).
    COOKIE_SECURE = env_bool("COOKIE_SECURE", False)
    COOKIE_SAMESITE = os.environ.get("COOKIE_SAMESITE", "Lax")
    COOKIE_DOMAIN = os.environ.get("COOKIE_DOMAIN") or None
    # JWT_COOKIE_SECURE still wins when set (the older name, F28)
    JWT_COOKIE_SECURE = env_bool("JWT_COOKIE_SECURE", COOKIE_SECURE)
    JWT_COOKIE_SAMESITE = COOKIE_SAMESITE
    JWT_COOKIE_DOMAIN = COOKIE_DOMAIN
    # Flask's session cookie carries the OAuth state between login and callback
    SESSION_COOKIE_SECURE = JWT_COOKIE_SECURE
    SESSION_COOKIE_SAMESITE = COOKIE_SAMESITE

    ACCESS_TOKEN_COOKIE_NAME = os.environ.get(
        "ACCESS_TOKEN_COOKIE_NAME", "access_token")
    JWT_ACCESS_COOKIE_NAME = ACCESS_TOKEN_COOKIE_NAME

    REFRESH_TOKEN_COOKIE_NAME = os.environ.get(
        "REFRESH_TOKEN_COOKIE_NAME", "refresh_token")
    JWT_REFRESH_COOKIE_NAME = REFRESH_TOKEN_COOKIE_NAME

    CSRF_COOKIE_NAME = os.environ.get("CSRF_COOKIE_NAME", "csrf_access_token")
    JWT_ACCESS_CSRF_COOKIE_NAME = CSRF_COOKIE_NAME

    CSRF_REFRESH_COOKIE_NAME = os.environ.get(
        "CSRF_REFRESH_COOKIE_NAME", "csrf_refresh_token")
    JWT_REFRESH_CSRF_COOKIE_NAME = CSRF_REFRESH_COOKIE_NAME

    # Rate limiting
    RATELIMIT_STORAGE_URI = os.environ.get(
        "RATELIMIT_STORAGE_URI", "memory://")
    TRUST_PROXY_HEADERS = os.environ.get(
        "TRUST_PROXY_HEADERS", "false").lower() == "true"

    # Order in which /generate offers courses to the path builder (Phase 2, D17):
    # "vector" (default since baseline-v7: nearest to the target skills first,
    # pgvector; needs the course_embedding table filled) or "created" (the old
    # creation order, as a fallback).
    COURSE_ORDER = os.environ.get("COURSE_ORDER", "vector")

    # Query for the vector order (F23, src/agent/course_vectors.query_vector):
    # "mean" (default since baseline-v10: target skills and the learner's own
    # description, embedded apart and averaged) or "skills" (target skills
    # only, the order up to baseline-v9).
    COURSE_QUERY = os.environ.get("COURSE_QUERY", "mean")

    # Difficulty-aware selection (D21): "demote" moves courses two levels away
    # from the learner's predicted level (profile `level`) after all others,
    # using the course_level table (default since baseline-v9, 2026-12-11);
    # "off" leaves the order as it is.
    COURSE_LEVELS = os.environ.get("COURSE_LEVELS", "demote")

    # Catalogue fit (F24, path_tools.catalogue_fit): "on" (default) gives an
    # empty path when the request lies outside the catalogue (few target skills
    # taught, and no course close to the request); "off" always builds a path.
    CATALOGUE_FIT = os.environ.get("CATALOGUE_FIT", "on")

    # Tracing (F10, src/tracing.py): "log" (default), "otlp" or "none".
    # For otlp, the standard OTEL_EXPORTER_OTLP_ENDPOINT / _HEADERS apply.
    TRACING_EXPORTER = os.environ.get("TRACING_EXPORTER", "log")
    # Learner text, prompts and replies in spans: personal data, off by default
    TRACE_CONTENT = os.environ.get("TRACE_CONTENT", "false").lower() == "true"
    OTEL_SERVICE_NAME = os.environ.get("OTEL_SERVICE_NAME", "eduflex-backend")
    # Request metrics (D47, src/monitoring.py): one request_metric row per path or
    # skill request (no learner text, no user id). "on" (default) or "off".
    REQUEST_METRICS = os.environ.get("REQUEST_METRICS", "on").strip().lower() != "off"

    GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET")

    GITHUB_CLIENT_ID = os.environ.get("GITHUB_CLIENT_ID")
    GITHUB_CLIENT_SECRET = os.environ.get("GITHUB_CLIENT_SECRET")

    LINKEDIN_CLIENT_ID = os.environ.get("LINKEDIN_CLIENT_ID")
    LINKEDIN_CLIENT_SECRET = os.environ.get("LINKEDIN_CLIENT_SECRET")

    # Must exactly match what's registered in each provider's OAuth app config.
    BACKEND_BASE_URL = os.environ.get(
        "BACKEND_BASE_URL", "http://localhost:5001")
