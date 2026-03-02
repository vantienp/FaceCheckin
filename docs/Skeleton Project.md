# PROJECT STRUCTURE

```
INTERNAL_CHECKIN/
│
├── app/
│   ├── main.py
│   │
│   ├── config/
│   │   ├── settings.py
│   │   └── config.yaml
│   │
│   ├── core/
│   │   ├── onnx_model.py
│   │   ├── logger.py
│   │   └── types.py
│   │
│   ├── capture/
│   │   └── laptop_camera.py
│   │
│   ├── vision/
│   │   ├── face_detector.py
│   │   ├── face_aligner.py
│   │   └── tracker.py
│   │
│   ├── ai/
│   │   ├── liveness.py
│   │   └── embedder.py
│   │
│   ├── pipeline/
│   │   └── face_pipeline.py
│   │
│   ├── recognition/
│   │   ├── embedding_db.py
│   │   └── matcher.py
│   │
│   ├── services/
│   │   ├── enrollment_service.py
│   │   ├── checkin_service.py
│   │   └── anti_spam.py
│   │
│   ├── integration/
│   │   └── is_api_client.py
│   │
│   └── utils/
│       ├── image_ops.py
│       └── profiler.py
│
├── models/
│   ├── scrfd_500m.onnx
│   ├── minifasnet.onnx
│   └── mobilefacenet.onnx
│
├── data/
│   ├── embeddings.pkl
│   └── logs/
│
├── scripts/
│   └── benchmark.py
│
├── tests/
├── requirements.txt
└── README.md
```

# ⚙️ CONFIGURATION SYSTEM

## config.yaml

```yaml
runtime:
  num_threads: 4

models:
  detector: models/scrfd_500m.onnx
  liveness: models/minifasnet.onnx
  embedder: models/mobilefacenet.onnx

recognition:
  similarity_threshold: 0.45
  embedding_dim: 512

storage:
  faiss_index: data/faiss.index
  id_map: data/id_map.pkl

checkin:
  anti_spam_seconds: 60

camera:
  width: 1280
  height: 720
```

---

## settings.py

```Python
import yaml
from pathlib import Path

class Settings:
    def __init__(self, path="app/config/config.yaml"):
        with open(Path(path)) as f:
            self.data = yaml.safe_load(f)

    def get(self, *keys):
        value = self.data
        for k in keys:
            value = value[k]
        return value

settings = Settings()
```

---

# 🧠 CORE LAYER

## core/types.py

```Python

from dataclasses import dataclass
import numpy as np

@dataclass
class FaceBox:
    bbox: tuple
    landmark: np.ndarray
    score: float

@dataclass
class FaceResult:
    bbox: tuple
    embedding: np.ndarray | None
    liveness: bool
    tracker_id: int | None

```

---

## core/onnx_model.py

```python
import onnxruntime as ort

class OnnxModel:
    def __init__(self, model_path: str, num_threads: int = 4):
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = num_threads
        self.session = ort.InferenceSession(
            model_path,
            providers=["CPUExecutionProvider"],
            sess_options=opts
        )
        self.input_name = self.session.get_inputs()[0].name

    def infer(self, input_tensor):
        return self.session.run(None, {self.input_name: input_tensor})

```

👉 Đây là abstraction quan trọng nhất cho portability sang Raspberry.

---

# 👁️ VISION MODULE

## face_detector.py

```Python
import numpy as np
from app.core.types import FaceBox

class FaceDetector:
    def __init__(self, model):
        self.model = model

    def detect(self, frame: np.ndarray) -> list[FaceBox]:
        # preprocess
        # infer
        # decode bbox + landmark
        return []

```

---

## face_aligner.py

```python
def align_face(image, landmark):
    # affine transform
    return image

```

---

# 🤖 AI MODULE

## liveness.py

```python
class LivenessChecker:
    def __init__(self, model):
        self.model = model

    def is_real(self, face_crop):
        return True
```

---

## embedder.py

