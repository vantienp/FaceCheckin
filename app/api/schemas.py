from pydantic import BaseModel, Field, model_validator
from typing import List, Optional

class CheckinRequest(BaseModel):
    """
    Request model for check-in via image.
    Supports either Base64 string or image URL.
    """
    image_base64: Optional[str] = Field(None, description="Base64 encoded image string")
    image_url: Optional[str] = Field(None, description="URL of the image (e.g. Azure Blob URL)")

    @model_validator(mode='after')
    def check_at_least_one(self) -> 'CheckinRequest':
        if not self.image_base64 and not self.image_url:
            raise ValueError('Either image_base64 or image_url must be provided')
        return self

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
    Requires exactly 5 images representing different poses.
    Supports either Base64 strings or image URLs.
    """
    employee_id: str = Field(..., description="Unique employee identifier")
    name: str = Field(..., description="Full name of the employee")
    department: Optional[str] = None
    images_base64: Optional[List[str]] = Field(
        None, 
        min_length=5, 
        max_length=5, 
        description="Array of 5 base64 encoded images"
    )
    images_urls: Optional[List[str]] = Field(
        None,
        min_length=5,
        max_length=5,
        description="Array of 5 image URLs"
    )

    @model_validator(mode='after')
    def check_at_least_one_batch(self) -> 'EnrollmentBatchRequest':
        if not self.images_base64 and not self.images_urls:
            raise ValueError('Either images_base64 or images_urls must be provided')
        return self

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
