"""Application configuration using Pydantic Settings."""

import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: str = "8946298463:AAG4vUsGb__1Gx7pM-MWRPK8LR3cqitoOHA"
    database_url: str = "sqlite+aiosqlite:///./bot_notify.db"

    ai_api_key: Optional[str] = os.environ.get("AI_API_KEY")
    ai_provider: str = "gemini"  # "gemini", "openai", "groq"
    groq_api_key: Optional[str] = os.environ.get("GROQ_API_KEY")

    # Optional explicit webhook URL; falls back to Render's RENDER_EXTERNAL_URL automatically
    webhook_url: Optional[str] = os.environ.get("WEBHOOK_URL") or os.environ.get("RENDER_EXTERNAL_URL")
    webhook_secret: Optional[str] = os.environ.get("WEBHOOK_SECRET")

    default_timezone: str = "Europe/Kyiv"
    default_language: str = "uk"
    log_level: str = "INFO"

    # Poll interval in seconds for the persistent background scheduler
    scheduler_poll_interval: int = 15
    # Interval in seconds for self keep-alive HTTP ping (8 min; Render Free idle timeout is 15 min)
    keepalive_interval: int = 480

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
