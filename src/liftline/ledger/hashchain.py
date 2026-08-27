"""Hash-chain helpers: link, verify, detect a broken prev pointer."""

from __future__ import annotations

from liftline.ledger.event import GENESIS_HASH, LedgerEvent


class ChainBroken(Exception):
    """A stored event's prev_hash or content_hash does not match recomputation."""


def link(event: LedgerEvent, prev_hash: str) -> LedgerEvent:
    event.prev_hash = prev_hash or GENESIS_HASH
    event.content_hash = event.fingerprint()
    return event


def verify(events: list[LedgerEvent]) -> str:
    prev = GENESIS_HASH
    for event in events:
        if event.prev_hash != prev:
            raise ChainBroken(
                f"seq {event.seq} prev_hash mismatch: {event.prev_hash} != {prev}"
            )
        recomputed = event.fingerprint()
        if event.content_hash != recomputed:
            raise ChainBroken(f"seq {event.seq} content_hash mismatch")
        prev = event.content_hash
    return prev
