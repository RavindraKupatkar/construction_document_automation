"""Simple LLM response cache (in-memory for now)."""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import hashlib
import json


class LLMCache:
    """Simple in-memory cache for LLM responses."""
    
    def __init__(self, ttl_minutes: int = 60):
        """
        Initialize cache.
        
        Args:
            ttl_minutes: Time-to-live for cache entries in minutes
        """
        self._cache: Dict[str, Dict[str, Any]] = {}
        self.ttl = timedelta(minutes=ttl_minutes)
    
    def _generate_key(self, prompt: str, model: str, **kwargs) -> str:
        """Generate cache key from prompt and parameters."""
        cache_data = {
            "prompt": prompt,
            "model": model,
            **kwargs
        }
        cache_string = json.dumps(cache_data, sort_keys=True)
        return hashlib.sha256(cache_string.encode()).hexdigest()
    
    def get(self, prompt: str, model: str, **kwargs) -> Optional[str]:
        """
        Get cached response if available and not expired.
        
        Args:
            prompt: The prompt
            model: Model name
            **kwargs: Additional parameters
            
        Returns:
            Cached response or None
        """
        key = self._generate_key(prompt, model, **kwargs)
        
        if key in self._cache:
            entry = self._cache[key]
            if datetime.now() - entry["timestamp"] < self.ttl:
                return entry["response"]
            else:
                # Expired, remove it
                del self._cache[key]
        
        return None
    
    def set(self, prompt: str, model: str, response: str, **kwargs) -> None:
        """
        Cache a response.
        
        Args:
            prompt: The prompt
            model: Model name
            response: The response to cache
            **kwargs: Additional parameters
        """
        key = self._generate_key(prompt, model, **kwargs)
        self._cache[key] = {
            "response": response,
            "timestamp": datetime.now()
        }
    
    def clear(self) -> None:
        """Clear all cached entries."""
        self._cache.clear()
    
    def clear_expired(self) -> None:
        """Remove expired entries."""
        now = datetime.now()
        expired_keys = [
            key for key, entry in self._cache.items()
            if now - entry["timestamp"] >= self.ttl
        ]
        for key in expired_keys:
            del self._cache[key]


# Global cache instance
_llm_cache = LLMCache(ttl_minutes=60)


def get_cache() -> LLMCache:
    """Get global LLM cache instance."""
    return _llm_cache
