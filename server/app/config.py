import os
from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # App
    APP_ENV: str = "development"
    APP_NAME: str = "CampusAI"
    CLIENT_URL: str = "http://localhost:3000"

    # Auth
    JWT_SECRET: str = "super_secret_jwt_key_at_least_32_characters_long_for_security_production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_MINUTES: int = 1440
    PASSWORD_HASH_ROUNDS: int = 12

    # Database
    DATABASE_URL: str = "sqlite:///./campus_ai.db"

    # Vector Search
    VECTOR_DIMENSIONS: int = 768
    TOP_K: int = 8
    FINAL_CONTEXT_CHUNKS: int = 5
    SIMILARITY_THRESHOLD: float = 0.20

    # AI Providers
    LLM_PROVIDER: str = "gemini"  # "gemini" | "openai"
    LLM_MODEL: str = "gemini-2.0-flash"
    EMBEDDING_PROVIDER: str = "gemini"  # "gemini" | "openai"
    EMBEDDING_MODEL: str = "text-embedding-004"
    LLM_API_KEY: Optional[str] = None
    EMBEDDING_API_KEY: Optional[str] = None

    # Storage
    STORAGE_PROVIDER: str = "local"
    STORAGE_BUCKET: str = "uploads"
    STORAGE_ACCESS_KEY: Optional[str] = None
    STORAGE_SECRET_KEY: Optional[str] = None
    STORAGE_ENDPOINT: Optional[str] = None

    # Limits
    MAX_UPLOAD_SIZE_MB: int = 25

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
