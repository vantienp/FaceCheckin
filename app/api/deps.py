import httpx
from typing import Generator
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

# Singletons for heavy AI models/databases/network
_db = SQLiteDB()
_faiss_db = FaissDB()
_pipeline = FacePipeline()
_http_client = httpx.AsyncClient(
    limits=httpx.Limits(
        max_connections=settings.network.max_connections,
        max_keepalive_connections=settings.network.max_keepalive_connections
    ),
    timeout=settings.network.request_timeout
)

def get_db() -> SQLiteDB:
    return _db

def get_http_client() -> httpx.AsyncClient:
    return _http_client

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
        employee_repo=get_employee_repo()
    )
