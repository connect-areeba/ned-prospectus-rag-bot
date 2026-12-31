"""Unit tests for the LLM API CircuitBreaker."""

from __future__ import annotations

import pytest

from ned_assistant.generation.circuit_breaker import CircuitBreaker


@pytest.mark.unit
def test_circuit_breaker_opens_after_threshold_and_recovers():
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=10.0)
    assert cb.state == "closed"
    assert cb.allow_request(now=100.0) is True

    cb.record_failure(now=100.0)
    assert cb.state == "closed"
    cb.record_failure(now=101.0)
    assert cb.allow_request(now=105.0) is False

    # After recovery timeout, circuit enters half-open and allows probe
    assert cb.allow_request(now=112.0) is True
    cb.record_success()
    assert cb.state == "closed"
    assert cb.allow_request(now=113.0) is True
