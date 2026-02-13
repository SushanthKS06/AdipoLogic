from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    age = Column(Integer)

    gender = Column(String)
    height = Column(Float)
    weight = Column(Float)
    bmi = Column(Float)
    family_history = Column(String)
    favc = Column(String)
    fcvc = Column(Float)
    ncp = Column(Float)
    caec = Column(String)
    smoke = Column(String)
    ch2o = Column(Float)
    scc = Column(String)
    faf = Column(Float)
    tue = Column(Float)
    calc = Column(String)
    mtrans = Column(String)
    
    predictions = relationship("Prediction", back_populates="assessment", uselist=False)
    personalized_plan = relationship("PersonalizedPlan", back_populates="assessment", uselist=False)
