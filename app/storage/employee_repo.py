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
