from pydantic import BaseModel, Field, validator
from typing import Optional, List

class UserInput(BaseModel):
    age: int = Field(..., gt=0, lt=120)
    gender: str = Field(..., pattern="^(Male|Female)$")
    height: float = Field(..., gt=0.5, lt=3.0, description="Height in meters")
    weight: float = Field(..., gt=10, lt=500, description="Weight in kg")
    family_history: str = Field(..., pattern="^(yes|no)$")
    favc: str = Field(..., pattern="^(yes|no)$", description="Frequent consumption of high caloric food")
    fcvc: float = Field(..., ge=1, le=3, description="Frequency of consumption of vegetables")
    ncp: float = Field(..., ge=1, le=4, description="Number of main meals")
    caec: str = Field(..., pattern="^(no|Sometimes|Frequently|Always)$", description="Consumption of food between meals")
    smoke: str = Field(..., pattern="^(yes|no)$")
    ch2o: float = Field(..., ge=1, le=3, description="Consumption of water daily")
    scc: str = Field(..., pattern="^(yes|no)$", description="Calories consumption monitoring")
    faf: float = Field(..., ge=0, le=3, description="Physical activity frequency")
    tue: float = Field(..., ge=0, le=2, description="Time using technology devices")
    calc: str = Field(..., pattern="^(no|Sometimes|Frequently|Always)$", description="Consumption of alcohol")
    mtrans: str = Field(..., pattern="^(Automobile|Motorbike|Bike|Public_Transportation|Walking)$", description="Transportation used")

class PersonalizationInput(BaseModel):
    assessment_id: int
    user_preferences: Optional[str] = None
    allergies: Optional[str] = None
    food_type: Optional[str] = None
    time_available: Optional[str] = None

    budget: Optional[str] = None
    region: Optional[str] = "Global"

class FeedbackInput(BaseModel):
    assessment_id: int
    followed_plan: bool
    comments: Optional[str] = None
