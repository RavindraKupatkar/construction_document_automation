"""Base storage provider interface."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime


class StorageProvider(ABC):
    """Abstract base class for storage providers."""
    
    @abstractmethod
    async def save_workflow(self, workflow_id: str, state: Dict[str, Any]) -> None:
        """Save workflow state."""
        pass
    
    @abstractmethod
    async def get_workflow(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve workflow state."""
        pass
    
    @abstractmethod
    async def update_workflow(self, workflow_id: str, updates: Dict[str, Any]) -> None:
        """Update workflow state."""
        pass
    
    @abstractmethod
    async def list_workflows(
        self,
        status: Optional[str] = None,
        user_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """List workflows with optional filters."""
        pass
    
    @abstractmethod
    async def delete_workflow(self, workflow_id: str) -> None:
        """Delete workflow state."""
        pass
