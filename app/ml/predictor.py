import os
import joblib
import numpy as np

class CaloriePredictorModel:
    """
    Singleton-style predictor wrapping the trained machine learning pipeline.
    Implements:
    - Preprocessing (Standard Scaling)
    - Inference
    - Evaluation of Intensity & Workout Efficiency
    """
    _model = None
    _scaler = None

    @classmethod
    def load_model(cls):
        if cls._model is None or cls._scaler is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            model_path = os.path.join(base_dir, 'app', 'ml', 'best_model.joblib')
            scaler_path = os.path.join(base_dir, 'app', 'ml', 'scaler.joblib')
            
            if not os.path.exists(model_path) or not os.path.exists(scaler_path):
                raise FileNotFoundError("Trained ML model or scaler not found. Please run training pipeline first.")
                
            cls._model = joblib.load(model_path)
            cls._scaler = joblib.load(scaler_path)
            
        return cls._model, cls._scaler

    @classmethod
    def predict(cls, gender, age, height, weight, duration, heart_rate, body_temp):
        """
        Runs ML prediction.
        Inputs:
            gender: 'Male', 'Female', or 'Other'
            age: integer
            height: float in cm
            weight: float in kg
            duration: float in minutes
            heart_rate: float BPM
            body_temp: float Celsius
        Returns:
            predicted_calories: float
            workout_intensity: string
            efficiency: float (kcal/min)
        """
        model, scaler = cls.load_model()
        
        # Preprocess gender to numeric
        gender_num = 1 if gender.lower() == 'male' else 0
        
        # Feature array: Gender, Age, Height, Weight, Duration, Heart_Rate, Body_Temp
        features = np.array([[gender_num, age, height, weight, duration, heart_rate, body_temp]])
        features_scaled = scaler.transform(features)
        
        prediction = model.predict(features_scaled)[0]
        prediction = max(1.0, round(float(prediction), 2))
        
        # Calculate Workout Intensity
        # Maximum Heart Rate estimate: 220 - Age
        max_hr = 220.0 - age
        hr_percentage = (heart_rate / max_hr) * 100
        
        if hr_percentage < 50:
            intensity = "Resting/Very Light"
        elif 50 <= hr_percentage < 60:
            intensity = "Light (Warm-up)"
        elif 60 <= hr_percentage < 70:
            intensity = "Moderate (Fat Burn)"
        elif 70 <= hr_percentage < 85:
            intensity = "Heavy (Aerobic/Cardio)"
        else:
            intensity = "Maximum Effort (Anaerobic)"
            
        # Calculate Exercise Efficiency (Calories Burned per minute)
        efficiency = round(prediction / duration, 2) if duration > 0 else 0.0
        
        return prediction, intensity, efficiency
