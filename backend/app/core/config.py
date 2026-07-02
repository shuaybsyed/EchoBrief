"""
EchoBrief — Application Configuration
Uses Pydantic BaseSettings for environment variable management.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "EchoBrief"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./echobrief.db"

    # JWT Auth
    SECRET_KEY: str = "echobrief-secret-key-change-in-production-abc123xyz"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # AI / LLM Configuration
    OPENAI_API_KEY: Optional[str] = None
    LLM_MODEL: str = "gpt-4"
    USE_MOCK_AI: bool = True  # Use simulated AI responses

    # Whisper Configuration
    WHISPER_MODEL: str = "base"
    USE_MOCK_TRANSCRIPTION: bool = True

    # Embeddings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    USE_MOCK_EMBEDDINGS: bool = False  # FAISS works locally

    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 100

    # Integrations
    SLACK_WEBHOOK_URL: Optional[str] = None
    SLACK_BOT_TOKEN: Optional[str] = None
    GOOGLE_CALENDAR_CREDENTIALS: Optional[str] = None
    USE_MOCK_INTEGRATIONS: bool = True

    # Redis (optional caching)
    REDIS_URL: Optional[str] = None

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
