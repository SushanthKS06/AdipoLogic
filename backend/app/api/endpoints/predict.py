from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.input import UserInput
from app.schemas.response import PredictionResponse
from app.services.ml_service import ml_service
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

@router.post("/predict", response_model=PredictionResponse)
def predict(input_data: UserInput, db: Session = Depends(get_db)):
    try:

        predicted_class, risk_score, class_probabilities, df_processed = ml_service.predict(input_data)
        

        top_features, explanation = ml_service.explain(df_processed)
        

        bmi = input_data.weight / (input_data.height ** 2)
        
        assessment_data = {
            "age": input_data.age,
            "gender": input_data.gender,
            "height": input_data.height,
            "weight": input_data.weight,
            "bmi": bmi,
            "family_history": input_data.family_history,
            "favc": input_data.favc,
            "fcvc": input_data.fcvc,
            "ncp": input_data.ncp,
            "caec": input_data.caec,
            "smoke": input_data.smoke,
            "ch2o": input_data.ch2o,
            "scc": input_data.scc,
            "faf": input_data.faf,
            "tue": input_data.tue,
            "calc": input_data.calc,
            "mtrans": input_data.mtrans,
        }
        
        assessment = Assessment(**assessment_data)

        db.add(assessment)
        db.commit()
        db.refresh(assessment)
        

        prediction = Prediction(
            assessment_id=assessment.id,
            predicted_class=predicted_class,
            risk_score=risk_score,
            class_probabilities=class_probabilities,
            top_features=top_features,
            explanation=explanation
        )
        db.add(prediction)
        db.commit()
        
        return PredictionResponse(
            assessment_id=assessment.id,
            bmi=bmi,
            predicted_class=predicted_class,
            risk_score=risk_score,
            class_probabilities=class_probabilities,
            top_features=top_features,
            explanation=explanation
        )
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
