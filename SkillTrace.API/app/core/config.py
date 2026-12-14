from __future__ import annotations

from datetime import timedelta
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///./dev.db"

    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_ttl_minutes: int = 15
    refresh_ttl_days: int = 7

    app_origin: str = "http://localhost:3000"
    is_production: bool = False
    seed_on_startup: bool = True

    anthropic_api_key: str = ""
    ai_model: str = "claude-haiku-5-5"
    ai_force_offline: bool = False
    ai_max_input_tokens: int = 80_000
    ai_max_output_tokens: int = 16_000
    ai_chars_per_token: float = 2.5
    ai_open_answer_max_chars: int = 1_000

    assistments_csv: str = ""
    research_max_rows: int = 300_000

    @property
    def ai_provider_name(self) -> str:
        return "offline" if (self.ai_force_offline or not self.anthropic_api_key) else "anthropic"

    @property
    def access_ttl(self) -> timedelta:
        return timedelta(minutes=self.access_ttl_minutes)

    @property
    def refresh_ttl(self) -> timedelta:
        return timedelta(days=self.refresh_ttl_days)


settings = Settings()
