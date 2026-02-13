
import os
import json
from groq import Groq
from app.core.config import settings
from typing import Dict, Any

class PersonalizationService:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)

    def generate_plan(self, 
                      assessment_data: Dict[str, Any], 
                      prediction_data: Dict[str, Any], 
                      constraints: Dict[str, Any]) -> Dict[str, str]:
        
        prompt = self._construct_prompt(assessment_data, prediction_data, constraints)

        
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful health assistant. You output ONLY valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model="llama3-70b-8192",
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            response_content = completion.choices[0].message.content
            return json.loads(response_content)
        except Exception as e:
            print(f"Groq API Error: {e}")

            return {
                "diet_plan": "Error generating plan.",
                "workout_plan": "Error generating plan.",
                "habit_suggestions": "Error generating plan.",
                "safety_disclaimer": "Consult a doctor."
            }

    def _construct_prompt(self, assessment, prediction, constraints) -> str:
        
        return f"""
        Generate a personalized health plan based on the following data:

        USER PROFILE:
        - Age: {assessment.get('age')}
        - Gender: {assessment.get('gender')}
        - Input BMI: {prediction.get('bmi'):.2f}
        - Predicted Classification: {prediction.get('predicted_class')}
        - Risk Score: {prediction.get('risk_score'):.2f}
        - Top Contributing Risk Factors: {", ".join(prediction.get('top_contributing_factors', []))}
        
        CONSTRAINTS & SAFETY (Rule Engine Output):
        - Allowed Workout Types: {", ".join(constraints.get('allowed_workout_types', []))}
        - Recommended Intensity: {constraints.get('recommended_intensity')}
        
        REQUIREMENTS:
        1. Diet Plan: 3 meals + 2 snacks. Tailored to the classification.
        2. Workout Plan: Weekly schedule using ONLY allowed workout types.
        3. Habit Nudges: 3 specific behavioral changes.
        4. Safety Disclaimer: Explicit medical disclaimer.
        
        OUTPUT FORMAT (JSON ONLY):
        {{
            "diet_plan": "markdown string...",
            "workout_plan": "markdown string...",
            "habit_suggestions": "markdown string...",
            "safety_disclaimer": "string..."
        }}
        
        DO NOT provide a medical diagnosis. The classification is a statistical prediction.
        """

personalization_service = PersonalizationService()
