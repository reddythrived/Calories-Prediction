from datetime import datetime, timedelta, time
from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from app.models import Prediction, FoodEntry
from app.ml.model_evaluator import ModelEvaluator

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/analytics')
@login_required
def index():
    # Read ML comparison metrics
    comparison_data = ModelEvaluator.generate_comparison_report()
    
    # Pre-extract lists for Chart.js to avoid Jinja 'do' extension requirement
    models = [row['model'] for row in comparison_data]
    r2_scores = [row['r2'] for row in comparison_data]
    cv_scores = [row['cv_r2'] for row in comparison_data]
    
    return render_template(
        'analytics/index.html', 
        model_comparison=comparison_data,
        models=models,
        r2_scores=r2_scores,
        cv_scores=cv_scores
    )


@analytics_bp.route('/api/charts/calories-trend')
@login_required
def calories_trend_api():
    """
    JSON API for Calories Consumed vs Burned over the last 7 days.
    """
    labels = []
    consumed_data = []
    burned_data = []
    
    today = datetime.utcnow().date()
    
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_str = day.strftime('%b %d')
        labels.append(day_str)
        
        # Start and end datetimes for query
        start_dt = datetime.combine(day, time.min)
        end_dt = datetime.combine(day, time.max)
        
        # Consumed
        foods = FoodEntry.query.filter(
            FoodEntry.user_id == current_user.id,
            FoodEntry.logged_at >= start_dt,
            FoodEntry.logged_at <= end_dt
        ).all()
        day_consumed = sum(f.calories * f.quantity for f in foods)
        consumed_data.append(round(day_consumed, 1))
        
        # Burned (from predictions)
        preds = Prediction.query.filter(
            Prediction.user_id == current_user.id,
            Prediction.predicted_at >= start_dt,
            Prediction.predicted_at <= end_dt
        ).all()
        day_burned = sum(p.predicted_calories for p in preds)
        # Note: If no workouts logged, let's show 0
        burned_data.append(round(day_burned, 1))
        
    return jsonify({
        'labels': labels,
        'consumed': consumed_data,
        'burned': burned_data
    })


@analytics_bp.route('/api/charts/macros')
@login_required
def macros_api():
    """
    JSON API for average macro distribution (Carbs, Protein, Fat) from logged foods.
    """
    foods = FoodEntry.query.filter_by(user_id=current_user.id).all()
    
    total_cals = sum(f.calories * f.quantity for f in foods)
    if total_cals == 0:
        # Defaults
        return jsonify({
            'labels': ['Carbs', 'Protein', 'Fat'],
            'percentages': [50, 25, 25]
        })
        
    # We can infer macronutrient ratio based on categories for absolute visual realism
    # Or query from FoodDatabase lookup
    from app.services.food_database import FoodDatabase
    food_db = FoodDatabase()
    
    carbs_g = 0
    protein_g = 0
    fat_g = 0
    
    for f in foods:
        info = food_db.lookup_food_o1(f.food_name)
        if info:
            carbs_g += info.get('carbs', 10) * f.quantity
            protein_g += info.get('protein', 5) * f.quantity
            fat_g += info.get('fat', 2) * f.quantity
        else:
            # General defaults
            carbs_g += 15 * f.quantity
            protein_g += 10 * f.quantity
            fat_g += 5 * f.quantity
            
    total_g = carbs_g + protein_g + fat_g
    if total_g == 0:
        return jsonify({
            'labels': ['Carbs', 'Protein', 'Fat'],
            'percentages': [50, 25, 25]
        })
        
    return jsonify({
        'labels': ['Carbs', 'Protein', 'Fat'],
        'percentages': [
            round((carbs_g / total_g) * 100, 1),
            round((protein_g / total_g) * 100, 1),
            round((fat_g / total_g) * 100, 1)
        ]
    })
