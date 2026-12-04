# ADR 0003: Treat live connectors as adapter boundaries

## Decision

The public demo uses recorded payloads and a local workspace. Live ad-platform and marketplace connectors belong behind explicit adapters.

## Consequences

Reviewers can reproduce the same ledger and allocation behavior without secrets. Connector coverage is limited to the recorded shapes until live adapters are added and separately verified.

## Alternatives rejected

A credential-required demo was rejected because external account state would make verification non-deterministic and expose commercial data.
