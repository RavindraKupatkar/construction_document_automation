"""
Production Configuration Settings
Override base settings for production deployment
"""
import os
from pathlib import Path
from .settings import Settings


class ProductionSettings(Settings):
    """Production-specific settings"""
    
    # Environment
    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    
    # Use /tmp for ephemeral storage on serverless platforms
    INPUT_DIR: str = os.getenv("INPUT_DIR", "/tmp/input")
    OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "/tmp/output")
    LOGS_DIR: str = os.getenv("LOGS_DIR", "/tmp/logs")
    TEMP_UPLOADS_DIR: str = os.getenv("TEMP_UPLOADS_DIR", "/tmp/temp_uploads")
    
    # Templates should be in app directory (read-only)
    TEMPLATES_DIR: str = str(Path(__file__).parent.parent.parent / "templates")
    
    # API Configuration
    API_WORKERS: int = int(os.getenv("API_WORKERS", "1"))
    
    # Security: Stricter CORS in production
    CORS_ALLOW_CREDENTIALS: bool = True
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env.production"
        case_sensitive = True


def get_settings():
    """Factory function to get appropriate settings"""
    env = os.getenv("ENVIRONMENT", "development")
    
    if env == "production":
        return ProductionSettings()
    else:
        return Settings()
