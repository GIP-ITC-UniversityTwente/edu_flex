import logging
import os
import secrets
from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from src.config import Config

db = SQLAlchemy()
migrate = Migrate()


# Signing keys (F28): Flask's SECRET_KEY signs the session (OAuth state);
# JWT_SECRET_KEY signs login tokens. Without it Flask-JWT-Extended falls back to
# SECRET_KEY, and the old default for that was public, so anyone could forge a login.
SIGNING_KEYS = ("SECRET_KEY", "JWT_SECRET_KEY")
PUBLIC_DEFAULT_KEYS = {"dev-secret-key"}
MIN_KEY_BYTES = 32


def check_signing_keys(config, random_if_missing=False):
    """Refuse to start without both signing keys, or with a known public one.
    random_if_missing (tests only): use a fresh random key instead, so tokens
    from one process are never valid in another."""
    bad = [k for k in SIGNING_KEYS if not config.get(
        k) or config[k] in PUBLIC_DEFAULT_KEYS]
    if bad and not random_if_missing:
        raise RuntimeError(f"Set {' and '.join(bad)} in the environment to long random values "
                           "(for example: python -c \"import secrets; print(secrets.token_hex(32))\")")
    for key in bad:
        config[key] = secrets.token_hex(32)
    for key in SIGNING_KEYS:
        if len(config[key].encode()) < MIN_KEY_BYTES:
            logging.warning(
                "%s is shorter than %d bytes; use a longer random value", key, MIN_KEY_BYTES)


SAMESITE_VALUES = {"lax": "Lax", "strict": "Strict", "none": "None"}


def check_cookie_settings(config):
    """SameSite must be Lax, Strict or None (any case), and None needs Secure:
    browsers drop SameSite=None cookies without it, so login would silently fail (F28)."""
    raw = config.get("COOKIE_SAMESITE") or "Lax"
    samesite = SAMESITE_VALUES.get(str(raw).strip().lower())
    if samesite is None:
        raise ValueError(
            f"COOKIE_SAMESITE must be Lax, Strict or None, not {raw!r}")
    if samesite == "None" and not config.get("JWT_COOKIE_SECURE"):
        raise RuntimeError(
            "COOKIE_SAMESITE=None needs COOKIE_SECURE=true (HTTPS)")
    config["COOKIE_SAMESITE"] = config["JWT_COOKIE_SAMESITE"] = samesite
    # The session cookie holds the OAuth state; the provider's redirect back is a
    # cross-site navigation, which carries Lax cookies but not Strict ones
    config["SESSION_COOKIE_SAMESITE"] = "None" if samesite == "None" else "Lax"


def create_app(config_class=Config, random_keys_if_missing=False):
    """random_keys_if_missing is for tests only (see check_signing_keys)."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    check_signing_keys(app.config, random_keys_if_missing)
    check_cookie_settings(app.config)

    # Spans for /generate and LLM calls (F10); before the fork under --preload
    from src.tracing import init_tracing
    init_tracing()

    JWTManager(app)

    CORS(app,
         supports_credentials=True,
         origins=[app.config["FRONTEND_URL"]],
         )

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    from src.api.auth.extensions import init_oauth
    from src.api.auth.limiter import init_limiter

    init_oauth(app)
    init_limiter(app)

    from src.api.auth.routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    # Register blueprints
    from src.api.v1.routes import routes_bp
    app.register_blueprint(routes_bp, url_prefix='/v1')

    # Load the embedding model now, once per process, not on the first request (F4, F12)
    from src.agent.embeddings import warm_up
    warm_up()

    # Register error handlers
    from src.api.errors import register_error_handlers
    register_error_handlers(app)

    @app.route('/', methods=['GET'])
    def index():
        app.logger.info("Index route successfully accessed")
        return jsonify({
            "status": "success",
            "message": "EDUFLEX Backend!",
            "environment": os.environ.get('FLASK_ENV', 'production')
        }), 200

    # 404 Error handler returning JSON instead of default HTML
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "status": "error",
            "message": "Resource not found"
        }), 404

    @app.route("/health", methods=['GET'])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
