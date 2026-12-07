from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os

class Settings(BaseSettings):
    APP_NAME: str = "MedVault AI"
    ENV: str = "development"
    SECRET_KEY: str = "change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    DATABASE_URL: str = "sqlite:///./medvault.db"
    # For PostgreSQL use: postgresql+psycopg2://postgres:postgres@localhost:5432/medvault
    REDIS_URL: str = "redis://localhost:6379/0"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    UPLOAD_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "uploads")
    MAX_UPLOAD_MB: int = 10
    RATE_LIMIT_PER_MINUTE: int = 120
    MFA_ENABLED_DEFAULT: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

settings = Settings()
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
