import os
import time
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# Graceful import of XGBoost
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

# Ensure matplotlib style
sns.set_theme(style="whitegrid")

def generate_synthetic_data(data_dir):
    """
    Generates realistic calories prediction data matching the Kaggle exercise/calories datasets.
    Creates ml_data/exercise.csv and ml_data/calories.csv
    """
    os.makedirs(data_dir, exist_ok=True)
    exercise_path = os.path.join(data_dir, 'exercise.csv')
    calories_path = os.path.join(data_dir, 'calories.csv')
    
    if os.path.exists(exercise_path) and os.path.exists(calories_path):
        print("Dataset already exists. Skipping synthetic generation.")
        return

    print("Generating realistic synthetic fitness datasets...")
    np.random.seed(42)
    num_samples = 5000
    
    user_ids = np.arange(10000000, 10000000 + num_samples)
    genders = np.random.choice(['male', 'female'], size=num_samples, p=[0.5, 0.5])
    ages = np.random.randint(15, 75, size=num_samples)
    
    # Height in cm
    heights = np.zeros(num_samples)
    weights = np.zeros(num_samples)
    
    # Correlate height and weight with gender
    for i in range(num_samples):
        if genders[i] == 'male':
            heights[i] = np.random.normal(175, 7)
            weights[i] = np.random.normal(80, 12)
        else:
            heights[i] = np.random.normal(162, 6)
            weights[i] = np.random.normal(62, 10)
            
    heights = np.round(heights, 1)
    weights = np.round(weights, 1)
    
    # Workout Duration in minutes (5 to 30 mins)
    durations = np.random.randint(5, 31, size=num_samples).astype(float)
    
    # Heart Rate (correlates with duration and intensity)
    heart_rates = np.zeros(num_samples)
    for i in range(num_samples):
        # Base HR + intensity multiplier
        heart_rates[i] = np.random.normal(80 + (durations[i] * 2.5), 10)
        # Clip HR to human limits (60 - 200)
        heart_rates[i] = np.clip(heart_rates[i], 60, 200)
    heart_rates = np.round(heart_rates, 1)
    
    # Body Temperature (in Celsius, correlates with duration & HR)
    body_temps = np.zeros(num_samples)
    for i in range(num_samples):
        body_temps[i] = np.random.normal(37.5 + (durations[i] * 0.08), 0.3)
        body_temps[i] = np.clip(body_temps[i], 36.5, 41.5)
    body_temps = np.round(body_temps, 1)
    
    # Calculate Calories Burned using a physiological model
    # Male: (Duration * (0.6309 * HR + 0.1988 * Wt + 0.2017 * Age - 55.0969)) / 4.184
    # Female: (Duration * (0.4472 * HR - 0.1263 * Wt + 0.074 * Age - 20.4022)) / 4.184
    calories = np.zeros(num_samples)
    for i in range(num_samples):
        if genders[i] == 'male':
            c = (durations[i] * (0.6309 * heart_rates[i] + 0.1988 * weights[i] + 0.2017 * ages[i] - 55.0969)) / 4.184
        else:
            c = (durations[i] * (0.4472 * heart_rates[i] - 0.1263 * weights[i] + 0.074 * ages[i] - 20.4022)) / 4.184
        # Add random noise and ensure positive calories
        calories[i] = max(5.0, c + np.random.normal(0, 5))
    calories = np.round(calories, 1)

    # Save files
    df_exercise = pd.DataFrame({
        'User_ID': user_ids,
        'Gender': genders,
        'Age': ages,
        'Height': heights,
        'Weight': weights,
        'Duration': durations,
        'Heart_Rate': heart_rates,
        'Body_Temp': body_temps
    })
    
    df_calories = pd.DataFrame({
        'User_ID': user_ids,
        'Calories': calories
    })
    
    df_exercise.to_csv(exercise_path, index=False)
    df_calories.to_csv(calories_path, index=False)
    print("Synthetic exercise and calories datasets successfully generated.")


def clean_and_prepare_data(exercise_df, calories_df):
    """
    Cleans datasets: drops duplicates, handles missing values, handles outliers.
    Merges datasets on User_ID.
    """
    # Merge datasets
    df = pd.merge(exercise_df, calories_df, on='User_ID')
    
    # Missing Value Handling
    df = df.dropna()
    
    # Duplicate Removal
    df = df.drop_duplicates()
    
    # Outlier Detection (Z-Score method)
    # Remove rows where heart rate or duration is outside 3 standard deviations
    for col in ['Heart_Rate', 'Body_Temp', 'Duration']:
        mean = df[col].mean()
        std = df[col].std()
        df = df[np.abs(df[col] - mean) <= (3 * std)]
        
    # Encoding: Male=1, Female=0
    df['Gender'] = df['Gender'].map({'male': 1, 'female': 0})
    
    # Drop User_ID as it is not a feature
    df = df.drop(columns=['User_ID'])
    return df


