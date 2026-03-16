import os
import sys
import argparse
import sqlite3
import pickle
import numpy as np
import faiss

# Xác định thư mục gốc của dự án (Project Root)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

from app.configs.setting import settings
from app.core.logger import get_logger

logger = get_logger("DBManager")

def get_abs_path(rel_path):
    """Chuyển đổi đường dẫn tương đối từ settings thành tuyệt đối."""
    if not rel_path:
        return None
    if os.path.isabs(rel_path):
        return rel_path
    return os.path.join(PROJECT_ROOT, rel_path)

def list_employees():
    """Liệt kê tất cả nhân viên trong SQLite."""
    db_path = get_abs_path(settings.get("storage", "sqlite_path"))
    
    if not db_path or not os.path.exists(db_path):
        print(f"Database file does not exist at: {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT employee_id, name, department, created_at FROM employees")
        rows = cursor.fetchall()
        
        if not rows:
            print("No employees found in database.")
        else:
            print(f"{'ID':<15} | {'Name':<25} | {'Dept':<15} | {'Created At'}")
            print("-" * 80)
            for row in rows:
                print(f"{row['employee_id']:<15} | {row['name']:<25} | {str(row['department']):<15} | {row['created_at']}")
    except sqlite3.OperationalError as e:
        print(f"Database error: {e}. Có thể bảng chưa được khởi tạo.")
    finally:
        conn.close()

def clear_all():
    """Xóa sạch toàn bộ dữ liệu (SQLite và FAISS)."""
    db_path = get_abs_path(settings.get("storage", "sqlite_path"))
    faiss_path = get_abs_path(settings.get("storage", "faiss_index") or "data/faiss.index")
    id_map_path = get_abs_path("data/id_map.pkl")
    
    confirm = input("Bạn có chắc chắn muốn xóa TOÀN BỘ dữ liệu (SQLite và FAISS)? (y/N): ")
    if confirm.lower() != 'y':
        print("Đã hủy thao tác.")
        return
        
    # Clear SQLite tables
    if db_path and os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM checkin_logs")
            cursor.execute("DELETE FROM employees")
            conn.commit()
            conn.close()
            print("Successfully cleared SQLite tables: employees, checkin_logs")
        except Exception as e:
            print(f"Error clearing SQLite: {e}")
            
    # Clear FAISS and ID Map
    for path in [faiss_path, id_map_path]:
        if path and os.path.exists(path):
            try:
                os.remove(path)
                print(f"Removed {path}")
            except Exception as e:
                print(f"Error removing {path}: {e}")
            
    print("All data cleared successfully.")

def delete_employee(employee_id):
    """Xóa một nhân viên cụ thể trong SQLite và FAISS."""
    db_path = get_abs_path(settings.get("storage", "sqlite_path"))
    faiss_path = get_abs_path(settings.get("storage", "faiss_index") or "data/faiss.index")
    id_map_path = get_abs_path("data/id_map.pkl")
    
    if not db_path or not os.path.exists(db_path):
        print(f"Database file does not exist at: {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 1. Kiểm tra tồn tại trong SQLite
        cursor.execute("SELECT name FROM employees WHERE employee_id = ?", (employee_id,))
        row = cursor.fetchone()
        if not row:
            print(f"Employee ID {employee_id} không tìm thấy trong SQLite.")
        else:
            name = row[0]
            confirm = input(f"Xóa nhân viên '{name}' (ID: {employee_id})? (y/N): ")
            if confirm.lower() != 'y':
                print("Đã hủy.")
                return
                
            # Xóa logs và employee trong SQLite
            cursor.execute("DELETE FROM checkin_logs WHERE employee_id = ?", (employee_id,))
            cursor.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,))
            conn.commit()
            print(f"1. Đã xóa {name} khỏi SQLite.")

        # 2. Xóa trong FAISS và ID Map
        if os.path.exists(faiss_path) and os.path.exists(id_map_path):
            print("2. Đang cập nhật FAISS index...")
            
            # Load ID map
            with open(id_map_path, 'rb') as f:
                id_map = pickle.load(f)
            
            # Tìm các index cần giữ lại
            keep_indices = [i for i, eid in enumerate(id_map) if eid != employee_id]
            removed_count = len(id_map) - len(keep_indices)
            
            if removed_count > 0:
                # Load index
                index = faiss.read_index(faiss_path)
                
                if len(keep_indices) > 0:
                    # Trích xuất các vector cần giữ lại
                    all_vectors = index.reconstruct_n(0, index.ntotal)
                    keep_vectors = all_vectors[keep_indices]
                    
                    # Tạo index mới và thêm lại các vector
                    new_index = faiss.IndexFlatIP(index.d)
                    new_index.add(keep_vectors.astype('float32'))
                    
                    # Cập nhật ID map
                    new_id_map = [id_map[i] for i in keep_indices]
                    
                    # Lưu lại
                    faiss.write_index(new_index, faiss_path)
                    with open(id_map_path, 'wb') as f:
                        pickle.dump(new_id_map, f)
                else:
                    # Nếu không còn ai, xóa luôn file
                    os.remove(faiss_path)
                    os.remove(id_map_path)
                
                print(f"   - Đã xóa {removed_count} vector liên quan trong FAISS.")
            else:
                print("   - Không tìm thấy vector nào liên quan trong FAISS.")
        
        print(f"Hoàn tất xóa sạch dữ liệu cho ID: {employee_id}")

    except Exception as e:
        print(f"Lỗi khi thực hiện xóa: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Database Manager for Internal Checkin System (Testing only)")
    parser.add_argument("command", choices=["list", "delete", "clear-all"], help="Command to execute")
    parser.add_argument("--id", help="Employee ID (required for 'delete')")
    
    args = parser.parse_args()
    
    if args.command == "list":
        list_employees()
    elif args.command == "clear-all":
        clear_all()
    elif args.command == "delete":
        if not args.id:
            print("Error: --id is required for 'delete' command.")
        else:
            delete_employee(args.id)
