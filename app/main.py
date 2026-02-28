import cv2
import sys
import signal
import threading
from app.vision.detector import FaceDetector
from app.vision.face_cropper import align_face
from app.ai.liveness import LivenessChecker
from app.ai.embedder import FaceEmbedder
from app.pipeline.face_pipeline import FacePipeline
from app.core.onnx_model import OnnxModel
from app.configs.setting import settings
from app.core.logger import get_logger
import logging


def _load_models():
	det_path = settings.get("models", "detector")
	liv_path = settings.get("models", "liveness")
	emb_path = settings.get("models", "embedder")

	det_model = None
	liv_model = None
	emb_model = None
	try:
		if det_path:
			det_model = OnnxModel(det_path, num_threads=settings.get("runtime", "num_threads", default=4))
	except Exception:
		det_model = None
	try:
		if liv_path:
			liv_model = OnnxModel(liv_path, num_threads=settings.get("runtime", "num_threads", default=4))
	except Exception:
		liv_model = None
	try:
		if emb_path:
			emb_model = OnnxModel(emb_path, num_threads=settings.get("runtime", "num_threads", default=4))
	except Exception:
		emb_model = None

	return det_model, liv_model, emb_model


def main():
	det_model, liv_model, emb_model = _load_models()

	# enable debug logging for investigation
	root_logger = get_logger()
	root_logger.setLevel(logging.DEBUG)

	detector = FaceDetector(model=det_model)
	aligner = align_face
	liveness = LivenessChecker(model=liv_model)
	embedder = FaceEmbedder(model=emb_model)

	pipeline = FacePipeline(detector, aligner, liveness, embedder)

	# If an image path is passed, process single image; otherwise open camera
	if len(sys.argv) > 1:
		img = cv2.imread(sys.argv[1])
		if img is None:
			print("Could not read image", sys.argv[1])
			return
		results = pipeline.process(img)
		print("Results:", results)
		for r in results:
			x1, y1, x2, y2 = r.bbox
			cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
		cv2.imshow("out", img)
		cv2.waitKey(0)
		cv2.destroyAllWindows()
		return

	cap = cv2.VideoCapture(0)
	if not cap.isOpened():
		print("Camera not available")
		return

	stop_event = threading.Event()

	def _cleanup_and_exit(signum=None, frame=None):
		try:
			stop_event.set()
			if cap is not None and cap.isOpened():
				cap.release()
		except Exception:
			pass
		try:
			cv2.destroyAllWindows()
		except Exception:
			pass
		# if called from signal handler, exit
		try:
			sys.exit(0)
		except SystemExit:
			raise

	# register signal handlers for graceful shutdown
	try:
		signal.signal(signal.SIGINT, _cleanup_and_exit)
		signal.signal(signal.SIGTERM, _cleanup_and_exit)
	except Exception:
		# some platforms may not support signals exactly
		pass

	try:
		while not stop_event.is_set():
			ret, frame = cap.read()
			if not ret:
				break

			results = pipeline.process(frame)
			for r in results:
				x1, y1, x2, y2 = r.bbox
				cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
				label = "Liveness" if r.liveness else "Spoof"
				cv2.putText(frame, label, (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

			cv2.imshow("camera", frame)
			if cv2.waitKey(1) & 0xFF == 27:
				break
	except KeyboardInterrupt:
		# user pressed Ctrl+C or terminal killed; ensure cleanup
		pass
	finally:
		try:
			if cap is not None and cap.isOpened():
				cap.release()
		except Exception:
			pass
		try:
			cv2.destroyAllWindows()
		except Exception:
			pass


if __name__ == "__main__":
	main()

