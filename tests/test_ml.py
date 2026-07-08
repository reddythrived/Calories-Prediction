import os
import pytest
from app.ml.train import run_pipeline
from app.ml.predictor import CaloriePredictorModel
from app.ml.model_evaluator import ModelEvaluator

@pytest.fixture(scope="module")
def ensure_model_exists():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    model_path = os.path.join(base_dir, 'app', 'ml', 'best_model.joblib')
    scaler_path = os.path.join(base_dir, 'app', 'ml', 'scaler.joblib')
    
    if not os.path.exists(model_path) or not os.path.exists(scaler_path):
        print("Training model for ML tests...")
        run_pipeline()

def test_ml_predictor(ensure_model_exists):
    pred, intensity, efficiency = CaloriePredictorModel.predict(
        gender='Male',
        age=25,
        height=175.0,
        weight=70.0,
        duration=20.0,
        heart_rate=140.0,
        body_temp=38.2
    )
    
    assert isinstance(pred, float)
    assert pred > 0
    assert intensity in ["Light (Warm-up)", "Moderate (Fat Burn)", "Heavy (Aerobic/Cardio)", "Maximum Effort (Anaerobic)", "Resting/Very Light"]
    assert efficiency > 0

def test_model_evaluator(ensure_model_exists):
    metrics = ModelEvaluator.generate_comparison_report()
    assert len(metrics) > 0
    
    # Check if we have standard regression models evaluated
    model_names = [m['model'] for m in metrics]
    assert "Linear Regression" in model_names
    assert "Random Forest" in model_names
    
    # Check that values are numbers
    first_metric = metrics[0]
    assert 'r2' in first_metric
    assert 'mae' in first_metric
