# UI Improvements & Face Corner Frame Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Enhance the UI with a "Check-in Successful" notification, a "Recent Check-ins" list, and a smooth "Corner-only" face detection frame.

**Architecture:** Use asynchronous-like processing in the camera loop: run detection every frame for smooth Corner-only frames, but run liveness/embedding only at a lower frequency (cooldown) to save CPU. Add a `/history` endpoint for the UI to poll.

**Tech Stack:** Python, FastAPI, OpenCV, Jinja2, SQLite, HTML/CSS/JS.

---

### Task 1: Corner-only Frame Utility

**Files:**
- Create: `app/utils/image_ops.py`
- Test: `test_image_ops.py`

**Step 1: Write the failing test**

```python
import numpy as np
import cv2
from app.utils.image_ops import draw_corner_rect

def test_draw_corner_rect():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    bbox = (10, 10, 50, 50)
    color = (0, 255, 0)
    # This is a visual test mainly, but we check if it doesn't crash
    res = draw_corner_rect(frame, bbox, color)
    assert res is not None
    assert res.shape == (100, 100, 3)
```

**Step 2: Run test to verify it fails**

Run: `pytest test_image_ops.py`
Expected: FAIL (ImportError)

**Step 3: Write minimal implementation**

```python
import cv2
import numpy as np

def draw_corner_rect(frame, bbox, color=(0, 255, 0), thickness=2, line_length=20):
    x1, y1, x2, y2 = map(int, bbox)
    # Top-left corner
    cv2.line(frame, (x1, y1), (x1 + line_length, y1), color, thickness)
    cv2.line(frame, (x1, y1), (x1, y1 + line_length), color, thickness)
    # Top-right corner
    cv2.line(frame, (x2, y1), (x2 - line_length, y1), color, thickness)
    cv2.line(frame, (x2, y1), (x2, y1 + line_length), color, thickness)
    # Bottom-left corner
    cv2.line(frame, (x1, y2), (x1 + line_length, y2), color, thickness)
    cv2.line(frame, (x1, y2), (x1, y2 - line_length), color, thickness)
    # Bottom-right corner
    cv2.line(frame, (x2, y2), (x2 - line_length, y2), color, thickness)
    cv2.line(frame, (x2, y2), (x2, y2 - line_length), color, thickness)
    return frame
```

**Step 4: Run test to verify it passes**

Run: `pytest test_image_ops.py`
Expected: PASS

**Step 5: Commit**

```bash
git add app/utils/image_ops.py test_image_ops.py
git commit -m "feat: add draw_corner_rect utility"
```

---

### Task 2: Update CheckinRepository for History with Names

**Files:**
- Modify: `app/storage/checkin_repo.py`

**Step 1: Update `get_history` to join with `employees`**

```python
    def get_history(self, employee_id: str = None, limit: int = 5) -> List[Dict]:
        cursor = self.db.get_cursor()
        query = """
            SELECT c.employee_id, c.timestamp, c.score, c.status, e.name, e.department
            FROM checkin_logs c
            LEFT JOIN employees e ON c.employee_id = e.employee_id
            WHERE c.status = 'SUCCESS'
        """
        params = []
        if employee_id:
            query += " AND c.employee_id = ?"
            params.append(employee_id)
        
        query += " ORDER BY c.timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, tuple(params))
        return [dict(row) for row in cursor.fetchall()]
```

**Step 2: Run existing `test_storage.py` to ensure no regression**

Run: `python test_storage.py` (assuming it exists and works)
Expected: PASS

**Step 3: Commit**

```bash
git add app/storage/checkin_repo.py
git commit -m "feat: update get_history to include employee names"
```

---

### Task 3: Backend History API & Async-like Camera Feed

**Files:**
- Modify: `app/main.py`

**Step 1: Add `/history` endpoint**

```python
@app.get("/history")
async def get_history():
    return checkin_repo.get_history(limit=5)
```

**Step 2: Refactor `gen_frames` for performance**

- Add `last_process_time = 0` and `process_interval = 1.0` (1 second between full AI checks).
- In `gen_frames`:
    - `faces = pipeline.detector.detect(frame)`
    - For `face` in `faces`: `draw_corner_rect(frame, face.bbox)`
    - If `time.time() - last_process_time > process_interval`:
        - `result = checkin_service.process_frame(frame)`
        - If `result`: `last_result = result; last_process_time = time.time()`

**Step 3: Test with a mock frame or visually**

**Step 4: Commit**

```bash
git add app/main.py
git commit -m "feat: add history API and optimize camera stream performance"
```

---

### Task 4: UI Enhancements (index.html)

**Files:**
- Modify: `app/ui/templates/index.html`

**Step 1: Add "Recent Check-ins" Panel to Sidebar**

```html
            <div class="panel">
                <h2>Recent Check-ins</h2>
                <div id="recent-history" style="max-height: 200px; overflow-y: auto;">
                    <div class="status-waiting">No recent check-ins</div>
                </div>
            </div>
```

**Step 2: Update "Live Result" styling for success banner**

- Add CSS for `.success-banner`.
- Update JS to show banner on `SUCCESS`.

**Step 3: Add JS Polling for History**

```javascript
        setInterval(async () => {
            try {
                const res = await fetch('/history');
                const data = await res.json();
                const historyDiv = document.getElementById('recent-history');
                if (data.length > 0) {
                    historyDiv.innerHTML = data.map(item => `
                        <div style="border-bottom: 1px solid #f0f2f5; padding: 5px 0;">
                            <strong>${item.name}</strong><br>
                            <small>${item.timestamp.split(' ')[1]} - ${item.employee_id}</small>
                        </div>
                    `).join('');
                }
            } catch (e) {}
        }, 2000);
```

**Step 4: Final visual verification**

**Step 5: Commit**

```bash
git add app/ui/templates/index.html
git commit -m "feat: enhance UI with history card and success notification"
```
