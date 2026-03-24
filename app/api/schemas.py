from pydantic import BaseModel, Field
from typing import List, Optional
from app.core.types import CheckinStatus, EnrollmentStatus

class CheckinRequest(BaseModel):
    """
    Request model for check-in via image.
    Supports Base64 encoded image string.
    """
    image_base64: str = Field(..., description="Base64 encoded image string")

class CheckinResponse(BaseModel):
    """
    Response model for check-in process.
    """
    status: CheckinStatus = Field(..., description="SUCCESS, FAILED, SPAM, or UNRECOGNIZED")
    employee_id: Optional[str] = None
    name: Optional[str] = None
    score: Optional[float] = None
    liveness_score: Optional[float] = None
    reason: Optional[str] = None

class EnrollmentBatchRequest(BaseModel):
    """
    Request model for batch enrollment (one-shot).
    Requires exactly 5 images representing different poses via Base64 strings.
    """
    employee_id: str = Field(..., description="Unique employee identifier")
    name: str = Field(..., description="Full name of the employee")
    department: Optional[str] = None
    images_base64: List[str] = Field(
        ...,
        min_length=5,
        max_length=5,
        description="Array of 5 Base64 encoded image strings"
    )

class EnrollmentResponse(BaseModel):
    """
    Response model for enrollment process.
    """
    status: EnrollmentStatus = Field(..., description="SUCCESS or FAILED")
    reason: Optional[str] = None

class FaceBoxSchema(BaseModel):
    """
    Coordinates of a detected face.
    """
    bbox: List[float] = Field(..., description="[x1, y1, x2, y2]")
    score: float = Field(..., description="Confidence score")

class DetectionResponse(BaseModel):
    """
    Response for standalone face detection API.
    """
    status: str
    faces: List[FaceBoxSchema]
    count: int

class EmployeeSchema(BaseModel):
    employee_id: str
    name: str
    department: Optional[str] = None

class LogSchema(BaseModel):
    id: int
    employee_id: Optional[str] = None
    name: Optional[str] = None
    timestamp: str
    type: Optional[str] = None
    score: Optional[float] = None
    liveness_score: Optional[float] = None
    status: str
    reason: Optional[str] = None