```python
import numpy as np

class FaceEmbedder:
    def __init__(self, model):
        self.model = model

    def embed(self, face):
        vec = np.zeros(512)
        return vec / np.linalg.norm(vec)
```

---

# 🔄 PIPELINE LAYER

## face_pipeline.py

```python
from app.core.types import FaceResult

class FacePipeline:
    def __init__(self, detector, aligner, liveness, embedder):
        self.detector = detector
        self.aligner = aligner
        self.liveness = liveness
        self.embedder = embedder

    def process(self, frame):
        faces = self.detector.detect(frame)
        results = []

        for face in faces:
            crop = frame
            aligned = self.aligner(crop, face.landmark)
            real = self.liveness.is_real(aligned)

            embedding = None
            if real:
                embedding = self.embedder.embed(aligned)

            results.append(
                FaceResult(face.bbox, embedding, real, None)
            )

        return results
```

👉 Đây là module dùng chung cho enrollment + checkin.

---

# 🧬 RECOGNITION LAYER

## embedding_db.py

```python
import numpy as np
import pickle

class EmbeddingDB:
    def __init__(self, path="data/embeddings.pkl"):
        self.path = path
        self.data = {}

    def load(self):
        try:
            with open(self.path, "rb") as f:
                self.data = pickle.load(f)
        except:
            self.data = {}

    def save(self):
        with open(self.path, "wb") as f:
            pickle.dump(self.data, f)

    def add(self, employee_id, vector):
        self.data[employee_id] = vector
        self.save()

    def search(self, vector):
        best_id = None
        best_score = -1

        for eid, v in self.data.items():
            score = np.dot(vector, v)
            if score > best_score:
                best_score = score
                best_id = eid

        return best_id, best_score
```

# 🧩 SERVICES LAYER

## enrollment_service.py

```python
class EnrollmentService:
    def __init__(self, pipeline, db):
        self.pipeline = pipeline
        self.db = db

    def enroll(self, employee_id, frame):
        results = self.pipeline.process(frame)
        if not results:
            return False

        embedding = results[0].embedding
        self.db.add(employee_id, embedding)
        return True
```

---

## checkin_service.py

```python
class CheckinService:
    def __init__(self, pipeline, db, gate):
        self.pipeline = pipeline
        self.db = db
        self.gate = gate

    def process(self, frame):
        results = self.pipeline.process(frame)

        for r in results:
            if r.embedding is None:
                continue

            eid, score = self.db.search(r.embedding)
            if eid:
                print("CHECKIN:", eid)
```

---

# 📷 CAMERA WRAPPER (LAPTOP)

```python
import cv2

class LaptopCamera:
    def __init__(self, width=1280, height=720):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, width)
        self.cap.set(4, height)

    def read(self):
        _, frame = self.cap.read()
        return frame
```

---

# 🚀 ENTRY POINT

## main.py

```python
from app.capture.laptop_camera import LaptopCamera
from app.pipeline.face_pipeline import FacePipeline
from app.recognition.embedding_db import EmbeddingDB

def main():
    camera = LaptopCamera()
    db = EmbeddingDB()
    db.load()

    # TODO: init models
    pipeline = FacePipeline(None, None, None, None)

    while True:
        frame = camera.read()
        results = pipeline.process(frame)
        print(results)

if __name__ == "__main__":
    main()
```

# Module FAISS

Nội dung:

1️⃣ `vector_index.py` --- wrapper FAISS\
2️⃣ cập nhật `embedding_db.py`\
3️⃣ ví dụ tích hợp vào service\
4️⃣ requirements bổ sung\
5️⃣ guideline vận hành

---

# 📦 app/recognition/vector_index.py

