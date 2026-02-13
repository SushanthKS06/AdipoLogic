
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class AssessmentBase(BaseModel):
    age: int = Field(..., gt=0, lt=120)
    gender: str = Field(..., pattern="^(Male|Female)$")
    height: float = Field(..., gt=0.5, lt=3.0) # Meters
    weight: float = Field(..., gt=10, lt=500) # Kg
    family_history_with_overweight: bool
    favc: bool
    fcvc: int = Field(..., ge=1, le=3)
    ncp: int = Field(..., ge=1, le=4)
    caec: str = Field(..., pattern="^(no|Sometimes|Frequently|Always)$")
    smoke: bool
    ch2o: int = Field(..., ge=1, le=3)
    scc: bool
    faf: int = Field(..., ge=0, le=3)
    tue: int = Field(..., ge=0, le=2)
    calc: str = Field(..., pattern="^(no|Sometimes|Frequently|Always)$")
    mtrans: str = Field(..., pattern="^(Automobile|Motorbike|Bike|Public_Transportation|Walking)$")
    
    allergies: Optional[List[str]] = []
    food_preferences: Optional[List[str]] = []
    time_available_for_workout: str = "30 mins"

    
class AssessmentCreate(AssessmentBase):
    pass

class AssessmentResponse(AssessmentBase):
    id: int
    user_id: Optional[int]
    created_at: datetime
    bmi: float

    class Config:
        from_attributes = True


class PredictionResponse(BaseModel):
    id: int
    assessment_id: int
    predicted_class: str
    risk_score: float
    probabilities: Dict[str, float]
    top_contributing_factors: List[str]
    explanation_text: str
    created_at: datetime

    class Config:
        from_attributes = True


class PlanResponse(BaseModel):
    id: int
    prediction_id: int
    diet_plan: str
    workout_plan: str
    habit_suggestions: str
    safety_disclaimer: str
    created_at: datetime

    class Config:
        from_attributes = True


class FeedbackCreate(BaseModel):
    plan_id: int
    followed_plan: bool
    comments: Optional[str] = None
    rating: Optional[int] = None

class FeedbackResponse(FeedbackCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
