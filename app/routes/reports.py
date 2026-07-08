import os
from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, send_from_directory, current_app
from flask_login import login_required, current_user
from app.extensions import db
from app.models.report import Report
from app.models.prediction import Prediction
from app.models.food_entry import FoodEntry
from app.models.exercise_entry import ExerciseEntry
from app.services.health_analyzer import HealthAnalyzer
from app.services.recommendation import RecommendationEngine
from app.services.pdf_generator import PDFGenerator

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/reports')
@login_required
def index():
    user_reports = Report.query.filter_by(user_id=current_user.id).order_by(Report.generated_at.desc()).all()
    return render_template('reports/index.html', reports=user_reports)


@reports_bp.route('/reports/generate')
@login_required
def generate():
    # 1. Health Analyzer
    analyzer = HealthAnalyzer(current_user)
    
    # Ranges
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    
    # 2. Gather Vitals
    food_records = FoodEntry.query.filter(
        FoodEntry.user_id == current_user.id,
        FoodEntry.logged_at >= today_start
    ).all()
    total_consumed = sum(record.calories * record.quantity for record in food_records)

    exercise_records = ExerciseEntry.query.filter(
        ExerciseEntry.user_id == current_user.id,
        ExerciseEntry.logged_at >= today_start
    ).all()
    predicted_records = Prediction.query.filter(
        Prediction.user_id == current_user.id,
        Prediction.predicted_at >= today_start
    ).all()
    
    total_burned = sum(record.calories_burned for record in exercise_records) + \
                   sum(record.predicted_calories for record in predicted_records)
                   
    # Water & Sleep (Defaults/Inferred)
    water_records = FoodEntry.query.filter(
        FoodEntry.user_id == current_user.id,
        FoodEntry.food_name.ilike('%water%'),
        FoodEntry.logged_at >= today_start
    ).all()
    total_water = sum(record.quantity * 250 for record in water_records)
    water_ml = total_water if total_water > 0 else 1500
    sleep_hours = 7.5
    
    health_score = analyzer.calculate_health_score(total_consumed, total_burned, water_ml, sleep_hours)
    net_calc = analyzer.analyze_net_calories(total_consumed, total_burned)
    
    health_stats = {
        'bmi': analyzer.bmi,
        'bmi_category': analyzer.bmi_category,
        'bmr': analyzer.bmr,
        'tdee': analyzer.tdee,
        'daily_requirement': analyzer.get_daily_calorie_requirement(),
        'total_consumed': round(total_consumed, 1),
        'total_burned': round(total_burned, 1),
        'net_calc': net_calc,
        'health_score': health_score
    }
    
    # 3. Recommendations
    recommender = RecommendationEngine()
    last_pred = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.predicted_at.desc()).first()
    fav_exercise = last_pred.exercise_type if last_pred else "Walking"
    
    workout_recs = recommender.recommend_workouts(fav_exercise, current_user.goal)
    food_recs = recommender.recommend_foods(current_user.goal, analyzer.bmi_category)
    lifestyle_tips = recommender.generate_lifestyle_tips(current_user, water_ml, sleep_hours, steps=8500)
    
    recommendations = {
        'workout_recs': workout_recs,
        'food_recs': food_recs,
        'lifestyle_tips': lifestyle_tips
    }
    
    # 4. Generate Report Document
    filename = f"health_report_{current_user.id}_{int(datetime.utcnow().timestamp())}.pdf"
    file_path = os.path.join(current_app.config['REPORTS_DIR'], filename)
    
    try:
        PDFGenerator.generate_report(
            user=current_user,
            health_stats=health_stats,
            food_history=food_records,
            exercise_history=predicted_records,
            recommendations=recommendations,
            file_path=file_path
        )
        
        # Save metadata to DB
        report_meta = Report(
            user_id=current_user.id,
            filename=filename,
            report_type='Daily'
        )
        db.session.add(report_meta)
        db.session.commit()
        
        # Directly download the newly generated PDF report
        return send_from_directory(
            current_app.config['REPORTS_DIR'],
            filename,
            as_attachment=True
        )
    except Exception as e:
        db.session.rollback()
        flash(f"Error generating report PDF: {str(e)}", "danger")
        return redirect(url_for('reports.index'))


@reports_bp.route('/reports/download/<int:report_id>')
@login_required
def download(report_id):
    report_meta = Report.query.get_or_404(report_id)
    
    # Security check: User can only download their own reports
    if report_meta.user_id != current_user.id and not current_user.is_admin:
        flash("Unauthorized access to report.", "danger")
        return redirect(url_for('reports.index'))
        
    return send_from_directory(
        current_app.config['REPORTS_DIR'],
        report_meta.filename,
        as_attachment=True
    )
