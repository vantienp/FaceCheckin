from fastapi import APIRouter
from app.api.v1.endpoints import checkin, enrollment

api_router = APIRouter()

api_router.include_router(checkin.router, prefix="/checkin", tags=["checkin"])
api_router.include_router(enrollment.router, prefix="/enroll", tags=["enroll"])
