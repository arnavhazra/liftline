# Spec 08 — Allocator and scenarios

Files: [src/liftline/allocator/constraints.py](../../src/liftline/allocator/constraints.py), [greedy.py](../../src/liftline/allocator/greedy.py), [evaluate.py](../../src/liftline/allocator/evaluate.py).

Reallocate next-period spend across channels under constraints (min/max share, ROAS or incremental-CAC floors, remaining budget). Greedy + repair, not an NLP package. `evaluate` replays waterfall + lift on the proposed mix.

Console: scenario slider (“shift 20% Meta → Shopee”) and before/after net + incremental.

Tests: [tests/allocator/test_allocator.py](../../tests/allocator/test_allocator.py).
