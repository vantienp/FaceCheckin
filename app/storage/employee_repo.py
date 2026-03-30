from typing import List, Optional, Dict
import numpy as np
from app.storage.sqlite_db import SQLiteDB
from app.core.exceptions import StorageError

class EmployeeRepository:
    def __init__(self, db: SQLiteDB):
        self.db = db

    def upsert_employee(self, employee_id: str, name: str, department: str = None) -> bool:
        """
        Thêm mới hoặc cập nhật nhân viên nếu đã tồn tại (dựa trên employee_id).
        """
        try:
            cursor = self.db.get_cursor()
            cursor.execute(
                """
                INSERT INTO employees (employee_id, name, department) 
                VALUES (?, ?, ?)
                ON CONFLICT(employee_id) DO UPDATE SET
                    name = excluded.name,
                    department = COALESCE(excluded.department, department)
                """,
                (employee_id, name, department)
            )
            self.db.commit()
            return True
        except Exception as e:
            self.db.conn.rollback()
            raise StorageError(f"Failed to upsert employee {employee_id}: {str(e)}")

    def add_employee(self, employee_id: str, name: str, department: str = None) -> bool:
        try:
            cursor = self.db.get_cursor()
            cursor.execute(
                "INSERT INTO employees (employee_id, name, department) VALUES (?, ?, ?)",
                (employee_id, name, department)
            )
            self.db.commit()
            return True
        except Exception as e:
            self.db.conn.rollback()
            raise StorageError(f"Failed to add employee {employee_id}: {str(e)}")

    def get_employee(self, employee_id: str) -> Optional[Dict]:
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def list_employees(self) -> List[Dict]:
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM employees")
        return [dict(row) for row in cursor.fetchall()]

    def update_employee(self, employee_id: str, name: str = None, department: str = None) -> bool:
        try:
            cursor = self.db.get_cursor()
            query = "UPDATE employees SET "
            params = []
            if name:
                query += "name = ?, "
                params.append(name)
            if department:
                query += "department = ?, "
                params.append(department)
            
            if not params:
                return False
                
            query = query.rstrip(", ") + " WHERE employee_id = ?"
            params.append(employee_id)
            
            cursor.execute(query, tuple(params))
            self.db.commit()
            return cursor.rowcount > 0
        except Exception as e:
            self.db.conn.rollback()
            raise StorageError(f"Failed to update employee {employee_id}: {str(e)}")

    def delete_employee(self, employee_id: str) -> bool:
        try:
            cursor = self.db.get_cursor()
            # FK cascade sẽ tự động xóa embeddings và set null logs
            cursor.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,))
            self.db.commit()
            return cursor.rowcount > 0
        except Exception as e:
            self.db.conn.rollback()
            raise StorageError(f"Failed to delete employee {employee_id}: {str(e)}")

    # --- Embedding Management ---

    def add_embedding(self, employee_id: str, embedding: np.ndarray) -> bool:
        """Lưu raw embedding vào database."""
        try:
            cursor = self.db.get_cursor()
            # Chuyển numpy array sang bytes để lưu vào BLOB
            embedding_bytes = embedding.astype(np.float32).tobytes()
            cursor.execute(
                "INSERT INTO employee_embeddings (employee_id, embedding) VALUES (?, ?)",
                (employee_id, embedding_bytes)
            )
            self.db.commit()
            return True
        except Exception as e:
            self.db.conn.rollback()
            raise StorageError(f"Failed to add embedding for employee {employee_id}: {str(e)}")

    def delete_embeddings(self, employee_id: str) -> bool:
        """Xóa toàn bộ embeddings của một nhân viên."""
        try:
            cursor = self.db.get_cursor()
            cursor.execute("DELETE FROM employee_embeddings WHERE employee_id = ?", (employee_id,))
            self.db.commit()
            return True
        except Exception as e:
            self.db.conn.rollback()
            raise StorageError(f"Failed to delete embeddings for employee {employee_id}: {str(e)}")

    def get_all_embeddings(self) -> List[Dict]:
        """Lấy toàn bộ embeddings để rebuild FAISS index."""
        try:
            cursor = self.db.get_cursor()
            cursor.execute("SELECT employee_id, embedding FROM employee_embeddings")
            results = []
            for row in cursor.fetchall():
                # Chuyển bytes ngược lại numpy array
                embedding = np.frombuffer(row['embedding'], dtype=np.float32)
                results.append({
                    "employee_id": row['employee_id'],
                    "embedding": embedding
                })
            return results
        except Exception as e:
            raise StorageError(f"Failed to retrieve all embeddings: {str(e)}")
