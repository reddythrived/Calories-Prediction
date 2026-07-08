from datetime import datetime
from app.extensions import db

class Prediction(db.Model):
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    exercise_type = db.Column(db.String(50), nullable=False)
    duration = db.Column(db.Float, nullable=False)  # in minutes
    heart_rate = db.Column(db.Float, nullable=False)
    body_temp = db.Column(db.Float, nullable=False)  # in Celsius
    steps = db.Column(db.Integer, default=0)
    distance = db.Column(db.Float, default=0.0)  # in km
    predicted_calories = db.Column(db.Float, nullable=False)
    predicted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'exercise_type': self.exercise_type,
            'duration': self.duration,
            'heart_rate': self.heart_rate,
            'body_temp': self.body_temp,
            'steps': self.steps,
            'distance': self.distance,
            'predicted_calories': self.predicted_calories,
            'predicted_at': self.predicted_at.strftime('%Y-%m-%d %H:%M:%S')
        }
