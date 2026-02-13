
from fastapi import APIRouter
from app.api.endpoints import predict, personalize, feedback

api_router = APIRouter()
api_router.include_router(predict.router, tags=["predict"])
api_router.include_router(personalize.router, tags=["personalize"])
api_router.include_router(feedback.router, tags=["feedback"])
