from fastapi import APIRouter, Depends
from app.api.schemas import EnrollmentBatchRequest, EnrollmentResponse
from app.api.deps import get_enrollment_service
from app.services.enrollment_service import EnrollmentService
from app.utils.image_ops import base64_to_cv2
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("EnrollmentAPI")

@router.post("/batch", response_model=EnrollmentResponse)
async def enroll_batch(
    request: EnrollmentBatchRequest,
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """
    Enroll a new employee with a batch of 5 images via Base64.
    """
    logger.info(f"Enrollment batch request for employee_id: {request.employee_id}")
    
    try:
        embeddings = []
        
        # 1. Process 5 Base64 images
        for i, b64 in enumerate(request.images_base64):
            frame = base64_to_cv2(b64)
            if frame is None:
                return EnrollmentResponse(status="FAILED", reason=f"Invalid Base64 image at index {i+1}")
            
            embedding = service.capture_pose(frame)
            if embedding is None:
                return EnrollmentResponse(status="FAILED", reason=f"Face not detected in Base64 image {i+1}")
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
