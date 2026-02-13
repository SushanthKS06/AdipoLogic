from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.endpoints import predict, personalize, feedback
from app.db.base import Base
from app.db.session import engine

import app.models.all_models


Base.metadata.create_all(bind=engine)


app = FastAPI(title=settings.PROJECT_NAME, openapi_url=f"{settings.API_V1_STR}/openapi.json")

app.add_middleware(

    CORSMiddleware,
    allow_origins=["*"],

    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predict.router, prefix=settings.API_V1_STR, tags=["predict"])
app.include_router(personalize.router, prefix=settings.API_V1_STR, tags=["personalize"])
app.include_router(feedback.router, prefix=settings.API_V1_STR, tags=["feedback"])


@app.get("/")
def root():
    return {"message": "Obesity Risk Prediction API is running"}
