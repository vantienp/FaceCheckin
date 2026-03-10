import os
import sys

# Thêm thư mục gốc vào PYTHONPATH để có thể import các module trong app/
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.storage.sqlite_db import SQLiteDB
from app.storage.employee_repo import EmployeeRepository
from app.storage.checkin_repo import CheckinRepository

def test_storage():
    db_path = "data/test_app.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    print(f"Initializing test database at {db_path}...")
    db = SQLiteDB(db_path)
    emp_repo = EmployeeRepository(db)
    log_repo = CheckinRepository(db)

    # 1. Test Add Employee
    print("Testing EmployeeRepository...")
    success = emp_repo.add_employee("EMP001", "Nguyen Van A", "AI Dept")
    if not success:
        print("Add employee: FAILED")
        return

    emp = emp_repo.get_employee("EMP001")
    if emp and emp["name"] == "Nguyen Van A":
        print("Add/Get employee: PASSED")
    else:
        print(f"Add/Get employee: FAILED (Result: {emp})")
        return

    # 2. Test Checkin Log
    print("Testing CheckinRepository...")
    log_repo.log_checkin("EMP001", 0.95, "SUCCESS")
    history = log_repo.get_history("EMP001")
    
    if len(history) > 0 and history[0]["score"] == 0.95:
        print("Log/Get checkin: PASSED")
    else:
        print(f"Log/Get checkin: FAILED (History: {history})")
        return

    db.close()
    print("\n--- All storage tests PASSED ---")

if __name__ == "__main__":
    test_storage()
