import unittest
from unittest.mock import MagicMock
from app.services.anti_spam import AntiSpamService
from app.core.exceptions import StorageError

class TestAntiSpamService(unittest.TestCase):
    def setUp(self):
        self.repo = MagicMock()
        self.service = AntiSpamService(self.repo)

    def test_is_spam_success_no_spam(self):
        # Setup: Last checkin was a long time ago
        self.repo.get_history.return_value = [{"timestamp": "2000-01-01 00:00:00"}]
        self.assertFalse(self.service.is_spam("emp123"))

    def test_is_spam_db_failure(self):
        # Setup: Repository raises an exception
        self.repo.get_history.side_effect = Exception("DB Connection Lost")
        
        with self.assertRaises(StorageError) as cm:
            self.service.is_spam("emp123")
        
        self.assertIn("Database error while checking anti-spam", str(cm.exception))

    def test_is_spam_invalid_timestamp(self):
        # Setup: Repository returns invalid timestamp format
        self.repo.get_history.return_value = [{"timestamp": "invalid-date"}]
        
        with self.assertRaises(StorageError) as cm:
            self.service.is_spam("emp123")
            
        self.assertIn("Invalid timestamp format in database", str(cm.exception))

if __name__ == "__main__":
    unittest.main()
