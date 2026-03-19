import httpx
import numpy as np
import cv2
from typing import Optional
from app.core.logger import get_logger
from app.core.config import settings

logger = get_logger("NetworkOps")

async def download_image_async(url: str, client: httpx.AsyncClient) -> Optional[np.ndarray]:
    """
    Download an image from a URL and convert it to an OpenCV BGR matrix.
    Uses httpx.AsyncClient to avoid blocking the event loop.
    """
    try:
        logger.info(f"Downloading image from: {url}")
        
        response = await client.get(url, timeout=settings.network.request_timeout)
        response.raise_for_status()
        
        # Convert bytes directly to numpy array
        img_bytes = response.content
        img_arr = np.frombuffer(img_bytes, dtype=np.uint8)
        img = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)
        
        if img is None:
            logger.error(f"Failed to decode image from URL: {url}")
            return None
            
        return img
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error downloading image: {e.response.status_code} for {url}")
        return None
    except Exception as e:
        logger.error(f"Error downloading image from {url}: {e}")
        return None
