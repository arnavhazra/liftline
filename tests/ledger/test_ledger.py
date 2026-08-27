from liftline.ledger import GENESIS_HASH, LedgerStore
from liftline.types import EventType


def test_append_sets_hash_chain_and_is_idempotent():
    store = LedgerStore()
    a = store.append(
        EventType.SPEND_POSTED, "meta", "c1:2026-07-01", {"spend_minor": 100}, "2026-07-01T00:00:00Z"
    )
    b = store.append(
        EventType.ORDER_CAPTURED, "shopify", "gid://1", {"gross_minor": 8800}, "2026-07-01T01:00:00Z"
    )
    again = store.append(
        EventType.SPEND_POSTED, "meta", "c1:2026-07-01", {"spend_minor": 999}, "2026-07-01T02:00:00Z"
    )
    assert a.prev_hash == GENESIS_HASH
    assert b.prev_hash == a.content_hash
    assert again.event_id == a.event_id
    assert again.payload["spend_minor"] == 100
    assert store.verify() == b.content_hash
    snap = store.snapshot()
    assert snap.count == 2
    assert snap.by_source["meta"] == 1


def test_persist_roundtrip(tmp_path):
    path = tmp_path / "ledger.jsonl"
    store = LedgerStore(path=path)
    store.append(EventType.FEE_ASSESSED, "shopee", "SP1", {"fee": 1}, "2026-07-01T00:00:00Z")
    store.persist()
    loaded = LedgerStore(path=path)
    assert len(loaded) == 1
    assert loaded.verify() == store.last_hash
