"""Application configuration loaded exclusively from environment variables."""

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    database_url: str
    telegram_bot_token: SecretStr = Field(min_length=10)
    telegram_webhook_secret: SecretStr = Field(min_length=32)
    public_base_url: str | None = None
    webhook_path: str = "/telegram/webhook"

    @field_validator("database_url")
    @classmethod
    def database_must_use_async_postgres_driver(cls, value: str) -> str:
        parsed = urlsplit(value)
        if parsed.scheme not in {"postgresql", "postgresql+asyncpg"}:
            raise ValueError("DATABASE_URL must be a PostgreSQL connection URL.")

        query = dict(parse_qsl(parsed.query, keep_blank_values=True))
        ssl_mode = query.pop("sslmode", None)
        query.pop("channel_binding", None)
        if ssl_mode is not None:
            query["ssl"] = ssl_mode

        return urlunsplit(
            (
                "postgresql+asyncpg",
                parsed.netloc,
                parsed.path,
                urlencode(query),
                "",
            )
        )

    @field_validator("public_base_url")
    @classmethod
    def public_base_url_must_be_https(cls, value: str | None) -> str | None:
        if value is None:
            return None
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("PUBLIC_BASE_URL must be an HTTPS URL.")
        return value.rstrip("/")
