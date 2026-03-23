from datetime import datetime, timedelta
from app.storage.checkin_repo import CheckinRepository
from app.core.config import settings
from app.core.logger import get_logger

logger = get_logger("AntiSpamService")

class AntiSpamService:
    def __init__(self, checkin_repo: CheckinRepository):
        self.repo = checkin_repo
        self.interval = settings.checkin.anti_spam_seconds
        self.timezone_offset = settings.checkin.timezone_offset

    def is_spam(self, employee_id: str) -> bool:
        """
        Check if the employee has checked in recently.
        """
        history = self.repo.get_history(employee_id, limit=1)
        if not history:
            return False
            
        last_checkin_str = history[0]["timestamp"]
        # SQLite default format: YYYY-MM-DD HH:MM:SS (in UTC)
        last_checkin_utc = datetime.strptime(last_checkin_str, "%Y-%m-%d %H:%M:%S")
        
        # Calculate comparison using UTC
        now_utc = datetime.utcnow()
        if now_utc - last_checkin_utc < timedelta(seconds=self.interval):
            # Convert to Local Time for logging clarity (using offset from config)
            last_checkin_local = last_checkin_utc + timedelta(hours=self.timezone_offset)
            local_time_str = last_checkin_local.strftime("%Y-%m-%d %H:%M:%S")
            
            logger.info(f"Spam detected for {employee_id}. Last checkin (Local): {local_time_str}")
            return True
            
        return False
