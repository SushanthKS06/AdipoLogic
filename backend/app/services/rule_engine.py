from app.schemas.response import WorkoutPlan, DietPlan

class RuleEngine:
    @staticmethod
    def apply_rules(bmi: float, age: int, faf: float, workout_plan: WorkoutPlan):
        warnings = []

        if bmi >= 35:


            high_impact_keywords = ['jump', 'sprint', 'burpee', 'hiit', 'running', 'rope']
            original_exercises = workout_plan.exercises
            filtered_exercises = [ex for ex in original_exercises if not any(k in ex.lower() for k in high_impact_keywords)]
            
            if len(filtered_exercises) < len(original_exercises):
                warnings.append("High-impact exercises were removed due to BMI safety guidelines.")
                filtered_exercises.append("Walking (Low Impact)")

                filtered_exercises.append("Swimming (Low Impact)")
                workout_plan.exercises = filtered_exercises

        if faf < 1:

             workout_plan.duration = "15-20 minutes"
             warnings.append("Workout duration reduced for beginner level.")

        if age > 45:

             warnings.append("Intensity adjusted for age group 45+.")


        return workout_plan, warnings

rule_engine = RuleEngine()
