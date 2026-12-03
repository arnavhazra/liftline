# Harbor & Co (synthetic)

Demo workspace brand. D2C on Shopify plus Shopee and Lazada, Meta as the paid channel. 45 days. No real companies, no PII.

Inspectable series a senior can open without running the seeder:

- [geos.json](geos.json) — daily SG (treated) and MY/TH/ID/VN (donor) outcomes with a known injected ATT of 9.0 after day 15. `liftline.demo.harbor_geo_series` must match this file.
- [recon_days.json](recon_days.json) — first Harbor week of ads vs waterfall vs GMV recon. Same numbers as [tests/goldens/harbor_recon_week.json](../../../tests/goldens/harbor_recon_week.json).

Identity tokens in later fixtures are already hashed.
