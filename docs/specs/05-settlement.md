# Spec 05 — Settlement waterfall

Files: [src/liftline/settlement/waterfall.py](../../src/liftline/settlement/waterfall.py), [rules.py](../../src/liftline/settlement/rules.py), [currency.py](../../src/liftline/settlement/currency.py). Algorithms: [docs/algorithms.md](../algorithms.md).

Per-order / per-payout cascade:

gross → platform commission → shipping fee → seller voucher subsidy → payment fee → withholding tax → **net payout**

Multi-currency amounts convert to the workspace reporting currency (SGD) before rungs are applied. Skipping a rung raises. Golden file: [tests/goldens/harbor_week_net.json](../../tests/goldens/harbor_week_net.json) (hand-checked). Tests fail if a step is skipped or an order gross changes without the net moving.

Console: waterfall inspector (click a payout, see each rung, download every payout as CSV). Daily ads vs net vs GMV recon is [src/liftline/recon/daily.py](../../src/liftline/recon/daily.py); golden [tests/goldens/harbor_recon_week.json](../../tests/goldens/harbor_recon_week.json).
