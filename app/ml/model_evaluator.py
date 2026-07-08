import os
import pandas as pd

class ModelEvaluator:
    """
    ModelEvaluator reads and formats evaluation metrics for regression models
    (MAE, MSE, RMSE, R2, Cross-Validation, and training/prediction times).
    """
    @staticmethod
    def get_evaluation_metrics():
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        report_path = os.path.join(base_dir, 'app', 'ml', 'training_report.csv')
        
        if not os.path.exists(report_path):
            return {}
            
        try:
            df = pd.read_csv(report_path, index_col=0)
            return df.to_dict(orient='index')
        except Exception as e:
            print(f"Error reading model evaluation report: {str(e)}")
            return {}
            
    @staticmethod
    def generate_comparison_report():
        metrics = ModelEvaluator.get_evaluation_metrics()
        report = []
        for model_name, score_dict in metrics.items():
            report.append({
                'model': model_name,
                'mae': score_dict.get('MAE'),
                'mse': score_dict.get('MSE'),
                'rmse': score_dict.get('RMSE'),
                'r2': score_dict.get('R2'),
                'cv_r2': score_dict.get('CV_R2'),
                'train_time': score_dict.get('TrainTime'),
                'pred_time': score_dict.get('PredTime')
            })
        return report
