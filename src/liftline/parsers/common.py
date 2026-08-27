"""Parser state machine, quarantine records, and parse results."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class ParserState(StrEnum):
    INIT = "init"
    ENVELOPE = "envelope"
    PAGE = "page"
    ROW = "row"
    NESTED = "nested"
    DONE = "done"
    QUARANTINE = "quarantine"


@dataclass(frozen=True, slots=True)
class QuarantineRecord:
    source: str
    reason: str
    path: str
    raw: dict[str, Any]
    state: str


@dataclass
class ParseResult:
    accepted: list[dict[str, Any]] = field(default_factory=list)
    quarantine: list[QuarantineRecord] = field(default_factory=list)
    next_cursor: str | None = None
    states_visited: list[str] = field(default_factory=list)

    def quarantine_row(
        self,
        source: str,
        reason: str,
        path: str,
        raw: dict[str, Any],
        state: ParserState,
    ) -> None:
        self.quarantine.append(
            QuarantineRecord(
                source=source,
                reason=reason,
                path=path,
                raw=raw,
                state=state.value,
            )
        )


class ParserError(Exception):
    """Envelope or state-machine failure that is not a single-row quarantine."""


def require_mapping(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ParserError(f"{path} must be an object")
    return value


def require_list(value: Any, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise ParserError(f"{path} must be an array")
    return value
