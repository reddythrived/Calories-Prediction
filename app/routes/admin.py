from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import User, Prediction, FoodEntry, Report

admin_bp = Blueprint('admin', __name__)

def admin_required(func):
    """
    Decorator to ensure user is an administrator.
    """
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Access denied. Administrator privileges required.", "danger")
            return redirect(url_for('dashboard.index'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper


@admin_bp.route('/admin')
@login_required
@admin_required
def index():
    # Gather aggregate stats
    total_users = User.query.count()
    total_predictions = Prediction.query.count()
    total_food_logs = FoodEntry.query.count()
    total_reports = Report.query.count()
    
    # User lists
    users = User.query.order_by(User.created_at.desc()).all()
    
    # Detailed stats
    goals_stats = {
        'Weight Loss': User.query.filter_by(goal='Weight Loss').count(),
        'Weight Gain': User.query.filter_by(goal='Weight Gain').count(),
        'Maintain Weight': User.query.filter_by(goal='Maintain Weight').count()
    }
    
    return render_template(
        'admin/index.html',
        total_users=total_users,
        total_predictions=total_predictions,
        total_food_logs=total_food_logs,
        total_reports=total_reports,
        users=users,
        goals_stats=goals_stats
    )


@admin_bp.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    if user_id == current_user.id:
        flash("You cannot delete your own admin account.", "danger")
        return redirect(url_for('admin.index'))
        
    user = User.query.get_or_404(user_id)
    try:
        db.session.delete(user)
        db.session.commit()
        flash(f"User account for {user.name} was successfully deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting user: {str(e)}", "danger")
        
    return redirect(url_for('admin.index'))
