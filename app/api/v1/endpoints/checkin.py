from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
import asyncio
from app.api.schemas import CheckinRequest, CheckinResponse
from app.api.deps import get_checkin_service, get_ai_semaphore
from app.services.checkin_service import CheckinService
from app.utils.image_ops import base64_to_cv2
from app.core.logger import get_logger
from app.core.types import CheckinStatus
from app.core.exceptions import FaceDetectionError

router = APIRouter()
logger = get_logger("CheckinAPI")

@router.post("/process", response_model=CheckinResponse)
async def process_checkin(
    request: CheckinRequest,
    service: CheckinService = Depends(get_checkin_service),
    semaphore: asyncio.Semaphore = Depends(get_ai_semaphore)
):
    """
    Process face check-in from a Base64 image string.
    """
    logger.info("Processing check-in request via Base64")
    
    # 1. Decode Base64 image
    frame = base64_to_cv2(request.image_base64)
    if frame is None:
        return CheckinResponse(status=CheckinStatus.FAILED, reason="Invalid Base64 image data")
            
    # 2. Process check-in with concurrency limit
    async with semaphore:
        # Use run_in_threadpool for CPU-bound AI task to avoid blocking event loop
        result = await run_in_threadpool(service.process_frame, frame)
        
    if not result:
        raise FaceDetectionError()
        
    return result
