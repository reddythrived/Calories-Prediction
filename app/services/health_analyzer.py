class BMICalculator:
    """
    Calculator class for Body Mass Index.
    """
    @staticmethod
    def calculate(weight_kg, height_cm):
        if height_cm <= 0:
            return 0.0, "Invalid Height"
        height_m = height_cm / 100.0
        bmi = weight_kg / (height_m ** 2)
        
        if bmi < 18.5:
            category = "Underweight"
        elif 18.5 <= bmi < 24.9:
            category = "Normal weight"
        elif 25.0 <= bmi < 29.9:
            category = "Overweight"
        else:
            category = "Obese"
            
        return round(bmi, 2), category


class BMRCalculator:
    """
    Calculator class for Basal Metabolic Rate using the Revised Harris-Benedict Equation.
    """
    @staticmethod
    def calculate(weight_kg, height_cm, age, gender):
        if gender.lower() == 'male':
            bmr = 88.362 + (13.397 * weight_kg) + (4.799 * height_cm) - (5.677 * age)
        elif gender.lower() == 'female':
            bmr = 447.593 + (9.247 * weight_kg) + (3.098 * height_cm) - (4.330 * age)
        else:  # Other/Average
            bmr = 267.978 + (11.322 * weight_kg) + (3.948 * height_cm) - (5.004 * age)
        return round(bmr, 2)


class TDEECalculator:
    """
    Calculator class for Total Daily Energy Expenditure.
    Multipliers:
    - Sedentary: 1.2 (little or no exercise)
    - Light: 1.375 (1-3 days/week)
    - Moderate: 1.55 (3-5 days/week)
    - Active: 1.725 (6-7 days/week)
    - Very Active: 1.9 (twice daily, hard workouts)
    """
    @staticmethod
    def calculate(bmr, activity_level='Moderate'):
        multipliers = {
            'Sedentary': 1.2,
            'Light': 1.375,
            'Moderate': 1.55,
            'Active': 1.725,
            'Very Active': 1.9
        }
        multiplier = multipliers.get(activity_level, 1.55)
        return round(bmr * multiplier, 2)


class HealthAnalyzer:
    """
    Coordinates and analyzes complete health profiles including BMI, BMR, TDEE,
    net calories balance, estimated weight trends, and overall Health Score.
    Adheres to Composition by referencing individual calculators.
    """
    def __init__(self, user):
        self.user = user
        self.bmi, self.bmi_category = BMICalculator.calculate(user.weight, user.height)
        self.bmr = BMRCalculator.calculate(user.weight, user.height, user.age, user.gender)
        
        # Default activity level to Moderate, but can be scaled
        self.tdee = TDEECalculator.calculate(self.bmr, 'Moderate')
        
    def get_daily_calorie_requirement(self):
        """
        Determines daily calorie target based on user goal.
        - Weight Loss: Deficit of 500 kcal
        - Weight Gain: Surplus of 500 kcal
        - Maintain Weight: Equal to TDEE
        """
        if self.user.goal == 'Weight Loss':
            return max(1200.0, self.tdee - 500.0)  # Safe lower limit is 1200 kcal
        elif self.user.goal == 'Weight Gain':
            return self.tdee + 500.0
        else:
            return self.tdee

    def analyze_net_calories(self, calories_consumed, calories_burned):
        """
        Calculates Net Calories = Consumed - Burned
        If we account for the daily target/TDEE:
        Net Balance = Consumed - Burned - TDEE (basal metabolic output)
        But the standard definition is:
        Net Calories = Calories Consumed - Calories Burned
        Let's provide both definitions or use Net Calories = Consumed - Burned.
        """
        net_calories = calories_consumed - calories_burned
        daily_target = self.get_daily_calorie_requirement()
        
        # Calorie surplus/deficit compared to TDEE
        # Total daily energy expenditure includes TDEE + exercise burned
        # Surplus/Deficit = Consumed - (TDEE + (calories_burned - (TDEE_active_component)))
        # To keep it simple and standard:
        # Total out = TDEE + exercise_calories
        # Balance = Consumed - (TDEE + exercise_calories)
        total_expenditure = self.tdee + calories_burned
        balance = calories_consumed - total_expenditure
        
        # 7700 kcal is approximately equal to 1kg of body fat
        # Expected weekly/monthly weight change
        weekly_weight_change_kg = (balance * 7) / 7700.0
        monthly_weight_change_kg = (balance * 30) / 7700.0
        
        trend = "Maintain"
        if balance > 50:
            trend = "Weight Gain"
        elif balance < -50:
            trend = "Weight Loss"
            
        disclaimer = ("*Disclaimer: These are estimated trends based on your average daily calorie balance. "
                      "Actual weight changes may vary based on metabolism, hydration levels, and consistency, "
                      "and this is not a guaranteed medical prediction.")

        return {
            'net_calories': round(net_calories, 2),
            'total_expenditure': round(total_expenditure, 2),
            'balance': round(balance, 2),
            'trend': trend,
            'weekly_change_kg': round(weekly_weight_change_kg, 2),
            'monthly_change_kg': round(monthly_weight_change_kg, 2),
            'disclaimer': disclaimer
        }

    def calculate_health_score(self, calories_consumed, calories_burned, water_ml, sleep_hours):
        """
        Calculates a health score out of 100 based on target adherence.
        Factors:
        - Calorie Balance (30 pts)
        - BMI status (20 pts)
        - Sleep hours (20 pts)
        - Water Intake (20 pts)
        - Exercise / Activity (10 pts)
        """
        score = 0
        
        # 1. Calorie Balance Adherence (30 pts)
        target = self.get_daily_calorie_requirement()
        if calories_consumed > 0:
            ratio = calories_consumed / target
            if 0.85 <= ratio <= 1.15:
                score += 30
            elif 0.70 <= ratio <= 1.30:
                score += 20
            else:
                score += 10
        else:
            score += 10  # No logs yet
            
        # 2. BMI Score (20 pts)
        if self.bmi_category == "Normal weight":
            score += 20
        elif self.bmi_category in ["Underweight", "Overweight"]:
            score += 15
        else:
            score += 10
            
        # 3. Sleep Score (20 pts)
        # Target sleep: 7-9 hours
        if 7.0 <= sleep_hours <= 9.0:
            score += 20
        elif 6.0 <= sleep_hours < 7.0 or 9.0 < sleep_hours <= 10.0:
            score += 15
        else:
            score += 8
            
        # 4. Water Score (20 pts)
        # Target: 3000ml (3 Litres)
        if water_ml >= 3000:
            score += 20
        elif water_ml >= 2000:
            score += 15
        elif water_ml >= 1000:
            score += 10
        else:
            score += 5
            
        # 5. Exercise / Activity (10 pts)
        # Target: At least some active calorie burn
        if calories_burned >= 400:
            score += 10
        elif calories_burned >= 200:
            score += 8
        elif calories_burned > 0:
            score += 5
        else:
            score += 2
            
        return min(100, max(0, score))
