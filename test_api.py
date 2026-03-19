import pytest
from fastapi.testclient import TestClient
import base64
import cv2
import numpy as np
import os
from app.main import app
from app.api.deps import get_db, get_faiss_db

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

def test_checkin_no_face():
    img_b64 = get_test_image_base64()
    response = client.post(
        "/api/v1/checkin/process",
        json={"image_base64": img_b64}
    )
    assert response.status_code == 200
    # Should fail because it's a black image (no face)
    assert response.json()["status"] == "FAILED"
    assert "No face detected" in response.json()["reason"]

def test_enroll_batch_invalid_count():
    response = client.post(
        "/api/v1/enroll/batch",
        json={
            "employee_id": "test_emp",
            "name": "Test User",
            "images_base64": [get_test_image_base64()] * 3 # Only 3, but expects 5
        }
    )
    # Pydantic should catch this (min_length=5)
    assert response.status_code == 422

def test_enroll_batch_no_face():
    img_b64 = get_test_image_base64()
    response = client.post(
        "/api/v1/enroll/batch",
        json={
            "employee_id": "test_emp",
            "name": "Test User",
            "images_base64": [img_b64] * 5
        }
    )
    assert response.status_code == 200
    assert response.json()["status"] == "FAILED"
    assert "Face not detected" in response.json()["reason"]

def test_checkin_invalid_url():
    response = client.post(
        "/api/v1/checkin/process",
        json={"image_url": "http://invalid-url.com/non-existent.jpg"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "FAILED"
    assert "Failed to download image from URL" in response.json()["reason"]
