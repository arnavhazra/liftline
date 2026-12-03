# Liftline

Marketing control system for ingestion, append-only ledger reconciliation, identity stitching, settlement, incrementality, pacing, alerts, and analyst briefs.

## Run

```bash
make install
make demo
```

## Test

```bash
make test
```

## Reproducible numbers

- `53` Python test cases: `make test`
- `8.0` injected lift recovered within `0.01`: `.venv/bin/pytest tests/incrementality/test_known_lift.py`
- `2` golden reconciliation files: `ls tests/goldens/*.json`


---

# Liftline

Marketing operating system for a growth lead who needs net payout, incrementality, and pacing in one workspace — not four vendor logins.

Python engine plus a FastAPI layer and a React console. Demo workspace runs from fixtures with **no API keys**.

## Quick start

```bash
make demo
```

Opens the API on `http://127.0.0.1:8477` and the console on `http://127.0.0.1:5173`. Click **Load demo** to seed Harbor & Co (synthetic SEA D2C + marketplace brand, 45 days, four channels).

```bash
make test
make cov
make lint
```

CLI (same engine, no browser):

```bash
.venv/bin/liftline report
```

## What this is

Liftline ingests Meta, Shopify, Shopee, and Lazada dumps into an append-only ledger, stitches hashed identities, runs a marketplace fee waterfall to net payout, reconciles daily ads spend against settlement and GMV, estimates synthetic-control geo-lift (with CUPED / DiD diagnostics and holdout MDE), paces budgets, evaluates allocation scenarios on contribution margin, raises deterministic alerts, and renders an analyst brief.

## Source map

Relative links to engine modules, API, console screens, specs, and tests. Specs: [docs/specs/00-product.md](docs/specs/00-product.md) through [docs/specs/12-console.md](docs/specs/12-console.md).

### Engine

- [src/liftline/__init__.py](src/liftline/__init__.py)
- [src/liftline/cli.py](src/liftline/cli.py)
- [src/liftline/clock.py](src/liftline/clock.py)
- [src/liftline/money.py](src/liftline/money.py)
- [src/liftline/types.py](src/liftline/types.py)
- [src/liftline/connectors.py](src/liftline/connectors.py)
- [src/liftline/demo.py](src/liftline/demo.py)
- [src/liftline/runtime/retry.py](src/liftline/runtime/retry.py)
- [src/liftline/runtime/ratelimit.py](src/liftline/runtime/ratelimit.py)
- [src/liftline/runtime/circuit.py](src/liftline/runtime/circuit.py)
- [src/liftline/runtime/locks.py](src/liftline/runtime/locks.py)
- [src/liftline/runtime/pool.py](src/liftline/runtime/pool.py)
- [src/liftline/parsers/common.py](src/liftline/parsers/common.py)
- [src/liftline/parsers/meta.py](src/liftline/parsers/meta.py)
- [src/liftline/parsers/shopify.py](src/liftline/parsers/shopify.py)
- [src/liftline/parsers/shopee.py](src/liftline/parsers/shopee.py)
- [src/liftline/parsers/lazada.py](src/liftline/parsers/lazada.py)
- [src/liftline/ledger/event.py](src/liftline/ledger/event.py)
- [src/liftline/ledger/store.py](src/liftline/ledger/store.py)
- [src/liftline/ledger/hashchain.py](src/liftline/ledger/hashchain.py)
- [src/liftline/identity/normalize.py](src/liftline/identity/normalize.py)
- [src/liftline/identity/match.py](src/liftline/identity/match.py)
- [src/liftline/identity/graph.py](src/liftline/identity/graph.py)
- [src/liftline/settlement/waterfall.py](src/liftline/settlement/waterfall.py)
- [src/liftline/settlement/rules.py](src/liftline/settlement/rules.py)
- [src/liftline/settlement/currency.py](src/liftline/settlement/currency.py)
- [src/liftline/recon/daily.py](src/liftline/recon/daily.py)
- [src/liftline/incrementality/geolift.py](src/liftline/incrementality/geolift.py)
- [src/liftline/incrementality/synthetic_control.py](src/liftline/incrementality/synthetic_control.py)
- [src/liftline/incrementality/power.py](src/liftline/incrementality/power.py)
- [src/liftline/incrementality/cuped.py](src/liftline/incrementality/cuped.py)
- [src/liftline/incrementality/did.py](src/liftline/incrementality/did.py)
- [src/liftline/incrementality/experiment_sm.py](src/liftline/incrementality/experiment_sm.py)
- [src/liftline/pacing/machine.py](src/liftline/pacing/machine.py)
- [src/liftline/pacing/budget.py](src/liftline/pacing/budget.py)
- [src/liftline/pacing/ticks.py](src/liftline/pacing/ticks.py)
- [src/liftline/allocator/constraints.py](src/liftline/allocator/constraints.py)
- [src/liftline/allocator/greedy.py](src/liftline/allocator/greedy.py)
- [src/liftline/allocator/evaluate.py](src/liftline/allocator/evaluate.py)
- [src/liftline/alerts/rules.py](src/liftline/alerts/rules.py)
- [src/liftline/alerts/detect.py](src/liftline/alerts/detect.py)
- [src/liftline/fatigue/curve.py](src/liftline/fatigue/curve.py)
- [src/liftline/brief/render.py](src/liftline/brief/render.py)

