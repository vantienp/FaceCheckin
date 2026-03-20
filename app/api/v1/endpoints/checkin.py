from fastapi import APIRouter, Depends
from app.api.schemas import CheckinRequest, CheckinResponse
from app.api.deps import get_checkin_service
from app.services.checkin_service import CheckinService
from app.utils.image_ops import base64_to_cv2
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("CheckinAPI")

@router.post("/process", response_model=CheckinResponse)
async def process_checkin(
    request: CheckinRequest,
    service: CheckinService = Depends(get_checkin_service)
):
    """
    Process face check-in from a Base64 image string.
    """
    logger.info("Processing check-in request via Base64")
    
    # 1. Decode Base64 image
    frame = base64_to_cv2(request.image_base64)
    if frame is None:
        return CheckinResponse(status="FAILED", reason="Invalid Base64 image data")
            
    # 2. Process check-in
    try:
        result = service.process_frame(frame)
        if not result:
            return CheckinResponse(status="FAILED", reason="No face detected")
            
        return CheckinResponse(**result)
    except Exception as e:
        logger.error(f"Check-in processing error: {e}")
        return CheckinResponse(status="FAILED", reason="Internal processing error")
