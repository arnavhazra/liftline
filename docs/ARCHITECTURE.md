# Architecture

Liftline is three packages in one repository:

1. **`src/liftline`** — pure Python engine (parsers, ledger, identity, settlement, incrementality, pacing, allocator, alerts, brief). No HTTP, no UI.
2. **`src/liftline_api`** — thin FastAPI wrapper. Demo seeder, CORS for the local console, workspace token. No secrets besides `LIFTLINE_DATA_DIR`.
3. **`console/`** — React 19 / Vite 6 ops console. Custom CSS. Screens are tools, not KPI tiles.

```
fixtures ──► parsers ──► ledger ──► identity
                 │            │
                 │            ├──► settlement waterfall
                 │            ├──► ads vs GMV recon
                 │            ├──► incrementality
                 │            ├──► pacing
                 │            ├──► allocator scenarios
                 │            ├──► alerts + fatigue
                 │            └──► analyst brief
                 ▼
              FastAPI ──► console
```

Demo mode never leaves the machine. Live connector interfaces accept recorded payloads and are unit-tested; CI does not call ad or marketplace networks.

Package roots: [src/liftline/__init__.py](../src/liftline/__init__.py), [src/liftline_api/__init__.py](../src/liftline_api/__init__.py), [console/](../console/).
