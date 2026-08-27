# Spec 06 — Incrementality

Files: [src/liftline/incrementality/synthetic_control.py](../../src/liftline/incrementality/synthetic_control.py), [geolift.py](../../src/liftline/incrementality/geolift.py), [power.py](../../src/liftline/incrementality/power.py), [cuped.py](../../src/liftline/incrementality/cuped.py), [did.py](../../src/liftline/incrementality/did.py), [experiment_sm.py](../../src/liftline/incrementality/experiment_sm.py).

Experiment state machine: `draft → running → cooldown → readout`. Design payload includes MDE and geos needed.

Headline estimator: donor-pool synthetic control (simplex weights, pre-fit RMSE, gap series, in-space placebos). CUPED and difference-in-differences are diagnostics. Mean-diff remains for two-sample CI comparison. **No lookup tables.** Tests recover an injected ATT on Harbor geos; a shuffled treated geo must not; weights are non-negative and sum to 1.

Console: treated vs synthetic overlay, donor weight table, placebo histogram, MDE.

Tests: [tests/incrementality/test_incrementality.py](../../tests/incrementality/test_incrementality.py), [test_synthetic_control.py](../../tests/incrementality/test_synthetic_control.py), [test_power.py](../../tests/incrementality/test_power.py). Fixture: [fixtures/brands/sea-demo/geos.json](../../fixtures/brands/sea-demo/geos.json).
