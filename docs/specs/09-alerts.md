# Spec 09 — Alerts and fatigue

Files: [src/liftline/alerts/rules.py](../../src/liftline/alerts/rules.py), [detect.py](../../src/liftline/alerts/detect.py), [src/liftline/fatigue/curve.py](../../src/liftline/fatigue/curve.py).

Deterministic alerts: settlement mismatch computed from recon (unexplained residual / contribution / MER), pacing `overspend`, lift CI crossing zero, identity merge storms, fee-rung jumps. Creative fatigue: frequency vs CTR decay curve with a change-point (not a dashboard sparkline).

Console: alert inbox with deep links into recon/ledger/waterfall/experiment, plus the fatigue chart.

Tests: [tests/alerts/test_alerts.py](../../tests/alerts/test_alerts.py).
