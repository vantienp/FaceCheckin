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
