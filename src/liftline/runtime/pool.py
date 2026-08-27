"""Worker pool for fan-out ingest. Exceptions surface; no silent drop."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import TypeVar

T = TypeVar("T")
R = TypeVar("R")


@dataclass
class PoolResult[R]:
    ok: list[R] = field(default_factory=list)
    errors: list[BaseException] = field(default_factory=list)

    @property
    def all_ok(self) -> bool:
        return not self.errors


class WorkerPool:
    def __init__(self, max_workers: int = 4) -> None:
        if max_workers < 1:
            raise ValueError("max_workers must be >= 1")
        self.max_workers = max_workers

    def map(self, fn: Callable[[T], R], items: Sequence[T]) -> list[R]:
        if not items:
            return []
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            return list(pool.map(fn, items))

    def gather(
        self,
        fn: Callable[[T], R],
        items: Iterable[T],
        *,
        raise_on_error: bool = False,
    ) -> PoolResult[R]:
        materialised = list(items)
        result: PoolResult[R] = PoolResult()
        if not materialised:
            return result
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            futures = {pool.submit(fn, item): item for item in materialised}
            for fut in as_completed(futures):
                try:
                    result.ok.append(fut.result())
                except BaseException as exc:
                    result.errors.append(exc)
                    if raise_on_error:
                        raise
        return result
