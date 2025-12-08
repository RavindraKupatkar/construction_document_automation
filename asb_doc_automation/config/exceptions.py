"""
Custom exceptions for ASB Document Automation
"""


class DocumentAutomationError(Exception):
    """Base exception for document automation errors"""
    pass


class StorageError(DocumentAutomationError):
    """Exception raised for storage-related errors"""
    pass


class OCRError(DocumentAutomationError):
    """Exception raised for OCR-related errors"""
    pass


class LLMError(DocumentAutomationError):
    """Exception raised for LLM-related errors"""
    pass


class ValidationError(DocumentAutomationError):
    """Exception raised for validation errors"""
    pass


class ProcessingError(DocumentAutomationError):
    """Exception raised for processing errors"""
    pass


class TemplateError(DocumentAutomationError):
    """Exception raised for template-related errors"""
    pass


class GenerationError(DocumentAutomationError):
    """Exception raised for document generation errors"""
    pass


class ExtractionError(DocumentAutomationError):
    """Exception raised for data extraction errors"""
    pass
