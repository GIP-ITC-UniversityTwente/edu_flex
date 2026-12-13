from sqlalchemy.exc import IntegrityError

from src import db
from src.models import AdminUser, User, LinkedIdentity, VerifiedEmailLink


def _apply_profile(user: User, profile: dict) -> None:
    """Fill in blanks and keep the most recently seen name/avatar, without
    ever overwriting the account's email based on an unverified profile."""
    if profile.get("name"):
        user.name = profile["name"]
    if profile.get("avatar_url"):
        user.avatar_url = profile["avatar_url"]
    if not user.email and profile.get("email"):
        user.email = profile["email"]


def _upsert_verified_email_link(email: str, user_id: str) -> None:
    link = db.session.get(VerifiedEmailLink, email)
    if link is None:
        db.session.add(VerifiedEmailLink(email=email, user_id=user_id))
    else:
        link.user_id = user_id


def get_user_by_id(user_id: str) -> dict | None:
    user = db.session.get(User, user_id)
    return user.to_dict() if user else None


def is_admin(user_id: str | None) -> bool:
    """True if the user may change the course catalogue (F25)."""
    return bool(user_id) and db.session.get(AdminUser, user_id) is not None


def get_user_by_email(email: str) -> dict | None:
    user = db.session.get(User, email)
    return user.to_dict() if user else None


def get_user_obj_by_email(email: str) -> User | None:
    objs = User.query.filter_by(email=email)
    if objs.count() > 0:
        return objs.first()


def create_user(
    email: str, password: str,
    name: str = None, avatar_url: str = None
) -> User | None:
    user = User(
        email=email, password=password,
        name=name, avatar_url=avatar_url
    )
    try:
        db.session.add(user)
        db.session.commit()
    except Exception as e:
        raise Exception("Error creating user : " + {str(e)})
    return user


def find_or_create_user(profile: dict) -> dict:
    """
    profile is the dict produced by normalize_google_profile /
    normalize_github_profile / normalize_linkedin_profile, and must include:
    provider, provider_user_id, email, email_verified, name, avatar_url.
    """
    return _find_or_create_user(profile, _retry=True)


def _find_or_create_user(profile: dict, *, _retry: bool) -> dict:
    provider = profile["provider"]
    provider_user_id = profile["provider_user_id"]
    email = profile.get("email")
    email_verified = bool(profile.get("email_verified")) and bool(email)

    # 1) We've seen this exact provider identity before -> same account.
    identity = db.session.get(LinkedIdentity, (provider, provider_user_id))
    if identity is not None:
        user = identity.user
        _apply_profile(user, profile)
        if email_verified:
            _upsert_verified_email_link(email, user.id)
        db.session.commit()
        return user.to_dict()

    # 2) New provider identity. If it comes with a verified email that
    #    matches an existing account, attach to that account instead of
    #    creating a duplicate.
    user = None
    if email_verified:
        link = db.session.get(VerifiedEmailLink, email)
        if link is not None:
            user = db.session.get(User, link.user_id)

    # 3) Otherwise, brand new account.
    created_new_user = user is None
    if created_new_user:
        user = User(email=email)
        db.session.add(user)
        db.session.flush()  # assigns user.id so the FK below has something to point at

    _apply_profile(user, profile)
    db.session.add(
        LinkedIdentity(
            provider=provider,
            provider_user_id=provider_user_id,
            user_id=user.id,
            email_at_link_time=email,
        )
    )
    if email_verified:
        _upsert_verified_email_link(email, user.id)

    try:
        db.session.commit()
    except IntegrityError:
        # Two requests raced to link the same provider identity or the same
        # verified email at once; the loser retries once against whatever
        # the winner committed.
        db.session.rollback()
        if not _retry:
            raise
        return _find_or_create_user(profile, _retry=False)

    return user.to_dict()
