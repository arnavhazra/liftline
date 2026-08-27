# Spec 06 — Incrementality

Files: [src/liftline/incrementality/geolift.py](../../src/liftline/incrementality/geolift.py), [cuped.py](../../src/liftline/incrementality/cuped.py), [did.py](../../src/liftline/incrementality/did.py), [experiment_sm.py](../../src/liftline/incrementality/experiment_sm.py).

Experiment state machine: `draft → running → cooldown → readout`.

Estimators: geo-lift (treatment vs control geos), CUPED variance reduction, difference-in-differences. **No lookup tables.** Tests use synthetic known-lift series; estimated lift must move toward injected lift; shuffling labels must collapse toward zero.

Console: experiment board + readout chart + CUPED vs raw.

Tests: [tests/incrementality/test_incrementality.py](../../tests/incrementality/test_incrementality.py).
