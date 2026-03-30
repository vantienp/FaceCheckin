from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
import asyncio
from app.api.schemas import EmployeeSchema, LogSchema, EnrollmentBatchRequest, EnrollmentResponse
from app.api.deps import (
    get_employee_repo, get_checkin_repo, get_matcher, 
    get_enrollment_service, get_ai_semaphore, verify_api_key
)
from app.storage.employee_repo import EmployeeRepository
from app.storage.checkin_repo import CheckinRepository
from app.recognition.matcher import Matcher
from app.services.enrollment_service import EnrollmentService
from app.utils.image_ops import base64_to_cv2
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("AdminAPI")

@router.get("/employees", response_model=List[EmployeeSchema])
async def list_employees(
    repo: EmployeeRepository = Depends(get_employee_repo)
):
    """List all enrolled employees."""
    return repo.list_employees()

@router.get("/employees/{employee_id}", response_model=EmployeeSchema)
async def get_employee(
    employee_id: str,
    repo: EmployeeRepository = Depends(get_employee_repo)
):
    """Get detailed information for a single employee."""
    employee = repo.get_employee(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail=f"Employee {employee_id} not found")
    return employee

@router.get("/employees/{employee_id}/logs", response_model=List[LogSchema])
async def get_employee_logs(
    employee_id: str,
    limit: int = 50,
    offset: int = 0,
    repo: CheckinRepository = Depends(get_checkin_repo)
):
    """Get check-in logs for a specific employee."""
    return repo.list_logs(employee_id=employee_id, limit=limit, offset=offset)

@router.put("/employees/{employee_id}")
async def update_employee(
    employee_id: str,
    name: Optional[str] = None,
    department: Optional[str] = None,
    repo: EmployeeRepository = Depends(get_employee_repo)
):
    """Update employee metadata."""
    success = repo.update_employee(employee_id, name, department)
    if not success:
        raise HTTPException(status_code=404, detail="Employee not found or no changes provided")
    return {"status": "SUCCESS", "message": f"Employee {employee_id} updated."}

@router.delete("/employees/{employee_id}")
async def delete_employee(
    employee_id: str,
    emp_repo: EmployeeRepository = Depends(get_employee_repo),
    matcher: Matcher = Depends(get_matcher)
):
    """Delete an employee and their embeddings."""
    logger.info(f"Admin request to delete employee: {employee_id}")
    
    # 1. Delete from SQLite
    db_success = emp_repo.delete_employee(employee_id)
    
    # 2. Delete from FAISS
    faiss_success = matcher.delete_employee(employee_id)
    
    if not db_success and not faiss_success:
        raise HTTPException(status_code=404, detail="Employee not found")
        
    return {"status": "SUCCESS", "message": f"Employee {employee_id} deleted."}

@router.post("/employees/{employee_id}/reenroll", response_model=EnrollmentResponse)
async def reenroll_employee(
    employee_id: str,
    request: EnrollmentBatchRequest,
    enroll_service: EnrollmentService = Depends(get_enrollment_service),
    matcher: Matcher = Depends(get_matcher),
    semaphore: asyncio.Semaphore = Depends(get_ai_semaphore)
):
    """Re-enroll an employee by updating their face embeddings."""
    if employee_id != request.employee_id:
        raise HTTPException(status_code=400, detail="Employee ID mismatch")
    
    logger.info(f"Re-enrolling employee: {employee_id}")
    
    # 1. Delete old embeddings in FAISS
    matcher.delete_employee(employee_id)
    
    # 2. Process new images
    embeddings = []
    async with semaphore:
        for i, img_b64 in enumerate(request.images_base64):
            frame = base64_to_cv2(img_b64)
            if frame is None:
                raise HTTPException(status_code=400, detail=f"Invalid image data at index {i}")
            
            # Using to_thread for CPU-bound capture_pose
            emb = await asyncio.to_thread(enroll_service.capture_pose, frame)
            if emb is None:
                 raise HTTPException(status_code=400, detail=f"Face not detected in image {i}")
            embeddings.append(emb)
            
    # 3. Save new embeddings and update metadata
    return enroll_service.enroll(
        request.employee_id, 
        request.name, 
        embeddings, 
        request.department,
        type="reenroll"
    )

@router.get("/logs", response_model=List[LogSchema])
async def list_logs(
    limit: int = 50,
    offset: int = 0,
    type: Optional[str] = Query(None, description="checkin / enroll / reenroll / failed / spam"),
    employee_id: Optional[str] = Query(None),
    from_date: Optional[str] = Query(None, description="ISO format date"),
    to_date: Optional[str] = Query(None, description="ISO format date"),
    repo: CheckinRepository = Depends(get_checkin_repo)
):
    """Retrieve full check-in/enrollment logs with advanced filtering."""
    return repo.list_logs(
        limit=limit, 
        offset=offset,
        type=type,
        employee_id=employee_id,
        from_date=from_date,
        to_date=to_date
    )
