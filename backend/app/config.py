"""Application configuration using Pydantic Settings."""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_name: str = "AI Real Estate Analyzer"
    app_version: str = "1.0.0"
    app_debug: bool = False
    app_secret_key: str = "change-me-in-production"
    app_cors_origins: str = "http://localhost:3000,http://localhost:3001"

    # Database
    database_url: str = "postgresql+asyncpg://reuser:repassword@localhost:5432/real_estate"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # Rate Limiting
    rate_limit_per_minute: int = 60
    rate_limit_per_hour: int = 1000

    # Scraping
    scrape_interval_minutes: int = 60
    scrape_concurrency: int = 5
    scrape_timeout_seconds: int = 30
    demo_mode: bool = True

    # AI
    ai_anomaly_threshold: float = 2.0
    ai_scam_score_threshold: float = 0.7

    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.app_cors_origins.split(",")]


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
