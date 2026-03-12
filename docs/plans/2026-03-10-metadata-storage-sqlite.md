# Metadata Storage (SQLite) Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Triển khai lớp lưu trữ SQLite bền vững để quản lý thông tin nhân viên (Metadata) và nhật ký điểm danh (Checkin logs), bổ trợ cho hệ thống tìm kiếm vector FAISS.

**Architecture:** Sử dụng Repository Pattern. Một lớp `SQLiteDB` cơ sở quản lý kết nối và khởi tạo Schema, các lớp `EmployeeRepository` và `CheckinRepository` thực hiện các thao tác nghiệp vụ cụ thể.

**Tech Stack:** Python 3.11+ `sqlite3` (built-in), `app/core/logger.py` để ghi log, `app/configs/setting.py` để lấy đường dẫn database.

---

### Task 1: Khởi tạo SQLiteDB Base Class

**Files:**
- Create: `app/storage/sqlite_db.py`

**Step 1: Định nghĩa lớp SQLiteDB**

```python
import sqlite3
import os
from app.core.logger import logger
from app.configs.setting import settings

class SQLiteDB:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.SQLITE_PATH
        self._ensure_dir()
        self.conn = None
        self._init_db()

    def _ensure_dir(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def _init_db(self):
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self._create_tables()
            logger.info(f"SQLite initialized at {self.db_path}")
        except Exception as e:
            logger.error(f"Failed to initialize SQLite: {e}")
            raise

    def _create_tables(self):
        cursor = self.conn.cursor()
        # Bảng employees
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Bảng checkin_logs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS checkin_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                score REAL,
                status TEXT,
                image_path TEXT,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
            )
        ''')
        self.conn.commit()

    def get_cursor(self):
        return self.conn.cursor()

    def commit(self):
        self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()
```

**Step 2: Commit**

```bash
git add app/storage/sqlite_db.py
git commit -m "feat(storage): add SQLiteDB base class and schema"
```

---

### Task 2: Triển khai EmployeeRepository

**Files:**
- Create: `app/storage/employee_repo.py`

**Step 1: Viết mã nguồn EmployeeRepository**

```python
from typing import List, Optional, Dict
from app.storage.sqlite_db import SQLiteDB

class EmployeeRepository:
    def __init__(self, db: SQLiteDB):
        self.db = db

    def add_employee(self, employee_id: str, name: str, department: str = None) -> bool:
        try:
            cursor = self.db.get_cursor()
            cursor.execute(
                "INSERT INTO employees (employee_id, name, department) VALUES (?, ?, ?)",
                (employee_id, name, department)
            )
            self.db.commit()
            return True
        except Exception:
            return False

    def get_employee(self, employee_id: str) -> Optional[Dict]:
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def list_employees(self) -> List[Dict]:
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM employees")
        return [dict(row) for row in cursor.fetchall()]
```

**Step 2: Commit**

```bash
git add app/storage/employee_repo.py
git commit -m "feat(storage): add EmployeeRepository for CRUD"
```

---

### Task 3: Triển khai CheckinRepository

**Files:**
- Create: `app/storage/checkin_repo.py`

**Step 1: Viết mã nguồn CheckinRepository**

```python
from typing import List, Dict
from app.storage.sqlite_db import SQLiteDB

class CheckinRepository:
    def __init__(self, db: SQLiteDB):
        self.db = db

    def log_checkin(self, employee_id: str, score: float, status: str = 'SUCCESS', image_path: str = None):
        cursor = self.db.get_cursor()
        cursor.execute(
            "INSERT INTO checkin_logs (employee_id, score, status, image_path) VALUES (?, ?, ?, ?)",
            (employee_id, score, status, image_path)
        )
        self.db.commit()

    def get_history(self, employee_id: str = None, limit: int = 50) -> List[Dict]:
        cursor = self.db.get_cursor()
        if employee_id:
            cursor.execute(
                "SELECT * FROM checkin_logs WHERE employee_id = ? ORDER BY timestamp DESC LIMIT ?",
                (employee_id, limit)
            )
        else:
            cursor.execute("SELECT * FROM checkin_logs ORDER BY timestamp DESC LIMIT ?", (limit,))
        return [dict(row) for row in cursor.fetchall()]
```

**Step 2: Commit**

```bash
git add app/storage/checkin_repo.py
git commit -m "feat(storage): add CheckinRepository for logging"
```

---

### Task 4: Xác minh (Verification)

**Files:**
- Create: `test_storage.py`

**Step 1: Viết script test tích hợp**

```python
import os
from app.storage.sqlite_db import SQLiteDB
from app.storage.employee_repo import EmployeeRepository
from app.storage.checkin_repo import CheckinRepository

def test_storage():
    db_path = "data/test_app.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    db = SQLiteDB(db_path)
    emp_repo = EmployeeRepository(db)
    log_repo = CheckinRepository(db)

    # 1. Test Add Employee
    print("Testing EmployeeRepository...")
    emp_repo.add_employee("EMP001", "Nguyen Van A", "AI Dept")
    emp = emp_repo.get_employee("EMP001")
    assert emp["name"] == "Nguyen Van A"
    print("Add employee: PASSED")

    # 2. Test Checkin Log
    print("Testing CheckinRepository...")
    log_repo.log_checkin("EMP001", 0.95, "SUCCESS")
    history = log_repo.get_history("EMP001")
    assert len(history) > 0
    assert history[0]["score"] == 0.95
    print("Log checkin: PASSED")

    db.close()
    print("All storage tests PASSED.")

if __name__ == "__main__":
    test_storage()
```

**Step 2: Chạy test và xác minh**

Run: `python test_storage.py`
Expected: Output có dòng "All storage tests PASSED."

**Step 3: Commit và dọn dẹp**

```bash
git add test_storage.py
git commit -m "test(storage): add integration test for SQLite storage"
```
