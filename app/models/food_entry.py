from datetime import datetime
from app.extensions import db

class FoodEntry(db.Model):
    __tablename__ = 'food_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    meal_type = db.Column(db.String(20), nullable=False)  # 'Breakfast', 'Lunch', 'Dinner', 'Snacks'
    food_name = db.Column(db.String(100), nullable=False)
    calories = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Float, default=1.0)  # portions / servings
    logged_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'meal_type': self.meal_type,
            'food_name': self.food_name,
            'calories': self.calories,
            'quantity': self.quantity,
            'total_calories': self.calories * self.quantity,
            'logged_at': self.logged_at.strftime('%Y-%m-%d %H:%M:%S')
        }
