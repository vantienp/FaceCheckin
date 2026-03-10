from datetime import datetime, timedelta
from app.storage.checkin_repo import CheckinRepository
from app.configs.setting import settings
from app.core.logger import get_logger

logger = get_logger("AntiSpamService")

class AntiSpamService:
    def __init__(self, checkin_repo: CheckinRepository):
        self.repo = checkin_repo
        self.interval = settings.get("checkin", "anti_spam_seconds", default=60)

    def is_spam(self, employee_id: str) -> bool:
        """
        Check if the employee has checked in recently.
        """
        history = self.repo.get_history(employee_id, limit=1)
        if not history:
            return False
            
        last_checkin_str = history[0]["timestamp"]
        # SQLite default format: YYYY-MM-DD HH:MM:SS
        last_checkin = datetime.strptime(last_checkin_str, "%Y-%m-%d %H:%M:%S")
        
        # SQLite CURRENT_TIMESTAMP is UTC
        # Use utcnow() to compare
        if datetime.utcnow() - last_checkin < timedelta(seconds=self.interval):
            logger.info(f"Spam detected for {employee_id}. Last checkin: {last_checkin_str}")
            return True
            
        return False
