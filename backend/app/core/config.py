
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    # Application configuration
    app_name: str = "AI Digital Twin API"
    app_description: str = "Backend API for the AI Digital Twin project"
    app_version: str = "0.3.0"

    # Database configuration
    db_host: str = "localhost"
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_name: str = Field(min_length=1)
    db_user: str = Field(min_length=1)
    db_password: SecretStr = Field(min_length=1)

    # Ollama configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = Field(
        default="llama3.2:3b",
        min_length=1,
    )

    # Network timeouts in seconds
    planning_timeout: int = Field(default=300, gt=0)
    extraction_timeout: int = Field(default=180, gt=0)
    readiness_timeout: int = Field(default=3, gt=0)

    # CORS configuration
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000"]
    )

    # Document upload configuration
    max_file_size: int = Field(
        default=10 * 1024 * 1024,
        gt=0,
    )

    allowed_extensions: set[str] = Field(
        default_factory=lambda: {
            ".pdf", ".docx", ".xlsx", ".txt"
        }
    )

    @property
    def ollama_generate_url(self) -> str:
        return self.ollama_base_url.rstrip("/") + "/api/generate"

    @property
    def ollama_tags_url(self) -> str:
        return self.ollama_base_url.rstrip("/") + "/api/tags"


settings = Settings()
