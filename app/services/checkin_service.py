
from app.services.anti_spam import AntiSpam
from app.configs.setting import settings
from app.core.logger import get_logger

logger = get_logger("CheckinService")


class CheckinService:
	def __init__(self, pipeline, db, gate=None, anti_spam: AntiSpam | None = None):
		self.pipeline = pipeline
		self.db = db
		self.gate = gate
		self.anti_spam = anti_spam or AntiSpam(window_seconds=settings.get("checkin", "anti_spam_seconds", default=60))
		self.threshold = settings.get("recognition", "similarity_threshold", default=0.45)

	def process(self, frame):
		results = self.pipeline.process(frame)

		for r in results:
			if r.embedding is None:
				continue

			eid, score = self.db.search(r.embedding)
			if eid is None:
				continue

			if score >= self.threshold:
				allow = self.anti_spam.allow(tracker_id=r.tracker_id, employee_id=eid)
				if not allow:
					logger.info(f"anti-spam blocked checkin for {eid} (score={score:.3f})")
					continue

				# trigger checkin: log, call gate or API
				logger.info(f"CHECKIN: {eid} score={score:.3f}")
				if self.gate is not None:
					try:
						self.gate.trigger_checkin(eid, score)
					except Exception as e:
						logger.exception("gate trigger failed: %s", e)
