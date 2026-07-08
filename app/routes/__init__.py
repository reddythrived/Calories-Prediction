from app.routes.auth import auth_bp
from app.routes.dashboard import dashboard_bp
from app.routes.prediction import prediction_bp
from app.routes.food import food_bp
from app.routes.analytics import analytics_bp
from app.routes.reports import reports_bp
from app.routes.admin import admin_bp

__all__ = [
    'auth_bp',
    'dashboard_bp',
    'prediction_bp',
    'food_bp',
    'analytics_bp',
    'reports_bp',
    'admin_bp'
]
