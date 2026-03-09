import cv2
import time
import numpy as np
from app.vision.detector import SCRFDDetector
from app.vision.alignment import FaceAligner
from app.ai.liveness import LivenessCheck
from app.ai.embedder import FaceEmbedder
from app.capture.camera_service import CameraService

def test_ai():
    print("Initializing AI components...")
    camera = CameraService(camera_id=0)
    detector = SCRFDDetector(conf_thresh=0.5)
    aligner = FaceAligner(output_size=112)
    liveness = LivenessCheck()
    embedder = FaceEmbedder()
    
    if not camera.start():
        print("Failed to start camera.")
        return
        
    print("Camera started. Verification in progress...")
    time.sleep(2)
    
    embeddings = []
    max_frames = 5
    
    try:
        found_count = 0
        for i in range(20): # Try up to 20 frames to find 5 faces
            if found_count >= max_frames:
                break
                
            frame = camera.read()
            if frame is None:
                continue
                
            faces = detector.detect(frame)
            if not faces:
                continue
                
            # Take the largest face
            faces.sort(key=lambda x: (x.bbox[2]-x.bbox[0])*(x.bbox[3]-x.bbox[1]), reverse=True)
            face = faces[0]
            
            # Align
            aligned = aligner.align(frame, face.landmark)
            
            # Liveness
            is_real = liveness.is_real(aligned)
            
            # Embed
            emb = embedder.embed(aligned)
            embeddings.append(emb)
            
            print(f"Captured face {found_count+1}: Liveness={is_real}, Embedding norm={np.linalg.norm(emb):.4f}")
            found_count += 1
            time.sleep(0.1)
            
        if len(embeddings) < 2:
            print("Not enough embeddings collected for comparison.")
            return

        print("\n--- Cosine Similarity Comparison (Frame 1 vs Others) ---")
        base_emb = embeddings[0]
        for i in range(1, len(embeddings)):
            sim = np.dot(base_emb, embeddings[i])
            print(f"Frame 1 vs Frame {i+1}: Similarity = {sim:.4f}")
            
        if np.mean([np.dot(base_emb, e) for e in embeddings[1:]]) > 0.8:
            print("\nAI components verification PASSED (Stable embeddings).")
        else:
            print("\nAI components verification FAILED or check face stability.")
            
    finally:
        camera.stop()

if __name__ == "__main__":
    test_ai()
