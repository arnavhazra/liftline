# Spec 04 — Identity

Files: [src/liftline/identity/normalize.py](../../src/liftline/identity/normalize.py), [match.py](../../src/liftline/identity/match.py), [graph.py](../../src/liftline/identity/graph.py).

Normalize email/phone/order-id **hashes** (never store raw PII; fixtures use already-hashed tokens with a `sha256:` prefix). Probabilistic match with Jaccard + evidence bonuses, lock around link writes, transitive merge. Console shows clusters and why they linked.

Tests: [tests/identity/test_identity.py](../../tests/identity/test_identity.py).
