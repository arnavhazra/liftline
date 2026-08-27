from liftline.settlement import cascade, settle_orders
from liftline.settlement.waterfall import payout_events


def test_shopify_full_refund_reverses_payment_fee_to_zero_net():
    result = cascade(
        order_id="gid://shopify/Order/r1",
        channel="shopify",
        gross_minor=10_000,
        currency="SGD",
        refund_minor=10_000,
    )
    original = cascade(
        order_id="gid://shopify/Order/r1",
        channel="shopify",
        gross_minor=10_000,
        currency="SGD",
    )
    payment = next(r for r in original.rungs if r.name == "payment_fee")
    clawed = next(c for c in result.clawbacks if c.name == "payment_fee")
    assert clawed.minor == -payment.minor
    assert clawed.minor < 0
    assert result.refund_minor == 10_000
    assert result.net_minor == 0
    assert [r.name for r in result.rungs] == [r.name for r in original.rungs]


def test_shopee_refund_reverses_commission_and_tax():
    result = cascade(
        order_id="SP-R1",
        channel="shopee",
        gross_minor=10_000,
        currency="SGD",
        overrides={
            "platform_commission": 1200,
            "shipping_fee": 0,
            "seller_voucher_subsidy": 0,
            "payment_fee": 0,
            "withholding_tax": 300,
        },
        refund_minor=10_000,
    )
    names = {c.name: c.minor for c in result.clawbacks}
    assert names["platform_commission"] == -1200
    assert names["withholding_tax"] == -300
    assert result.net_minor == 0


def test_partial_refund_scales_clawbacks_and_golden_path_untouched():
    half = cascade(
        order_id="gid://shopify/Order/half",
        channel="shopify",
        gross_minor=10_000,
        currency="SGD",
        refund_minor=5_000,
    )
    full = cascade(
        order_id="gid://shopify/Order/full",
        channel="shopify",
        gross_minor=10_000,
        currency="SGD",
    )
    assert half.net_minor == full.net_minor // 2
    book = settle_orders(
        [
            {
                "order_id": "gid://shopify/Order/half",
                "channel": "shopify",
                "gross_minor": 10_000,
                "currency": "SGD",
                "refund_minor": 5_000,
            }
        ]
    )
    events = payout_events(book, "2026-07-01T00:00:00Z")
    assert any(e["payload"].get("clawback") for e in events)
    assert book.items[0].clawbacks
