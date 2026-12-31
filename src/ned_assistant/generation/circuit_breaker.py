"""Lightweight circuit breaker for fast-fail recovery during sustained LLM API outages."""

from __future__ import annotations

import time
from typing import Literal

CircuitState = Literal["closed", "open", "half_open"]


class CircuitBreaker:
    """Prevents repeated blocking retries when an upstream API is persistently down."""

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout_seconds: float = 30.0,
    ) -> None:
        self.failure_threshold = max(1, failure_threshold)
        self.recovery_timeout_seconds = max(1.0, recovery_timeout_seconds)
        self._failure_count = 0
        self._opened_at: float | None = None

    @property
    def state(self) -> CircuitState:
        if self._opened_at is None:
            return "closed"
        elapsed = time.monotonic() - self._opened_at
        if elapsed >= self.recovery_timeout_seconds:
            return "half_open"
        return "open"

    def allow_request(self, now: float | None = None) -> bool:
        """Return True if a request should proceed, False if circuit is open."""
        if self._opened_at is None:
            return True
        current = time.monotonic() if now is None else now
        return (current - self._opened_at) >= self.recovery_timeout_seconds

    def record_success(self) -> None:
        """Reset failure count and close the circuit."""
        self._failure_count = 0
        self._opened_at = None

    def record_failure(self, now: float | None = None) -> None:
        """Increment failure count and trip the circuit when threshold is reached."""
        self._failure_count += 1
        if self._failure_count >= self.failure_threshold:
            self._opened_at = time.monotonic() if now is None else now
