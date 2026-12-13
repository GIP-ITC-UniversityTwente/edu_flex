from datetime import datetime, timezone

from sqlalchemy.dialects.postgresql import ARRAY

from src import db


class PathFeedback(db.Model):
    """A thumbs up or down on a generated path, with an optional reason (D39).

    Tied to the path's generation by `trace_id` (the OpenTelemetry trace of
    the /generate or /generate/refine call), so feedback can be joined to
    traces and used as a quality signal next to the eval suite. Anyone may
    give it, logged in or not; `user_id` is kept when there is one. The id
    is a random hex string: whoever holds it (the browser that sent the
    feedback) may change it. The snapshot fields are what the browser said
    it rated (untrusted); `learner_text` is stored only when TRACE_CONTENT
    is on, like learner text in traces. A new table: the app's database user
    owns no existing table (D18).
    """
    __tablename__ = 'path_feedback'
    __table_args__ = (
        db.CheckConstraint("rating IN (-1, 1)", name="path_feedback_rating_check"),
    )

    id = db.Column(db.String(32), primary_key=True)
    trace_id = db.Column(db.String(32), nullable=True, index=True)
    rating = db.Column(db.SmallInteger, nullable=False)
    reason = db.Column(db.Text, nullable=True)
    target_title = db.Column(db.String(300), nullable=True)
    course_titles = db.Column(ARRAY(db.String), nullable=False, default=list)
    learner_text = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.String(32), db.ForeignKey('user.id', ondelete='SET NULL'), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)
