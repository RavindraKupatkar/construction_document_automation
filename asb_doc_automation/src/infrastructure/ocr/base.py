"""Base OCR provider interface."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, List


class OCRProvider(ABC):
    """Abstract base class for OCR providers."""
    
    @abstractmethod
    async def extract_text(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract text from an image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary containing:
                - text: Extracted text
                - confidence: Confidence score (0-1)
                - metadata: Additional extraction metadata
        """
        pass
    
    @abstractmethod
    async def extract_structured_data(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract structured data from an image (tables, forms, etc.).
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary containing structured data
        """
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """Get list of supported image formats."""
        pass
