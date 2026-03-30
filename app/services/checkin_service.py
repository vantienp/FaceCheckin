import logging
import numpy as np
from typing import Optional, Dict
from app.pipeline.face_pipeline import FacePipeline
from app.recognition.matcher import Matcher
from app.storage.checkin_repo import CheckinRepository
from app.storage.employee_repo import EmployeeRepository
from app.services.anti_spam import AntiSpamService
from app.core.logger import get_logger
from app.core.config import settings
from app.api.schemas import CheckinResponse
from app.core.types import CheckinStatus

from app.core.exceptions import StorageError, ImageProcessError

logger = get_logger("CheckinService", console_level=logging.INFO)

class CheckinService:
    def __init__(self, 
                 pipeline: FacePipeline, 
                 matcher: Matcher, 
                 checkin_repo: CheckinRepository,
                 employee_repo: EmployeeRepository,
                 anti_spam: AntiSpamService):
        self.pipeline = pipeline
        self.matcher = matcher
        self.checkin_repo = checkin_repo
        self.employee_repo = employee_repo
        self.anti_spam = anti_spam

    def process_frame(self, frame: np.ndarray, detection_result: Optional[Dict] = None) -> Optional[CheckinResponse]:
        """
        Process a single frame for check-in.
        :param frame: The image frame.
        :param detection_result: Optional pre-calculated detection result to save CPU.
        """
        try:
            if detection_result:
                # Wrap pre-detected bbox into a format pipeline.process can handle
                results = self.pipeline.process(frame, only_best=True, pre_detected_faces=detection_result)
            else:
                results = self.pipeline.process(frame, only_best=True)
        except Exception as e:
            logger.error(f"Pipeline processing failed: {e}")
            raise ImageProcessError(f"Technical error during face processing: {str(e)}")
            
        if not results:
            return None
            
        res = results[0]
        
        try:
            # Liveness check for internal systems (Threshold from config)
            if res.liveness_score < settings.liveness.threshold:
                logger.info(f"Check-in failed: Liveness={res.liveness_score:.4f} (Threshold={settings.liveness.threshold})")
                # Sử dụng None thay vì "UNKNOWN" cho employee_id
                self.checkin_repo.log_checkin(
                    employee_id=None, 
                    score=0.0, 
                    status="FAILED", 
                    type="checkin", 
                    liveness_score=res.liveness_score,
                    reason="spoof"
                )
                return CheckinResponse(
                    status=CheckinStatus.FAILED, 
                    liveness_score=res.liveness_score,
                    reason="spoof"
                )
                
            if res.embedding is None:
                return CheckinResponse(status=CheckinStatus.FAILED, reason="no_face_features")

            # Match against FAISS
            employee_id, score = self.matcher.match(res.embedding)
            
            if employee_id:
                # Check Anti-Spam (AntiSpamService.is_spam already raises StorageError on DB failure)
                if self.anti_spam.is_spam(employee_id):
                    self.checkin_repo.log_checkin(
                        employee_id=employee_id, 
                        score=score, 
                        status="SPAM", 
                        type="checkin", 
                        liveness_score=res.liveness_score,
                        reason="anti_spam"
                    )
                    return CheckinResponse(
                        status=CheckinStatus.SPAM, 
                        employee_id=employee_id,
                        score=score,
                        liveness_score=res.liveness_score,
                        reason="Thao tác quá nhanh, vui lòng thử lại sau giây lát."
                    )
                
                # Log to SQLite
                self.checkin_repo.log_checkin(
                    employee_id=employee_id, 
                    score=score, 
                    status="SUCCESS", 
                    type="checkin", 
                    liveness_score=res.liveness_score
                )
                
                # Get employee info
                emp_info = self.employee_repo.get_employee(employee_id)
                return CheckinResponse(
                    status=CheckinStatus.SUCCESS,
                    employee_id=employee_id,
                    name=emp_info["name"] if emp_info else "Unknown",
                    score=score,
                    liveness_score=res.liveness_score
                )
            else:
                # Sử dụng None thay vì "UNKNOWN" cho employee_id
                self.checkin_repo.log_checkin(
                    employee_id=None, 
                    score=score, 
                    status="UNRECOGNIZED", 
                    type="checkin", 
                    liveness_score=res.liveness_score,
                    reason="low_score"
                )
                return CheckinResponse(
                    status=CheckinStatus.UNRECOGNIZED, 
                    score=score, 
                    liveness_score=res.liveness_score,
                    reason="low_score"
                )
        except (StorageError, ImageProcessError):
            # Re-raise known exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected technical error during check-in: {e}")
            raise StorageError(f"Technical error during check-in process: {str(e)}")
