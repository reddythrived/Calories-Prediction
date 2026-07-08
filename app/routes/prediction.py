from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.prediction import Prediction
from app.ml.predictor import CaloriePredictorModel
from app.services.dsa_structures import merge_sort_by_key, RequestQueue

prediction_bp = Blueprint('prediction', __name__)

# Enforce a Queue structure to simulate handling of high-concurrency background ML prediction requests
prediction_queue = RequestQueue()

@prediction_bp.route('/predict', methods=['GET', 'POST'])
@login_required
def form():
    if request.method == 'POST':
        exercise_type = request.form.get('exercise_type')
        duration = request.form.get('duration')
        heart_rate = request.form.get('heart_rate')
        body_temp = request.form.get('body_temp')
        steps = request.form.get('steps') or '0'
        distance = request.form.get('distance') or '0.0'
        
        # Validation
        if not exercise_type or not duration or not heart_rate or not body_temp:
            flash("Please fill in all the required fields.", "danger")
            return redirect(url_for('prediction.form'))
            
        try:
            # Create prediction data package
            data = {
                'gender': current_user.gender,
                'age': current_user.age,
                'height': current_user.height,
                'weight': current_user.weight,
                'duration': float(duration),
                'heart_rate': float(heart_rate),
                'body_temp': float(body_temp),
                'steps': int(steps),
                'distance': float(distance),
                'exercise_type': exercise_type
            }
            
            # Enqueue request (Queue DSA)
            prediction_queue.enqueue(data)
            
            # Dequeue to simulate real-time request processing
            req = prediction_queue.dequeue()
            
            # Run ML Predictor
            predicted_cals, intensity, efficiency = CaloriePredictorModel.predict(
                gender=req['gender'],
                age=req['age'],
                height=req['height'],
                weight=req['weight'],
                duration=req['duration'],
                heart_rate=req['heart_rate'],
                body_temp=req['body_temp']
            )
            
            # Save to Database
            record = Prediction(
                user_id=current_user.id,
                exercise_type=req['exercise_type'],
                duration=req['duration'],
                heart_rate=req['heart_rate'],
                body_temp=req['body_temp'],
                steps=req['steps'],
                distance=req['distance'],
                predicted_calories=predicted_cals
            )
            db.session.add(record)
            db.session.commit()
            
            # Redirect to result
            return render_template('prediction/result.html', 
                                   result=record, 
                                   intensity=intensity, 
                                   efficiency=efficiency)
        except Exception as e:
            db.session.rollback()
            flash(f"Prediction failed: {str(e)}", "danger")
            return redirect(url_for('prediction.form'))
            
    return render_template('prediction/form.html')


@prediction_bp.route('/prediction/history')
@login_required
def history():
    # Search and sort query params
    search_q = request.args.get('search', '')
    sort_by = request.args.get('sort_by', 'date')  # 'date', 'calories', 'duration'
    sort_order = request.args.get('order', 'desc')  # 'asc', 'desc'
    
    # Query database
    query = Prediction.query.filter_by(user_id=current_user.id)
    
    # Simple search filter: Exercise Type (SQL Injection protected via SQLAlchemy parameterization)
    if search_q:
        query = query.filter(Prediction.exercise_type.ilike(f'%{search_q}%'))
        
    records = [record.to_dict() for record in query.all()]
    
    # Sort history using Merge Sort (DSA requirement)
    # Map sorting key
    sort_key_map = {
        'date': 'predicted_at',
        'calories': 'predicted_calories',
        'duration': 'duration'
    }
    
    key = sort_key_map.get(sort_by, 'predicted_at')
    reverse = True if sort_order == 'desc' else False
    
    sorted_records = merge_sort_by_key(records, key, reverse)
    
    return render_template('prediction/history.html', 
                           records=sorted_records, 
                           search=search_q, 
                           sort_by=sort_by, 
                           order=sort_order)


@prediction_bp.route('/prediction/undo', methods=['POST'])
@login_required
def undo_prediction():
    """
    Remove the last logged prediction using Stack-like logical rollback.
    """
    last_record = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.predicted_at.desc()).first()
    if last_record:
        try:
            db.session.delete(last_record)
            db.session.commit()
            flash("Last exercise prediction record successfully undone.", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Could not undo record: {str(e)}", "danger")
    else:
        flash("No recent prediction records found to undo.", "warning")
        
    return redirect(url_for('prediction.history'))