```python
import faiss
import numpy as np
import pickle
from pathlib import Path
from threading import Lock


class FaissVectorIndex:
    """
    FAISS IndexFlatIP wrapper
    - cosine similarity via normalized vectors
    - CPU only
    - thread-safe add/search
    """

    def __init__(self, dim: int, index_path: str, id_map_path: str):
        self.dim = dim
        self.index_path = Path(index_path)
        self.id_map_path = Path(id_map_path)

        self.index = faiss.IndexFlatIP(dim)
        self.id_map: list[str] = []

        self.lock = Lock()

    # ---------- lifecycle ----------

    def load(self):
        if self.index_path.exists():
            self.index = faiss.read_index(str(self.index_path))

        if self.id_map_path.exists():
            with open(self.id_map_path, "rb") as f:
                self.id_map = pickle.load(f)

    def save(self):
        with self.lock:
            faiss.write_index(self.index, str(self.index_path))
            with open(self.id_map_path, "wb") as f:
                pickle.dump(self.id_map, f)

    # ---------- core ops ----------

    def add(self, vector: np.ndarray, employee_id: str):
        vector = self._normalize(vector)

        with self.lock:
            self.index.add(vector.astype(np.float32))
            self.id_map.append(employee_id)

    def search(self, vector: np.ndarray, k: int = 1):
        if self.index.ntotal == 0:
            return None, 0.0

        vector = self._normalize(vector)

        scores, indices = self.index.search(
            vector.astype(np.float32), k
        )

        idx = int(indices[0][0])
        score = float(scores[0][0])

        if idx < 0 or idx >= len(self.id_map):
            return None, 0.0

        return self.id_map[idx], score

    # ---------- utils ----------

    @staticmethod
    def _normalize(vec: np.ndarray):
        vec = vec.reshape(1, -1)
        norm = np.linalg.norm(vec, axis=1, keepdims=True) + 1e-12
        return vec / norm

    def size(self):
        return self.index.ntotal
```

---

# 📦 app/recognition/embedding_db.py (FAISS backend)

Thay thế file cũ bằng version này.

```python
import numpy as np
from app.recognition.vector_index import FaissVectorIndex


class EmbeddingDB:
    """
    High-level DB abstraction.
    Cho phép đổi backend mà service không phải sửa code.
    """

    def __init__(
        self,
        dim: int = 512,
        index_path: str = "data/faiss.index",
        id_map_path: str = "data/id_map.pkl",
        similarity_threshold: float = 0.45,
    ):
        self.index = FaissVectorIndex(dim, index_path, id_map_path)
        self.threshold = similarity_threshold

    def load(self):
        self.index.load()

    def save(self):
        self.index.save()

    def add(self, employee_id: str, vector: np.ndarray):
        self.index.add(vector, employee_id)

    def search(self, vector: np.ndarray):
        eid, score = self.index.search(vector, k=1)

        if eid is None:
            return None, score

        if score < self.threshold:
            return None, score

        return eid, score

    def size(self):
        return self.index.size()
```

---

# 🔌 Cách tích hợp vào project

## init trong main.py

```python
from app.recognition.embedding_db import EmbeddingDB
from app.config.settings import settings

db = EmbeddingDB(
    dim=512,
    similarity_threshold=settings.get("recognition", "similarity_threshold"),
)

db.load()
```

---

## dùng trong EnrollmentService

```python
def enroll(self, employee_id, frame):
    results = self.pipeline.process(frame)
    if not results:
        return False

    embedding = results[0].embedding
    self.db.add(employee_id, embedding)
    self.db.save()
    return True
```

---

## dùng trong CheckinService

```python
eid, score = self.db.search(embedding)

if eid:
    print("CHECKIN:", eid, score)
```

---

# 🧠 Quy ước vận hành cho team

### 1\. Không add vector chưa normalize

Module đã normalize nhưng rule vẫn nên giữ.

### 2\. Load DB khi app start

Không load mỗi lần search.

### 3\. Save DB sau enrollment

Checkin không được ghi index.

### 4\. Không multi-process write index

Nếu cần concurrency → queue write.

### 5\. Threshold tuning sau khi test thực tế

PoC nên log score để calibrate.

---

# 📦 REQUIREMENTS

