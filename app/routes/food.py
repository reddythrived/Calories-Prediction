from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.food_entry import FoodEntry
from app.services.food_database import FoodDatabase

food_bp = Blueprint('food', __name__)
food_db = FoodDatabase()

@food_bp.route('/food/tracker', methods=['GET', 'POST'])
@login_required
def tracker():
    if request.method == 'POST':
        meal_type = request.form.get('meal_type')
        food_names = request.form.getlist('food_names[]')
        quantities = request.form.getlist('quantities[]')
        
        if not meal_type or not food_names:
            flash("Meal type and food items are required.", "danger")
            return redirect(url_for('food.tracker'))
            
        logged_items = []
        try:
            for name, qty in zip(food_names, quantities):
                name_clean = name.strip()
                if not name_clean:
                    continue
                try:
                    qty_val = float(qty)
                except ValueError:
                    qty_val = 1.0
                
                # Predict or fetch calories
                calories = food_db.predict_food_calories(name_clean)
                
                # Create Food Entry
                entry = FoodEntry(
                    user_id=current_user.id,
                    meal_type=meal_type,
                    food_name=name_clean.title(),
                    calories=calories,
                    quantity=qty_val
                )
                db.session.add(entry)
                logged_items.append(f"{qty_val} serving(s) of {name_clean.title()}")
                
            if logged_items:
                db.session.commit()
                flash(f"Successfully logged meal items: {', '.join(logged_items)}.", "success")
            else:
                flash("No valid food items were entered.", "warning")
        except Exception as e:
            db.session.rollback()
            flash(f"Error logging meal: {str(e)}", "danger")
            
        return redirect(url_for('food.tracker'))
        
    # Get all foods sorted using BST inorder traversal
    all_foods = food_db.get_all_foods_sorted()
    
    # Get today's logs for display
    from datetime import datetime, timedelta
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_logs = FoodEntry.query.filter(
        FoodEntry.user_id == current_user.id,
        FoodEntry.logged_at >= today_start
    ).all()
    
    # Summarize calories by meal type
    meal_summary = {'Breakfast': 0, 'Lunch': 0, 'Dinner': 0, 'Snacks': 0}
    total_consumed = 0
    for log in today_logs:
        meal_summary[log.meal_type] += log.calories * log.quantity
        total_consumed += log.calories * log.quantity
        
    return render_template('food/tracker.html', 
                           foods=all_foods, 
                           today_logs=today_logs,
                           meal_summary=meal_summary,
                           total_consumed=round(total_consumed, 1))


@food_bp.route('/food/search')
@login_required
def search():
    """
    Search endpoint returned as JSON for autocomplete UI search.
    Time Complexity: O(log N) prefix search on the BST.
    """
    q = request.args.get('q', '')
    if not q:
        return jsonify([])
        
    # BST search
    results = food_db.search_food_bst(q)
    # Return top 10 matches
    return jsonify(results[:10])


@food_bp.route('/food/history')
@login_required
def history():
    records = FoodEntry.query.filter_by(user_id=current_user.id).order_by(FoodEntry.logged_at.desc()).all()
    return render_template('food/history.html', records=records)


@food_bp.route('/food/undo', methods=['POST'])
@login_required
def undo():
    """
    Simulates LIFO Stack Pop operation to delete the last logged food entry.
    """
    last_log = FoodEntry.query.filter_by(user_id=current_user.id).order_by(FoodEntry.logged_at.desc()).first()
    if last_log:
        try:
            food_name = last_log.food_name
            db.session.delete(last_log)
            db.session.commit()
            flash(f"Removed last logged food item: {food_name}", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error undoing food entry: {str(e)}", "danger")
    else:
        flash("No recent food entries to undo.", "warning")
        
    return redirect(url_for('food.tracker'))
