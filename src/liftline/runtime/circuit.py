"""Circuit breaker: closed / open / half-open."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import TypeVar

from liftline.clock import Clock, WallClock

T = TypeVar("T")


class CircuitState(StrEnum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitOpenError(Exception):
    """Call rejected because the breaker is open."""


@dataclass
class CircuitBreaker:
    failure_threshold: int = 5
    recovery_timeout: float = 30.0
    half_open_max_calls: int = 1
    clock: Clock | None = None

    def __post_init__(self) -> None:
        self._clock: Clock = self.clock or WallClock()
        self._state = CircuitState.CLOSED
        self._failures = 0
        self._opened_at = 0.0
        self._half_open_inflight = 0
        self._half_open_successes = 0

    @property
    def state(self) -> CircuitState:
        self._maybe_half_open()
        return self._state

    def _maybe_half_open(self) -> None:
        if self._state is CircuitState.OPEN:
            if self._clock.now() - self._opened_at >= self.recovery_timeout:
                self._state = CircuitState.HALF_OPEN
                self._half_open_inflight = 0
                self._half_open_successes = 0

    def call(self, fn: Callable[[], T]) -> T:
        self._maybe_half_open()
        if self._state is CircuitState.OPEN:
            raise CircuitOpenError("circuit open")
        if self._state is CircuitState.HALF_OPEN:
            if self._half_open_inflight >= self.half_open_max_calls:
                raise CircuitOpenError("circuit half-open; probe already in flight")
            self._half_open_inflight += 1
        try:
            result = fn()
        except Exception:
            self.record_failure()
            raise
        self.record_success()
        return result

    def record_success(self) -> None:
        if self._state is CircuitState.HALF_OPEN:
            self._half_open_inflight = max(0, self._half_open_inflight - 1)
            self._half_open_successes += 1
            self._state = CircuitState.CLOSED
            self._failures = 0
            return
        self._failures = 0

    def record_failure(self) -> None:
        if self._state is CircuitState.HALF_OPEN:
            self._trip()
            return
        self._failures += 1
        if self._failures >= self.failure_threshold:
            self._trip()

    def _trip(self) -> None:
        self._state = CircuitState.OPEN
        self._opened_at = self._clock.now()
        self._half_open_inflight = 0
        self._half_open_successes = 0

    def force_open(self) -> None:
        self._trip()

    def force_close(self) -> None:
        self._state = CircuitState.CLOSED
        self._failures = 0
