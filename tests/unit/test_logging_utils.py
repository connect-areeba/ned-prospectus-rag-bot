"""Unit tests for logging redaction and logger setup."""

from __future__ import annotations

import logging

import pytest

from ned_assistant.logging_utils import (
    SecretRedactingFilter,
    configure_logging,
    get_logger,
    redact_sensitive_text,
)


@pytest.mark.unit
def test_redact_sensitive_text_masks_api_key_and_cnic():
    raw = "Error with AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz12345 and CNIC 42101-1234567-1"
    sanitized = redact_sensitive_text(raw)
    assert "AIzaSy" not in sanitized
    assert "42101-1234567-1" not in sanitized
    assert "[REDACTED_API_KEY]" in sanitized
    assert "[REDACTED_CNIC]" in sanitized


@pytest.mark.unit
def test_redact_sensitive_text_masks_kv_secrets():
    raw = "Failed auth: api_key=supersecret123 token=tok_xyz password=hunter2"
    sanitized = redact_sensitive_text(raw)
    assert "supersecret123" not in sanitized
    assert "tok_xyz" not in sanitized
    assert "hunter2" not in sanitized


@pytest.mark.unit
def test_secret_redacting_filter_scrubs_log_record():
    filt = SecretRedactingFilter()
    record = logging.LogRecord(
        name="ned_assistant.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Key is %s",
        args=("AIzaSySecretValue123456789012345678",),
        exc_info=None,
    )
    assert filt.filter(record) is True
    assert "AIzaSy" not in record.getMessage()
    assert "[REDACTED_API_KEY]" in record.getMessage()


@pytest.mark.unit
def test_configure_and_get_logger():
    root_logger = configure_logging("DEBUG")
    assert root_logger.level == logging.DEBUG
    child = get_logger("retrieval")
    assert child.name == "ned_assistant.retrieval"
