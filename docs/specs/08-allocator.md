# Spec 08 — Allocator and scenarios

Files: [src/liftline/allocator/constraints.py](../../src/liftline/allocator/constraints.py), [greedy.py](../../src/liftline/allocator/greedy.py), [evaluate.py](../../src/liftline/allocator/evaluate.py).

Reallocate next-period spend across channels under constraints (min/max share, ROAS or incremental-CAC floors, remaining budget). Greedy + repair, not an NLP package. `evaluate` scales the mix, re-runs the waterfall, and applies synthetic-control ATT × channel share. There is no `lift_scale` nudge.

Console: scenario slider (“shift 20% Meta → Shopee”) and before/after contribution, MER, and iCAC.

Tests: [tests/allocator/test_allocator.py](../../tests/allocator/test_allocator.py).
