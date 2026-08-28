"""Application configuration loaded exclusively from environment variables."""

from urllib.parse import urlsplit

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    database_url: str
    telegram_bot_token: SecretStr = Field(min_length=10)
    telegram_webhook_secret: SecretStr = Field(min_length=32)
    public_base_url: str
    webhook_path: str = "/telegram/webhook"

    @field_validator("database_url")
    @classmethod
    def database_must_use_async_postgres_driver(cls, value: str) -> str:
        if not value.startswith("postgresql+asyncpg://"):
            raise ValueError("DATABASE_URL must use postgresql+asyncpg.")
        return value

    @field_validator("public_base_url")
    @classmethod
    def public_base_url_must_be_https(cls, value: str) -> str:
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("PUBLIC_BASE_URL must be an HTTPS URL.")
        return value.rstrip("/")
