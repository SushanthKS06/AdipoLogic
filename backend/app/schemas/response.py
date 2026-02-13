from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class ShapFeature(BaseModel):
    name: str
    value: float

class PredictionResponse(BaseModel):
    assessment_id: int
    bmi: float
    predicted_class: str
    risk_score: float
    class_probabilities: Dict[str, float]
    top_features: List[ShapFeature]
    explanation: str
    warnings: List[str] = []

class DietPlan(BaseModel):
    breakfast: str
    lunch: str
    dinner: str
    snacks: str

class WorkoutPlan(BaseModel):
    frequency: str
    exercises: List[str]
    duration: str

class PersonalizationResponse(BaseModel):
    assessment_id: int
    diet_plan: Dict[str, Any]
    workout_plan: Dict[str, Any]
    habit_nudges: List[str]
    safety_disclaimer: str
