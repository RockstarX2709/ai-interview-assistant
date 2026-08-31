import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./data/interview_platform.db"
    
    # Redis Cache/Auth Settings
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # Security
    JWT_SECRET: str = "super_secret_interview_jwt_key_123!"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15          # 15 minutes for access tokens
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7             # 7 days for refresh tokens
    
    # API Keys can be passed as env variables or headers
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None

    LOG_LEVEL: str = "INFO"

    # Load from system environment variables first, then optionally from a .env file
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
