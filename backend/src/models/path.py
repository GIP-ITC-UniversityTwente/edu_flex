from src import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import ARRAY


class Path(db.Model):
    __tablename__ = 'path'

    id = db.Column(db.Integer, primary_key=True)
    difficulty = db.Column(db.String(50), nullable=True)
    duration_hours = db.Column(db.Integer, nullable=True)
    hours_per_week = db.Column(db.Integer, nullable=True)
    learning_path = db.Column(db.JSON, nullable=True)
    milestone_count = db.Column(db.Integer, nullable=True)
    source_title = db.Column(db.String(255), nullable=True)
    target_title = db.Column(db.String(255), nullable=True)
    is_public = db.Column(db.Boolean, default=False, nullable=True)
    sparkline = db.Column(ARRAY(db.Float), default=[], nullable=True)

    current_skills = db.Column(ARRAY(db.String), default=[], nullable=True)
    skills_covered = db.Column(ARRAY(db.String), default=[], nullable=True)
    target_skills = db.Column(ARRAY(db.String), default=[], nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.String, db.ForeignKey('user.id'), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "targetTitle": self.target_title,
            "sourceTitle": self.source_title,
            "difficulty": self.difficulty,
            "durationHours": self.duration_hours,
            "hoursPerWeek": self.hours_per_week,
            "sparkline": self.sparkline,
            "learningPath": self.learning_path,
            "milestoneCount": self.milestone_count,
            "created_at": self.created_at.isoformat(),
            "is_public": self.is_public,
            "author_id": self.user_id,
            "target_skills": self.target_skills,
            "current_skills": self.current_skills,
            "skills_covered": self.skills_covered
        }
