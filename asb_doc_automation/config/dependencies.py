"""
Dependency Injection Container
Manages application dependencies following SOLID principles
"""
from typing import Optional
from functools import lru_cache
import logging

from config.settings import get_settings, Settings


class DependencyContainer:
    """
    Container for managing application dependencies.
    Implements Dependency Injection pattern for loose coupling.
    """
    
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or get_settings()
        self._logger: Optional[logging.Logger] = None
        self._ocr_service = None
        self._llm_service = None
        self._storage_service = None
        self._storage_provider = None
        self._document_processor = None
    
    @property
    def logger(self) -> logging.Logger:
        """Get application logger (lazy initialization)"""
        if self._logger is None:
            self._logger = self._create_logger()
        return self._logger
    
    def _create_logger(self) -> logging.Logger:
        """Create and configure logger"""
        import sys
        logger = logging.getLogger(self.settings.app_name)
        logger.setLevel(getattr(logging, self.settings.log_level))
        
        # Console handler with UTF-8 encoding
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, self.settings.log_level))
        
        # File handler with UTF-8 encoding
        if not self.settings.logs_dir.exists():
            self.settings.logs_dir.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(
            self.settings.logs_dir / self.settings.log_file,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, self.settings.log_level))
        
        # Formatter
        formatter = logging.Formatter(self.settings.log_format)
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        
        return logger
    
    def get_ocr_service(self):
        """Get OCR service instance (lazy initialization)"""
        if self._ocr_service is None:
            from src.infrastructure.ocr.google_vision import GoogleVisionOCR
            self._ocr_service = GoogleVisionOCR()
        return self._ocr_service
    
    def get_llm_service(self):
        """Get LLM service instance (lazy initialization)"""
        if self._llm_service is None:
            from src.infrastructure.llm.groq_client import GroqLLM
            self._llm_service = GroqLLM(
                api_key=self.settings.groq_api_key,
                model=self.settings.llm_model
            )
        return self._llm_service
    
    def get_storage_service(self):
        """Get storage service instance (lazy initialization)"""
        if self._storage_service is None:
            # Simple storage: just use output_dir from settings
            self._storage_service = None
        return self._storage_service
    
    def get_storage(self):
        """Get storage provider instance (lazy initialization)"""
        if self._storage_provider is None:
            from src.infrastructure.storage.sqlite import SQLiteStorage
            self._storage_provider = SQLiteStorage()
        return self._storage_provider
    
    def get_document_processor(self):
        """Get document processor instance (lazy initialization)"""
        if self._document_processor is None:
            from src.application.process_documents import DocumentProcessingService
            self._document_processor = DocumentProcessingService(
                settings=self.settings,
                logger=self.logger,
                ocr_service=self.get_ocr_service(),
                llm_service=self.get_llm_service()
            )
        return self._document_processor
    
    def cleanup(self):
        """Cleanup resources"""
        if self._logger:
            for handler in self._logger.handlers:
                handler.close()
        
        self._ocr_service = None
        self._llm_service = None
        self._storage_service = None
        self._document_processor = None


@lru_cache()
def get_container() -> DependencyContainer:
    """Get singleton dependency container"""
    return DependencyContainer()


# Global container instance
container = get_container()
