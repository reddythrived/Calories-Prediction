import os
import pandas as pd
from app.ml.train import generate_eda_plots

class EDAGenerator:
    """
    Handles exploratory data analysis visualization triggers.
    """
    @staticmethod
    def generate_all_plots():
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        data_dir = os.path.join(base_dir, 'ml_data')
        plot_dir = os.path.join(base_dir, 'app', 'static', 'ml_plots')
        
        exercise_path = os.path.join(data_dir, 'exercise.csv')
        calories_path = os.path.join(data_dir, 'calories.csv')
        
        if not os.path.exists(exercise_path) or not os.path.exists(calories_path):
            raise FileNotFoundError("Data files not found. Run model training first to generate them.")
            
        ex_df = pd.read_csv(exercise_path)
        cal_df = pd.read_csv(calories_path)
        
        # Merge and clean
        df = pd.merge(ex_df, cal_df, on='User_ID')
        df['Gender'] = df['Gender'].map({'male': 1, 'female': 0})
        df = df.drop(columns=['User_ID'])
        
        generate_eda_plots(df, plot_dir)
        print("EDA Plots regenerated successfully.")
