"""Ledger append lock and in-flight request dedupe."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import TypeVar

T = TypeVar("T")


class DuplicateInflightError(Exception):
    """A request with this key is already running."""


class LedgerAppendLock:
    """Serialize hash-chain appends so two writers cannot fork the chain."""

    def __init__(self) -> None:
        self._lock = threading.RLock()

    @contextmanager
    def hold(self) -> Iterator[None]:
        with self._lock:
            yield

    def locked(self) -> bool:
        got = self._lock.acquire(blocking=False)
        if got:
            self._lock.release()
            return False
        return True


class InflightDedupe:
    """Reject a second begin() for the same key until complete()."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._inflight: set[str] = set()
        self._done: set[str] = set()

    def begin(self, key: str) -> bool:
        with self._lock:
            if key in self._inflight:
                return False
            if key in self._done:
                return False
            self._inflight.add(key)
            return True

    def complete(self, key: str, *, remember: bool = True) -> None:
        with self._lock:
            self._inflight.discard(key)
            if remember:
                self._done.add(key)

    def fail(self, key: str) -> None:
        """Release the inflight slot without remembering success (retry allowed)."""
        with self._lock:
            self._inflight.discard(key)

    @contextmanager
    def slot(self, key: str) -> Iterator[bool]:
        started = self.begin(key)
        try:
            yield started
        except Exception:
            if started:
                self.fail(key)
            raise
        else:
            if started:
                self.complete(key)

    def is_inflight(self, key: str) -> bool:
        with self._lock:
            return key in self._inflight
