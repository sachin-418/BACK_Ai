"""
Application configuration using Pydantic Settings.

Why this file exists:
    Centralizes all environment variables and configuration.
    Provides type safety and validation for config values.
    Prevents hard-coded secrets in source code.

Input: Environment variables (from .env file or OS)
Output: Config object used throughout the backend
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./healthcare.db"

    # Backend
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    debug: bool = False
    secret_key: str = "change-me-in-production"

    # Model Paths
    text_model_path: str = "artifacts/text_model/model.pkl"
    text_tokenizer_path: str = "artifacts/text_model/tokenizer/"
    text_shap_path: str = "artifacts/text_model/shap_explainer.pkl"
    image_model_path: str = "artifacts/image_model/model/"
    image_label_encoder_path: str = "artifacts/image_model/label_encoder.pkl"

    # Whisper
    whisper_service_url: str = "http://localhost:8001"

    # Safety
    enable_emergency_detection: bool = True
    max_followup_questions: int = 5
    min_confidence_threshold: float = 0.15

    # Storage
    upload_dir: str = "data/uploads"
    max_upload_size_mb: int = 10

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance.
    Using lru_cache prevents re-reading .env on every request.
    """
    return Settings()
