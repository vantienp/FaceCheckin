import cv2
import numpy as np
import base64
import httpx
from fastapi import APIRouter, Depends, HTTPException
from app.api.schemas import CheckinRequest, CheckinResponse
from app.api.deps import get_checkin_service, get_http_client
from app.services.checkin_service import CheckinService
from app.utils.network_ops import download_image_async
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("CheckinAPI")

def decode_base64_image(base64_str: str) -> np.ndarray:
    """Decode base64 string to OpenCV BGR image."""
    try:
        if "," in base64_str:
            base64_str = base64_str.split(",")[1]
            
        img_bytes = base64.b64decode(base64_str)
        img_arr = np.frombuffer(img_bytes, dtype=np.uint8)
        img = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise ValueError("Failed to decode image.")
        return img
    except Exception as e:
        logger.error(f"Image decode error: {e}")
        raise HTTPException(status_code=400, detail="Invalid base64 image data")

@router.post("/process", response_model=CheckinResponse)
async def process_checkin(
    request: CheckinRequest,
    service: CheckinService = Depends(get_checkin_service),
    http_client: httpx.AsyncClient = Depends(get_http_client)
):
    """
    Process face check-in from either a base64 encoded image or an image URL.
    """
    logger.info("Processing check-in request via API.")
    
    # 1. Get frame (from URL or Base64)
    if request.image_url:
        frame = await download_image_async(request.image_url, http_client)
        if frame is None:
            return CheckinResponse(status="FAILED", reason="Failed to download image from URL")
    else:
        frame = decode_base64_image(request.image_base64)
    
    # 2. Process check-in
    try:
        # CheckinService.process_frame is still synchronous as it runs AI models.
        # AI models should ideally run in a threadpool if they block for too long, 
        # but for now we keep it simple or use run_in_threadpool if needed.
        result = service.process_frame(frame)
        if not result:
            return CheckinResponse(status="FAILED", reason="No face detected")
            
        return CheckinResponse(**result)
    except Exception as e:
        logger.error(f"Check-in processing error: {e}")
        return CheckinResponse(status="FAILED", reason="Internal processing error")
