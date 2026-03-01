"""Application configuration with secure defaults."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "CovenantAI"
    debug: bool = False

    # Database
    database_url: str = "postgresql+asyncpg://covenantai:covenantai@localhost:5432/covenantai"
    database_url_sync: str = "postgresql://covenantai:covenantai@localhost:5432/covenantai"

    # JWT
    secret_key: str = "change-me-in-production-use-openssl-rand-hex-32"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours

    # File storage
    upload_dir: str = "./uploads"
    max_upload_mb: int = 100

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"

    # AI (placeholders for Unstructured/LlamaParse)
    unstructured_api_key: str | None = None
    llama_parse_api_key: str | None = None
    embedding_model: str = "all-MiniLM-L6-v2"
    confidence_amber_threshold: int = 70
    confidence_green_threshold: int = 85

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
