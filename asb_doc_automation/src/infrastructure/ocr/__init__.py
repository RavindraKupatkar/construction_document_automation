"""OCR infrastructure package."""

from .base import OCRProvider
from .google_vision import GoogleVisionOCR

__all__ = ["OCRProvider", "GoogleVisionOCR"]
