import cv2
import time
import numpy as np
from app.vision.detector import SCRFDDetector
from app.capture.camera_service import CameraService

def test_detector():
    print("Initializing Camera and Detector...")
    camera = CameraService(camera_id=0)
    detector = SCRFDDetector(conf_thresh=0.5)
    
    if not camera.start():
        print("Failed to start camera.")
        return
        
    print("Camera started. Detecting faces...")
    time.sleep(2) # Warmup
    
    try:
        # Try to capture a few frames and detect
        found_face = False
        for i in range(20):
            frame = camera.read()
            if frame is None:
                continue
                
            start_time = time.perf_counter()
            faces = detector.detect(frame)
            end_time = time.perf_counter()
            
            latency = (end_time - start_time) * 1000
            print(f"Frame {i+1}: Detected {len(faces)} faces in {latency:.2f}ms")
            
            if len(faces) > 0:
                found_face = True
                # Draw on frame
                for face in faces:
                    x1, y1, x2, y2 = map(int, face.bbox)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    # Draw landmarks
                    for lm in face.landmark:
                        lx, ly = map(int, lm)
                        cv2.circle(frame, (lx, ly), 2, (0, 0, 255), -1)
                    
                    cv2.putText(frame, f"{face.score:.2f}", (x1, y1-10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                
                # Save the last frame with detection
                cv2.imwrite("data/debug/test_detector_result.jpg", frame)
                print(f"Saved detection result to data/debug/test_detector_result.jpg")
            
            time.sleep(0.1)
            
        if not found_face:
            print("No faces detected in 20 frames. Make sure you are in front of the camera.")
        else:
            print("Detector test finished successfully.")
            
    finally:
        camera.stop()

if __name__ == "__main__":
    test_detector()
