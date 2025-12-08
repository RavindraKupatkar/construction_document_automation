"""Base document generator interface."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any


class DocumentGenerator(ABC):
    """Abstract base class for document generators."""
    
    @abstractmethod
    async def generate(
        self,
        data: Dict[str, Any],
        template_path: Path,
        output_path: Path
    ) -> Path:
        """
        Generate document from data and template.
        
        Args:
            data: Extracted and processed data
            template_path: Path to document template
            output_path: Path for generated document
            
        Returns:
            Path to generated document
        """
        pass
    
    @abstractmethod
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate that data contains required fields.
        
        Args:
            data: Data to validate
            
        Returns:
            True if valid
        """
        pass
    
    @abstractmethod
    def get_required_fields(self) -> list[str]:
        """Get list of required data fields."""
        pass
