from src import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import ARRAY


class Course(db.Model):
    __tablename__ = 'course'

    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), nullable=True)
    internal_id = db.Column(db.String(20), nullable=True)
    title = db.Column(db.String(255), nullable=True)
    credits = db.Column(db.String(20), nullable=True)
    content = db.Column(db.Text, nullable=False)
    aim = db.Column(db.Text, nullable=True)
    organization = db.Column(db.String(255), nullable=True)

    url = db.Column(db.String(255), nullable=True)
    is_public = db.Column(db.Boolean, default=False, nullable=True)

    skills_gained = db.Column(ARRAY(db.String(200)), default=[], nullable=True)
    prerequisite_skills = db.Column(
        ARRAY(db.String(200)), default=[], nullable=True)
    learning_outcomes = db.Column(db.JSON, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.String, db.ForeignKey('user.id'), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "course_code": self.course_code,
            "internal_id": self.internal_id,
            "title": self.title,
            "credits": self.credits,
            "content": self.content,
            "aim": self.aim,
            "skills_gained": self.skills_gained,
            "prerequisite_skills": self.prerequisite_skills,
            "created_at": self.created_at.isoformat(),
            "url": self.url,
            "is_public": self.is_public,
            "author_id": self.user_id,
            "organization": self.organization,
            "learning_outcomes": self.learning_outcomes
        }
