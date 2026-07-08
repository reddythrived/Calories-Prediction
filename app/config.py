import os

class Config:
    # Set SECRET_KEY as a Secret in HuggingFace Space → Settings → Variables and secrets
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-fallback-change-in-production-hf')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///calorie_app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Custom paths
    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    REPORTS_DIR = os.path.join(BASE_DIR, 'reports')
    ML_MODEL_PATH = os.path.join(BASE_DIR, 'app', 'ml', 'best_model.joblib')
    ML_SCALER_PATH = os.path.join(BASE_DIR, 'app', 'ml', 'scaler.joblib')
    
    # Create reports directory if it doesn't exist
    os.makedirs(REPORTS_DIR, exist_ok=True)
