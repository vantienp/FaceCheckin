import os
import yaml
from pathlib import Path
from typing import Optional, Any, Dict
from pydantic import Field, BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

# Base directory: internal-checkin/
BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONFIG_PATH = BASE_DIR / "app" / "configs" / "config.yaml"

class RuntimeSettings(BaseModel):
    num_threads: int = 4

class ModelSettings(BaseModel):
    detector: str = "models/scrfd_500m_bnkps.onnx"
    liveness: str = "models/MiniFASNetV2.onnx"
    embedder: str = "models/w600k_mbf.onnx"

class DetectionSettings(BaseModel):
    conf_threshold: float = 0.5
    nms_threshold: float = 0.4

class RecognitionSettings(BaseModel):
    similarity_threshold: float = 0.75

class LivenessSettings(BaseModel):
    threshold: float = 0.2

class CheckinSettings(BaseModel):
    anti_spam_seconds: int = 60
    timezone_offset: int = 7
    liveness_threshold: float = 0.2 # Legacy/Deprecated, use liveness.threshold instead
    process_interval: float = 0.5

class CameraSettings(BaseModel):
    width: int = 1280
    height: int = 720
    flip_horizontal: bool = True

class StorageSettings(BaseModel):
    sqlite_path: str = "data/app.db"
    faiss_index: str = "data/faiss.index"
    id_map_path: str = "data/id_map.pkl"

class FaceGuideSettings(BaseModel):
    visual_ratio: float = 0.50
    logic_ratio: float = 0.4
    size_min: float = 0.7
    size_max: float = 1.2
    center_offset: float = 0.3

class NetworkSettings(BaseModel):
    request_timeout: int = 10  # seconds
    max_connections: int = 100
    max_keepalive_connections: int = 20

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_nested_delimiter="__", 
        extra="ignore"
    )

    runtime: RuntimeSettings = RuntimeSettings()
    models: ModelSettings = ModelSettings()
    detection: DetectionSettings = DetectionSettings()
    recognition: RecognitionSettings = RecognitionSettings()
    liveness: LivenessSettings = LivenessSettings()
    checkin: CheckinSettings = CheckinSettings()
    camera: CameraSettings = CameraSettings()
    storage: StorageSettings = StorageSettings()
    face_guide: FaceGuideSettings = FaceGuideSettings()
    network: NetworkSettings = NetworkSettings()

    api_key: str = Field("mebisoft_secret_key_2026", env="API_KEY")

    def __init__(self, **values: Any):
        super().__init__(**values)
        self._load_config_yaml()

    def _load_config_yaml(self):
        """Loads and updates settings from config.yaml if it exists."""
        if CONFIG_PATH.exists():
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    config_data = yaml.safe_load(f) or {}
                    self._deep_update(self, config_data)
            except Exception as e:
                # Fallback to defaults on error
                pass

    def _deep_update(self, settings_obj: Any, config_dict: Dict[str, Any]):
        """Recursively updates nested Pydantic models with data from a dictionary."""
        for key, value in config_dict.items():
            if hasattr(settings_obj, key):
                attr = getattr(settings_obj, key)
                if isinstance(value, dict) and isinstance(attr, (BaseModel, BaseSettings)):
                    self._deep_update(attr, value)
                else:
                    setattr(settings_obj, key, value)

    def save_config_yaml(self):
        """Saves current settings back to config.yaml."""
        try:
            # Convert Pydantic model to dict, exclude private attributes
            data = self.model_dump()
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                yaml.safe_dump(data, f, default_flow_style=False, allow_unicode=True)
            return True
        except Exception as e:
            print(f"Failed to save config: {e}")
            return False

    @property
    def SQLITE_PATH(self):
        return self.storage.sqlite_path

    def get(self, *keys, default=None):
        """Classic dictionary-style access for backward compatibility."""
        v = self
        try:
            for k in keys:
                if hasattr(v, k):
                    v = getattr(v, k)
                elif isinstance(v, dict) and k in v:
                    v = v[k]
                else:
                    return default
            return v
        except Exception:
            return default

# Global settings instance
settings = Settings()
