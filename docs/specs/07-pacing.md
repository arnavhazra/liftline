# Spec 07 — Pacing

Files: [src/liftline/pacing/machine.py](../../src/liftline/pacing/machine.py), [budget.py](../../src/liftline/pacing/budget.py), [ticks.py](../../src/liftline/pacing/ticks.py).

Daily ticks vs remaining budget and expected even-pace line. States: `behind`, `on_track`, `overspend`, `exhausted`, `circuit_open`. Transitions are explicit and tested.

Console: pacing board by campaign/channel.

Tests: [tests/pacing/test_pacing.py](../../tests/pacing/test_pacing.py).
