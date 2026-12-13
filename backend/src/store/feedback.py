"""Feedback on generated paths (D39). The caller commits."""
import secrets

from src import db
from src.models.feedback import PathFeedback


def create_feedback(**fields) -> str:
    """Store new feedback and return its id (random, so it cannot be guessed)."""
    feedback_id = secrets.token_hex(16)
    db.session.add(PathFeedback(id=feedback_id, **fields))
    return feedback_id


def update_feedback(feedback_id: str, rating: int, reason: str | None) -> PathFeedback | None:
    """Change the rating and reason; None when there is no such feedback."""
    row = db.session.get(PathFeedback, feedback_id)
    if row is not None:
        row.rating = rating
        row.reason = reason
    return row
