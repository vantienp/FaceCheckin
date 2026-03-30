from fastapi import APIRouter
from app.api.v1.endpoints import checkin, enrollment, admin, system

api_router = APIRouter()

api_router.include_router(checkin.router, prefix="/checkin", tags=["checkin"])
api_router.include_router(enrollment.router, prefix="/enroll", tags=["enroll"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(system.router, prefix="/system", tags=["system"])
