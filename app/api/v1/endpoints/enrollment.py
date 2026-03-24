from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
import asyncio
from app.api.schemas import EnrollmentBatchRequest, EnrollmentResponse
from app.api.deps import get_enrollment_service, get_ai_semaphore
from app.services.enrollment_service import EnrollmentService
from app.utils.image_ops import base64_to_cv2
from app.core.logger import get_logger
from app.core.types import EnrollmentStatus
from app.core.exceptions import AIBackendException, FaceDetectionError

router = APIRouter()
logger = get_logger("EnrollmentAPI")

@router.post("/batch", response_model=EnrollmentResponse)
async def enroll_batch(
    request: EnrollmentBatchRequest,
    service: EnrollmentService = Depends(get_enrollment_service),
    semaphore: asyncio.Semaphore = Depends(get_ai_semaphore)
):
    """
    Enroll a new employee with a batch of 5 images via Base64.
    """
    logger.info(f"Enrollment batch request for employee_id: {request.employee_id}")
    
    embeddings = []
    
    # 1. Process 5 Base64 images
    for i, b64 in enumerate(request.images_base64):
        frame = base64_to_cv2(b64)
        if frame is None:
            return EnrollmentResponse(status=EnrollmentStatus.FAILED, reason=f"Invalid Base64 image at index {i+1}")
        
        async with semaphore:
            # CPU-bound AI task
            embedding = await run_in_threadpool(service.capture_pose, frame)
            
        if embedding is None:
            raise FaceDetectionError(f"Face not detected in Base64 image {i+1}")
        embeddings.append(embedding)
            
    # 2. Register employee
    # This involves DB and FAISS (CPU/IO)
    async with semaphore:
        return await run_in_threadpool(
            service.enroll,
            employee_id=request.employee_id,
            name=request.name,
            embeddings=embeddings,
            department=request.department
        )
