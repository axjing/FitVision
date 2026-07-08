"""Backend configuration."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_DIR = DATA_DIR / "database"
UPLOAD_DIR = DATA_DIR / "uploads"
EXPORT_DIR = DATA_DIR / "exports"


class BackendConfig(BaseSettings):
    """Backend server configuration."""

    host: str = "0.0.0.0"
    port: int = 8000
    database_url: str = f"sqlite:///{DB_DIR}/fitvision.db"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    upload_max_size_mb: int = 500
    model_config = {"env_prefix": "FITVISION_"}


config = BackendConfig()

# Ensure directories exist
DB_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
