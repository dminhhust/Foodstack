from __future__ import annotations

import os
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "your database URL here, e.g. postgresql+psycopg2://user:password@localhost/dbname"
    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60 * 24 * 7

    default_city: str = "Hanoi"
    default_country: str = "VN"
    frontend_origin: str = "http://localhost:5173"

    gemini_api_keys: str = Field(default="")
    gemini_model: str = Field(default="gemma-3-27b-it")
    gemini_temperature: float = Field(default=0.2)
    gemini_max_output_tokens: int = Field(default=512)

    # ── Tunnel / cross-network settings ─────────────────────────────────────
    # Set in .env once you have a stable tunnel URL, e.g.:
    #   TUNNEL_URL=https://foodstack.yourdomain.com
    # The start scripts also read this to configure the Vite proxy target.
    tunnel_url: str = Field(default="")

    # Comma-separated list of allowed CORS origins.  Defaults to "*" so tunnel
    # URLs work without restarting the server.  Tighten once your tunnel URL
    # is known:  ALLOWED_ORIGINS=https://foodstack.yourdomain.com
    allowed_origins: str = Field(default="*")

    # Rate limiter (applied to /api/chat)
    rate_limit_enabled: bool = Field(default=True)
    rate_limit_requests: int = Field(default=30)
    rate_limit_window_seconds: int = Field(default=60)
    # ────────────────────────────────────────────────────────────────────────

    @property
    def gemini_keys_list(self) -> list[str]:
        return [key.strip() for key in self.gemini_api_keys.split(",") if key.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
