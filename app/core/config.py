from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional
import os
from pathlib import Path

class RuntimeSettings(BaseSettings):
    num_threads: int = 4

class ModelSettings(BaseSettings):
    detector: str = "models/scrfd_500m_bnkps.onnx"
    liveness: str = "models/MiniFASNetV2.onnx"
    embedder: str = "models/w600k_mbf.onnx"

class RecognitionSettings(BaseSettings):
    similarity_threshold: float = 0.75

class CheckinSettings(BaseSettings):
    anti_spam_seconds: int = 60
    liveness_threshold: float = 0.2
    process_interval: float = 0.5

class CameraSettings(BaseSettings):
    width: int = 1280
    height: int = 720
    flip_horizontal: bool = True

class StorageSettings(BaseSettings):
    sqlite_path: str = "data/app.db"
    faiss_index: str = "data/faiss.index"
    id_map_path: str = "data/id_map.pkl"

class FaceGuideSettings(BaseSettings):
    visual_ratio: float = 0.50
    logic_ratio: float = 0.4
    size_min: float = 0.7
    size_max: float = 1.2
    center_offset: float = 0.3

class NetworkSettings(BaseSettings):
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
    recognition: RecognitionSettings = RecognitionSettings()
    checkin: CheckinSettings = CheckinSettings()
    camera: CameraSettings = CameraSettings()
    storage: StorageSettings = StorageSettings()
    face_guide: FaceGuideSettings = FaceGuideSettings()
    network: NetworkSettings = NetworkSettings()

    @property
    def SQLITE_PATH(self):
        return self.storage.sqlite_path

# Global settings instance
settings = Settings()
