import unittest
from unittest.mock import MagicMock
import numpy as np
from app.services.enrollment_service import EnrollmentService
from app.core.exceptions import StorageError, ValidationError, ImageProcessError
from app.core.types import EnrollmentStatus

class TestEnrollmentService(unittest.TestCase):
    def setUp(self):
        self.pipeline = MagicMock()
        self.matcher = MagicMock()
        self.employee_repo = MagicMock()
        self.checkin_repo = MagicMock()
        self.service = EnrollmentService(self.pipeline, self.matcher, self.employee_repo, self.checkin_repo)

    def test_enroll_missing_input(self):
        with self.assertRaises(ValidationError):
            self.service.enroll("", "John Doe", [np.random.rand(512)])

    def test_enroll_no_embeddings(self):
        # Domain failure: should return FAILED status, not raise exception
        resp = self.service.enroll("emp1", "John Doe", [])
        self.assertEqual(resp.status, EnrollmentStatus.FAILED)
        self.assertEqual(resp.reason, "No embeddings provided")

    def test_enroll_db_failure(self):
        # Technical failure: should raise StorageError
        self.employee_repo.upsert_employee.return_value = False
        
        with self.assertRaises(StorageError) as cm:
            self.service.enroll("emp1", "John Doe", [np.random.rand(512)])
        self.assertIn("Failed to save employee metadata", str(cm.exception))

    def test_enroll_unexpected_exception(self):
        # Technical failure: unexpected exception should be wrapped in StorageError
        self.employee_repo.upsert_employee.side_effect = Exception("System Crash")
        
        with self.assertRaises(StorageError) as cm:
            self.service.enroll("emp1", "John Doe", [np.random.rand(512)])
        self.assertIn("Technical error during enrollment", str(cm.exception))

    def test_capture_pose_detection_failure(self):
        self.pipeline.detector.detect.side_effect = Exception("Model Error")
        with self.assertRaises(ImageProcessError):
            self.service.capture_pose(np.zeros((100, 100, 3), dtype=np.uint8))

if __name__ == "__main__":
    unittest.main()