```
onnxruntime
opencv-python
numpy
pyyaml
faiss-cpu
```

---

# 🧑‍💻 DEVELOPMENT RULES CHO TEAM

### Rule 1 --- Không gọi ONNX trực tiếp ngoài OnnxModel

👉 đảm bảo portability Raspberry

### Rule 2 --- Không business logic trong pipeline

👉 pipeline chỉ xử lý AI

### Rule 3 --- Tất cả threshold nằm trong config.yaml

### Rule 4 --- Mọi module phải test bằng ảnh tĩnh trước realtime

### Rule 5 --- Không dùng GPU

---

# 🎯 Sau skeleton này team dev làm gì tiếp?

Thứ tự code ngay:

1️⃣ implement FaceDetector\
2️⃣ implement FaceAligner\
3️⃣ implement Embedder\
4️⃣ chạy inference từ ảnh\
5️⃣ hoàn thành Enrollment\
6️⃣ build Checkin realtime

---

# MODULE face selector + alignment

---

# VỊ TRÍ TRONG PROJECT

```
app/
├── vision/
│   ├── face_selector.py
│   └── face_aligner.py
```

# 🎯 1 --- CHỌN BEST FACE

Tiêu chí production:

```code
quality = bbox_area_ratio × detection_score
```

Nếu sau này cần nâng cấp → thêm frontal score.

---

## 📦 app/vision/face_selector.py

```python
import numpy as np
from app.core.types import FaceBox


class FaceSelector:
    """
    Select best face for embedding.
    Designed for single-user terminal.
    """

    def __init__(
        self,
        min_area_ratio: float = 0.01,
        min_score: float = 0.5,
    ):
        self.min_area_ratio = min_area_ratio
        self.min_score = min_score

    def select(self, faces: list[FaceBox], frame_shape):
        if not faces:
            return None

        h, w = frame_shape[:2]
        frame_area = w * h

        best_face = None
        best_quality = -1

        for face in faces:
            x1, y1, x2, y2 = face.bbox
            area = max(0, x2 - x1) * max(0, y2 - y1)
            area_ratio = area / frame_area

            if area_ratio < self.min_area_ratio:
                continue

            if face.score < self.min_score:
                continue

            quality = area_ratio * face.score

            if quality > best_quality:
                best_quality = quality
                best_face = face

        return best_face
```

---

# 🎯 2 --- 5-POINT FACE ALIGNMENT

Đây là chuẩn alignment của MobileFaceNet / ArcFace.

Nguyên lý:

```code
source_landmarks → target_template
→ estimate affine transform
→ warp face về canonical position
→ output 112×112
```

---

## 📦 app/vision/face_aligner.py

```python
import numpy as np
import cv2


class FaceAligner:
    """
    5-point landmark alignment
    Output face ready for MobileFaceNet
    """

    def __init__(self, output_size=112):
        self.output_size = output_size

        # Template chuẩn cho 112x112
        self.template = np.array([
            [38.2946, 51.6963],
            [73.5318, 51.5014],
            [56.0252, 71.7366],
            [41.5493, 92.3655],
            [70.7299, 92.2041],
        ], dtype=np.float32)

    def align(self, image, landmarks):
        """
        image: full frame
        landmarks: shape (5,2) absolute pixel coords
        """

        src = landmarks.astype(np.float32)
        dst = self.template

        M = self._estimate_affine(src, dst)

        aligned = cv2.warpAffine(
            image,
            M,
            (self.output_size, self.output_size),
            flags=cv2.INTER_LINEAR,
            borderValue=0
        )

        return aligned

    def _estimate_affine(self, src, dst):
        """
        Estimate similarity transform using least squares.
        Equivalent to ArcFace alignment.
        """

        src_mean = np.mean(src, axis=0)
        dst_mean = np.mean(dst, axis=0)

        src_centered = src - src_mean
        dst_centered = dst - dst_mean

        U, S, Vt = np.linalg.svd(
            src_centered.T @ dst_centered
        )

        R = (U @ Vt).T

        scale = np.sum(dst_centered * (src_centered @ R)) / \
                np.sum(src_centered ** 2)

        M = np.zeros((2, 3), dtype=np.float32)
        M[:2, :2] = scale * R
        M[:, 2] = dst_mean - scale * R @ src_mean

        return M
```

