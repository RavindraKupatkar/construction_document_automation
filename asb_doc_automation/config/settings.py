"""Application settings using Pydantic."""

from functools import lru_cache
from pathlib import Path
from typing import List, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable loading."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Application
    app_name: str = Field(default="ASB Document Automation", alias="APP_NAME")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    environment: Literal["development", "staging", "production"] = Field(
        default="development", alias="ENVIRONMENT"
    )
    debug: bool = Field(default=False, alias="DEBUG")

    # API Configuration
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_workers: int = Field(default=4, alias="API_WORKERS")

    # Database
    database_url: str = Field(default="sqlite:///./workflows.db", alias="DATABASE_URL")

    # Frontend
    frontend_url: str = Field(default="http://localhost:3000", alias="FRONTEND_URL")
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        alias="CORS_ORIGINS"
    )

    # File Storage
    input_dir: Path = Field(default=Path("./input"), alias="INPUT_DIR")
    output_dir: Path = Field(default=Path("./output"), alias="OUTPUT_DIR")
    templates_dir: Path = Field(default=Path("./templates"), alias="TEMPLATES_DIR")
    logs_dir: Path = Field(default=Path("./logs"), alias="LOGS_DIR")
    temp_dir: Path = Field(default=Path("./temp_uploads"), alias="TEMP_DIR")
    max_file_size_mb: int = Field(default=50, alias="MAX_FILE_SIZE_MB")
    
    # File Extensions
    allowed_boq_extensions: List[str] = Field(
        default=[".docx", ".doc", ".xlsx", ".xls"], 
        alias="ALLOWED_BOQ_EXTENSIONS"
    )
    allowed_project_extensions: List[str] = Field(
        default=[".docx", ".doc"], 
        alias="ALLOWED_PROJECT_EXTENSIONS"
    )
    allowed_wir_extensions: List[str] = Field(
        default=[".png", ".jpg", ".jpeg"], 
        alias="ALLOWED_WIR_EXTENSIONS"
    )

    # API Keys
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    google_application_credentials: str = Field(default="", alias="GOOGLE_APPLICATION_CREDENTIALS")

    # Feature Flags
    enable_parallel_generation: bool = Field(default=False, alias="ENABLE_PARALLEL_GENERATION")
    enable_human_review: bool = Field(default=False, alias="ENABLE_HUMAN_REVIEW")
    enable_metrics: bool = Field(default=True, alias="ENABLE_METRICS")

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", alias="LOG_LEVEL"
    )
    log_format_type: Literal["json", "text"] = Field(default="json", alias="LOG_FORMAT")
    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        alias="LOG_FORMAT_STRING"
    )
    log_file: str = Field(default="app.log", alias="LOG_FILE")

    # LLM Configuration
    llm_provider: Literal["groq", "openai"] = Field(default="groq", alias="LLM_PROVIDER")
    llm_model: str = Field(default="mixtral-8x7b-32768", alias="LLM_MODEL")
    llm_temperature: float = Field(default=0.3, alias="LLM_TEMPERATURE", ge=0.0, le=2.0)
    llm_max_tokens: int = Field(default=4096, alias="LLM_MAX_TOKENS", gt=0)
    llm_timeout: int = Field(default=60, alias="LLM_TIMEOUT", gt=0)

    # OCR Configuration
    ocr_provider: Literal["google_vision"] = Field(default="google_vision", alias="OCR_PROVIDER")
    ocr_language: str = Field(default="en", alias="OCR_LANGUAGE")

    # Workflow Configuration
    workflow_timeout: int = Field(default=300, alias="WORKFLOW_TIMEOUT", gt=0)
    max_retry_attempts: int = Field(default=3, alias="MAX_RETRY_ATTEMPTS", ge=0)

    # Monitoring
    prometheus_port: int = Field(default=9090, alias="PROMETHEUS_PORT")
    enable_tracing: bool = Field(default=False, alias="ENABLE_TRACING")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            # Handle JSON string format
            if v.startswith("["):
                import json
                return json.loads(v)
            # Handle comma-separated format
            return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("input_dir", "output_dir", "templates_dir", "logs_dir", "temp_dir", mode="after")
    @classmethod
    def ensure_directory_exists(cls, v: Path) -> Path:
        """Ensure directories exist."""
        v.mkdir(parents=True, exist_ok=True)
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.environment == "development"

    @property
    def max_file_size_bytes(self) -> int:
        """Get max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
