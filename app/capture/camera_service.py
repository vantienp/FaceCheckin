import logging
import cv2
import threading
import time
from typing import Optional, Tuple
import numpy as np

from app.configs.setting import settings
from app.capture.frame_buffer import FrameBuffer
from app.core.logger import get_logger

logger = get_logger("CameraService", console_level=logging.INFO)

class CameraService:
    """
    Service for managing camera input using OpenCV.
    Runs a background thread to continuously capture frames and store them in a buffer.
    """
    def __init__(self, camera_id: int = 0, buffer_size: int = 3):
        self.camera_id = camera_id
        self.width = settings.get("camera", "width", default=1280)
        self.height = settings.get("camera", "height", default=720)
        self.flip_horizontal = settings.get("camera", "flip_horizontal", default=False)
        
        self.cap: Optional[cv2.VideoCapture] = None
        self.buffer = FrameBuffer(max_size=buffer_size)
        
        self.is_running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        
    def _open_camera(self) -> bool:
        """Initialize OpenCV camera capture."""
        try:
            # Explicitly release before re-opening to clear OS-level locks
            if self.cap:
                self.cap.release()
                
            self.cap = cv2.VideoCapture(self.camera_id)
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera with ID: {self.camera_id}")
                return False
                
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            
            # Wait a bit for hardware to stabilize
            time.sleep(0.5)
            
            # Re-read actual resolution (some cameras might not support requested resolution)
            actual_w = self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            actual_h = self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            logger.info(f"Camera opened. Requested: {self.width}x{self.height}, Actual: {actual_w}x{actual_h}")
            
            return True
        except Exception as e:
            logger.error(f"Error opening camera: {e}")
            return False

    def start(self) -> bool:
        """Start the background capture thread."""
        if self.is_running:
            return True
            
        # Ensure buffer is fresh on start
        self.buffer.clear()
        
        if not self._open_camera():
            return False
            
        self._stop_event.clear()
        self.is_running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()
        logger.info("Camera service started.")
        return True

    def stop(self):
        """Stop the background capture thread and release the camera."""
        self.is_running = False
        self._stop_event.set()
        
        if self._thread:
            self._thread.join(timeout=2.0)
            
        if self.cap:
            self.cap.release()
            self.cap = None
            
        logger.info("Camera service stopped.")

    def _capture_loop(self):
        """Internal loop to continuously capture frames."""
        while not self._stop_event.is_set():
            if self.cap is None:
                break
                
            ret, frame = self.cap.read()
            if not ret:
                logger.warning("Failed to read frame from camera. Retrying...")
                time.sleep(0.1)
                continue
            
            # Apply horizontal flip if enabled
            if self.flip_horizontal:
                frame = cv2.flip(frame, 1)
                
            # Push the frame to the buffer
            self.buffer.push(frame)
            
            # Small sleep to prevent 100% CPU usage if camera is too fast
            # but usually cap.read() blocks until next frame is available
            time.sleep(0.001)

    def read(self) -> Optional[np.ndarray]:
        """Get the latest frame from the buffer."""
        return self.buffer.get_latest()

    def pop_latest(self) -> Optional[np.ndarray]:
        """Get and remove the latest frame from the buffer."""
        return self.buffer.pop_latest()

    def get_resolution(self) -> Tuple[int, int]:
        return self.width, self.height

    def __del__(self):
        self.stop()
