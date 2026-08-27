# Spec 11 — FastAPI

Files: [src/liftline_api/app.py](../../src/liftline_api/app.py), [routes.py](../../src/liftline_api/routes.py), [demo.py](../../src/liftline_api/demo.py).

Routes for workspace, ingest, ledger query, identity, waterfall, recon, experiments, pacing, scenarios, alerts, brief. CORS for local console. Health endpoint. Demo seeder. No secrets in settings; `LIFTLINE_DATA_DIR` only.

Demo brand seeder: [src/liftline/demo.py](../../src/liftline/demo.py).

Tests: [tests/api/test_api.py](../../tests/api/test_api.py).
