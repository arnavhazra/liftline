# Spec 00 — Product and demo brand

Liftline is a marketing operating system. A growth lead loads a workspace, ingests channel dumps, and reads net payout, incrementality, pacing, and allocation scenarios from the same ledger. The console is the product; the CLI (`liftline report`) is the same engine without a browser.

## Demo brand: Harbor & Co

Synthetic D2C plus Shopee/Lazada presence. Not a real company. 45 days of mixed-channel events. Fixtures live under [fixtures/brands/sea-demo/](../../fixtures/brands/sea-demo/).

- **Workspace reporting currency:** SGD
- **Channels:** Meta Ads, Shopify, Shopee, Lazada
- **Markets:** SG treated vs MY/TH/ID/VN donor pool
- **PII:** none. Identity fixtures are already-hashed tokens (`sha256:` prefix + hex). No emails, phones, or names.

## Objects

| Object | Role |
| --- | --- |
| Channel | Meta, Shopify, Shopee, Lazada (and later ingest sources) |
| Campaign | Spend container with a pacing plan |
| Ad | Creative under a campaign; fatigue curve input |
| Order | Commerce capture (Shopify / Shopee / Lazada) |
| SettlementLine | One fee or payout rung on an order |
| Identity | Hashed cluster of order and click tokens |
| Experiment | Synthetic-control geo-lift with CUPED / DiD diagnostics and MDE |
| PacingPlan | Daily budget vs even-pace line |
| Scenario | Next-period mix under constraints; contribution, MER, iCAC |
| Recon | Daily ads vs waterfall vs GMV |
| Alert | Deterministic inbox item with a deep link |
| Brief | Markdown/JSON analyst report, no LLM |

## Modes

- **`demo` (default):** fixtures only. `make demo` + Load demo. Zero API keys.
- **`live`:** connector interfaces exist and are tested with recorded payloads. They do not call the network in CI.

## Out of v1 on main

LLM chat, Meta/Shopify OAuth, billing, multi-tenant SaaS chrome, Omnirio/Ginee.

## Package roots

- Engine: [src/liftline/__init__.py](../../src/liftline/__init__.py)
- CLI: [src/liftline/cli.py](../../src/liftline/cli.py)
- API: [src/liftline_api/__init__.py](../../src/liftline_api/__init__.py)
- Console: [console/](../../console/)
- Tests: [tests/](../../tests/)
- CI: [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
- Makefile: [Makefile](../../Makefile)
