# Spec 02 — Parsers

Files: [src/liftline/parsers/common.py](../../src/liftline/parsers/common.py), [meta.py](../../src/liftline/parsers/meta.py), [shopify.py](../../src/liftline/parsers/shopify.py), [shopee.py](../../src/liftline/parsers/shopee.py), [lazada.py](../../src/liftline/parsers/lazada.py).

Parsers are state machines (`init → envelope → page → row → nested → done`). Invalid rows go to a quarantine stream with a reason; they do not abort the page.

## Meta

[MetaInsightsParser](../../src/liftline/parsers/meta.py) walks `data[]` plus nested `actions[]` / `action_values[]`. Spend, purchase count, and purchase value become ledger-ready minors. Golden: [fixtures/parsers/meta_insights.json](../../fixtures/parsers/meta_insights.json).

## Shopify

[ShopifyOrdersParser](../../src/liftline/parsers/shopify.py) walks GraphQL-style `edges[].node` including `refunds[]` and `pageInfo.endCursor`. Golden: [fixtures/parsers/shopify_orders.json](../../fixtures/parsers/shopify_orders.json).

## Shopee

[ShopeePayoutParser](../../src/liftline/parsers/shopee.py) requires an HMAC-shaped envelope (`request_id`, hex `sign`) and payout detail rows (escrow, commission, shipping, voucher, payment fee). Golden: [fixtures/parsers/shopee_payout.json](../../fixtures/parsers/shopee_payout.json).

## Lazada

[LazadaSettlementParser](../../src/liftline/parsers/lazada.py) accepts JSON or CSV. Fees may sit in a different currency than gross and convert before acceptance. Golden: [fixtures/parsers/lazada_settlement.json](../../fixtures/parsers/lazada_settlement.json).

Tests: [tests/parsers/test_parsers.py](../../tests/parsers/test_parsers.py).
