from datetime import datetime

from pgvector.sqlalchemy import Vector

from src import db


class CourseEmbedding(db.Model):
    """One vector per course for retrieval (Phase 2, D17; see src/agent/course_vectors.py).

    A separate table, not a column on `course`, because the app's database user
    can create tables but does not own `course`. `model` and `text_sha` (sha256
    of the embedded text) show when a row is stale after a course edit or a
    model change.
    """
    __tablename__ = 'course_embedding'

    course_id = db.Column(db.Integer, db.ForeignKey('course.id', ondelete='CASCADE'),
                          primary_key=True)
    model = db.Column(db.String(100), nullable=False)
    text_sha = db.Column(db.String(64), nullable=False)
    embedding = db.Column(Vector(384), nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)
