"""Configurações lidas de variáveis de ambiente."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação, com prefixo ``F1_``."""

    model_config = SettingsConfigDict(
        env_prefix="F1_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    api_base_url: str = "https://api.openf1.org/v1"
    database_path: Path = Path("data/f1.duckdb")
    request_timeout_seconds: float = Field(default=30.0, gt=0)
    request_interval_seconds: float = Field(default=2.0, ge=0)
    max_rejection_rate: float = Field(default=0.05, ge=0, le=1)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Carrega as configurações uma única vez por processo."""
    return Settings()
