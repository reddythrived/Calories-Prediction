from datetime import datetime
from app.extensions import db

class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    report_type = db.Column(db.String(20), default='Daily')  # 'Daily', 'Weekly', 'Monthly'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'filename': self.filename,
            'generated_at': self.generated_at.strftime('%Y-%m-%d %H:%M:%S'),
            'report_type': self.report_type
        }
