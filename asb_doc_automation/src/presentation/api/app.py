"""
FastAPI Application Factory
Creates and configures the FastAPI application instance
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime

from config.settings import get_settings
from config.dependencies import get_container


def create_app() -> FastAPI:
    """
    Application factory pattern - creates configured FastAPI instance.
    Open/Closed Principle: Easy to extend with new routes/middleware
    """
    settings = get_settings()
    container = get_container()
    
    # Create app
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="AI-powered construction document generation system",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # Security: Add trusted host middleware
    if settings.environment == "production":
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=["*.run.app", "*.vercel.app", "localhost"]
        )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        max_age=3600,  # Cache preflight requests for 1 hour
    )
    
    # Register routes
    from src.presentation.api.routes import health, documents, frontend, pipeline
    
    app.include_router(health.router, tags=["Health"])
    app.include_router(documents.router, prefix="/api/v1", tags=["Documents"])
    app.include_router(pipeline.router, prefix="/api", tags=["Pipeline"])
    app.include_router(frontend.router, prefix="/ui", tags=["Frontend"])
    
    # Startup event
    @app.on_event("startup")
    async def startup_event():
        """Initialize application on startup"""
        import os
        
        # Create necessary directories
        directories = [
            settings.input_dir,
            settings.output_dir,
            settings.logs_dir,
            settings.templates_dir,
            settings.temp_uploads_dir
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            container.logger.info(f"Ensured directory exists: {directory}")
        
        container.logger.info(f"Starting {settings.app_name} v{settings.app_version}")
        container.logger.info(f"Environment: {settings.environment}")
        container.logger.info(f"Debug mode: {settings.debug}")
        container.logger.info(f"CORS origins: {settings.cors_origins}")
    
    # Shutdown event
    @app.on_event("shutdown")
    async def shutdown_event():
        container.logger.info("Shutting down application")
        container.cleanup()
    
    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        container.logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "message": str(exc) if settings.debug else "An error occurred",
                "timestamp": datetime.now().isoformat()
            }
        )
    
    return app
