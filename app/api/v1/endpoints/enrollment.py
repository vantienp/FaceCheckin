import cv2
import numpy as np
import httpx
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form
from typing import List, Optional
from app.api.schemas import EnrollmentBatchRequest, EnrollmentResponse
from app.api.deps import get_enrollment_service, get_http_client
from app.services.enrollment_service import EnrollmentService
from app.utils.network_ops import download_image_async
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("EnrollmentAPI")

@router.post("/batch", response_model=EnrollmentResponse)
async def enroll_batch(
    request: EnrollmentBatchRequest,
    service: EnrollmentService = Depends(get_enrollment_service),
    http_client: httpx.AsyncClient = Depends(get_http_client)
):
    """
    Enroll a new employee with a batch of 5 image URLs (one-shot).
    """
    logger.info(f"Enrollment batch request for employee_id: {request.employee_id} via URLs")
    
    try:
        # 1. Download images and capture embeddings
        embeddings = []
        
        for i, url in enumerate(request.images_urls):
            frame = await download_image_async(url, http_client)
            if frame is None:
                return EnrollmentResponse(status="FAILED", reason=f"Failed to download image {i+1} from URL")
                
            embedding = service.capture_pose(frame)
            if embedding is None:
                return EnrollmentResponse(status="FAILED", reason=f"Face not detected in image {i+1}")
            embeddings.append(embedding)
            
        # 2. Register employee
        success = service.enroll(
            employee_id=request.employee_id,
            name=request.name,
            embeddings=embeddings,
            department=request.department
        )
        
        if success:
            return EnrollmentResponse(status="SUCCESS")
        else:
            return EnrollmentResponse(status="FAILED", reason="Enrollment failed at storage level")
            
    except Exception as e:
        logger.error(f"Enrollment batch error: {e}")
        return EnrollmentResponse(status="FAILED", reason=f"Internal error: {str(e)}")

@router.post("/batch-file", response_model=EnrollmentResponse)
async def enroll_batch_file(
    employee_id: str = Form(...),
    name: str = Form(...),
    department: Optional[str] = Form(None),
    files: List[UploadFile] = File(...),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """
    Enroll a new employee with a batch of uploaded files.
    """
    logger.info(f"Enrollment batch request for employee_id: {employee_id} via files")
    
    if len(files) != 5:
        return EnrollmentResponse(status="FAILED", reason="Exactly 5 images are required")

    try:
        embeddings = []
        for i, file in enumerate(files):
            contents = await file.read()
            nparr = np.frombuffer(contents, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                return EnrollmentResponse(status="FAILED", reason=f"Invalid image file at index {i+1}")
                
            embedding = service.capture_pose(frame)
            if embedding is None:
                return EnrollmentResponse(status="FAILED", reason=f"Face not detected in image {i+1}")
            embeddings.append(embedding)
            
        # 2. Register employee
        success = service.enroll(
            employee_id=employee_id,
            name=name,
            embeddings=embeddings,
            department=department
        )
        
        if success:
            return EnrollmentResponse(status="SUCCESS")
        else:
            return EnrollmentResponse(status="FAILED", reason="Enrollment failed at storage level")
            
    except Exception as e:
        logger.error(f"Enrollment batch file error: {e}")
        return EnrollmentResponse(status="FAILED", reason=f"Internal error: {str(e)}")

