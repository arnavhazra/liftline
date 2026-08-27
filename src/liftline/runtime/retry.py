"""Jittered exponential backoff. Retryable vs terminal errors."""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

from liftline.clock import Clock, WallClock

T = TypeVar("T")


class RetryableError(Exception):
    """Transient failure. The policy may retry."""


class TerminalError(Exception):
    """Non-retryable. The policy stops immediately."""


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    max_attempts: int = 5
    base_delay: float = 0.05
    max_delay: float = 8.0
    jitter_ratio: float = 0.25
    multiplier: float = 2.0

    def delay_for(self, attempt: int, rng: random.Random | None = None) -> float:
        """Attempt is 0-based (delay after the first failure)."""
        if attempt < 0:
            raise ValueError("attempt must be >= 0")
        raw = min(self.max_delay, self.base_delay * (self.multiplier**attempt))
        spread = raw * self.jitter_ratio
        dice = rng or random.Random()
        return max(0.0, raw - spread + dice.random() * (2 * spread))

    def should_retry(self, error: BaseException, attempt: int) -> bool:
        if isinstance(error, TerminalError):
            return False
        if attempt + 1 >= self.max_attempts:
            return False
        return isinstance(error, RetryableError) or isinstance(error, TimeoutError)


def run_with_retry(
    fn: Callable[[], T],
    policy: RetryPolicy | None = None,
    clock: Clock | None = None,
    rng: random.Random | None = None,
) -> T:
    policy = policy or RetryPolicy()
    clock = clock or WallClock()
    last: BaseException | None = None
    for attempt in range(policy.max_attempts):
        try:
            return fn()
        except BaseException as exc:
            last = exc
            if not policy.should_retry(exc, attempt):
                raise
            clock.sleep(policy.delay_for(attempt, rng=rng))
    assert last is not None
    raise last
