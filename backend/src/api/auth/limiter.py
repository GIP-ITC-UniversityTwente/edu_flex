from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity


def _rate_limit_key() -> str:
    """
    Authenticated requests are limited per user (via the JWT identity) so one
    heavy user can't starve others sharing an IP/NAT. Everything else --
    anonymous, pre-login endpoints like /login, /callback, /token, or calls
    with no/invalid JWT -- is limited per IP address.
    """
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
    except Exception:
        identity = None

    if identity:
        return f"user:{identity}"
    return f"ip:{get_remote_address()}"


limiter = Limiter(
    key_func=_rate_limit_key,
    default_limits=["200 per day", "50 per hour"],
    headers_enabled=True,     # adds X-RateLimit-* / Retry-After response headers
)


def init_limiter(app):
    limiter.init_app(app)

    # If deployed behind a reverse proxy (nginx, Render, Heroku, etc.), the
    # client IP arrives in X-Forwarded-For rather than the raw socket, or
    # get_remote_address will key everyone by the proxy's IP.
    if app.config.get("TRUST_PROXY_HEADERS"):
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

    @app.errorhandler(429)
    def rate_limit_exceeded(err):
        return (
            {"error": "Too many requests. Please slow down and try again shortly."},
            429,
        )

    return limiter
