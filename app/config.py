"""
Application configuration using Pydantic Settings.
Centralizes all environment variables and app-level config.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    APP_NAME: str = "Patient Management System"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = (
        "A production-ready FastAPI application for managing patient records. "
        "Supports full CRUD, filtering, sorting, pagination, and BMI analytics."
    )

    # Database
    DATABASE_URL: str = "sqlite:///./patients.db"

    # Pagination defaults
    DEFAULT_PAGE_SIZE: int = 10
    MAX_PAGE_SIZE: int = 100

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance — read once, reuse everywhere."""
    return Settings()
