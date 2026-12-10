from src import db
import uuid
from datetime import datetime, timezone


def _uuid_hex() -> str:
    return uuid.uuid4().hex


class User(db.Model):
    __tablename__ = 'user'

    id = db.Column(db.String(32), primary_key=True, default=_uuid_hex)
    email = db.Column(db.String, unique=True, nullable=False)
    name = db.Column(db.String)
    avatar_url = db.Column(db.String)

    password = db.Column(db.String, nullable=True)

    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    courses = db.relationship(
        'Course', backref='course', lazy=True, cascade="all, delete-orphan")

    identities = db.relationship(
        "LinkedIdentity", backref="user", cascade="all, delete-orphan", lazy="joined"
    )

    def to_dict(self):
        return {"id": self.id, "email": self.email, "name": self.name, "avatar_url": self.avatar_url}


class LinkedIdentity(db.Model):
    __tablename__ = 'linked_identities'

    provider = db.Column(db.String(32), primary_key=True)
    provider_user_id = db.Column(db.String(255), primary_key=True)
    user_id = db.Column(db.String(32), db.ForeignKey(
        "user.id"), nullable=False, index=True)
    email_at_link_time = db.Column(db.String(255))
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc))


class VerifiedEmailLink(db.Model):
    """
    email -> user_id, but ONLY for emails a provider has actually verified.
    This table is the DB-level equivalent of the account-linking rule: a new
    provider identity is only attached to an existing account when its
    (verified) email matches a row here. The primary key on email is what
    makes "one verified email, one account" an actual database guarantee
    instead of just application logic that could be bypassed by a bug
    elsewhere.
    """

    __tablename__ = "verified_email_links"

    email = db.Column(db.String(255), primary_key=True)
    user_id = db.Column(db.String(32), db.ForeignKey(
        "user.id"), nullable=False, index=True)
