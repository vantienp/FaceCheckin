import sqlite3
import os
from app.core.logger import logger
from app.core.config import settings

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
            # Kích hoạt Foreign Key
            self.conn.execute("PRAGMA foreign_keys = ON")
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
        # Bảng checkin_logs (employee_id nullable để lưu UNKNOWN/NULL)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS checkin_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                type TEXT,
                score REAL,
                liveness_score REAL,
                status TEXT,
                reason TEXT,
                image_path TEXT,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE SET NULL
            )
        ''')
        # Bảng employee_embeddings (Source of Truth cho FAISS)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employee_embeddings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                embedding BLOB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
            )
        ''')
        self.conn.commit()
        self._migrate_db()

    def _migrate_db(self):
        cursor = self.conn.cursor()
        
        # 1. Kiểm tra liveness_score, reason, type (giữ nguyên logic cũ nhưng gộp lại)
        cursor.execute("PRAGMA table_info(checkin_logs)")
        columns = [row['name'] for row in cursor.fetchall()]
        
        migrations = [
            ("type", "TEXT"),
            ("liveness_score", "REAL"),
            ("reason", "TEXT")
        ]
        
        for col_name, col_type in migrations:
            if col_name not in columns:
                try:
                    cursor.execute(f"ALTER TABLE checkin_logs ADD COLUMN {col_name} {col_type}")
                    logger.info(f"Migration: Added column {col_name} to checkin_logs")
                except Exception as e:
                    logger.error(f"Migration failed for column {col_name}: {e}")
        
        # 2. Xử lý nullable employee_id và FK (Phức tạp hơn trong SQLite)
        # Kiểm tra xem employee_id có đang là NOT NULL không
        cursor.execute("PRAGMA table_info(checkin_logs)")
        col_info = {row['name']: row['notnull'] for row in cursor.fetchall()}
        
        if col_info.get('employee_id') == 1: # 1 có nghĩa là NOT NULL
            logger.info("Migration: Making employee_id nullable in checkin_logs...")
            try:
                # Script migration chuẩn của SQLite để đổi schema
                cursor.execute("CREATE TABLE checkin_logs_new AS SELECT * FROM checkin_logs")
                cursor.execute("DROP TABLE checkin_logs")
                cursor.execute('''
                    CREATE TABLE checkin_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        employee_id TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        type TEXT,
                        score REAL,
                        liveness_score REAL,
                        status TEXT,
                        reason TEXT,
                        image_path TEXT,
                        FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE SET NULL
                    )
                ''')
                cursor.execute("""
                    INSERT INTO checkin_logs (id, employee_id, timestamp, type, score, liveness_score, status, reason, image_path)
                    SELECT id, employee_id, timestamp, type, score, liveness_score, status, reason, image_path FROM checkin_logs_new
                """)
                cursor.execute("DROP TABLE checkin_logs_new")
                logger.info("Migration: successfully made employee_id nullable")
            except Exception as e:
                logger.error(f"Migration failed for nullable employee_id: {e}")
                self.conn.rollback()

        self.conn.commit()

    def get_cursor(self):
        return self.conn.cursor()

    def commit(self):
        self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()
