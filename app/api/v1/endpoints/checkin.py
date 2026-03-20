import cv2
import numpy as np
import httpx
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from app.api.schemas import CheckinRequest, CheckinResponse
from app.api.deps import get_checkin_service, get_http_client
from app.services.checkin_service import CheckinService
from app.utils.network_ops import download_image_async
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("CheckinAPI")

@router.post("/process", response_model=CheckinResponse)
async def process_checkin(
    request: CheckinRequest,
    service: CheckinService = Depends(get_checkin_service),
    http_client: httpx.AsyncClient = Depends(get_http_client)
):
    """
    Process face check-in from an image URL.
    """
    logger.info(f"Processing check-in request via URL: {request.image_url}")
    
    # 1. Download image
    frame = await download_image_async(request.image_url, http_client)
    if frame is None:
        return CheckinResponse(status="FAILED", reason="Failed to download image from URL")
    
    # 2. Process check-in
    try:
        result = service.process_frame(frame)
        if not result:
            return CheckinResponse(status="FAILED", reason="No face detected")
            
        return CheckinResponse(**result)
    except Exception as e:
        logger.error(f"Check-in processing error: {e}")
        return CheckinResponse(status="FAILED", reason="Internal processing error")

@router.post("/process-file", response_model=CheckinResponse)
async def process_checkin_file(
    file: UploadFile = File(...),
    service: CheckinService = Depends(get_checkin_service)
):
    """
    Process face check-in from a multipart uploaded file.
    """
    logger.info(f"Processing check-in request via file: {file.filename}")
    
    try:
        # 1. Read and decode image
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return CheckinResponse(status="FAILED", reason="Invalid image file")
            
        # 2. Process check-in
        result = service.process_frame(frame)
        if not result:
            return CheckinResponse(status="FAILED", reason="No face detected")
            
        return CheckinResponse(**result)
    except Exception as e:
        logger.error(f"Check-in file processing error: {e}")
        return CheckinResponse(status="FAILED", reason=f"Internal processing error: {str(e)}")

