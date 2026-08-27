# Spec 09 — Alerts and fatigue

Files: [src/liftline/alerts/rules.py](../../src/liftline/alerts/rules.py), [detect.py](../../src/liftline/alerts/detect.py), [src/liftline/fatigue/curve.py](../../src/liftline/fatigue/curve.py).

Deterministic alerts: settlement mismatch vs ads spend, pacing `overspend`, lift CI crossing zero, identity merge storms, fee-rung jumps. Creative fatigue: frequency vs CTR decay curve with a change-point (not a dashboard sparkline).

Console: alert inbox with deep links into ledger/waterfall/experiment.

Tests: [tests/alerts/test_alerts.py](../../tests/alerts/test_alerts.py).
