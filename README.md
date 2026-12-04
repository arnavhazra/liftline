# Liftline

Marketing control system for ingestion, append-only ledger reconciliation, identity stitching, settlement, incrementality, pacing, alerts, allocation scenarios, and analyst briefs.

![Liftline operations console](docs/assets/hero.png)

## Run locally

Prerequisites: Python 3.12, Node.js 22, and npm. `make install` installs `uv` into the user Python environment when it is not already available.

```bash
make install
make demo
```

Open the console at http://127.0.0.1:5173. The API runs at http://127.0.0.1:8477. The demo uses a deterministic Harbor & Co workspace and does not require API keys or a login.

## Verify

```bash
make lint
make test
make eval
make smoke
cd console && npm run lint && npm run test && npm run build
```

Measured in this workspace:

- `make test` — 53 Python tests passed
- `make eval` — runs the injected-lift regression in `tests/incrementality/test_known_lift.py`; an injected `8.0` lift is recovered within `0.01`
- `cd console && npm run test` — 4 React formatting tests passed
- `cd console && npm run build` — passed with Vite 8.4.1
- Golden reconciliation fixtures: `tests/goldens/harbor_week_net.json` and `tests/goldens/harbor_recon_week.json`

## Why this exists

Marketing, marketplace, settlement, and incrementality data usually live in separate vendor exports. Liftline reconciles those exports through one append-only ledger so spend, payout, identity, and allocation decisions can be checked against source rows rather than dashboard aggregates.

The public demo intentionally uses recorded connector payloads. Live ad-platform and marketplace adapters belong behind explicit connector boundaries and are not required for local evaluation.

## Architecture

```mermaid
flowchart LR
  exports[Recorded commerce exports] --> parsers[Parsers]
  parsers --> ledger[Append-only ledger]
  ledger --> identity[Identity stitching]
  identity --> settlement[Settlement waterfall]
  identity --> recon[Ads versus settlement reconciliation]
  identity --> lift[Incrementality]
  identity --> pacing[Budget pacing]
  identity --> allocation[Allocation scenarios]
  ledger --> api[FastAPI transport]
  api --> console[React operations console]
```

See `docs/ARCHITECTURE.md`, `docs/algorithms.md`, `docs/specs/`, and `docs/adr/` for implementation boundaries and tradeoffs.

## Configuration

| Variable | Required | Default | Purpose |
|---|---:|---|---|
| `LIFTLINE_DATA_DIR` | No | `.demo-data` | Local demo workspace directory. |
| `API_PORT` | No | `8477` | FastAPI port used by `make demo`. |
| `CONSOLE_PORT` | No | `5173` | Vite console port used by `make demo`. |

## Layout

| Path | Purpose |
|---|---|
| `src/liftline/` | Pure Python engine for parsing, ledgering, identity, settlement, incrementality, pacing, allocation, alerts, and briefs |
| `src/liftline_api/` | Thin FastAPI transport and demo seeding |
| `console/` | React operations console |
| `tests/` | Engine, API, golden, and regression tests |
| `fixtures/` | Recorded connector payloads and demo workspace inputs |
| `docs/` | Architecture, algorithms, specs, ADRs, and visual proof |

## Security and license

Security scope and reporting are documented in `SECURITY.md`. The repository is MIT licensed; see `LICENSE`.
