from sqlalchemy import Column, Integer, String, ForeignKey, JSON, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class PersonalizedPlan(Base):
    __tablename__ = "personalized_plans"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    diet_plan = Column(JSON)
    workout_plan = Column(JSON)
    habit_nudges = Column(JSON)
    
    assessment = relationship("Assessment", back_populates="personalized_plan")
