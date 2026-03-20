from pydantic import BaseModel, Field, model_validator
from typing import List, Optional

class CheckinRequest(BaseModel):
    """
    Request model for check-in via image.
    Supports image URL.
    """
    image_url: str = Field(..., description="URL of the image (e.g. Azure Blob URL)")

class CheckinResponse(BaseModel):
    """
    Response model for check-in process.
    """
    status: str = Field(..., description="SUCCESS, FAILED, SPAM, or UNRECOGNIZED")
    employee_id: Optional[str] = None
    name: Optional[str] = None
    score: Optional[float] = None
    reason: Optional[str] = None

class EnrollmentBatchRequest(BaseModel):
    """
    Request model for batch enrollment (one-shot).
    Requires exactly 5 images representing different poses via image URLs.
    """
    employee_id: str = Field(..., description="Unique employee identifier")
    name: str = Field(..., description="Full name of the employee")
    department: Optional[str] = None
    images_urls: List[str] = Field(
        ...,
        min_length=5,
        max_length=5,
        description="Array of 5 image URLs"
    )

class EnrollmentResponse(BaseModel):
    """
    Response model for enrollment process.
    """
    status: str = Field(..., description="SUCCESS or FAILED")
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
