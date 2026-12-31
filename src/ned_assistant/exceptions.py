"""Domain-specific exception hierarchy for the NED AI Admission Assistant."""

from __future__ import annotations


class NEDAssistantError(Exception):
    """Base exception for all NED Admission Assistant errors."""


class ConfigurationError(NEDAssistantError):
    """Raised when required environment variables or config values are invalid."""


class IngestionError(NEDAssistantError):
    """Raised when document parsing, OCR, chunking, or indexing fails."""


class RetrievalError(NEDAssistantError):
    """Raised when vector or lexical retrieval fails."""


class GenerationError(NEDAssistantError):
    """Raised when LLM generation fails across all fallback models."""


class SecurityError(NEDAssistantError):
    """Raised when an input fails security validation or policy checks."""


class RateLimitError(SecurityError):
    """Raised when a session or client exceeds allowed request rate."""

    def __init__(self, message: str, retry_after_seconds: float = 0.0) -> None:
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds
