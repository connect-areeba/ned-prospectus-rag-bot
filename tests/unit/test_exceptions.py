"""Unit tests for domain exception hierarchy."""

from __future__ import annotations

import pytest

from ned_assistant.exceptions import (
    ConfigurationError,
    GenerationError,
    IngestionError,
    NEDAssistantError,
    RateLimitError,
    RetrievalError,
    SecurityError,
)


@pytest.mark.unit
def test_exception_inheritance():
    assert issubclass(ConfigurationError, NEDAssistantError)
    assert issubclass(IngestionError, NEDAssistantError)
    assert issubclass(RetrievalError, NEDAssistantError)
    assert issubclass(GenerationError, NEDAssistantError)
    assert issubclass(SecurityError, NEDAssistantError)
    assert issubclass(RateLimitError, SecurityError)


@pytest.mark.unit
def test_rate_limit_error_carries_retry_after():
    err = RateLimitError("Too many requests", retry_after_seconds=12.5)
    assert str(err) == "Too many requests"
    assert err.retry_after_seconds == 12.5
