import unittest
from unittest.mock import MagicMock
import numpy as np
from app.services.checkin_service import CheckinService
from app.core.exceptions import StorageError, ImageProcessError
from app.core.types import CheckinStatus, FaceResult

class TestCheckinService(unittest.TestCase):
    def setUp(self):
        self.pipeline = MagicMock()
        self.matcher = MagicMock()
        self.checkin_repo = MagicMock()
        self.employee_repo = MagicMock()
        self.anti_spam = MagicMock()
        self.service = CheckinService(
            self.pipeline, self.matcher, self.checkin_repo, self.employee_repo, self.anti_spam
        )

    def test_process_frame_pipeline_failure(self):
        self.pipeline.process.side_effect = Exception("Pipeline Crash")
        with self.assertRaises(ImageProcessError):
            self.service.process_frame(np.zeros((100, 100, 3), dtype=np.uint8))

    def test_process_frame_db_failure_during_log(self):
        # Mock successful pipeline and matcher
        face_res = FaceResult(bbox=(0,0,10,10), embedding=np.random.rand(512), liveness_score=0.9)
        self.pipeline.process.return_value = [face_res]
        self.matcher.match.return_value = ("emp1", 0.9)
        self.anti_spam.is_spam.return_value = False
        
        # Technical failure: DB error during log_checkin
        self.checkin_repo.log_checkin.side_effect = Exception("DB Disk Full")
        
        with self.assertRaises(StorageError) as cm:
            self.service.process_frame(np.zeros((100, 100, 3), dtype=np.uint8))
        self.assertIn("Technical error during check-in process", str(cm.exception))

    def test_process_frame_domain_failed_spoof(self):
        # Domain failure: liveness score below threshold
        face_res = FaceResult(bbox=(0,0,10,10), embedding=np.random.rand(512), liveness_score=0.1)
        self.pipeline.process.return_value = [face_res]
        
        resp = self.service.process_frame(np.zeros((100, 100, 3), dtype=np.uint8))
        self.assertEqual(resp.status, CheckinStatus.FAILED)
        self.assertEqual(resp.reason, "spoof")

    def test_process_frame_domain_unrecognized(self):
        # Domain failure: matcher returns None (unknown face)
        face_res = FaceResult(bbox=(0,0,10,10), embedding=np.random.rand(512), liveness_score=0.9)
        self.pipeline.process.return_value = [face_res]
        self.matcher.match.return_value = (None, 0.4)
        
        resp = self.service.process_frame(np.zeros((100, 100, 3), dtype=np.uint8))
        self.assertEqual(resp.status, CheckinStatus.UNRECOGNIZED)
        self.assertEqual(resp.reason, "low_score")

if __name__ == "__main__":
    unittest.main()
