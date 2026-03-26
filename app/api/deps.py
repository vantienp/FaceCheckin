import asyncio
from fastapi import Security, HTTPException, status, Request, Depends
from fastapi.security import APIKeyHeader
from app.storage.sqlite_db import SQLiteDB
from app.storage.employee_repo import EmployeeRepository
from app.storage.checkin_repo import CheckinRepository
from app.recognition.faiss_db import FaissDB
from app.recognition.matcher import Matcher
from app.pipeline.face_pipeline import FacePipeline
from app.services.anti_spam import AntiSpamService
from app.services.checkin_service import CheckinService
from app.services.enrollment_service import EnrollmentService
from app.core.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key"
        )
    return api_key

# Semaphore to limit concurrent AI processing (e.g., 2 concurrent requests)
_ai_semaphore = asyncio.Semaphore(2)

def get_db(request: Request) -> SQLiteDB:
    return request.app.state.db

def get_employee_repo(request: Request) -> EmployeeRepository:
    """Dependency to get EmployeeRepository from app state."""
    return request.app.state.employee_repo

def get_checkin_repo(request: Request) -> CheckinRepository:
    """Dependency to get CheckinRepository from app state."""
    return request.app.state.checkin_repo

def get_faiss_db(request: Request) -> FaissDB:
    """Dependency to get FaissDB from app state via matcher."""
    return request.app.state.matcher.db

def get_matcher(request: Request) -> Matcher:
    """Dependency to get Matcher from app state."""
    return request.app.state.matcher

def get_pipeline(request: Request) -> FacePipeline:
    """Dependency to get FacePipeline from app state."""
    return request.app.state.pipeline

def get_ai_semaphore() -> asyncio.Semaphore:
    return _ai_semaphore

def get_anti_spam(checkin_repo: CheckinRepository = Depends(get_checkin_repo)) -> AntiSpamService:
    return AntiSpamService(checkin_repo)

def get_checkin_service(
    pipeline: FacePipeline = Depends(get_pipeline),
    matcher: Matcher = Depends(get_matcher),
    checkin_repo: CheckinRepository = Depends(get_checkin_repo),
    employee_repo: EmployeeRepository = Depends(get_employee_repo),
    anti_spam: AntiSpamService = Depends(get_anti_spam)
) -> CheckinService:
    return CheckinService(
        pipeline=pipeline,
        matcher=matcher,
        checkin_repo=checkin_repo,
        employee_repo=employee_repo,
        anti_spam=anti_spam
    )

def get_enrollment_service(
    pipeline: FacePipeline = Depends(get_pipeline),
    matcher: Matcher = Depends(get_matcher),
    employee_repo: EmployeeRepository = Depends(get_employee_repo),
    checkin_repo: CheckinRepository = Depends(get_checkin_repo)
) -> EnrollmentService:
    return EnrollmentService(
        pipeline=pipeline,
        matcher=matcher,
        employee_repo=employee_repo,
        checkin_repo=checkin_repo
    )
