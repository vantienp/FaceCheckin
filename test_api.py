import pytest
from fastapi.testclient import TestClient
import base64
import cv2
import numpy as np
import os
from app.main import app
from app.api.deps import get_db, get_faiss_db

client = TestClient(app)

def get_test_image_bytes():
    # Create a dummy image for testing (black image)
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    _, buffer = cv2.imencode('.jpg', img)
    return buffer.tobytes()

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_checkin_file_no_face():
    img_bytes = get_test_image_bytes()
    response = client.post(
        "/api/v1/checkin/process-file",
        files={"file": ("test.jpg", img_bytes, "image/jpeg")}
    )
    assert response.status_code == 200
    # Should fail because it's a black image (no face)
    assert response.json()["status"] == "FAILED"
    assert "No face detected" in response.json()["reason"]

def test_enroll_batch_file_invalid_count():
    img_bytes = get_test_image_bytes()
    # Sending only 3 files instead of 5
    files = [("files", ("test1.jpg", img_bytes, "image/jpeg")) for _ in range(3)]
    response = client.post(
        "/api/v1/enroll/batch-file",
        data={"employee_id": "test_emp", "name": "Test User"},
        files=files
    )
    # The endpoint should check the count
    assert response.status_code == 200
    assert response.json()["status"] == "FAILED"
    assert "Exactly 5 images are required" in response.json()["reason"]

def test_enroll_batch_file_no_face():
    img_bytes = get_test_image_bytes()
    files = [("files", (f"test{i}.jpg", img_bytes, "image/jpeg")) for i in range(5)]
    response = client.post(
        "/api/v1/enroll/batch-file",
        data={"employee_id": "test_emp", "name": "Test User"},
        files=files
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
