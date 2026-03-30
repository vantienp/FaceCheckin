import numpy as np
import os
import shutil
from app.recognition.faiss_db import FaissDB
from app.recognition.matcher import Matcher

def test_recognition():
    print("Initializing test data...")
    test_data_dir = "data/test_db"
    os.makedirs(test_data_dir, exist_ok=True)
    
    index_path = os.path.join(test_data_dir, "test.index")
    map_path = os.path.join(test_data_dir, "test.pkl")
    
    # Clean up old test data if exists
    if os.path.exists(index_path): os.remove(index_path)
    if os.path.exists(map_path): os.remove(map_path)
    
    db = FaissDB(index_path=index_path, id_map_path=map_path)
    matcher = Matcher(db=db)
    
    # Create two dummy normalized embeddings
    alice_emb = np.random.randn(512).astype('float32')
    alice_emb /= np.linalg.norm(alice_emb)
    
    bob_emb = np.random.randn(512).astype('float32')
    bob_emb /= np.linalg.norm(bob_emb)
    
    # 1. Test Add
    print("Testing Add...")
    matcher.add_employee("Alice", alice_emb)
    matcher.add_employee("Bob", bob_emb)
    
    # 2. Test Match (Exact)
    print("Testing Match (Exact)...")
    res_id, score = matcher.match(alice_emb)
    print(f"Search Alice: Found {res_id}, Score: {score:.4f}")
    assert res_id == "Alice"
    
    res_id, score = matcher.match(bob_emb)
    print(f"Search Bob: Found {res_id}, Score: {score:.4f}")
    assert res_id == "Bob"
    
    # 3. Test Match (With small noise)
    print("Testing Match (With noise)...")
    alice_noisy = alice_emb + np.random.normal(0, 0.01, 512).astype('float32')
    alice_noisy /= np.linalg.norm(alice_noisy)
    res_id, score = matcher.match(alice_noisy)
    print(f"Search Alice Noisy: Found {res_id}, Score: {score:.4f}")
    assert res_id == "Alice"
    
    # 4. Test Persistence (Save/Load)
    print("Testing Persistence...")
    db.save()
    
    db2 = FaissDB(index_path=index_path, id_map_path=map_path)
    matcher2 = Matcher(db=db2)
    res_id, score = matcher2.match(bob_emb)
    print(f"Search Bob (from reloaded DB): Found {res_id}, Score: {score:.4f}")
    assert res_id == "Bob"
    
    print("\nRecognition & Storage verification PASSED.")
    
    # Cleanup
    shutil.rmtree(test_data_dir)

if __name__ == "__main__":
    test_recognition()
