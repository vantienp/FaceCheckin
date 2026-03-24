from typing import Any, Dict, Optional

class AIBackendException(Exception):
    """Base class for all AI Backend exceptions"""
    def __init__(self, message: str, status_code: int = 500, detail: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.detail = detail

class FaceDetectionError(AIBackendException):
    """Raised when face detection fails or no face is found"""
    def __init__(self, message: str = "No face detected in the image"):
        super().__init__(message, status_code=200) # Still 200 as per business logic requirement for status: FAILED

class LivenessFailedException(AIBackendException):
    """Raised when liveness check fails"""
    def __init__(self, message: str = "Liveness check failed"):
        super().__init__(message, status_code=200)

class UserNotFoundError(AIBackendException):
    """Raised when an employee is not found in the database"""
    def __init__(self, employee_id: str):
        super().__init__(f"Employee with ID {employee_id} not found", status_code=404)

class AntiSpamException(AIBackendException):
    """Raised when a user triggers anti-spam protection"""
    def __init__(self, message: str = "Thao tác quá nhanh, vui lòng thử lại sau giây lát."):
        super().__init__(message, status_code=200)
