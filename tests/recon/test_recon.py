import json
from pathlib import Path

from liftline.alerts import detect_settlement_mismatch
from liftline.demo import harbor_recon_week, seed_harbor
from liftline.recon import reconcile
from liftline.settlement import settle_orders

GOLDEN = Path(__file__).resolve().parents[1] / "goldens" / "harbor_recon_week.json"


def test_unexplained_is_gmv_minus_net_minus_fees():
    orders = [
        {
            "order_id": "s1",
            "channel": "shopify",
            "gross_minor": 10000,
            "currency": "SGD",
            "captured_date": "2026-06-13",
        }
    ]
    book = settle_orders(orders)
    recon = reconcile(
        spend=[{"date": "2026-06-13", "channel": "meta", "spend_minor": 2500}],
        orders=orders,
        book=book,
    )
    shopify = next(r for r in recon.rows if r.channel == "shopify")
    assert shopify.unexplained_minor == shopify.gmv_minor - shopify.net_payout_minor - shopify.fees_minor
    assert shopify.unexplained_minor == 0
    meta = next(r for r in recon.rows if r.channel == "meta")
    assert meta.contribution_minor == meta.net_payout_minor - meta.spend_minor
    assert meta.contribution_minor == -2500
    totals = recon.totals()
    assert totals.contribution_minor == totals.net_payout_minor - totals.spend_minor
    assert totals.mer == totals.net_payout_minor / totals.spend_minor


def test_mismatch_alert_is_computed_from_recon():
    orders = [
        {
            "order_id": "s1",
            "channel": "shopify",
            "gross_minor": 10000,
            "currency": "SGD",
            "captured_date": "2026-06-13",
        }
    ]
    book = settle_orders(orders)
    recon = reconcile(
        spend=[{"date": "2026-06-13", "channel": "meta", "spend_minor": 80_000}],
        orders=orders,
        book=book,
    )
    alert = detect_settlement_mismatch(80_000, 10_000, recon=recon)
    assert alert is not None
    assert alert.payload["contribution_minor"] == recon.totals().contribution_minor
    assert "/recon" in alert.deep_link


def test_harbor_recon_week_matches_golden():
    ws = seed_harbor()
    payload = harbor_recon_week(ws)
    golden = json.loads(GOLDEN.read_text())
    assert payload["week"] == golden["week"]
    assert payload["totals"] == golden["totals"]
    assert payload["by_channel"] == golden["by_channel"]
    assert payload["rows"] == golden["rows"]
    for row in payload["rows"]:
        assert row["contribution_minor"] == row["net_payout_minor"] - row["spend_minor"]
        assert row["unexplained_minor"] == row["gmv_minor"] - row["net_payout_minor"] - row["fees_minor"]
