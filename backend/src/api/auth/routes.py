from urllib.parse import urlencode

from flask import (
    Blueprint, current_app, jsonify,
    redirect, request, session,
    make_response
)
from flask_jwt_extended import (
    set_access_cookies,
    set_refresh_cookies,
    jwt_required,
    get_jwt_identity,
    create_access_token,
    unset_jwt_cookies,
)
from joserfc.errors import MissingClaimError
from werkzeug.security import generate_password_hash, check_password_hash

from src.api.auth.extensions import oauth
from src.api.auth.utils import (
    issue_tokens,
    normalize_google_profile,
    normalize_linkedin_profile,
    normalize_github_profile,
)

from src.store.user import (
    find_or_create_user, get_user_by_id, create_user, get_user_obj_by_email, is_admin
)
from src.api.auth.limiter import limiter

auth_bp = Blueprint("auth", __name__)

SUPPORTED_PROVIDERS = {"google", "github", "linkedin"}


def _frontend_callback_url(return_to: str | None) -> str:
    base = return_to or (
        current_app.config["FRONTEND_URL"] + current_app.config["FRONTEND_CALLBACK_PATH"])
    return base


@auth_bp.route('/register', methods=['POST'])
@jwt_required()
@limiter.limit("2 per minute")
def register():
    """Helper route to populate the database with a user"""
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    avatar_url = data.get('avatar_url')

    if not email or not password:
        return jsonify({"msg": "Email and password are required"}), 400

    user = get_user_obj_by_email(email=email)
    if user:
        return jsonify({"msg": "User already exists"}), 400

    # Hash the password before saving!
    hashed_pw = generate_password_hash(password)
    new_user = create_user(
        email=email, password=hashed_pw,
        name=name, avatar_url=avatar_url
    )

    if new_user:
        return jsonify(new_user.to_dict()), 201
    else:
        return jsonify({"msg": "Failed to create a new user."}), 400


@auth_bp.route('/login', methods=['POST'])
# Burst limit for password guessing (F26), on top of the default 50/hour and
# 200/day per IP (override_defaults=False keeps those; a route limit alone replaces them)
@limiter.limit("5 per minute", override_defaults=False)
def form_login():
    data = request.get_json()

    if not data:
        return jsonify({"msg": "Missing JSON request body"}), 400

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"msg": "Missing email or password"}), 400

    user = get_user_obj_by_email(email=email)
    if not user or not check_password_hash(user.password, password):
        return jsonify({"msg": "Invalid email or password"}), 401

    response = jsonify(user.to_dict())
    tokens = issue_tokens(user.to_dict())

    set_access_cookies(response, tokens.get("access_token"))
    set_refresh_cookies(response,  tokens.get("refresh_token"))

    return response


@auth_bp.route("/<provider>/login")
@limiter.limit("10 per minute")
def login(provider: str):
    if provider not in SUPPORTED_PROVIDERS:
        return jsonify({"error": f"Unsupported provider '{provider}'"}), 404

    # Stashed in the session so the callback knows where to send the user
    # back to on the frontend after setting the login cookies.
    return_to = request.args.get("return_to")
    session["oauth_return_to"] = return_to or (
        current_app.config["FRONTEND_URL"] +
        current_app.config["FRONTEND_CALLBACK_PATH"]
    )

    redirect_uri = f"{current_app.config['BACKEND_BASE_URL']}/auth/{provider}/callback"
    client = oauth.create_client(provider)
    return client.authorize_redirect(redirect_uri)


@auth_bp.route("/<provider>/callback")
@limiter.limit("10 per minute")
def callback(provider: str):
    if provider not in SUPPORTED_PROVIDERS:
        return jsonify({"error": f"Unsupported provider '{provider}'"}), 404

    frontend_callback = _frontend_callback_url(None) or session.pop(
        "oauth_return_to", None)

    client = oauth.create_client(provider)

    try:
        token = client.authorize_access_token()
    except MissingClaimError as exc:
        if exc.claim != "nonce":
            # Some other required claim is missing (iss, sub, aud, exp, iat)
            # -- that's a genuinely malformed/untrustworthy token, not the
            # known LinkedIn quirk. Treat it as fatal like any other failure.
            current_app.logger.exception(
                "OAuth callback failed for provider=%s", provider)
            return redirect(f"{frontend_callback}?{urlencode({'error': 'access_denied'})}")

        current_app.logger.warning(
            "Ignoring missing 'nonce' claim in ID token for provider=%s "
            "(known LinkedIn non-compliance); falling back to the access "
            "token already obtained.",
            provider,
        )
        token = client.token
    except Exception:
        current_app.logger.exception(
            "OAuth callback failed for provider=%s", provider)
        return redirect(f"{frontend_callback}?{urlencode({'error': 'access_denied'})}")

    try:
        profile = _fetch_normalized_profile(provider, client, token)
    except Exception:
        current_app.logger.exception(
            "Failed to fetch profile for provider=%s", provider)
        return redirect(f"{frontend_callback}?{urlencode({'error': 'profile_fetch_failed'})}")

    if not profile.get("email"):
        return redirect(f"{frontend_callback}?{urlencode({'error': 'email_not_available'})}")

    user = find_or_create_user(profile)

    tokens = issue_tokens(user)

    response = make_response(
        redirect(f"{frontend_callback}?{urlencode({'authorized': True})}"))

    print("Callback: ", frontend_callback)

    set_access_cookies(response, tokens.get("access_token"))
    set_refresh_cookies(response,  tokens.get("refresh_token"))

    return response


@auth_bp.route('/refresh', methods=['POST'])
@limiter.limit("30 per minute")
@jwt_required(refresh=True)
def refresh_token_cookie():
    """
    Looks for the refresh cookie automatically, validates it,
    and returns a brand new access cookie.
    """
    current_user = get_jwt_identity()
    user = get_user_by_id(current_user)
    response = jsonify({"user": user})

    access_token = create_access_token(identity=current_user)
    set_access_cookies(response, access_token)

    return response, 200


@auth_bp.route("/profile", methods=["GET"])
@jwt_required()
@limiter.limit("60 per minute")
def profile():
    user = get_user_by_id(get_jwt_identity())

    if user is None:
        return jsonify({"error": "User profile not found"}), 400

    # is_admin: whether the frontend may offer course editing (F25, D34)
    return jsonify({**user, "is_admin": is_admin(user["id"])})


@auth_bp.route('/logout', methods=['POST'])
@limiter.limit("20 per minute")
@jwt_required()
def logout():
    """
    Instructs the browser to delete both authentication cookies.
    """
    response = jsonify({"status": "logged_out"})
    unset_jwt_cookies(response)
    return response, 200


def _fetch_normalized_profile(provider: str, client, token: dict) -> dict:
    if provider == "google":
        userinfo = client.userinfo()
        return normalize_google_profile(userinfo)

    if provider == "linkedin":
        userinfo = client.userinfo()
        return normalize_linkedin_profile(userinfo)

    if provider == "github":
        profile_resp = client.get("user", token=token)
        profile_resp.raise_for_status()
        profile = profile_resp.json()

        emails_resp = client.get("user/emails", token=token)
        emails_resp.raise_for_status()
        emails = emails_resp.json()

        return normalize_github_profile(profile, emails)

    raise ValueError(f"Unsupported provider '{provider}'")
