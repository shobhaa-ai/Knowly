from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Knowly"
    APP_ENV: str = "development"
    DEBUG: bool = True

    GROQ_API_KEY: str | None = None
    GROQ_MODEL_NAME: str = "openai/gpt-oss-120b"
    GROQ_TEMPERATURE: float = 0.0

    DATABASE_URL: str = "sqlite+aiosqlite:///./storage/knowly.db"

    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    CHROMA_PERSIST_DIRECTORY: Path = Path("data/chroma")
    RAW_DOCUMENTS_DIRECTORY: Path = Path("data/raw")
    PROCESSED_DOCUMENTS_DIRECTORY: Path = Path("data/processed")
    TEMP_UPLOAD_DIRECTORY: Path = Path("storage/temp")
    CORS_ORIGINS: str = "http://localhost:3000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


settings = Settings()
