"""Append-only ledger. Duplicate (source, external_id) is idempotent."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from uuid import uuid4

from liftline.ledger.event import GENESIS_HASH, LedgerEvent, Snapshot
from liftline.ledger.hashchain import link, verify
from liftline.runtime.locks import InflightDedupe, LedgerAppendLock
from liftline.types import EventType


class LedgerStore:
    def __init__(self, path: Path | None = None, workspace_id: str = "harbor") -> None:
        self.path = path
        self.workspace_id = workspace_id
        self._events: list[LedgerEvent] = []
        self._by_id: dict[str, LedgerEvent] = {}
        self._index: dict[tuple[str, str], str] = {}
        self._lock = LedgerAppendLock()
        self._dedupe = InflightDedupe()
        self._last_hash = GENESIS_HASH
        if path and path.exists():
            self._load(path)

    def __len__(self) -> int:
        return len(self._events)

    @property
    def last_hash(self) -> str:
        return self._last_hash

    def append(
        self,
        event_type: EventType,
        source: str,
        external_id: str,
        payload: dict[str, Any],
        ts: str,
        *,
        event_id: str | None = None,
    ) -> LedgerEvent:
        key = (source, external_id)
        with self._lock.hold():
            existing_id = self._index.get(key)
            if existing_id:
                return self._by_id[existing_id]
            inflight_key = f"{source}:{external_id}"
            if not self._dedupe.begin(inflight_key):
                existing_id = self._index.get(key)
                if existing_id:
                    return self._by_id[existing_id]
                raise RuntimeError(f"inflight append without stored event: {inflight_key}")
            try:
                event = LedgerEvent(
                    event_id=event_id or str(uuid4()),
                    event_type=event_type,
                    source=source,
                    external_id=external_id,
                    payload=payload,
                    ts=ts,
                    content_hash="",
                    prev_hash=self._last_hash,
                    seq=len(self._events) + 1,
                    workspace_id=self.workspace_id,
                )
                link(event, self._last_hash)
                self._events.append(event)
                self._by_id[event.event_id] = event
                self._index[key] = event.event_id
                self._last_hash = event.content_hash
                self._dedupe.complete(inflight_key)
                return event
            except Exception:
                self._dedupe.fail(inflight_key)
                raise

    def get(self, source: str, external_id: str) -> LedgerEvent | None:
        eid = self._index.get((source, external_id))
        return self._by_id.get(eid) if eid else None

    def events(
        self,
        *,
        event_type: EventType | None = None,
        source: str | None = None,
        since_seq: int = 0,
        limit: int = 500,
    ) -> list[LedgerEvent]:
        out: list[LedgerEvent] = []
        for event in self._events:
            if event.seq <= since_seq:
                continue
            if event_type is not None and event.event_type is not event_type:
                continue
            if source is not None and event.source != source:
                continue
            out.append(event)
            if len(out) >= limit:
                break
        return out

    def snapshot(
        self,
        *,
        event_type: EventType | None = None,
        source: str | None = None,
        limit: int = 200,
    ) -> Snapshot:
        filtered = self.events(event_type=event_type, source=source, limit=limit)
        by_type: dict[str, int] = {}
        by_source: dict[str, int] = {}
        for event in self._events:
            by_type[event.event_type.value] = by_type.get(event.event_type.value, 0) + 1
            by_source[event.source] = by_source.get(event.source, 0) + 1
        return Snapshot(
            count=len(self._events),
            last_hash=self._last_hash,
            events=filtered,
            by_type=by_type,
            by_source=by_source,
        )

    def verify(self) -> str:
        return verify(self._events)

    def persist(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(e.to_dict()) for e in self._events]
        self.path.write_text("\n".join(lines) + ("\n" if lines else ""))

    def _load(self, path: Path) -> None:
        text = path.read_text().strip()
        if not text:
            return
        for line in text.splitlines():
            event = LedgerEvent.from_dict(json.loads(line))
            self._events.append(event)
            self._by_id[event.event_id] = event
            self._index[(event.source, event.external_id)] = event.event_id
            self._last_hash = event.content_hash
        verify(self._events)
