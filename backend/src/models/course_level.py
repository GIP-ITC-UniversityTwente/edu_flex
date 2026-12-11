from datetime import datetime

from src import db

LEVELS = ("beginner", "intermediate", "advanced")


class CourseLevel(db.Model):
    """Difficulty level of a course for level-aware selection (D21).

    A separate table, like course_embedding, because the app's database user can
    create tables but does not own `course`. `source` says where the level came
    from (e.g. "llm-reviewed" for the owner-reviewed eval labels); `text_sha`
    (sha256 of the course fields it was judged from) shows when a row is stale
    after a course edit.
    """
    __tablename__ = 'course_level'
    __table_args__ = (
        db.CheckConstraint("level IN ('beginner', 'intermediate', 'advanced')",
                           name='course_level_level_check'),
    )

    course_id = db.Column(db.Integer, db.ForeignKey('course.id', ondelete='CASCADE'),
                          primary_key=True)
    level = db.Column(db.String(20), nullable=False)
    source = db.Column(db.String(40), nullable=False)
    text_sha = db.Column(db.String(64), nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)
