"""Chat history of logged-in learners (Phase 3 step 4, D30).

A session groups one learner's /generate turns. Each turn stores two
messages: the learner's text and the /generate response (JSON text).
Anonymous requests are not stored. Separate tables, like course_embedding:
the legacy chat_messages table (ChatMessage) is left as it is and no longer
written. Deleting a user deletes their sessions; deleting a session deletes
its messages (ON DELETE CASCADE, and the ORM cascade below).
"""
import uuid
from datetime import datetime, timezone

from src import db

ROLES = ("user", "assistant")


def _now():
    return datetime.now(timezone.utc)


def _uuid_hex():
    return uuid.uuid4().hex


class ChatSession(db.Model):
    __tablename__ = "chat_sessions"

    id = db.Column(db.String(32), primary_key=True, default=_uuid_hex)
    user_id = db.Column(db.String(32), db.ForeignKey("user.id", ondelete="CASCADE"),
                        nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=_now)

    messages = db.relationship("ChatSessionMessage", backref="session", lazy=True,
                               cascade="all, delete-orphan",
                               order_by="ChatSessionMessage.id")


class ChatSessionMessage(db.Model):
    __tablename__ = "chat_session_messages"
    __table_args__ = (
        db.CheckConstraint("role IN ('user', 'assistant')", name="chat_session_messages_role_check"),
    )

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(32), db.ForeignKey("chat_sessions.id", ondelete="CASCADE"),
                           nullable=False, index=True)
    role = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=_now)
