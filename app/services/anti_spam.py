import time
from typing import Optional


class AntiSpam:
    def __init__(self, window_seconds: int = 60):
        self.window = int(window_seconds)
        self._last_by_tracker: dict[int, float] = {}
        self._last_by_employee: dict[str, float] = {}

    def allow(self, tracker_id: Optional[int] = None, employee_id: Optional[str] = None) -> bool:
        now = time.time()
        if tracker_id is not None:
            last = self._last_by_tracker.get(int(tracker_id))
            if last and (now - last) < self.window:
                return False
            self._last_by_tracker[int(tracker_id)] = now

        if employee_id is not None:
            last = self._last_by_employee.get(str(employee_id))
            if last and (now - last) < self.window:
                return False
            self._last_by_employee[str(employee_id)] = now

        return True
