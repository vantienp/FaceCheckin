import pytest
from fastapi.testclient import TestClient
import base64
import cv2
import numpy as np
import os
from app.main import app
from app.api.deps import get_db, get_faiss_db
from app.core.types import CheckinStatus, EnrollmentStatus

client = TestClient(app)

def get_test_image_base64():
    # Create a dummy image for testing (black image)
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    _, buffer = cv2.imencode('.jpg', img)
    return base64.b64encode(buffer).decode('utf-8')

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_checkin_base64_no_face():
    b64_str = get_test_image_base64()
    response = client.post(
        "/api/v1/checkin/process",
        json={"image_base64": b64_str}
    )
    assert response.status_code == 200
    # Should fail because it's a black image (no face)
    assert response.json()["status"] == CheckinStatus.FAILED.value
    assert "No face detected" in response.json()["reason"]

def test_enroll_batch_base64_invalid_count():
    b64_str = get_test_image_base64()
    # Sending only 3 files instead of 5
    images = [b64_str for _ in range(3)]
    response = client.post(
        "/api/v1/enroll/batch",
        json={
            "employee_id": "test_emp", 
            "name": "Test User",
            "images_base64": images
        }
    )
    # Pydantic schema enforces exactly 5 items, returning 422 Unprocessable Entity
    assert response.status_code == 422

def test_enroll_batch_base64_no_face():
    b64_str = get_test_image_base64()
    images = [b64_str for _ in range(5)]
    response = client.post(
        "/api/v1/enroll/batch",
        json={
            "employee_id": "test_emp", 
            "name": "Test User",
            "images_base64": images
        }
    )
    assert response.status_code == 200
    assert response.json()["status"] == EnrollmentStatus.FAILED.value
    assert "Face not detected" in response.json()["reason"]

def test_checkin_invalid_base64():
    response = client.post(
        "/api/v1/checkin/process",
        json={"image_base64": "invalid-base64-string-@#$%^"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == CheckinStatus.FAILED.value
    assert "Invalid Base64 image data" in response.json()["reason"]
