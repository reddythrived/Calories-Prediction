import os
from app import create_app, db
from app.ml.train import run_pipeline

app = create_app()

def check_and_train_model():
    """
    Checks if model and database exist; if not, triggers initialization automatically.
    """
    with app.app_context():
        # 1. Initialize SQLite Database if it doesn't exist
        db_path = os.path.join(app.instance_path, 'calorie_app.db')
        if not os.path.exists(db_path):
            print("Database not found. Creating database tables...")
            db.create_all()
            print("Database tables created successfully!")

        # 2. Train ML Model if joblib binaries are missing
        model_path = app.config['ML_MODEL_PATH']
        scaler_path = app.config['ML_SCALER_PATH']
        if not os.path.exists(model_path) or not os.path.exists(scaler_path):
            print("Machine Learning model files not found. Auto-training regressor models...")
            try:
                run_pipeline()
                print("Model auto-training completed successfully!")
            except Exception as e:
                print(f"Auto-training failed: {str(e)}")

# Run at module level so Gunicorn (and __main__) both trigger initialization
check_and_train_model()

if __name__ == '__main__':
    app.run(debug=False, port=5000)

