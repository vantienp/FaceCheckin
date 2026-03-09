import cv2
import time
import os
import numpy as np
from app.vision.detector import SCRFDDetector
from app.vision.alignment import FaceAligner
from app.capture.camera_service import CameraService

def test_alignment():
    print("Initializing Camera, Detector and Aligner...")
    camera = CameraService(camera_id=0)
    detector = SCRFDDetector(conf_thresh=0.5)
    aligner = FaceAligner(output_size=112)
    
    # Create debug directory if it doesn't exist
    os.makedirs("data/debug", exist_ok=True)
    
    if not camera.start():
        print("Failed to start camera.")
        return
        
    print("Camera started. Aligning faces...")
    time.sleep(2) # Warmup
    
    try:
        # Try to capture a few frames and align
        found_face = False
        for i in range(30):
            frame = camera.read()
            if frame is None:
                continue
                
            faces = detector.detect(frame)
            
            if len(faces) > 0:
                found_face = True
                print(f"Found {len(faces)} face(s) at frame {i+1}")
                
                # Align the first face
                face = faces[0]
                aligned_face = aligner.align(frame, face.landmark)
                
                # Draw on original frame for context
                x1, y1, x2, y2 = map(int, face.bbox)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                for lm in face.landmark:
                    lx, ly = map(int, lm)
                    cv2.circle(frame, (lx, ly), 2, (0, 0, 255), -1)
                
                # Save results
                cv2.imwrite("data/debug/align_original.jpg", frame)
                cv2.imwrite("data/debug/align_result.jpg", aligned_face)
                
                print(f"Saved original to data/debug/align_original.jpg")
                print(f"Saved aligned face to data/debug/align_result.jpg")
                break # Just test one face
            
            time.sleep(0.1)
            
        if not found_face:
            print("No faces detected.")
        else:
            print("Alignment test finished successfully.")
            
    finally:
        camera.stop()

if __name__ == "__main__":
    test_alignment()
