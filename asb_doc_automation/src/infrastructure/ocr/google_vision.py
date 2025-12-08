"""Google Cloud Vision API OCR implementation."""

import os
from pathlib import Path
from typing import Dict, Any, List, Optional

from google.cloud import vision
from google.oauth2 import service_account
import structlog

from .base import OCRProvider
from config.exceptions import ExtractionError
from config.settings import get_settings


logger = structlog.get_logger(__name__)


class GoogleVisionOCR(OCRProvider):
    """Google Cloud Vision API OCR provider."""
    
    def __init__(self, credentials_path: Optional[str] = None):
        """
        Initialize Google Vision OCR.
        
        Args:
            credentials_path: Path to Google Cloud credentials JSON file
        """
        self.settings = get_settings()
        
        # Set credentials
        creds_path = credentials_path or self.settings.google_application_credentials
        if creds_path and Path(creds_path).exists():
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = creds_path
            self.credentials = service_account.Credentials.from_service_account_file(creds_path)
            self.client = vision.ImageAnnotatorClient(credentials=self.credentials)
        else:
            # Try default credentials
            try:
                self.client = vision.ImageAnnotatorClient()
                logger.info("Using default Google Cloud credentials")
            except Exception as e:
                logger.error("Failed to initialize Google Vision client", error=str(e))
                raise ExtractionError(f"Google Vision credentials not configured: {e}")
        
        logger.info("Google Vision OCR initialized successfully")
    
    async def extract_text(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract text from image using Google Vision OCR.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with extracted text, confidence, and metadata
        """
        try:
            logger.info("Starting text extraction", image_path=str(image_path))
            
            # Read image file
            with open(image_path, "rb") as image_file:
                content = image_file.read()
            
            image = vision.Image(content=content)
            
            # Perform text detection
            response = self.client.document_text_detection(image=image)
            
            if response.error.message:
                raise ExtractionError(
                    f"Google Vision API error: {response.error.message}"
                )
            
            # Extract full text
            full_text = response.full_text_annotation.text if response.full_text_annotation else ""
            
            # Calculate average confidence
            confidence = 0.0
            if response.full_text_annotation and response.full_text_annotation.pages:
                confidences = []
                for page in response.full_text_annotation.pages:
                    if hasattr(page, 'confidence'):
                        confidences.append(page.confidence)
                confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            # Extract metadata
            metadata = {
                "pages": len(response.full_text_annotation.pages) if response.full_text_annotation else 0,
                "language": self._detect_language(response),
                "word_count": len(full_text.split()) if full_text else 0,
            }
            
            logger.info(
                "Text extraction completed",
                text_length=len(full_text),
                confidence=confidence,
                **metadata
            )
            
            return {
                "text": full_text,
                "confidence": confidence,
                "metadata": metadata,
            }
            
        except Exception as e:
            logger.error("Text extraction failed", error=str(e), image_path=str(image_path))
            raise ExtractionError(f"Failed to extract text from image: {e}")
    
    async def extract_structured_data(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract structured data (blocks, paragraphs, words) from image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with structured data
        """
        try:
            logger.info("Starting structured data extraction", image_path=str(image_path))
            
            # Read image file
            with open(image_path, "rb") as image_file:
                content = image_file.read()
            
            image = vision.Image(content=content)
            
            # Perform document text detection (more detailed than text_detection)
            response = self.client.document_text_detection(image=image)
            
            if response.error.message:
                raise ExtractionError(f"Google Vision API error: {response.error.message}")
            
            structured_data = {
                "blocks": [],
                "paragraphs": [],
                "words": [],
                "full_text": response.full_text_annotation.text if response.full_text_annotation else ""
            }
            
            if not response.full_text_annotation:
                return structured_data
            
            # Extract blocks and paragraphs
            for page in response.full_text_annotation.pages:
                for block in page.blocks:
                    block_text = ""
                    block_words = []
                    
                    for paragraph in block.paragraphs:
                        paragraph_text = ""
                        paragraph_words = []
                        
                        for word in paragraph.words:
                            word_text = "".join([symbol.text for symbol in word.symbols])
                            word_confidence = word.confidence if hasattr(word, 'confidence') else 0.0
                            
                            word_data = {
                                "text": word_text,
                                "confidence": word_confidence,
                            }
                            
                            paragraph_words.append(word_data)
                            block_words.append(word_data)
                            structured_data["words"].append(word_data)
                            paragraph_text += word_text + " "
                        
                        structured_data["paragraphs"].append({
                            "text": paragraph_text.strip(),
                            "words": paragraph_words,
                        })
                        
                        block_text += paragraph_text
                    
                    structured_data["blocks"].append({
                        "text": block_text.strip(),
                        "words": block_words,
                    })
            
            logger.info(
                "Structured data extraction completed",
                blocks=len(structured_data["blocks"]),
                paragraphs=len(structured_data["paragraphs"]),
                words=len(structured_data["words"])
            )
            
            return structured_data
            
        except Exception as e:
            logger.error("Structured data extraction failed", error=str(e))
            raise ExtractionError(f"Failed to extract structured data: {e}")
    
    def _detect_language(self, response) -> str:
        """Detect primary language from OCR response."""
        if response.full_text_annotation and response.full_text_annotation.pages:
            for page in response.full_text_annotation.pages:
                if page.property and page.property.detected_languages:
                    return page.property.detected_languages[0].language_code
        return "en"
    
    def get_supported_formats(self) -> List[str]:
        """Get supported image formats for Google Vision."""
        return ["jpg", "jpeg", "png", "gif", "bmp", "webp", "tiff", "pdf"]


def get_ocr_provider(provider_name: str = "google_vision") -> OCRProvider:
    """
    Factory function to get OCR provider.
    
    Args:
        provider_name: Name of the OCR provider
        
    Returns:
        OCR provider instance
    """
    if provider_name == "google_vision":
        return GoogleVisionOCR()
    else:
        raise ValueError(f"Unknown OCR provider: {provider_name}")
