try:
	import onnxruntime as ort
except Exception:  # pragma: no cover - optional dependency
	ort = None

from app.core.logger import get_logger
import time

logger = get_logger("OnnxModel")


class OnnxModel:
	def __init__(self, model_path: str, num_threads: int = 4):
		self.model_path = model_path
		self.session = None
		self.input_name = None

		if ort is None:
			logger.info("onnxruntime not available; OnnxModel will be disabled")
			return

		opts = ort.SessionOptions()
		opts.intra_op_num_threads = int(num_threads)
		try:
			t0 = time.time()
			self.session = ort.InferenceSession(
				model_path,
				providers=["CPUExecutionProvider"],
				sess_options=opts,
			)
			t1 = time.time()
			logger.info(f"Loaded ONNX model {model_path} in {(t1-t0):.3f}s")
			inputs = self.session.get_inputs()
			if inputs:
				self.input_name = inputs[0].name
				logger.info(f"Model input name: {self.input_name}")
		except Exception as e:
			logger.exception("Failed to create ONNX session: %s", e)
			self.session = None
			self.input_name = None

	def infer(self, input_tensor):
		if self.session is None:
			raise RuntimeError("ONNX Runtime session not available")
		t0 = time.time()
		out = self.session.run(None, {self.input_name: input_tensor})
		t1 = time.time()
		logger.debug(f"ONNX infer took {(t1-t0)*1000:.1f} ms")
		return out