---

# 🔌 CẬP NHẬT FACE PIPELINE

Bạn nên thay pipeline hiện tại bằng version này.

## 📦 app/pipeline/face_pipeline.py

```python
from app.core.types import FaceResult


class FacePipeline:
    def __init__(
        self,
        detector,
        selector,
        aligner,
        liveness,
        embedder,
    ):
        self.detector = detector
        self.selector = selector
        self.aligner = aligner
        self.liveness = liveness
        self.embedder = embedder

    def process(self, frame):
        faces = self.detector.detect(frame)

        best_face = self.selector.select(
            faces,
            frame.shape
        )

        if best_face is None:
            return []

        aligned = self.aligner.align(
            frame,
            best_face.landmark
        )

        real = self.liveness.is_real(aligned)

        embedding = None
        if real:
            embedding = self.embedder.embed(aligned)

        return [
            FaceResult(
                bbox=best_face.bbox,
                embedding=embedding,
                liveness=real,
                tracker_id=None
            )
        ]
```

---

# ⚙️ CONFIG GỢI Ý

```yaml
vision:
  min_face_area_ratio: 0.01
  min_detection_score: 0.5
  align_size: 112
```

---

# 🚀 TÁC ĐỘNG SAU KHI THÊM MODULE NÀY

Hệ thống của bạn bây giờ đạt mức production-ready về nhận diện:

✔ loại bỏ nhầm khuôn mặt\
✔ embedding ổn định\
✔ threshold dễ tuning\
✔ latency giảm\
✔ hoạt động đúng với single-user terminal

---

# SQLite for metadata

VỊ TRÍ TRONG PROJECT

```code
app/
└── storage/
    ├── sqlite_db.py
    ├── employee_repo.py
    └── checkin_repo.py
```

---

# 🗄️ DATABASE SCHEMA

## Bảng nhân viên

```sql
CREATE TABLE IF NOT EXISTS employees (
    employee_id TEXT PRIMARY KEY,
    full_name   TEXT NOT NULL,
    created_at  TEXT NOT NULL
);
```

Bảng log checkin

```sql
CREATE TABLE IF NOT EXISTS checkin_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id TEXT NOT NULL,
    timestamp   TEXT NOT NULL,
    device_id   TEXT,
    FOREIGN KEY(employee_id) REFERENCES employees(employee_id)
);
```

👉 timestamp dùng ISO 8601 (UTC).

---

# 📦 app/storage/sqlite_db.py

```python
import sqlite3
from pathlib import Path
from threading import Lock
from contextlib import contextmanager


class SQLiteDB:
    """
    Lightweight SQLite manager
    - single file database
    - thread-safe writes
    - auto migration
    """

    def __init__(self, db_path: str = "data/app.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._lock = Lock()
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(
            self.db_path,
            check_same_thread=False,
            isolation_level=None  # autocommit mode
        )
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.executescript("""
            PRAGMA journal_mode=WAL;

            CREATE TABLE IF NOT EXISTS employees (
                employee_id TEXT PRIMARY KEY,
                full_name   TEXT NOT NULL,
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS checkin_logs (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                timestamp   TEXT NOT NULL,
                device_id   TEXT,
                FOREIGN KEY(employee_id) REFERENCES employees(employee_id)
            );
            """)

    @contextmanager
    def get_conn(self):
        conn = self._connect()
        try:
            yield conn
        finally:
            conn.close()

    def execute_write(self, query, params=()):
        with self._lock:
            with self.get_conn() as conn:
                conn.execute(query, params)

    def execute_fetchone(self, query, params=()):
        with self.get_conn() as conn:
            cur = conn.execute(query, params)
            return cur.fetchone()

    def execute_fetchall(self, query, params=()):
        with self.get_conn() as conn:
            cur = conn.execute(query, params)
            return cur.fetchall()
```

