from src import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import ARRAY


class Profile(db.Model):
    __tablename__ = 'profile'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(255), nullable=True)
    is_public = db.Column(db.Boolean, default=False, nullable=True)

    skills = db.Column(ARRAY(db.String(200)), default=[], nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.String, db.ForeignKey('user.id'), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "skills": self.skills,
            "created_at": self.created_at.isoformat(),
            "is_public": self.is_public,
            "author_id": self.user_id,
        }
