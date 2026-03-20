import requests
import base64
import cv2
import numpy as np
import time

def test_base64_checkin():
    url = "http://localhost:8000/api/v1/checkin/process"
    
    # Create a dummy image
    img = np.zeros((720, 1280, 3), dtype=np.uint8)
    cv2.putText(img, "Test Face", (400, 360), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
    
    _, buffer = cv2.imencode('.jpg', img)
    img_base64 = base64.b64encode(buffer).decode('utf-8')
    img_with_prefix = f"data:image/jpeg;base64,{img_base64}"
    
    payload = {
        "image_base64": img_with_prefix
    }
    
    print(f"Sending Check-in request with Base64 (Size: {len(img_with_prefix) / 1024:.2f} KB)...")
    start_time = time.time()
    response = requests.post(url, json=payload)
    end_time = time.time()
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Body: {response.json()}")
    print(f"Time taken: {end_time - start_time:.4f} seconds")

def test_base64_enrollment():
    url = "http://localhost:8000/api/v1/enroll/batch"
    
    # Create 5 dummy images
    images_base64 = []
    for i in range(5):
        img = np.zeros((720, 1280, 3), dtype=np.uint8)
        cv2.putText(img, f"Pose {i+1}", (400, 360), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
        _, buffer = cv2.imencode('.jpg', img)
        images_base64.append(base64.b64encode(buffer).decode('utf-8'))
        
    payload = {
        "employee_id": "TEST_B64_001",
        "name": "Base64 Test User",
        "images_base64": images_base64
    }
    
    total_size = sum(len(s) for s in images_base64) / 1024
    print(f"\nSending Enrollment request with 5 Base64 images (Total Size: {total_size:.2f} KB)...")
    start_time = time.time()
    response = requests.post(url, json=payload)
    end_time = time.time()
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Body: {response.json()}")
    print(f"Time taken: {end_time - start_time:.4f} seconds")

if __name__ == "__main__":
    try:
        test_base64_checkin()
        test_base64_enrollment()
    except Exception as e:
        print(f"Error: {e}. Is the server running at localhost:8000?")
