from flask_jwt_extended import (
    create_access_token,
    create_refresh_token
)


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
