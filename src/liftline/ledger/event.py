"""Ledger event types. Content is hashed; payload never includes raw PII."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any

from liftline.types import EventType


def canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def content_hash(payload: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(payload).encode()).hexdigest()


@dataclass(slots=True)
class LedgerEvent:
    event_id: str
    event_type: EventType
    source: str
    external_id: str
    payload: dict[str, Any]
    ts: str
    content_hash: str
    prev_hash: str
    seq: int = 0
    workspace_id: str = "harbor"

    def fingerprint(self) -> str:
        body = {
            "event_type": self.event_type.value,
            "source": self.source,
            "external_id": self.external_id,
            "payload": self.payload,
            "ts": self.ts,
            "prev_hash": self.prev_hash,
        }
        return content_hash(body)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["event_type"] = self.event_type.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LedgerEvent:
        return cls(
            event_id=data["event_id"],
            event_type=EventType(data["event_type"]),
            source=data["source"],
            external_id=data["external_id"],
            payload=data["payload"],
            ts=data["ts"],
            content_hash=data["content_hash"],
            prev_hash=data["prev_hash"],
            seq=int(data.get("seq") or 0),
            workspace_id=data.get("workspace_id") or "harbor",
        )


GENESIS_HASH = "0" * 64


@dataclass
class Snapshot:
    """Console query surface: counts, last hash, filtered events."""

    count: int
    last_hash: str
    events: list[LedgerEvent] = field(default_factory=list)
    by_type: dict[str, int] = field(default_factory=dict)
    by_source: dict[str, int] = field(default_factory=dict)
