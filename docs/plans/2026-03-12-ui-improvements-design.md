# Design Doc: UI Improvements & Face Corner Frame (Req 1, 2, 3)

- **Date:** 2026-03-12
- **Topic:** UI Enhancement for PoC demo & Corner-only face detection frame.
- **Reference:** `tasks/request.md`

## 1. Overview
This design aims to improve the User Interface (UI) for the Proof of Concept (PoC) demo, adding a more professional feel with a "Corner-only" face detection frame and a recent check-in history card. To maintain high performance (FPS), we will use an asynchronous approach for face detection and full AI processing (liveness, embedding).

## 2. Requirements Analysis
- **Req 1:** Clearer "Check-in Successful" notification in the Live Result panel.
- **Req 2:** A scrollable list showing the 5 most recent successful check-ins (Name + Time).
- **Req 3:** A "Corner-only" bounding box around detected faces in the camera stream, without slowing down the system.

## 3. Architecture & Components

### 3.1. Asynchronous Face Processing (`app/main.py`)
To ensure high FPS for the camera stream, we will separate the lightweight face detection from the heavyweight alignment, liveness, and embedding.

- **Fast Path (Every Frame):**
    - `SCRFDDetector.detect()`: Runs every frame to get bounding boxes (BBox).
    - `UI Drawing`: Draw "Corner-only Frame" on the `frame` for every detected face immediately.
- **Slow Path (Limited Frequency):**
    - `CheckinService.process_frame()`: Triggered only when a face is present and at a lower frequency (e.g., every 5-10 frames or based on a cooldown timer) to avoid high CPU usage.
    - Uses the same `frame` as detection but performs the full pipeline.

### 3.2. New API Endpoint (`app/main.py`)
- `GET /history`:
    - Calls `CheckinRepository.get_history(limit=5)`.
    - Joins with `employees` table (optional if we store the name in logs, but `CheckinRepository` currently only logs `employee_id`). We'll update the repository to fetch employee names for the history.

### 3.3. UI Components (`app/ui/templates/index.html`)
- **Live Result Panel:** Enhanced with a "SUCCESS" banner and better styling.
- **Recent Check-ins Card:** A new scrollable list that polls `/history` every 1-2 seconds.
- **Corner-only Frame Logic (Backend):** Implement `draw_corner_rect` utility in `app/utils/image_ops.py` or similar.

## 4. Data Flow
1. `index.html` -> `GET /video_feed` -> `gen_frames()`:
    - `detector.detect()` -> Draw Corners -> Yield Frame.
    - If Cooldown Passed -> `checkin_service.process_frame()` in background/separate loop -> Update `last_result`.
2. `index.html` -> `GET /status` (Polled) -> Update "Live Result".
3. `index.html` -> `GET /history` (Polled) -> Update "Recent Check-ins" list.

## 5. Success Criteria
- Camera stream maintains > 20 FPS (on PC).
- Corner-only frame follows the face smoothly.
- Successful check-ins are clearly visible and logged in the history list.

## 6. Implementation Plan Preview
- **Step 1:** Create `draw_corner_rect` utility.
- **Step 2:** Refactor `gen_frames` in `app/main.py` for asynchronous-like processing.
- **Step 3:** Implement `/history` endpoint and update `CheckinRepository`.
- **Step 4:** Update `index.html` UI and styling.
