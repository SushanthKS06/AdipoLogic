from sqlalchemy import Column, Integer, String, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.db.base import Base

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"))
    
    predicted_class = Column(String)
    risk_score = Column(Float)
    class_probabilities = Column(JSON)
    top_features = Column(JSON)

    explanation = Column(String)
    
    assessment = relationship("Assessment", back_populates="predictions")
