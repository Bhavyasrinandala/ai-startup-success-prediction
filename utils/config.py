"""Environment-driven application configuration using Pydantic BaseSettings."""

from functools import lru_cache
from pathlib import Path
from typing import Optional
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Centralized settings loaded from environment variables and optional .env file."""

    APP_NAME: str = "AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM"
    APP_SUBTITLE: str = (
        "AI-Powered Business Intelligence, Startup Evaluation and Predictive Analytics Platform"
    )
    APP_ENV: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    POSTGRES_HOST: str = "127.0.0.1"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "startup_validation_db"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = ""
    DATABASE_URL: Optional[str] = None

    ALLOW_SQLITE_FALLBACK: bool = True
    SQLITE_DB_PATH: str = "database/local_startup_validation.db"

    ML_MODEL_PATH: str = "models/startup_success_model.joblib"
    ML_PREPROCESSOR_PATH: str = "models/data_preprocessor.joblib"
    ML_METADATA_PATH: str = "models/model_evaluation.json"

    LLM_PROVIDER: str = "none"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_BASE_URL: str = "https://api.openai.com/v1"

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def postgresql_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        user = quote_plus(self.POSTGRES_USER)
        pwd = quote_plus(self.POSTGRES_PASSWORD)
        auth = f"{user}:{pwd}" if pwd else user
        return f"postgresql+psycopg2://{auth}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def sqlite_url(self) -> str:
        db_path = Path(self.SQLITE_DB_PATH)
        resolved = db_path if db_path.is_absolute() else PROJECT_ROOT / db_path
        resolved.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{resolved.as_posix()}"

    def resolve_path(self, relative_or_abs: str) -> Path:
        p = Path(relative_or_abs)
        return p if p.is_absolute() else PROJECT_ROOT / p


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
