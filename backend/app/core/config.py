import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Obesity Risk Prediction System"
    API_V1_STR: str = "/api/v1"
    
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/obesity_db")

    
    MODEL_PATH: str = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'models', 'best_model.joblib')
    SHAP_PATH: str = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'models', 'shap_explainer.joblib')
    FEATURE_NAMES_PATH: str = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'models', 'feature_names.joblib')
    LABEL_ENCODER_PATH: str = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'models', 'label_encoder.joblib')


    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")


    class Config:
        case_sensitive = True

settings = Settings()
