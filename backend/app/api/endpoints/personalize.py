from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.input import PersonalizationInput
from app.schemas.response import PersonalizationResponse, WorkoutPlan
from app.services.llm_service import llm_service
from app.services.rule_engine import rule_engine
from app.models.plan import PersonalizedPlan
from app.models.assessment import Assessment
from app.models.prediction import Prediction
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/personalize", response_model=PersonalizationResponse)
def personalize(input_data: PersonalizationInput, db: Session = Depends(get_db)):
    try:

        assessment = db.query(Assessment).filter(Assessment.id == input_data.assessment_id).first()
        prediction = db.query(Prediction).filter(Prediction.assessment_id == input_data.assessment_id).first()
        
        if not assessment or not prediction:
            raise HTTPException(status_code=404, detail="Assessment or Prediction not found")
        

        context = {
            "bmi": assessment.bmi,
            "predicted_class": prediction.predicted_class,
            "risk_score": prediction.risk_score,
            "top_features": prediction.top_features
        }
        

        plan_data = llm_service.generate_plan(input_data, context)
        

        workout_plan_obj = WorkoutPlan(**plan_data['workout_plan'])
        
        refined_workout, warnings = rule_engine.apply_rules(
            bmi=assessment.bmi,
            age=assessment.age,
            faf=assessment.faf,
            workout_plan=workout_plan_obj
        )
        

        plan_data['workout_plan'] = refined_workout.dict()
        
        if warnings:

            plan_data['habit_nudges'].extend([f"Safety Note: {w}" for w in warnings])
        

        plan = PersonalizedPlan(
            assessment_id=input_data.assessment_id,
            diet_plan=plan_data['diet_plan'],
            workout_plan=plan_data['workout_plan'],
            habit_nudges=plan_data['habit_nudges']
        )
        db.add(plan)
        db.commit()
        
        return PersonalizationResponse(
            assessment_id=input_data.assessment_id,
            diet_plan=plan_data['diet_plan'],
            workout_plan=plan_data['workout_plan'],
            habit_nudges=plan_data['habit_nudges'],
            safety_disclaimer=plan_data['safety_disclaimer']
        )
        
    except Exception as e:
        logger.error(f"Personalization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
