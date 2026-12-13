from datetime import datetime, timezone

from sqlalchemy.dialects.postgresql import ARRAY

from src import db


class PathProgress(db.Model):
    """The courses a saved path's owner has finished (D38).

    A separate table, like admin_user and course_embedding, because the app's
    database user can create tables but does not own `path` (D18). One row per
    path, written only by the path's owner; no row means nothing ticked.
    Deleting the path deletes its row. Courses are named by their title on the
    path (the `label` in `path.learning_path`), in path order.
    """
    __tablename__ = 'path_progress'

    path_id = db.Column(db.Integer, db.ForeignKey('path.id', ondelete='CASCADE'), primary_key=True)
    completed_courses = db.Column(ARRAY(db.String), nullable=False, default=list)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)