def generate_eda_plots(df, plot_dir):
    """
    Creates histograms, boxplots, correlation heatmaps, etc.
    """
    os.makedirs(plot_dir, exist_ok=True)
    
    # 1. Distribution of Calories Burned (Histogram)
    plt.figure(figsize=(8, 5))
    sns.histplot(df['Calories'], kde=True, color='teal')
    plt.title('Distribution of Calories Burned')
    plt.xlabel('Calories')
    plt.ylabel('Frequency')
    plt.savefig(os.path.join(plot_dir, 'calories_dist.png'), dpi=150)
    plt.close()
    
    # 2. Correlation Matrix Heatmap
    plt.figure(figsize=(10, 8))
    corr = df.corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5)
    plt.title('Feature Correlation Matrix')
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'correlation_matrix.png'), dpi=150)
    plt.close()
    
    # 3. Boxplot: Heart Rate vs Calories Burned (binned or scatter)
    plt.figure(figsize=(8, 5))
    sns.scatterplot(x='Heart_Rate', y='Calories', data=df, hue='Gender', alpha=0.7, palette='coolwarm')
    plt.title('Heart Rate vs Calories Burned')
    plt.xlabel('Heart Rate (BPM)')
    plt.ylabel('Calories Burned')
    plt.savefig(os.path.join(plot_dir, 'hr_vs_calories.png'), dpi=150)
    plt.close()
    
    # 4. Boxplot: Duration vs Calories Burned
    plt.figure(figsize=(8, 5))
    sns.scatterplot(x='Duration', y='Calories', data=df, hue='Gender', alpha=0.7, palette='coolwarm')
    plt.title('Workout Duration vs Calories Burned')
    plt.xlabel('Duration (Minutes)')
    plt.ylabel('Calories Burned')
    plt.savefig(os.path.join(plot_dir, 'duration_vs_calories.png'), dpi=150)
    plt.close()


def train_and_evaluate_models(X, y):
    """
    Trains multiple regression models, evaluates metrics, and chooses the best one.
    """
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    models = {
        'Linear Regression': LinearRegression(),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
        'Gradient Boosting': GradientBoostingRegressor(random_state=42)
    }
    
    if XGBOOST_AVAILABLE:
        models['XGBoost'] = xgb.XGBRegressor(n_estimators=100, random_state=42, n_jobs=-1)
        
    results = {}
    best_model_name = None
    best_r2 = -1
    best_model = None
    
    for name, model in models.items():
        print(f"Training {name}...")
        start_time = time.time()
        model.fit(X_train_scaled, y_train)
        train_time = time.time() - start_time
        
        start_time = time.time()
        y_pred = model.predict(X_test_scaled)
        pred_time = time.time() - start_time
        
        # Scoring metrics
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        # Cross validation on full data
        cv_scores = cross_val_score(model, scaler.transform(X), y, cv=5, scoring='r2')
        cv_mean = cv_scores.mean()
        
        results[name] = {
            'MAE': round(mae, 4),
            'MSE': round(mse, 4),
            'RMSE': round(rmse, 4),
            'R2': round(r2, 4),
            'CV_R2': round(cv_mean, 4),
            'TrainTime': round(train_time, 4),
            'PredTime': round(pred_time, 6)
        }
        
        print(f"{name} Results -> R2: {results[name]['R2']}, MAE: {results[name]['MAE']}")
        
        # Select best model based on R2 score
        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name
            best_model = model
            
    print(f"\nBest Model: {best_model_name} with R2: {best_r2}")
    return best_model, scaler, results, best_model_name


def save_feature_importance(model, feature_names, plot_dir):
    """
    Saves a plot showing the feature importances if the model supports it.
    """
    if not hasattr(model, 'feature_importances_'):
        print("Best model does not support feature_importances_ plotting.")
        return
        
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1]
    
    plt.figure(figsize=(8, 5))
    sns.barplot(x=importances[indices], y=[feature_names[i] for i in indices], palette='viridis')
    plt.title('Feature Importances for Calorie Prediction')
    plt.xlabel('Relative Importance')
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'feature_importance.png'), dpi=150)
    plt.close()


def run_pipeline():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    data_dir = os.path.join(base_dir, 'ml_data')
    plot_dir = os.path.join(base_dir, 'app', 'static', 'ml_plots')
    
    # 1. Generate data
    generate_synthetic_data(data_dir)
    
    # 2. Read data
    exercise_df = pd.read_csv(os.path.join(data_dir, 'exercise.csv'))
    calories_df = pd.read_csv(os.path.join(data_dir, 'calories.csv'))
    
    # 3. Clean
    df = clean_and_prepare_data(exercise_df, calories_df)
    
    # 4. EDA
    generate_eda_plots(df, plot_dir)
    
    # 5. Split features and labels
    X = df.drop(columns=['Calories'])
    y = df['Calories']
    feature_names = X.columns.tolist()
    
    # 6. Train and Evaluate
    best_model, scaler, results, best_name = train_and_evaluate_models(X, y)
    
    # 7. Feature Importance
    save_feature_importance(best_model, feature_names, plot_dir)
    
    # 8. Save
    app_ml_dir = os.path.join(base_dir, 'app', 'ml')
    os.makedirs(app_ml_dir, exist_ok=True)
    
    joblib.dump(best_model, os.path.join(app_ml_dir, 'best_model.joblib'))
    joblib.dump(scaler, os.path.join(app_ml_dir, 'scaler.joblib'))
    
    # Save training report details for route access
    report_df = pd.DataFrame(results).T
    report_df.to_csv(os.path.join(app_ml_dir, 'training_report.csv'))
    print("Trained model and scaling artifacts successfully saved.")

if __name__ == '__main__':
    run_pipeline()
