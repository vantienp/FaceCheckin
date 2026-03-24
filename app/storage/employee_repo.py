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
        except Exception:
            return False

    def delete_employee(self, employee_id: str) -> bool:
        try:
            cursor = self.db.get_cursor()
            cursor.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,))
            self.db.commit()
            return cursor.rowcount > 0
        except Exception:
            return False