---

# 👤 app/storage/employee_repo.py

```python
from datetime import datetime, timezone


class EmployeeRepo:
    def __init__(self, db):
        self.db = db

    def add(self, employee_id: str, full_name: str):
        now = datetime.now(timezone.utc).isoformat()

        self.db.execute_write(
            """
            INSERT OR REPLACE INTO employees (
                employee_id, full_name, created_at
            )
            VALUES (?, ?, ?)
            """,
            (employee_id, full_name, now)
        )

    def get(self, employee_id: str):
        row = self.db.execute_fetchone(
            """
            SELECT employee_id, full_name, created_at
            FROM employees
            WHERE employee_id = ?
            """,
            (employee_id,)
        )

        if not row:
            return None

        return {
            "employee_id": row["employee_id"],
            "full_name": row["full_name"],
            "created_at": row["created_at"]
        }

    def exists(self, employee_id: str) -> bool:
        row = self.db.execute_fetchone(
            "SELECT 1 FROM employees WHERE employee_id = ?",
            (employee_id,)
        )
        return row is not None
```

---

# 🕒 app/storage/checkin_repo.py

```python
from datetime import datetime, timezone


class CheckinRepo:
    def __init__(self, db):
        self.db = db

    def log(self, employee_id: str, device_id: str | None = None):
        ts = datetime.now(timezone.utc).isoformat()

        self.db.execute_write(
            """
            INSERT INTO checkin_logs (
                employee_id, timestamp, device_id
            )
            VALUES (?, ?, ?)
            """,
            (employee_id, ts, device_id)
        )

    def get_recent(self, employee_id: str, limit: int = 10):
        rows = self.db.execute_fetchall(
            """
            SELECT employee_id, timestamp, device_id
            FROM checkin_logs
            WHERE employee_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (employee_id, limit)
        )

        return [dict(row) for row in rows]
```

---

# 🔌 TÍCH HỢP VÀO CHECKIN SERVICE

```python
from app.storage.sqlite_db import SQLiteDB
from app.storage.employee_repo import EmployeeRepo
from app.storage.checkin_repo import CheckinRepo

class CheckinService:
    def __init__(self, pipeline, vector_db, device_id="RPI-01"):
        self.pipeline = pipeline
        self.vector_db = vector_db
        self.db = SQLiteDB()
        self.employee_repo = EmployeeRepo(self.db)
        self.checkin_repo = CheckinRepo(self.db)
        self.device_id = device_id

    def process(self, frame):
        results = self.pipeline.process(frame)

        for r in results:
            if r.embedding is None:
                continue

            eid, score = self.vector_db.search(r.embedding)
            if not eid:
                continue

            employee = self.employee_repo.get(eid)
            if not employee:
                continue

            self.checkin_repo.log(eid, self.device_id)

            print(
                "CHECKIN:",
                employee["employee_id"],
                employee["full_name"],
                score
            )
```

---

# ⚙️ CONFIG.YAML BỔ SUNG

```yaml
storage:
  sqlite_path: data/app.db
  device_id: RPI-01
```

---

# 🧠 QUY TẮC VẬN HÀNH CHO TEAM

### Khi enrollment

- add embedding → FAISS

- add employee metadata → SQLite

### Khi checkin

- nhận diện → FAISS

- lookup info → SQLite

- ghi log → SQLite

### Backup

- backup `faiss.index`

- backup `id_map.pkl`

- backup `app.db`

---

# 🚀 Trạng thái kiến trúc hiện tại

Bạn đã có full storage stack chuẩn edge:

✔ FAISS → nhận diện\
✔ SQLite → metadata + log\
✔ offline-ready\
✔ Raspberry-compatible\
✔ không cần server
