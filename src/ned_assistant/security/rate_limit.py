"""Per-session sliding-window rate limiter to prevent abuse and API quota exhaustion."""

from __future__ import annotations

import time
from collections import defaultdict, deque

from ned_assistant.exceptions import RateLimitError


class SlidingWindowRateLimiter:
    """In-memory sliding-window rate limiter keyed by session or client identifier."""

    def __init__(self, max_requests: int = 20, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str = "default", now: float | None = None) -> None:
        """Record a request for `key` or raise RateLimitError if window quota is exceeded."""
        current = time.monotonic() if now is None else now
        bucket = self._buckets[key]
        cutoff = current - self.window_seconds

        while bucket and bucket[0] <= cutoff:
            bucket.popleft()

        if len(bucket) >= self.max_requests:
            retry_after = max(0.1, (bucket[0] + self.window_seconds) - current)
            raise RateLimitError(
                f"Rate limit reached ({self.max_requests} requests per {self.window_seconds}s). "
                f"Please wait {retry_after:.0f} seconds before asking again.",
                retry_after_seconds=retry_after,
            )

        bucket.append(current)

    def remaining(self, key: str = "default", now: float | None = None) -> int:
        """Return remaining requests in the current window for `key`."""
        current = time.monotonic() if now is None else now
        bucket = self._buckets[key]
        cutoff = current - self.window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        return max(0, self.max_requests - len(bucket))
