import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
import base64
import cv2
import numpy as np
from app.main import app
from app.api.deps import get_checkin_service, get_enrollment_service
from app.core.exceptions import StorageError

client = TestClient(app, raise_server_exceptions=False)

def get_test_image_base64():
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    _, buffer = cv2.imencode('.jpg', img)
    return base64.b64encode(buffer).decode('utf-8')

def test_checkin_technical_failure():
    # Mock the service to raise a StorageError
    mock_service = MagicMock()
    mock_service.process_frame.side_effect = StorageError("DB Connection Lost")
    
    app.dependency_overrides[get_checkin_service] = lambda: mock_service
    
    b64_str = get_test_image_base64()
    response = client.post(
        "/api/v1/checkin/process",
        json={"image_base64": b64_str}
    )
    
    # Reset overrides
    app.dependency_overrides = {}
    
    # Should return 500 (from AIBackendException.status_code)
    assert response.status_code == 500
    assert response.json()["status"] == "FAILED"
    assert "DB Connection Lost" in response.json()["reason"]

def test_enroll_technical_failure():
    # Mock the service to raise a StorageError
    mock_service = MagicMock()
    mock_service.enroll.side_effect = StorageError("Disk Full")
    
    # Also need to mock capture_pose as it's called by the endpoint
    mock_service.capture_pose.return_value = np.random.rand(512)
    
    app.dependency_overrides[get_enrollment_service] = lambda: mock_service
    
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
    
    app.dependency_overrides = {}
    
    assert response.status_code == 500
    assert response.json()["status"] == "FAILED"
    assert "Disk Full" in response.json()["reason"]

def test_unhandled_exception():
    # Mock to raise a generic Exception
    mock_service = MagicMock()
    mock_service.process_frame.side_effect = Exception("Strange Bug")
    
    app.dependency_overrides[get_checkin_service] = lambda: mock_service
    
    b64_str = get_test_image_base64()
    response = client.post(
        "/api/v1/checkin/process",
        json={"image_base64": b64_str}
    )
    
    app.dependency_overrides = {}
    
    # Should return 500 (from general_exception_handler)
    assert response.status_code == 500
    assert response.json()["status"] == "FAILED"
    assert response.json()["reason"] == "Internal Server Error"

if __name__ == "__main__":
    pytest.main([__file__])