### API and console

- [src/liftline_api/app.py](src/liftline_api/app.py)
- [src/liftline_api/routes.py](src/liftline_api/routes.py)
- [src/liftline_api/demo.py](src/liftline_api/demo.py)
- [console/src/App.tsx](console/src/App.tsx)
- [console/src/api.ts](console/src/api.ts)
- [console/src/format.ts](console/src/format.ts)
- [console/src/ops.css](console/src/ops.css)
- [console/src/screens/LoadDemo.tsx](console/src/screens/LoadDemo.tsx)
- [console/src/screens/Ingest.tsx](console/src/screens/Ingest.tsx)
- [console/src/screens/Ledger.tsx](console/src/screens/Ledger.tsx)
- [console/src/screens/Identity.tsx](console/src/screens/Identity.tsx)
- [console/src/screens/Waterfall.tsx](console/src/screens/Waterfall.tsx)
- [console/src/screens/Recon.tsx](console/src/screens/Recon.tsx)
- [console/src/screens/Experiments.tsx](console/src/screens/Experiments.tsx)
- [console/src/screens/Pacing.tsx](console/src/screens/Pacing.tsx)
- [console/src/screens/Scenarios.tsx](console/src/screens/Scenarios.tsx)
- [console/src/screens/Alerts.tsx](console/src/screens/Alerts.tsx)
- [console/src/screens/Brief.tsx](console/src/screens/Brief.tsx)

### Specs, algorithms, tests

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/specs/00-product.md](docs/specs/00-product.md)
- [docs/specs/01-runtime.md](docs/specs/01-runtime.md)
- [docs/specs/02-parsers.md](docs/specs/02-parsers.md)
- [docs/specs/03-ledger.md](docs/specs/03-ledger.md)
- [docs/specs/04-identity.md](docs/specs/04-identity.md)
- [docs/specs/05-settlement.md](docs/specs/05-settlement.md)
- [docs/specs/06-incrementality.md](docs/specs/06-incrementality.md)
- [docs/specs/07-pacing.md](docs/specs/07-pacing.md)
- [docs/specs/08-allocator.md](docs/specs/08-allocator.md)
- [docs/specs/09-alerts.md](docs/specs/09-alerts.md)
- [docs/specs/10-brief.md](docs/specs/10-brief.md)
- [docs/specs/11-fastapi.md](docs/specs/11-fastapi.md)
- [docs/specs/12-console.md](docs/specs/12-console.md)
- [tests/goldens/harbor_week_net.json](tests/goldens/harbor_week_net.json)
- [tests/goldens/harbor_recon_week.json](tests/goldens/harbor_recon_week.json)
- [fixtures/brands/sea-demo/geos.json](fixtures/brands/sea-demo/geos.json)
- [fixtures/brands/sea-demo/recon_days.json](fixtures/brands/sea-demo/recon_days.json)
- [fixtures/parsers/meta_insights.json](fixtures/parsers/meta_insights.json)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

## License

Proprietary. Source is sold as a zip, not as a hosted license.
