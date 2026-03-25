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
        super().__init__(message, status_code=200)

class LivenessFailedException(AIBackendException):
    """Raised when liveness check fails (spoof detected)"""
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

class StorageError(AIBackendException):
    """Raised when a database or file system operation fails"""
    def __init__(self, message: str, detail: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=500, detail=detail)

class ModelLoadError(AIBackendException):
    """Raised when an ONNX model fails to load"""
    def __init__(self, model_path: str, error_detail: str):
        super().__init__(f"Failed to load model at {model_path}: {error_detail}", status_code=500)

class ImageProcessError(AIBackendException):
    """Raised when image decoding or preprocessing fails"""
    def __init__(self, message: str = "Invalid image data"):
        super().__init__(message, status_code=400)

class ValidationError(AIBackendException):
    """Raised when input data fails business logic validation"""
    def __init__(self, message: str):
        super().__init__(message, status_code=400)
