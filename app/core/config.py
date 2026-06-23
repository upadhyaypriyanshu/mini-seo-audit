"""Configuration settings for the SEO audit application."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings from environment variables."""
    
    # Database - PostgreSQL Configuration
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    
    # Database URL (constructed from components)
    @property
    def DATABASE_URL(self) -> str:
        """Construct database URL from environment variables."""
        # Use SQLite for development instead of PostgreSQL
        return "sqlite:///./seo_audit.db"
    
    # Celery
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
    
    # API
    API_TITLE: str
    API_VERSION: str
    API_DESCRIPTION: str
    
    # Settings
    DEBUG: bool
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
    }
settings = Settings()
