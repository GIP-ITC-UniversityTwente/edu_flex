from datetime import datetime, timezone

from src import db


class AdminUser(db.Model):
    """Users who may change the course catalogue (F25).

    A separate table, like course_embedding and course_level, because the app's
    database user can create tables but does not own `user`. A row grants the
    role; no row means a normal user. Granted with `python -m scripts.set_admin`.
    """
    __tablename__ = 'admin_user'

    user_id = db.Column(db.String(32), db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    granted_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
