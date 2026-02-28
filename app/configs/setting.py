import yaml
from pathlib import Path


class Settings:
	DEFAULTS = {
		"runtime": {"num_threads": 4},
		"models": {
			"detector": "models/scrfd_500m_bnkps.onnx",
			"liveness": "models/MiniFASNetV2.onnx",
			"embedder": "models/w600k_mbf.onnx",
		},
		"recognition": {"similarity_threshold": 0.45},
		"checkin": {"anti_spam_seconds": 60},
		"camera": {"width": 1280, "height": 720},
	}

	def __init__(self, path: str = None):
		self.path = Path(path) if path else Path(__file__).parent / "config.yaml"
		self.data = dict(Settings.DEFAULTS)
		try:
			if self.path.exists():
				with open(self.path, "r", encoding="utf-8") as f:
					loaded = yaml.safe_load(f) or {}
					self._deep_update(self.data, loaded)
		except Exception:
			# keep defaults on any error
			pass

	def _deep_update(self, d: dict, u: dict):
		for k, v in u.items():
			if isinstance(v, dict) and k in d and isinstance(d[k], dict):
				self._deep_update(d[k], v)
			else:
				d[k] = v

	def get(self, *keys, default=None):
		v = self.data
		for k in keys:
			if not isinstance(v, dict) or k not in v:
				return default
			v = v[k]
		return v


settings = Settings()
