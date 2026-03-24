import pytest
from fastapi.testclient import TestClient
import numpy as np
from app.main import app
from app.api.deps import get_employee_repo, get_matcher

client = TestClient(app)

def test_admin_list_employees():
    response = client.get("/api/v1/admin/employees")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_admin_list_logs():
    response = client.get("/api/v1/admin/logs")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_admin_delete_non_existent_employee():
    response = client.delete("/api/v1/admin/employees/non_existent_id_12345")
    # It might return 404 or 200 depending on implementation if not found in either
    assert response.status_code in [200, 404] 
