from app.services.dsa_structures import WorkoutGraph

class RecommendationEngine:
    """
    RecommendationEngine provides smart workout, food, and lifestyle recommendations.
    Uses:
    - WorkoutGraph (Graph DSA) to find adjacent exercise recommendations.
    - Decisional heuristic rules mapping user stats (BMI, goal) to recommendations.
    """
    def __init__(self):
        self.workout_graph = WorkoutGraph()
        self._initialize_workout_graph()

    def _initialize_workout_graph(self):
        # Add vertices (exercises)
        exercises = [
            "Walking", "Power Walking", "Jogging", "Running", "Sprinting",
            "Cycling", "Spin Class", "HIIT", "Tabata", "Jump Rope",
            "Weight Lifting", "Bodyweight Calisthenics", "Pilates", "Yoga",
            "Swimming", "Water Aerobics", "Rowing", "Elliptical"
        ]
        for ex in exercises:
            self.workout_graph.add_vertex(ex)

        # Add edges connecting similar workouts (target category transitions)
        # Cardio/Endurance
        self.workout_graph.add_edge("Walking", "Power Walking", 1.2)
        self.workout_graph.add_edge("Power Walking", "Jogging", 1.5)
        self.workout_graph.add_edge("Jogging", "Running", 1.8)
        self.workout_graph.add_edge("Running", "Sprinting", 2.0)
        self.workout_graph.add_edge("Running", "HIIT", 1.9)
        self.workout_graph.add_edge("HIIT", "Tabata", 2.0)
        self.workout_graph.add_edge("HIIT", "Jump Rope", 1.7)
        self.workout_graph.add_edge("Cycling", "Spin Class", 1.5)
        self.workout_graph.add_edge("Cycling", "Elliptical", 1.1)
        self.workout_graph.add_edge("Running", "Cycling", 1.4)
        
        # Strength/Flexibility
        self.workout_graph.add_edge("Weight Lifting", "Bodyweight Calisthenics", 1.3)
        self.workout_graph.add_edge("Bodyweight Calisthenics", "Pilates", 1.1)
        self.workout_graph.add_edge("Pilates", "Yoga", 1.0)
        self.workout_graph.add_edge("Yoga", "Walking", 1.0)

        # Low Impact/Full Body
        self.workout_graph.add_edge("Swimming", "Water Aerobics", 1.2)
        self.workout_graph.add_edge("Swimming", "Rowing", 1.6)
        self.workout_graph.add_edge("Rowing", "Elliptical", 1.3)
        self.workout_graph.add_edge("Elliptical", "Walking", 1.0)

    def recommend_workouts(self, favorite_exercise, goal):
        """
        Recommends workouts based on user's favorite workout and goal.
        Uses BFS over the WorkoutGraph.
        """
        # Fallback if favorite exercise is not in graph
        start = favorite_exercise.title()
        if start not in self.workout_graph.adjacency_list:
            # Pick a logical entry point based on goal
            if goal == 'Weight Loss':
                start = 'Running'
            elif goal == 'Weight Gain':
                start = 'Weight Lifting'
            else:
                start = 'Walking'

        # Fetch BFS neighbors of depth 2
        raw_recs = self.workout_graph.recommend_workouts(start, depth=2)
        
        # Format the suggestions nicely
        suggestions = []
        for rec in raw_recs:
            intensity = "Moderate"
            if rec['strength'] >= 1.8:
                intensity = "High"
            elif rec['strength'] <= 1.1:
                intensity = "Low"
                
            suggestions.append({
                'name': rec['workout'],
                'intensity': intensity,
                'multiplier': rec['strength']
            })
            
        return suggestions

    def recommend_foods(self, goal, bmi_category):
        """
        Generates healthy food recommendations based on health profile.
        """
        if goal == 'Weight Loss':
            return {
                'description': "Focus on high-volume, low-calorie foods with high satiety.",
                'items': [
                    {"name": "Chicken Breast", "reason": "Lean protein, helps retain muscle mass while losing fat."},
                    {"name": "Broccoli", "reason": "High fiber, low calorie, highly filling."},
                    {"name": "Egg Whites", "reason": "Extremely high protein-to-calorie ratio."},
                    {"name": "Oatmeal", "reason": "Complex carbs that release energy slowly, preventing sugar spikes."},
                    {"name": "Greek Yogurt", "reason": "High protein, calcium, and good for gut health."}
                ],
                'habits': ["Drink a glass of water before meals.", "Use smaller plates to control portion sizes.", "Prioritize fiber and lean proteins."]
            }
        elif goal == 'Weight Gain':
            return {
                'description': "Focus on nutrient-dense, high-calorie foods that don't cause excessive bloating.",
                'items': [
                    {"name": "Almonds", "reason": "Rich in healthy fats, high calorie density."},
                    {"name": "Salmon Fillet", "reason": "Omega-3 fatty acids and high quality protein."},
                    {"name": "Sweet Potato", "reason": "Clean carbohydrate source to fuel muscle glycogen stores."},
                    {"name": "Whole Milk", "reason": "Easy calorie liquid source with protein and calcium."},
                    {"name": "Avocado", "reason": "Healthy monounsaturated fats and essential micronutrients."}
                ],
                'habits': ["Eat 4-5 smaller meals throughout the day.", "Add liquid calories like healthy smoothies.", "Keep healthy snacks like nuts nearby."]
            }
        else:  # Maintain Weight
            return {
                'description': "Focus on a balanced diet of whole foods to support energy and health stability.",
                'items': [
                    {"name": "Quinoa", "reason": "Complete plant-based protein with rich micronutrients."},
                    {"name": "Whole Eggs", "reason": "Perfect micronutrient balance and bioavailable protein."},
                    {"name": "Blueberries", "reason": "Powerful antioxidants to reduce metabolic inflammation."},
                    {"name": "Tuna canned", "reason": "Very lean protein to easily balance protein requirements."},
                    {"name": "Spinach", "reason": "Iron, calcium, and vitamins to support daily cellular functions."}
                ],
                'habits': ["Ensure balanced plate: 1/2 vegetables, 1/4 protein, 1/4 carbs.", "Eat foods rich in antioxidants.", "Limit processed sugars and refined grains."]
            }

    def generate_lifestyle_tips(self, user, water_ml, sleep_hours, steps):
        """
        Checks user habits against benchmark goals and generates custom alerts.
        """
        tips = []
        
        # 1. Water Intake
        if water_ml < 2000:
            tips.append("Hydration Alert: You are below 2L of water. Aim for at least 3L to support metabolic fat burn and muscle hydration.")
        elif water_ml < 3000:
            tips.append("Good job on hydration, but try adding another 500ml of water to reach the optimal 3L mark.")
            
        # 2. Sleep Hours
        if sleep_hours < 7:
            tips.append("Sleep Alert: Sleep is vital for muscle repair and fat regulation. Try to sleep 7.5 to 8 hours daily to reduce stress hormone (cortisol) production.")
        elif sleep_hours > 9:
            tips.append("Lifestyle Note: You are sleeping over 9 hours. Ensure this isn't due to chronic fatigue; consistency is key.")
            
        # 3. Steps Walked
        if steps < 6000:
            deficit = 10000 - steps
            tips.append(f"Steps Alert: Walk {deficit} more steps to meet the active standard of 10,000 daily steps. Incremental walking boosts passive calorie burn (NEAT).")
        elif steps < 10000:
            tips.append("You are close to the 10,000 steps milestone! A brisk 15-minute evening walk will get you there.")
            
        # 4. Protein / Diet Advice
        if user.goal == 'Weight Gain':
            tips.append("Muscle Gain Tip: Consume 1.6g to 2.2g of protein per kg of bodyweight, paired with progressive strength training.")
        elif user.goal == 'Weight Loss':
            tips.append("Fat Loss Tip: Keep a moderate calorie deficit. Quick drops crash metabolism; 0.5kg weight loss per week is sustainable.")
            
        return tips
