from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.input import FeedbackInput
from app.models.feedback import Feedback
from app.models.assessment import Assessment
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/feedback")
def submit_feedback(feedback_in: FeedbackInput, db: Session = Depends(get_db)):
    try:

        assessment = db.query(Assessment).filter(Assessment.id == feedback_in.assessment_id).first()
        if not assessment:
            raise HTTPException(status_code=404, detail="Assessment not found")
            
        db_feedback = Feedback(
            assessment_id=feedback_in.assessment_id,
            followed_plan=feedback_in.followed_plan,
            comments=feedback_in.comments
        )
        db.add(db_feedback)
        db.commit()
        db.refresh(db_feedback)
        
        return {"status": "success", "message": "Feedback submitted successfully"}
        
    except Exception as e:
        logger.error(f"Feedback error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
