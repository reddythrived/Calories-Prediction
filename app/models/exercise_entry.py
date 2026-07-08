from datetime import datetime
from app.extensions import db

class ExerciseEntry(db.Model):
    __tablename__ = 'exercise_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    exercise_type = db.Column(db.String(50), nullable=False)
    duration = db.Column(db.Float, nullable=False)  # in minutes
    calories_burned = db.Column(db.Float, nullable=False)
    logged_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'exercise_type': self.exercise_type,
            'duration': self.duration,
            'calories_burned': self.calories_burned,
            'logged_at': self.logged_at.strftime('%Y-%m-%d %H:%M:%S')
        }
