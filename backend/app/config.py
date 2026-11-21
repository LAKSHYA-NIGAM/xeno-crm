from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./xeno_crm_dev.db"
    ANTHROPIC_API_KEY: str = "mock-anthropic-key-for-dev"
    GEMINI_API_KEY: str = ""
    CHANNEL_SERVICE_URL: str = "http://localhost:8001"

    model_config = SettingsConfigDict(
        # Try loading from .env in the parent or current directory
        env_file=(".env", "backend/.env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
