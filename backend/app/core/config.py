from __future__ import annotations

from functools import lru_cache
from typing import Any, Literal

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ai-learning-mentor"
    app_version: str = "0.1.0"
    app_env: Literal["local", "test", "staging", "production"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    database_url: SecretStr

    db_pool_size: int = 5
    db_max_overflow: int = 5
    health_db_timeout_seconds: float = 2.0

    @field_validator("database_url", mode="before")
    @classmethod
    def validate_database_url(cls, v: Any) -> str:
        if isinstance(v, SecretStr):
            v = v.get_secret_value()
        if not isinstance(v, str):
            raise ValueError("debe ser una cadena de texto")
        for prefix in ("postgresql://", "postgres://"):
            if v.startswith(prefix):
                return "postgresql+asyncpg://" + v[len(prefix) :]
        if not v.startswith("postgresql+asyncpg://"):
            raise ValueError("debe empezar con postgresql:// o postgresql+asyncpg://")
        return v

    @model_validator(mode="after")
    def validate_ranges(self) -> Settings:
        if not (1 <= self.db_pool_size <= 50):
            raise ValueError("db_pool_size debe estar entre 1 y 50")
        if not (0 <= self.db_max_overflow <= 50):
            raise ValueError("db_max_overflow debe estar entre 0 y 50")
        if not (0 < self.health_db_timeout_seconds <= 30):
            raise ValueError("health_db_timeout_seconds debe ser > 0 y <= 30")
        return self


def load_settings() -> Settings:
    from pydantic import ValidationError

    try:
        return Settings()
    except ValidationError as exc:
        lines = ["Configuración inválida:"]
        for err in exc.errors():
            field = err["loc"][0] if err["loc"] else "unknown"
            lines.append(f"  {str(field).upper()}: {err['msg']}")
        raise SystemExit("\n".join(lines)) from None


@lru_cache
def get_settings() -> Settings:
    return load_settings()
