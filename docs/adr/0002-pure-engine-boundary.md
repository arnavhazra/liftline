# ADR 0002: Keep analytics outside the API and console

## Decision

Parsers, ledger behavior, identity stitching, settlement, incrementality, pacing, allocation, alerts, and brief generation stay in the pure Python engine. FastAPI and React are transport and presentation layers.

## Consequences

Core behavior can be tested without a browser, network, database, or paid connector. Some logic is duplicated in presentation shape, but the decision logic remains in one place.

## Alternatives rejected

Putting calculations in API handlers or React components was rejected because it would make golden outputs and regression tests depend on infrastructure.
