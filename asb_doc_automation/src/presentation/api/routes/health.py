"""Health check endpoints"""
from fastapi import APIRouter
from datetime import datetime
from config.settings import get_settings
from config.dependencies import get_container

router = APIRouter()


@router.get("/")
async def root():
    """Root endpoint"""
    settings = get_settings()
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }


@router.get("/health")
async def health_check():
    """Detailed health check"""
    settings = get_settings()
    container = get_container()
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "environment": settings.environment,
        "components": {
            "api": "operational",
            "processor": "ready",
            "storage": str(settings.output_dir)
        }
    }
