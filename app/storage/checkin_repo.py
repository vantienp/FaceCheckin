from typing import List, Dict
from app.storage.sqlite_db import SQLiteDB
from app.core.exceptions import StorageError

class CheckinRepository:
    def __init__(self, db: SQLiteDB):
        self.db = db

    def log_checkin(self, employee_id: str, score: float, status: str = 'SUCCESS', type: str = 'checkin', liveness_score: float = None, reason: str = None, image_path: str = None):
        try:
            cursor = self.db.get_cursor()
            cursor.execute(
                "INSERT INTO checkin_logs (employee_id, score, status, type, liveness_score, reason, image_path) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (employee_id, score, status, type, liveness_score, reason, image_path)
            )
            self.db.commit()
        except Exception as e:
            self.db.conn.rollback()
            raise StorageError(f"Failed to log checkin for {employee_id}: {str(e)}")

    def get_history(self, employee_id: str = None, limit: int = 5, status: str = 'SUCCESS') -> List[Dict]:
        try:
            cursor = self.db.get_cursor()
            query = """
                SELECT c.employee_id, c.timestamp, c.score, c.liveness_score, c.status, c.type, c.reason, e.name, e.department
                FROM checkin_logs c
                LEFT JOIN employees e ON c.employee_id = e.employee_id
                WHERE 1=1
            """
            params = []
            if employee_id:
                query += " AND c.employee_id = ?"
                params.append(employee_id)
            if status:
                query += " AND c.status = ?"
                params.append(status)
            
            query += " ORDER BY c.timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, tuple(params))
            return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            raise StorageError(f"Failed to retrieve checkin history: {str(e)}")

    def list_logs(self, limit: int = 50, offset: int = 0, type: str = None, employee_id: str = None, from_date: str = None, to_date: str = None) -> List[Dict]:
        try:
            cursor = self.db.get_cursor()
            query = """
                SELECT c.id, c.employee_id, c.timestamp, c.score, c.liveness_score, c.status, c.type, c.reason, e.name
                FROM checkin_logs c
                LEFT JOIN employees e ON c.employee_id = e.employee_id
                WHERE 1=1
            """
            params = []
            if type:
                query += " AND c.type = ?"
                params.append(type)
            if employee_id:
                query += " AND c.employee_id = ?"
                params.append(employee_id)
            if from_date:
                query += " AND c.timestamp >= ?"
                params.append(from_date)
            if to_date:
                query += " AND c.timestamp <= ?"
                params.append(to_date)

            query += " ORDER BY c.timestamp DESC LIMIT ? OFFSET ?"
            params.append(limit)
            params.append(offset)
            
            cursor.execute(query, tuple(params))
            return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            raise StorageError(f"Failed to list logs: {str(e)}")
