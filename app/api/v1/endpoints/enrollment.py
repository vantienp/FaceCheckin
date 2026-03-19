import httpx
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.api.schemas import EnrollmentBatchRequest, EnrollmentResponse
from app.api.deps import get_enrollment_service, get_http_client
from app.services.enrollment_service import EnrollmentService
from app.api.v1.endpoints.checkin import decode_base64_image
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
    Enroll a new employee with a batch of 5 images (one-shot).
    Supports either Base64 strings or image URLs.
    """
    logger.info(f"Enrollment batch request for employee_id: {request.employee_id}")
    
    try:
        # 1. Decode or download images and capture embeddings
        embeddings = []
        
        # Decide data source
        if request.images_urls:
            data_sources = request.images_urls
            is_url = True
        else:
            data_sources = request.images_base64
            is_url = False
            
        for i, source in enumerate(data_sources):
            if is_url:
                frame = await download_image_async(source, http_client)
                if frame is None:
                    return EnrollmentResponse(status="FAILED", reason=f"Failed to download image {i+1} from URL")
            else:
                frame = decode_base64_image(source)
                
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
            
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Enrollment batch error: {e}")
        return EnrollmentResponse(status="FAILED", reason=f"Internal error: {str(e)}")
