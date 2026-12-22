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

    student_id_header: str = "X-Student-Id"
    rate_limit_per_minute: int = 60
    rate_limit_window_seconds: float = 60.0
    redis_url: str = "redis://localhost:6379/0"
    rate_limit_redis_prefix: str = "rl:api-key:"

    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_api_key: SecretStr | None = None
    llm_model: str = "openai/gpt-oss-120b"
    llm_timeout_seconds: float = 30.0
    llm_max_output_tokens: int = 512
    llm_temperature: float = 0.0

    @field_validator("llm_api_key", mode="before")
    @classmethod
    def validate_llm_api_key(cls, v: Any) -> str | None:
        if v is None:
            return None
        if isinstance(v, SecretStr):
            v = v.get_secret_value()
        if not isinstance(v, str):
            raise TypeError("llm_api_key debe ser una cadena de texto")
        return v.strip() or None

    @field_validator("database_url", mode="before")
    @classmethod
    def validate_database_url(cls, v: Any) -> str:
        if isinstance(v, SecretStr):
            v = v.get_secret_value()
        if not isinstance(v, str):
            raise TypeError("debe ser una cadena de texto")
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
        if not (1 <= self.rate_limit_per_minute <= 10_000):
            raise ValueError("rate_limit_per_minute debe estar entre 1 y 10000")
        if not (1 <= self.rate_limit_window_seconds <= 3600):
            raise ValueError("rate_limit_window_seconds debe estar entre 1 y 3600")
        if not self.student_id_header:
            raise ValueError("La cabecera del estudiante no puede estar vacía")
        if not self.redis_url:
            raise ValueError("redis_url no puede estar vacía")
        if not self.rate_limit_redis_prefix:
            raise ValueError("rate_limit_redis_prefix no puede estar vacía")
        if not self.llm_base_url:
            raise ValueError("llm_base_url no puede estar vacía")
        if not (1 <= self.llm_timeout_seconds <= 300):
            raise ValueError("llm_timeout_seconds debe estar entre 1 y 300")
        if not (1 <= self.llm_max_output_tokens <= 8192):
            raise ValueError("llm_max_output_tokens debe estar entre 1 y 8192")
        if not 0 <= self.llm_temperature <= 2:
            raise ValueError("llm_temperature debe estar entre 0 y 2")
        return self


def load_settings() -> Settings:
    from pydantic import ValidationError

    try:
        # database_url se resuelve desde el entorno; mypy no lo infiere.
        return Settings()  # type: ignore[call-arg]
    except ValidationError as exc:
        lines = ["Configuración inválida:"]
        for err in exc.errors():
            field = err["loc"][0] if err["loc"] else "unknown"
            lines.append(f"  {str(field).upper()}: {err['msg']}")
        raise SystemExit("\n".join(lines)) from None


@lru_cache
def get_settings() -> Settings:
    return load_settings()
