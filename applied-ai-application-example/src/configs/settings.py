from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    model_config = SettingsConfigDict(extra="ignore")

    APP_NAME: str = Field(
        default="Applied AI Application Example",
        description="Human-readable application name.",
    )
    ENVIRONMENT: Literal["development", "qa", "staging", "production"] = Field(
        default="development",
        description="Application environment (development, qa, staging, production).",
    )
    ROOT_PATH: str = Field(
        default="",
        description="Optional ASGI root path when the service is mounted behind a reverse proxy.",
    )
    API_PREFIX: str = Field(
        default="/api/v1",
        description="Prefix applied to versioned API routes.",
    )
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Application log level.",
    )
    CORS_ALLOWED_ORIGINS: list[str] = Field(
        default=["*"],
        description="Allowed origins for CORS. Use ['*'] to allow all origins.",
    )
    OPENAI_API_KEY: str | None = Field(
        default=None,
        description="API key used by the OpenAI adapter.",
    )
    OPENAI_MODEL: str = Field(
        default="gpt-5-mini",
        description="Default OpenAI model used by the chat adapter.",
    )
    OPENAI_TIMEOUT_SECONDS: float = Field(
        default=30.0,
        description="Timeout for OpenAI requests in seconds.",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
