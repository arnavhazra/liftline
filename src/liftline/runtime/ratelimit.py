"""Sliding-window rate limiter with a threading lock."""

from __future__ import annotations

import threading
from collections import deque

from liftline.clock import Clock, WallClock


class RateLimitExceeded(Exception):
    def __init__(self, retry_after: float) -> None:
        super().__init__(f"rate limited; retry after {retry_after:.4f}s")
        self.retry_after = retry_after


class SlidingWindowLimiter:
    """Allow at most `max_calls` timestamps inside the trailing `window_seconds`."""

    def __init__(
        self,
        max_calls: int,
        window_seconds: float,
        clock: Clock | None = None,
    ) -> None:
        if max_calls < 1:
            raise ValueError("max_calls must be >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        self.max_calls = max_calls
        self.window_seconds = window_seconds
        self._clock = clock or WallClock()
        self._lock = threading.Lock()
        self._hits: deque[float] = deque()

    def _prune(self, now: float) -> None:
        cutoff = now - self.window_seconds
        while self._hits and self._hits[0] <= cutoff:
            self._hits.popleft()

    def try_acquire(self) -> bool:
        with self._lock:
            now = self._clock.now()
            self._prune(now)
            if len(self._hits) >= self.max_calls:
                return False
            self._hits.append(now)
            return True

    def acquire(self) -> None:
        if not self.try_acquire():
            raise RateLimitExceeded(self.retry_after())

    def retry_after(self) -> float:
        with self._lock:
            now = self._clock.now()
            self._prune(now)
            if len(self._hits) < self.max_calls:
                return 0.0
            return max(0.0, self._hits[0] + self.window_seconds - now)

    def wait(self) -> None:
        while not self.try_acquire():
            delay = self.retry_after()
            self._clock.sleep(delay if delay > 0 else 0.001)
