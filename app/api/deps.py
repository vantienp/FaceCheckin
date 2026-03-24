import asyncio
from fastapi import Security, HTTPException, status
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

# Singletons for heavy AI models/databases
_db = SQLiteDB()
_faiss_db = FaissDB()
_pipeline = FacePipeline()

# Semaphore to limit concurrent AI processing (e.g., 2 concurrent requests)
_ai_semaphore = asyncio.Semaphore(2)

def get_db() -> SQLiteDB:
    return _db

def get_employee_repo() -> EmployeeRepository:
    return EmployeeRepository(_db)

def get_checkin_repo() -> CheckinRepository:
    return CheckinRepository(_db)

def get_faiss_db() -> FaissDB:
    return _faiss_db

def get_matcher() -> Matcher:
    return Matcher(_faiss_db)

def get_pipeline() -> FacePipeline:
    return _pipeline

def get_ai_semaphore() -> asyncio.Semaphore:
    return _ai_semaphore

def get_anti_spam() -> AntiSpamService:
    return AntiSpamService(get_checkin_repo())

def get_checkin_service() -> CheckinService:
    return CheckinService(
        pipeline=get_pipeline(),
        matcher=get_matcher(),
        checkin_repo=get_checkin_repo(),
        employee_repo=get_employee_repo(),
        anti_spam=get_anti_spam()
    )

def get_enrollment_service() -> EnrollmentService:
    return EnrollmentService(
        pipeline=get_pipeline(),
        matcher=get_matcher(),
        employee_repo=get_employee_repo(),
        checkin_repo=get_checkin_repo()
    )
