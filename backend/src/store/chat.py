"""Chat history store (Phase 3 step 4, D30): sessions of /generate turns per user.

Every function takes the user id and only ever sees that user's sessions; a
session of another user is treated as not found. The caller commits nothing:
save_turn and delete_session commit themselves.
"""
import json
import re

from sqlalchemy import func

from src import db
from src.models.chat import ChatSession, ChatSessionMessage, _now

TITLE_CHARS = 200
SESSION_ID = re.compile(r"^[0-9a-f]{32}$")


def is_session_id(value) -> bool:
    """True for a string shaped like a session id (32 lower-case hex characters)."""
    return isinstance(value, str) and bool(SESSION_ID.match(value))


def session_title(profile_title: str | None, description: str) -> str:
    """The profile title from the model, else the start of the learner's text."""
    title = " ".join((profile_title or "").split()) or " ".join(description.split())
    return title if len(title) <= TITLE_CHARS else title[:TITLE_CHARS - 3] + "..."


def find_session(user_id: str, session_id: str) -> ChatSession | None:
    if not is_session_id(session_id):
        return None
    return ChatSession.query.filter_by(id=session_id, user_id=user_id).first()


def save_turn(user_id: str, session: ChatSession | None, description: str, response: dict,
              title: str) -> str:
    """Store one /generate turn (learner text, then the response) and return the session id.

    With session None a new session is started with `title`.
    """
    if session is None:
        session = ChatSession(user_id=user_id, title=title[:TITLE_CHARS])
        db.session.add(session)
    now = _now()
    session.messages.append(ChatSessionMessage(role="user", content=description, created_at=now))
    session.messages.append(ChatSessionMessage(role="assistant", content=json.dumps(response),
                                               created_at=now))
    session.updated_at = now
    db.session.commit()
    return session.id


def list_sessions(user_id: str) -> list[dict]:
    """The user's sessions, most recently used first, with their number of turns."""
    counts = (db.session.query(ChatSessionMessage.session_id, func.count(ChatSessionMessage.id))
              .join(ChatSession).filter(ChatSession.user_id == user_id)
              .filter(ChatSessionMessage.role == "user")
              .group_by(ChatSessionMessage.session_id).all())
    turns = dict(counts)
    rows = (ChatSession.query.filter_by(user_id=user_id)
            .order_by(ChatSession.updated_at.desc(), ChatSession.id).all())
    return [dict(_summary(s), turns=turns.get(s.id, 0)) for s in rows]


def get_session(user_id: str, session_id: str) -> dict | None:
    """One session with its messages in order; assistant content as the parsed response."""
    session = find_session(user_id, session_id)
    if session is None:
        return None
    messages = [{"role": m.role,
                 "content": json.loads(m.content) if m.role == "assistant" else m.content,
                 "created_at": m.created_at.isoformat()}
                for m in session.messages]
    return dict(_summary(session), messages=messages)


def delete_session(user_id: str, session_id: str) -> bool:
    """Delete one session and its messages; False when the user has no such session."""
    session = find_session(user_id, session_id)
    if session is None:
        return False
    db.session.delete(session)
    db.session.commit()
    return True


def _summary(session: ChatSession) -> dict:
    return {"id": session.id, "title": session.title,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat()}
