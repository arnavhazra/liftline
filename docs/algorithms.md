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
fees = gross - net_payout
```

Default bps when a dump does not post a column:

- Shopify: payment fee 290 bps + SGD 0.30
- Shopee: commission 1200 bps, payment 250 bps
- Lazada: commission 800 bps, payment 200 bps, withholding 100 bps

Skipping a named rung is an error. Golden: [tests/goldens/harbor_week_net.json](../tests/goldens/harbor_week_net.json).

## Ads vs settlement vs GMV recon

Source: [src/liftline/recon/daily.py](../src/liftline/recon/daily.py). Grain: workspace-day × channel.

Join Meta (and other) `SpendPosted` to waterfall net payout to Shopify/Shopee/Lazada `OrderCaptured`.

```
contribution = net_payout - spend
MER = net_payout / spend          # undefined when spend is 0
unexplained = GMV - net_payout - fees
```

A complete waterfall makes `unexplained = 0` (up to FX rounding). Gap spikes write `ReconGap` ledger events. Harbor week golden: [tests/goldens/harbor_recon_week.json](../tests/goldens/harbor_recon_week.json). Inspectable copy: [fixtures/brands/sea-demo/recon_days.json](../fixtures/brands/sea-demo/recon_days.json).

## Synthetic control (headline geo-lift)

Source: [src/liftline/incrementality/synthetic_control.py](../src/liftline/incrementality/synthetic_control.py), [geolift.py](../src/liftline/incrementality/geolift.py).

Donor-pool weights `w ≥ 0`, `sum(w) = 1`, fit on the pre-period (ridge, then simplex projection).

```
synthetic_t = sum_j w_j * donor_j,t
gap_t = treated_t - synthetic_t
ATT = mean(gap_post)
relative_ATT = ATT / mean(treated_pre)
pre_RMSE = sqrt(mean(gap_pre^2))
```

In-space placebos: each donor is treated as fake-treated using the remaining donors. Exact p-value:

```
p = (1 + #{ |ATT_placebo| ≥ |ATT| }) / (1 + J)
```

Mean-diff, CUPED, and DiD stay as diagnostics. Harbor series: [fixtures/brands/sea-demo/geos.json](../fixtures/brands/sea-demo/geos.json).

## Holdout power / MDE

Source: [src/liftline/incrementality/power.py](../src/liftline/incrementality/power.py).

```
se = σ_control * sqrt(1/n_t + 1/n_c)
MDE = (z_{1-α/2} + z_power) * se
```

`geos_for_mde` is the smallest equal-arm geo count whose MDE is at or below a target ATT.

## CUPED

Source: [src/liftline/incrementality/cuped.py](../src/liftline/incrementality/cuped.py).

`theta = cov(Y, X) / var(X)`
`Y_adj = Y - theta * (X - mean(X))`

## Difference-in-differences

Source: [src/liftline/incrementality/did.py](../src/liftline/incrementality/did.py).

`did = (mean(post_t) - mean(pre_t)) - (mean(post_c) - mean(pre_c))`

## Scenario contribution, MER, iCAC

Source: [src/liftline/allocator/evaluate.py](../src/liftline/allocator/evaluate.py).

Scale channel GMV with the proposed spend mix and re-run the waterfall. Incremental net uses synthetic-control ATT, not a lift nudge:

```
ATT_rel = ATT / pre_period treated mean
incremental_net = ATT_rel × scenario_net × treated_channel_share
contribution = net_payout - spend
MER = net_payout / spend
iCAC = extra_spend / incremental_net
```

`extra_spend` is the change in total spend, or the change on the treated channel when total spend is unchanged (a mix shift).

## Pacing

Source: [src/liftline/pacing/machine.py](../src/liftline/pacing/machine.py).

Even-pace line at day d of D: `budget * d / D`. Spent / even > 1.12 → overspend; < 0.85 → behind; spent ≥ budget → exhausted.

## Identity

Hashed tokens only. Jaccard overlap plus shared-order / shared-geo bonuses; union-find merge under a lock.
