import threading
import time
import json
from pathlib import Path
from typing import Optional
from collections import deque

import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

from app.services.enrollment_service import EnrollmentService
from app.vision.detector import FaceDetector
from app.ai.embedder import FaceEmbedder
from app.ai.liveness import LivenessChecker
from app.recognition.embedding_db import EmbeddingDB
from app.vision.face_cropper import align_face
from app.pipeline.face_pipeline import FacePipeline
from app.configs.setting import settings


class MetadataStore:
    def __init__(self, path: Optional[Path] = None):
        self.path = Path(path) if path else Path(__file__).parents[2] / "data" / "metadata.json"
        self.data = {}
        self.load()

    def load(self):
        try:
            if self.path.exists():
                with open(self.path, "r", encoding="utf-8") as f:
                    self.data = json.load(f) or {}
            else:
                self.data = {}
        except Exception:
            self.data = {}

    def save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def set(self, eid: str, name: str):
        self.data[str(eid)] = name
        self.save()

    def get(self, eid: str) -> Optional[str]:
        return self.data.get(str(eid))


class FrameBuffer:
    """Thread-safe frame buffer for camera frames"""
    def __init__(self, maxlen: int = 10):
        self._buffer = deque(maxlen=maxlen)
        self._lock = threading.Lock()
    
    def put(self, frame: np.ndarray):
        with self._lock:
            self._buffer.append(frame.copy())
    
    def get(self) -> Optional[np.ndarray]:
        with self._lock:
            if self._buffer:
                return self._buffer[-1].copy()
            return None
    
    def clear(self):
        with self._lock:
            self._buffer.clear()


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Face Checkin Demo")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Services and components
        self.db = EmbeddingDB()
        try:
            self.db.load()
        except Exception:
            pass

        self.detector = FaceDetector(model=None)
        self.embedder = FaceEmbedder(model=None)
        self.liveness = LivenessChecker(model=None)
        self.enroller = EnrollmentService(self.detector, self.embedder, self.liveness, self.db)
        self.pipeline = FacePipeline(self.detector, align_face, self.liveness, self.embedder)
        self.meta = MetadataStore()

        # Camera state - single camera thread for everything
        self.cap: Optional[cv2.VideoCapture] = None
        self.camera_thread: Optional[threading.Thread] = None
        self.camera_running = threading.Event()
        
        # Thread-safe frame storage
        self.frame_buffer = FrameBuffer(maxlen=5)
        self.latest_frame: Optional[np.ndarray] = None
        self.latest_faces: list = []
        self.frame_lock = threading.Lock()

        # Operation state
        self.operation_lock = threading.Lock()
        self.current_operation: Optional[str] = None  # None, "register", "checkin"
        
        # Build UI first, then start camera
        self._build_ui()
        self._start_camera()

    def _build_ui(self):
        frm = ttk.Frame(self)
        frm.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Inputs
        lbl_name = ttk.Label(frm, text="Full name:")
        lbl_name.grid(row=0, column=0, sticky=tk.W)
        self.entry_name = ttk.Entry(frm, width=30)
        self.entry_name.grid(row=0, column=1, sticky=tk.W)

        lbl_id = ttk.Label(frm, text="Employee ID:")
        lbl_id.grid(row=1, column=0, sticky=tk.W)
        self.entry_id = ttk.Entry(frm, width=30)
        self.entry_id.grid(row=1, column=1, sticky=tk.W)

        # Video preview
        self.video_label = ttk.Label(frm)
        self.video_label.grid(row=2, column=0, columnspan=2, pady=8)
        self.video_label.config(text="Initializing camera...")

        # Buttons
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=4)

        self.btn_register = ttk.Button(btn_frame, text="Register (Start)", command=self.start_register)
        self.btn_register.grid(row=0, column=0, padx=4)

        self.btn_checkin = ttk.Button(btn_frame, text="Check-in (Start)", command=self.start_checkin)
        self.btn_checkin.grid(row=0, column=1, padx=4)

        self.btn_stop = ttk.Button(btn_frame, text="Stop Operation", command=self.stop_operation)
        self.btn_stop.grid(row=0, column=2, padx=4)
        self.btn_stop.config(state=tk.DISABLED)

        # Status
        self.status_var = tk.StringVar(value="Idle - Camera running")
        self.status_label = ttk.Label(frm, textvariable=self.status_var)
        self.status_label.grid(row=4, column=0, columnspan=2, sticky=tk.W)

    def _start_camera(self):
        """Start the single camera capture thread that runs continuously"""
        if self.camera_thread and self.camera_thread.is_alive():
            return
        
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self._ui_after(lambda: messagebox.showerror("Error", "Cannot open camera"))
            self.video_label.config(text="Camera not available")
            return
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        self.camera_running.set()
        self.camera_thread = threading.Thread(target=self._camera_loop, daemon=True)
        self.camera_thread.start()
        
        # Start UI refresh loop (reduced frequency to avoid main-thread overload)
        self.after(100, self._refresh_preview)  # ~10 FPS

    def _camera_loop(self):
        """Continuous camera capture loop - runs until app closes"""
        while self.camera_running.is_set():
            try:
                ret, frame = self.cap.read()
                if not ret or frame is None:
                    time.sleep(0.01)
                    continue
                
                # Store raw frame in buffer
                self.frame_buffer.put(frame)
                
                # Run face detection (lightweight operation)
                try:
                    faces = self.detector.detect(frame)
                    with self.frame_lock:
                        self.latest_faces = faces if faces else []
                except Exception:
                    with self.frame_lock:
                        self.latest_faces = []
                
                time.sleep(0.01)  # Small delay to prevent CPU hogging
                
            except Exception:
                time.sleep(0.1)

    def _refresh_preview(self):
        """Update preview on main thread - runs continuously"""
        try:
            frame = self.frame_buffer.get()
            if frame is None:
                self.after(33, self._refresh_preview)
                return
            
            vis = frame.copy()
            
            # Draw face boxes
            with self.frame_lock:
                faces = self.latest_faces.copy()
            
            for f in faces:
                try:
                    x1, y1, x2, y2 = f.bbox
                    # Different color during operations
                    if self.current_operation == "register":
                        color = (0, 255, 255)  # Yellow for register
                    elif self.current_operation == "checkin":
                        color = (255, 255, 0)  # Cyan for checkin
                    else:
                        color = (0, 255, 0)  # Green for idle
                    cv2.rectangle(vis, (x1, y1), (x2, y2), color, 2)
                except Exception:
                    pass

            # Store for other threads to use
            with self.frame_lock:
                self.latest_frame = vis

            # Display
            if PIL_AVAILABLE:
                try:
                    img = cv2.cvtColor(vis, cv2.COLOR_BGR2RGB)
                    im_pil = Image.fromarray(img)
                    im_pil = im_pil.resize((320, 240))
                    imgtk = ImageTk.PhotoImage(image=im_pil)
                    self.video_label.imgtk = imgtk
                    self.video_label.configure(image=imgtk, text="")
                except Exception:
                    h, w = vis.shape[:2]
                    self.video_label.configure(text=f"Frame: {w}x{h}", image="")
            else:
                h, w = vis.shape[:2]
                self.video_label.configure(text=f"Frame: {w}x{h}", image="")
                
        except Exception:
            pass
        finally:
            # Schedule next refresh (reduced frequency)
            self.after(100, self._refresh_preview)

    def _get_current_frame(self) -> Optional[np.ndarray]:
        """Get the latest frame safely"""
        with self.frame_lock:
            if self.latest_frame is not None:
                return self.latest_frame.copy()
        return None

    def start_register(self):
        with self.operation_lock:
            if self.current_operation is not None:
                messagebox.showinfo("Busy", "Another operation is running")
                return
            self.current_operation = "register"
        
        eid = self.entry_id.get().strip()
        name = self.entry_name.get().strip()
        if not eid:
            self._ui_after(lambda: messagebox.showwarning("Input required", "Employee ID is required for registration"))
            self._ui_after(self._operation_done)
            return

        # Update UI state
        self._ui_after(lambda: self.btn_register.config(state=tk.DISABLED))
        self._ui_after(lambda: self.btn_checkin.config(state=tk.DISABLED))
        self._ui_after(lambda: self.btn_stop.config(state=tk.NORMAL))
        
        req = self.enroller.required_frames
        self.status_var.set(f"Registering: collecting {req} frames...")

        def worker():
            collected = []
            tries = 0
            max_tries = max(200, req * 40)
            
            while len(collected) < req and tries < max_tries:
                tries += 1
                
                # Check if operation should stop
                with self.operation_lock:
                    if self.current_operation != "register":
                        break
                
                frame = self._get_current_frame()
                if frame is not None:
                    collected.append(frame)
                    count = len(collected)
                    self._ui_after(lambda c=count: self.status_var.set(f"Registering: collected {c}/{req} frames"))
                
                time.sleep(0.1)

            try:
                if len(collected) < req:
                    self._ui_after(lambda: messagebox.showwarning("Failed", f"Could not collect enough frames ({len(collected)}/{req})"))
                else:
                    success, vec = self.enroller.enroll_from_frames(eid, collected)
                    if success:
                        if name:
                            self.meta.set(eid, name)
                        self._ui_after(lambda: messagebox.showinfo("Registered", f"{eid} registered successfully"))
                    else:
                        self._ui_after(lambda: messagebox.showwarning("Failed", f"Enrollment failed for {eid}"))
            except Exception as e:
                self._ui_after(lambda: messagebox.showerror("Error", f"Enrollment error: {str(e)}"))
            finally:
                self._ui_after(self._operation_done)

        threading.Thread(target=worker, daemon=True).start()

    def start_checkin(self):
        with self.operation_lock:
            if self.current_operation is not None:
                messagebox.showinfo("Busy", "Another operation is running")
                return
            self.current_operation = "checkin"
        
        # Update UI state
        self._ui_after(lambda: self.btn_register.config(state=tk.DISABLED))
        self._ui_after(lambda: self.btn_checkin.config(state=tk.DISABLED))
        self._ui_after(lambda: self.btn_stop.config(state=tk.NORMAL))
        self.status_var.set("Check-in: running...")

        def worker():
            threshold = settings.get("recognition", "similarity_threshold", default=0.45)
            matched_eid = None
            matched_score = 0.0
            matched_name = ""
            
            try:
                while matched_eid is None:
                    # Check if operation should stop
                    with self.operation_lock:
                        if self.current_operation != "checkin":
                            break
                    
                    frame = self._get_current_frame()
                    if frame is None:
                        time.sleep(0.05)
                        continue

                    try:
                        results = self.pipeline.process(frame)
                    except Exception:
                        results = []

                    for r in results:
                        if r.embedding is None:
                            continue
                        eid, score = self.db.search(r.embedding)
                        if eid is None:
                            continue
                        if score >= threshold:
                            matched_eid = eid
                            matched_score = score
                            matched_name = self.meta.get(eid) or ""
                            break

                    time.sleep(0.03)
                    
            finally:
                if matched_eid:
                    self._ui_after(lambda: self.entry_id.delete(0, tk.END))
                    self._ui_after(lambda: self.entry_id.insert(0, str(matched_eid)))
                    self._ui_after(lambda: self.entry_name.delete(0, tk.END))
                    self._ui_after(lambda: self.entry_name.insert(0, matched_name))
                    self._ui_after(lambda: messagebox.showinfo("Check-in", f"{matched_eid} matched (score={matched_score:.3f})"))
                self._ui_after(self._operation_done)

        threading.Thread(target=worker, daemon=True).start()

    def stop_operation(self):
        """Stop current operation (register/checkin), camera keeps running"""
        with self.operation_lock:
            if self.current_operation is None:
                return
            self.current_operation = None
        
        self.status_var.set("Operation stopped - Camera running")

    def _operation_done(self):
        """Reset UI after operation completes"""
        with self.operation_lock:
            self.current_operation = None
        
        self.btn_register.config(state=tk.NORMAL)
        self.btn_checkin.config(state=tk.NORMAL)
        self.btn_stop.config(state=tk.DISABLED)
        self.status_var.set("Idle - Camera running")

    def _ui_after(self, fn):
        """Safely schedule function on main thread"""
        try:
            self.after(0, fn)
        except Exception:
            pass

    def _on_close(self):
        """Cleanup on app close"""
        self.camera_running.clear()
        
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
        
        time.sleep(0.2)
        self.destroy()


def main():
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()