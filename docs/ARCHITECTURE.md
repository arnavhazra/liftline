# Architecture

Liftline is three packages in one repository:

1. **`src/liftline`** — pure Python engine (parsers, ledger, identity, settlement, incrementality, pacing, allocator, alerts, brief). No HTTP, no UI.
2. **`src/liftline_api`** — thin FastAPI wrapper. Demo seeder, CORS for the local console, workspace token. No secrets besides `LIFTLINE_DATA_DIR`.
3. **`console/`** — React 19 / Vite 6 ops console. Custom CSS. Screens are tools, not KPI tiles.

```mermaid
flowchart LR
  fixtures[Recorded commerce exports] --> parsers[Parsers]
  parsers --> ledger[Append-only ledger]
  ledger --> identity[Identity stitching]
  identity --> settlement[Settlement waterfall]
  identity --> recon[Ads versus GMV reconciliation]
  identity --> lift[Incrementality]
  identity --> pacing[Budget pacing]
  identity --> allocator[Allocation scenarios]
  identity --> alerts[Alerts and fatigue]
  identity --> brief[Analyst brief]
  ledger --> api[FastAPI transport]
  api --> console[React operations console]
```

Demo mode never leaves the machine. Live connector interfaces accept recorded payloads and are unit-tested; CI does not call ad or marketplace networks.

Package roots: [src/liftline/__init__.py](../src/liftline/__init__.py), [src/liftline_api/__init__.py](../src/liftline_api/__init__.py), [console/](../console/).
