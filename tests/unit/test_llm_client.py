"""Unit tests for GeminiClient model fallback, transient retries, and error handling."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from ned_assistant.config import Settings
from ned_assistant.exceptions import ConfigurationError, GenerationError
from ned_assistant.generation.llm_client import GeminiClient


class _FakeModels:
    def __init__(self, behavior) -> None:
        self.behavior = behavior
        self.calls: list[str] = []

    def generate_content(self, model: str, contents, config=None):
        self.calls.append(model)
        return self.behavior(model, len(self.calls))


def _fake_raw_client(behavior):
    models = _FakeModels(behavior)
    return SimpleNamespace(models=models), models


@pytest.mark.unit
def test_gemini_client_raises_configuration_error_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    settings = Settings(_env_file=None)
    client = GeminiClient(settings=settings)
    with pytest.raises(ConfigurationError):
        client.generate(contents="Hello")


@pytest.mark.unit
def test_gemini_client_succeeds_on_primary_model():
    raw, models = _fake_raw_client(lambda m, _: SimpleNamespace(text="Grounded answer"))
    settings = Settings(_env_file=None, CHAT_MODEL="m1", CHAT_FALLBACK_MODELS="m2")
    client = GeminiClient(settings=settings, raw_client=raw)

    text, used = client.generate(contents="Fee?", system_instruction="Rules")
    assert text == "Grounded answer"
    assert used == "m1"
    assert models.calls == ["m1"]


@pytest.mark.unit
def test_gemini_client_falls_back_when_primary_model_fails():
    def _behavior(model: str, _: int):
        if model == "m1":
            raise RuntimeError("404 NOT_FOUND")
        return SimpleNamespace(text="Recovered from m2")

    raw, models = _fake_raw_client(_behavior)
    settings = Settings(_env_file=None, CHAT_MODEL="m1", CHAT_FALLBACK_MODELS="m2")
    client = GeminiClient(settings=settings, raw_client=raw)

    text, used = client.generate(contents="Fee?")
    assert text == "Recovered from m2"
    assert used == "m2"
    assert models.calls == ["m1", "m2"]


@pytest.mark.unit
def test_gemini_client_retries_once_on_transient_429(monkeypatch):
    monkeypatch.setattr("ned_assistant.generation.llm_client.time.sleep", lambda _: None)
    attempts = {"count": 0}

    def _behavior(model: str, _: int):
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise RuntimeError("429 RESOURCE_EXHAUSTED")
        return SimpleNamespace(text="Succeeded on retry")

    raw, models = _fake_raw_client(_behavior)
    settings = Settings(_env_file=None, CHAT_MODEL="m1", CHAT_FALLBACK_MODELS="m2")
    client = GeminiClient(settings=settings, raw_client=raw)

    text, used = client.generate(contents="Fee?")
    assert text == "Succeeded on retry"
    assert used == "m1"
    assert models.calls == ["m1", "m1"]


@pytest.mark.unit
def test_gemini_client_raises_generation_error_when_all_models_fail(monkeypatch):
    monkeypatch.setattr("ned_assistant.generation.llm_client.time.sleep", lambda _: None)

    def _behavior(model: str, _: int):
        raise RuntimeError(f"503 unavailable on {model}")

    raw, _ = _fake_raw_client(_behavior)
    settings = Settings(_env_file=None, CHAT_MODEL="m1", CHAT_FALLBACK_MODELS="m2")
    client = GeminiClient(settings=settings, raw_client=raw)

    with pytest.raises(GenerationError):
        client.generate(contents="Fee?")
