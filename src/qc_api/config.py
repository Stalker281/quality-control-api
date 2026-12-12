"""Настройки приложения (читаются из переменных окружения / .env)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    database_url: str = "sqlite:///./data/qc.sqlite3"
    upload_max_mb: int = 10


settings = Settings()
