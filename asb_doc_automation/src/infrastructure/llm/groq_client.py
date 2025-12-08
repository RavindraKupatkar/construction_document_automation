"""Groq LLM client implementation."""

import json
from typing import Dict, Any, List, Optional

from groq import AsyncGroq
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .base import LLMProvider
from config.exceptions import ProcessingError
from config.settings import get_settings


logger = structlog.get_logger(__name__)


class GroqLLM(LLMProvider):
    """Groq LLM provider with async support."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize Groq LLM client.
        
        Args:
            api_key: Groq API key (or from settings)
            model: Model name (or from settings)
        """
        self.settings = get_settings()
        self.api_key = api_key or self.settings.groq_api_key
        self.model = model or self.settings.llm_model
        
        if not self.api_key:
            raise ProcessingError("Groq API key not configured")
        
        self.client = AsyncGroq(api_key=self.api_key)
        logger.info("Groq LLM client initialized", model=self.model)
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    async def generate(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096,
        **kwargs
    ) -> str:
        """
        Generate text using Groq.
        
        Args:
            prompt: User prompt
            system_message: System message
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            
        Returns:
            Generated text
        """
        try:
            messages = []
            
            if system_message:
                messages.append({"role": "system", "content": system_message})
            
            messages.append({"role": "user", "content": prompt})
            
            logger.info(
                "Generating completion",
                model=self.model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            generated_text = response.choices[0].message.content
            
            logger.info(
                "Generation completed",
                tokens_used=response.usage.total_tokens if response.usage else 0
            )
            
            return generated_text
            
        except Exception as e:
            logger.error("LLM generation failed", error=str(e))
            raise ProcessingError(f"Failed to generate text: {e}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    async def generate_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system_message: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate structured JSON output.
        
        Args:
            prompt: User prompt
            schema: JSON schema
            system_message: System message
            
        Returns:
            Parsed JSON dictionary
        """
        try:
            # Enhance prompt with schema instructions
            structured_prompt = f"""{prompt}

Please respond with valid JSON matching this schema:
```json
{json.dumps(schema, indent=2)}
```

Respond ONLY with the JSON object, no additional text."""
            
            if system_message:
                system_message = f"{system_message}\n\nYou must respond with valid JSON only."
            else:
                system_message = "You are a helpful assistant that responds with valid JSON only."
            
            response_text = await self.generate(
                prompt=structured_prompt,
                system_message=system_message,
                **kwargs
            )
            
            # Extract JSON from response (handle markdown code blocks)
            response_text = response_text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            # Parse JSON
            structured_data = json.loads(response_text)
            
            logger.info("Structured generation completed", schema_keys=list(schema.keys()))
            
            return structured_data
            
        except json.JSONDecodeError as e:
            logger.error("Failed to parse JSON response", error=str(e), response=response_text[:200])
            raise ProcessingError(f"LLM did not return valid JSON: {e}")
        except Exception as e:
            logger.error("Structured generation failed", error=str(e))
            raise ProcessingError(f"Failed to generate structured output: {e}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 4096,
        **kwargs
    ) -> str:
        """
        Chat completion with message history.
        
        Args:
            messages: Message history
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            
        Returns:
            Generated response
        """
        try:
            logger.info("Generating chat completion", message_count=len(messages))
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            generated_text = response.choices[0].message.content
            
            logger.info(
                "Chat completion finished",
                tokens_used=response.usage.total_tokens if response.usage else 0
            )
            
            return generated_text
            
        except Exception as e:
            logger.error("Chat completion failed", error=str(e))
            raise ProcessingError(f"Failed to generate chat response: {e}")


def get_llm_provider(provider_name: str = "groq") -> LLMProvider:
    """
    Factory function to get LLM provider.
    
    Args:
        provider_name: Name of LLM provider
        
    Returns:
        LLM provider instance
    """
    if provider_name == "groq":
        return GroqLLM()
    else:
        raise ValueError(f"Unknown LLM provider: {provider_name}")
