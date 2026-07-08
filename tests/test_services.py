import pytest
from app.services.dsa_structures import UndoStack, RequestQueue, FoodBST, WorkoutGraph, merge_sort_by_key
from app.services.health_analyzer import BMICalculator, BMRCalculator, TDEECalculator

def test_undo_stack():
    stack = UndoStack()
    assert stack.is_empty() is True
    
    stack.push("log_1")
    stack.push("log_2")
    
    assert stack.size() == 2
    assert stack.peek() == "log_2"
    
    popped = stack.pop()
    assert popped == "log_2"
    assert stack.size() == 1
    assert stack.pop() == "log_1"
    assert stack.is_empty() is True

def test_request_queue():
    queue = RequestQueue()
    assert queue.is_empty() is True
    
    queue.enqueue("req_1")
    queue.enqueue("req_2")
    
    assert queue.size() == 2
    assert queue.dequeue() == "req_1"
    assert queue.dequeue() == "req_2"
    assert queue.is_empty() is True

def test_food_bst():
    bst = FoodBST()
    bst.insert("Apple", {"calories": 52})
    bst.insert("Banana", {"calories": 89})
    bst.insert("Avocado", {"calories": 160})
    
    # Direct search
    assert bst.search("Apple") == {"calories": 52}
    assert bst.search("Banana") == {"calories": 89}
    assert bst.search("Pear") is None
    
    # Prefix search
    prefix_matches = bst.search_prefix("Av")
    assert len(prefix_matches) == 1
    assert prefix_matches[0]['name'] == "avocado"

def test_workout_graph():
    graph = WorkoutGraph()
    graph.add_vertex("Walking")
    graph.add_vertex("Running")
    graph.add_edge("Walking", "Running", 1.5)
    
    neighbors = graph.get_neighbors("Walking")
    assert len(neighbors) == 1
    assert neighbors[0][0] == "Running"
    
    recs = graph.recommend_workouts("Walking", depth=1)
    assert len(recs) == 1
    assert recs[0]['workout'] == "Running"

def test_merge_sort():
    records = [
        {'name': 'C', 'val': 10},
        {'name': 'A', 'val': 50},
        {'name': 'B', 'val': 20}
    ]
    sorted_recs = merge_sort_by_key(records, 'val')
    assert sorted_recs[0]['name'] == 'C'
    assert sorted_recs[1]['name'] == 'B'
    assert sorted_recs[2]['name'] == 'A'

def test_health_calculators():
    # BMI
    bmi, cat = BMICalculator.calculate(70.0, 175.0)
    assert bmi == 22.86
    assert cat == "Normal weight"
    
    # BMR Male
    bmr_m = BMRCalculator.calculate(70.0, 175.0, 25, "Male")
    # 88.362 + (13.397 * 70) + (4.799 * 175) - (5.677 * 25)
    # = 88.362 + 937.79 + 839.825 - 141.925 = 1724.052
    assert bmr_m == 1724.05
    
    # TDEE
    tdee = TDEECalculator.calculate(1700.0, 'Moderate')
    assert tdee == 2635.0
