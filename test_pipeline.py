import cv2
import time
import numpy as np
from app.pipeline.face_pipeline import FacePipeline
from app.capture.camera_service import CameraService

def test_pipeline():
    print("Starting Pipeline Integration Test...")
    pipeline = FacePipeline()
    camera = CameraService()
    camera.start()
    
    time.sleep(1) # Wait for camera to stabilize
    
    try:
        print("Capturing frame for processing...")
        frame = camera.read()
        if frame is None:
            print("Failed to capture frame.")
            return

        start_time = time.time()
        results = pipeline.process(frame)
        end_time = time.time()
        
        print(f"\nPipeline processed in {(end_time - start_time)*1000:.2f} ms")
        print(f"Detected {len(results)} face(s)")
        
        for i, res in enumerate(results):
            print(f"Face {i+1}:")
            print(f"  BBox: {res.bbox}")
            print(f"  Liveness: {res.liveness}")
            if res.embedding is not None:
                print(f"  Embedding Norm: {np.linalg.norm(res.embedding):.4f}")
                print(f"  Embedding Shape: {res.embedding.shape}")
            else:
                print("  Embedding: None (Face might be fake)")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        camera.stop()
        print("Test completed.")

if __name__ == "__main__":
    test_pipeline()
