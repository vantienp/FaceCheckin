import os
import sys

# Thêm thư mục hiện tại vào PYTHONPATH
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import uvicorn
    # Chạy uvicorn server gọi đến app trong app/main.py
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
