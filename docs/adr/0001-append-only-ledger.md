# ADR 0001: Use an append-only reconciliation ledger

## Decision

Reconciled commercial facts are appended as ledger rows rather than rewritten in place.

## Consequences

Exceptions remain visible, scenarios can be replayed, and allocation experiments cannot overwrite source evidence. Storage grows with input volume, so retention and compaction are live-system concerns outside the demo.

## Alternatives rejected

Mutable aggregate tables were rejected because they hide how a number was produced and make correction paths hard to audit.
