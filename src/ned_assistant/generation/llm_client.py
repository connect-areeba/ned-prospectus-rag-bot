"""Resilient Google GenAI client wrapper with ordered model fallback and retries."""

from __future__ import annotations

import time
from typing import Any

from ned_assistant.config import Settings, get_settings
from ned_assistant.exceptions import ConfigurationError, GenerationError
from ned_assistant.generation.circuit_breaker import CircuitBreaker
from ned_assistant.logging_utils import get_logger

logger = get_logger("generation.llm_client")


class GeminiClient:
    """Centralized Gemini generation client with automatic model failover and circuit breaker."""

    def __init__(
        self,
        settings: Settings | None = None,
        raw_client: Any | None = None,
        circuit_breaker: CircuitBreaker | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self._client = raw_client
        self.circuit_breaker = circuit_breaker or CircuitBreaker()

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        api_key = self.settings.get_api_key_or_none()
        if not api_key:
            raise ConfigurationError(
                "GEMINI_API_KEY is missing or still set to a placeholder. "
                "Add your key in .env to enable AI answer generation."
            )
        from google import genai

        self._client = genai.Client(api_key=api_key)
        return self._client

    def generate(
        self,
        contents: Any,
        system_instruction: str | None = None,
        temperature: float = 0.0,
    ) -> tuple[str, str]:
        """
        Generate text across `settings.ordered_chat_models` with transient retry.
        Returns `(response_text, model_used)`.
        """
        if not self.circuit_breaker.allow_request():
            raise GenerationError(
                "Gemini API circuit breaker is open after repeated failures; using fallback."
            )

        client = self._get_client()
        config: dict[str, Any] = {"temperature": temperature}
        if system_instruction:
            config["system_instruction"] = system_instruction

        last_err: Exception | None = None
        for model_name in self.settings.ordered_chat_models:
            for attempt in range(2):
                try:
                    res = client.models.generate_content(
                        model=model_name,
                        contents=contents,
                        config=config,
                    )
                    text = (getattr(res, "text", None) or "").strip()
                    if text:
                        self.circuit_breaker.record_success()
                        return text, model_name
                except Exception as exc:
                    last_err = exc
                    err_str = str(exc)
                    if ("429" in err_str or "503" in err_str) and attempt == 0:
                        logger.warning("Transient error on %s; retrying once.", model_name)
                        time.sleep(1.5)
                        continue
                    logger.warning("Model %s failed (%s); trying next fallback.", model_name, exc)
                    break

        self.circuit_breaker.record_failure()
        raise GenerationError(
            f"Unable to generate an answer across models {self.settings.ordered_chat_models}: {last_err}"
        ) from last_err
