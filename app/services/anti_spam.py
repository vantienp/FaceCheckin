from datetime import datetime, timedelta, timezone
from app.storage.checkin_repo import CheckinRepository
from app.core.config import settings
from app.core.logger import get_logger
from app.core.exceptions import StorageError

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
        try:
            history = self.repo.get_history(employee_id, limit=1)
        except Exception as e:
            logger.error(f"Failed to get check-in history for {employee_id}: {e}")
            raise StorageError(f"Database error while checking anti-spam for {employee_id}")
            
        if not history:
            return False
            
        last_checkin_str = history[0]["timestamp"]
        # SQLite default format: YYYY-MM-DD HH:MM:SS
        try:
            last_checkin_utc = datetime.strptime(last_checkin_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        except ValueError:
            # Handle cases where timestamp might have milliseconds or different format
            try:
                last_checkin_utc = datetime.fromisoformat(last_checkin_str).replace(tzinfo=timezone.utc)
            except Exception as e:
                logger.error(f"Failed to parse timestamp {last_checkin_str}: {e}")
                # This is a technical failure (bad data format)
                raise StorageError(f"Invalid timestamp format in database: {last_checkin_str}")
        
        # Calculate comparison using UTC
        now_utc = datetime.now(timezone.utc)
        if now_utc - last_checkin_utc < timedelta(seconds=self.interval):
            # Convert to Local Time for logging clarity
            last_checkin_local = last_checkin_utc + timedelta(hours=self.timezone_offset)
            local_time_str = last_checkin_local.strftime("%Y-%m-%d %H:%M:%S")
            
            logger.info(f"Spam detected for {employee_id}. Last checkin (Local): {local_time_str}")
            return True
            
        return False
