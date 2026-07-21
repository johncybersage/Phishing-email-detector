"""
Application configuration using pydantic-settings.
Loads from environment variables / .env file.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_ENV: str = "development"
    SECRET_KEY: str = "change-me-in-production-32-chars-min"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    DATABASE_URL: str = "sqlite+aiosqlite:///./phishing_detector.db"

    VIRUSTOTAL_API_KEY: str = ""
    ABUSEIPDB_API_KEY: str = ""
    PHISHTANK_API_KEY: str = ""

    RATE_LIMIT_PER_MINUTE: int = 30
    MAX_FILE_SIZE_MB: int = 10
    UPLOAD_DIR: str = "../uploads"
    REPORTS_DIR: str = "../reports"

    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()
