"""Application configuration module for AgriAssist backend.

Uses pydantic-settings for robust environment-based configuration management,
with auto-detection for hardware accelerators (CUDA/CPU) and model cache paths.
"""

from functools import lru_cache
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


def _detect_device() -> str:
    """Detect available compute device (CUDA GPU vs CPU).

    Returns:
        str: 'cuda' if NVIDIA GPU with CUDA is available, else 'cpu'.
    """
    try:
        import torch
        return "cuda" if torch.cuda.is_available() else "cpu"
    except ImportError:
        return "cpu"


class Settings(BaseSettings):
    """Central application settings loaded from environment variables and defaults."""

    # Project metadata
    PROJECT_NAME: str = "AgriAssist Backend"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Server configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]

    # Gemini API configuration
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-3.8-flash"

    # Hardware compute device (auto-detected if not explicitly overridden)
    MODEL_DEVICE: str = _detect_device()

    # Model cache directory for Hugging Face models
    MODEL_CACHE_DIR: Path = Path("./model_cache").resolve()

    # ASR Model Identifiers (Whisper Small Vaani models)
    ASR_MODEL_HI: str = "vasista22/whisper-hindi-small"
    ASR_MODEL_KN: str = "vasista22/whisper-kannada-small"

    # IndicBERT Model Identifier
    INDICBERT_MODEL_ID: str = "ai4bharat/IndicBERT-MLM-Sam"

    # Supported language codes
    SUPPORTED_LANGUAGES: List[str] = ["hi", "kn"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    """Return a cached singleton instance of application settings.

    Returns:
        Settings: The application settings instance.
    """
    settings = Settings()
    # Ensure cache directory exists
    try:
        settings.MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass
    return settings


# Convenience access
settings = get_settings()
