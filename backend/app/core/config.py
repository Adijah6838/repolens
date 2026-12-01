"""Centralized application configuration."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import PostgresDsn, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    PROJECT_NAME: str = "RepoLens"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "repolens"
    POSTGRES_PASSWORD: str = "repolens"
    POSTGRES_DB: str = "repolens"
    POSTGRES_PORT: int = 5434

    @property
    def DATABASE_URL(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    REDIS_URL: str = "redis://localhost:6379/0"
    WORKSPACE_DIR: Path = Path("workspace")
    MAX_REPO_SIZE_MB: int = 500

    COMPLEXITY_THRESHOLD: int = 10
    DUPLICATION_MIN_LINES: int = 6
    DUPLICATION_SIMILARITY_THRESHOLD: float = 0.85

    ENABLE_LLM: bool = False
    LLM_API_KEY: str | None = None
    LLM_MODEL: str = "gpt-4o"

    @field_validator("WORKSPACE_DIR", mode="before")
    @classmethod
    def ensure_workspace_exists(cls, v: str | Path) -> Path:
        path = Path(v)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @model_validator(mode="after")
    def check_secret_key(self) -> "Settings":
        """Fail fast if using the default secret key in production."""
        if self.ENVIRONMENT == "production" and self.SECRET_KEY == "dev-secret-key-change-in-production":
            raise ValueError("SECRET_KEY must be changed in production!")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
