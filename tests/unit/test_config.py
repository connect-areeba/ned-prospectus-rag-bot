"""Unit tests for validated Settings configuration."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from ned_assistant.config import Settings, get_settings, reset_settings_cache


@pytest.mark.unit
def test_settings_defaults_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    settings = Settings(_env_file=None)
    assert settings.has_api_key is False
    assert settings.get_api_key_or_none() is None
    assert settings.chat_model == "gemini-3.5-flash-lite"
    assert settings.embed_model == "gemini-embedding-001"
    assert settings.prospectus_year == "2025"
    assert settings.page_offset == 7


@pytest.mark.unit
def test_settings_rejects_placeholder_api_key():
    settings = Settings(_env_file=None, GEMINI_API_KEY="your_gemini_api_key_here")
    assert settings.has_api_key is False
    assert settings.get_api_key_or_none() is None


@pytest.mark.unit
def test_settings_masks_api_key_in_repr():
    secret = "AIzaSyFakeSecretKeyForTesting1234567890"
    settings = Settings(_env_file=None, GEMINI_API_KEY=secret)
    assert settings.has_api_key is True
    assert settings.get_api_key_or_none() == secret
    assert secret not in repr(settings)


@pytest.mark.unit
def test_settings_ordered_chat_models_deduplicates():
    settings = Settings(
        _env_file=None,
        CHAT_MODEL="gemini-2.5-flash",
        CHAT_FALLBACK_MODELS="gemini-2.5-flash, gemini-2.0-flash, gemini-2.5-flash-lite",
    )
    assert settings.ordered_chat_models == [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-2.5-flash-lite",
    ]


@pytest.mark.unit
def test_settings_validates_bounds():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, TOP_K=0)
    with pytest.raises(ValidationError):
        Settings(_env_file=None, CHAT_MODEL="   ")


@pytest.mark.unit
def test_get_settings_cache_reset():
    reset_settings_cache()
    first = get_settings()
    second = get_settings()
    assert first is second
    reset_settings_cache()
    third = get_settings()
    assert third is not first
