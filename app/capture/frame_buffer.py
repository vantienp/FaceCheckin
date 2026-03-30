from collections import deque
import threading
import numpy as np
from typing import Optional

class FrameBuffer:
    """
    A thread-safe buffer for storing the most recent camera frames.
    Uses a fixed-size deque to automatically drop older frames when full.
    """
    def __init__(self, max_size: int = 5):
        self.buffer = deque(maxlen=max_size)
        self.lock = threading.Lock()
        
    def push(self, frame: np.ndarray):
        """Add a new frame to the buffer."""
        with self.lock:
            self.buffer.append(frame)
            
    def get_latest(self) -> Optional[np.ndarray]:
        """Retrieve the most recent frame without removing it from the buffer."""
        with self.lock:
            if len(self.buffer) > 0:
                return self.buffer[-1]
            return None
            
    def pop_latest(self) -> Optional[np.ndarray]:
        """Retrieve and remove the most recent frame from the buffer."""
        with self.lock:
            if len(self.buffer) > 0:
                return self.buffer.pop()
            return None

    def pop_oldest(self) -> Optional[np.ndarray]:
        """Retrieve and remove the oldest frame from the buffer."""
        with self.lock:
            if len(self.buffer) > 0:
                return self.buffer.popleft()
            return None
            
    def is_empty(self) -> bool:
        """Check if the buffer is empty."""
        with self.lock:
            return len(self.buffer) == 0
            
    def clear(self):
        """Clear all frames from the buffer."""
        with self.lock:
            self.buffer.clear()
            
    def __len__(self) -> int:
        with self.lock:
            return len(self.buffer)
