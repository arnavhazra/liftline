# Algorithms

Formulas implemented in the engine. No lookup tables.

## Settlement waterfall

Source: [src/liftline/settlement/waterfall.py](../src/liftline/settlement/waterfall.py), [rules.py](../src/liftline/settlement/rules.py), [currency.py](../src/liftline/settlement/currency.py).

Convert every amount into the workspace reporting currency (SGD) first. Then, for each order:

```
running = gross
running -= platform_commission
running -= shipping_fee
running -= seller_voucher_subsidy
running -= payment_fee
running -= withholding_tax
net_payout = running
```

Default bps when a dump does not post a column:

- Shopify: payment fee 290 bps + SGD 0.30
- Shopee: commission 1200 bps, payment 250 bps
- Lazada: commission 800 bps, payment 200 bps, withholding 100 bps

Skipping a named rung is an error. Golden: [tests/goldens/harbor_week_net.json](../tests/goldens/harbor_week_net.json).

## Geo-lift

Source: [src/liftline/incrementality/geolift.py](../src/liftline/incrementality/geolift.py).

`lift = mean(treatment) - mean(control)`
`se = sqrt(var_t / n_t + var_c / n_c)`
`CI = lift ± 1.96 se`

## CUPED

Source: [src/liftline/incrementality/cuped.py](../src/liftline/incrementality/cuped.py).

`theta = cov(Y, X) / var(X)`
`Y_adj = Y - theta * (X - mean(X))`

## Difference-in-differences

Source: [src/liftline/incrementality/did.py](../src/liftline/incrementality/did.py).

`did = (mean(post_t) - mean(pre_t)) - (mean(post_c) - mean(pre_c))`

## Pacing

Source: [src/liftline/pacing/machine.py](../src/liftline/pacing/machine.py).

Even-pace line at day d of D: `budget * d / D`. Spent / even > 1.12 → overspend; < 0.85 → behind; spent ≥ budget → exhausted.

## Identity

Hashed tokens only. Jaccard overlap plus shared-order / shared-geo bonuses; union-find merge under a lock.
