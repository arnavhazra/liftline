# Spec 03 — Ledger

Files: [src/liftline/ledger/event.py](../../src/liftline/ledger/event.py), [store.py](../../src/liftline/ledger/store.py), [hashchain.py](../../src/liftline/ledger/hashchain.py).

Append-only events: `SpendPosted`, `OrderCaptured`, `FeeAssessed`, `PayoutReleased`, `IdentityLinked`, `ExperimentTransitioned`, `PacingTick`. Each event stores a content hash and `prev_hash`. Duplicate `(source, external_id)` returns the original event (idempotent). Snapshot query API feeds the console ledger screen.

Tests: [tests/ledger/test_ledger.py](../../tests/ledger/test_ledger.py).
