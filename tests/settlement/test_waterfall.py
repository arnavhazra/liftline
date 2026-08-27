import json
from pathlib import Path

import pytest

from liftline.settlement import RUNGS, cascade, settle_orders

GOLDEN = json.loads(
    (Path(__file__).resolve().parents[1] / "goldens" / "harbor_week_net.json").read_text()
)


def test_rung_order_and_skip_fails():
    result = cascade(order_id="x", channel="shopify", gross_minor=10000, currency="SGD")
    assert [r.name for r in result.rungs] == list(RUNGS)
    with pytest.raises(ValueError):
        cascade(order_id="x", channel="shopify", gross_minor=-1, currency="SGD")


def test_harbor_week_golden_net_payout():
    book = settle_orders(GOLDEN["orders"])
    assert book.net_total() == GOLDEN["net_payout_minor"]
    assert book.by_channel() == GOLDEN["by_channel"]
    sp = book.get("SP2607010001")
    assert sp is not None
    assert sp.net_minor == 4110
    lz = book.get("LZ2607010001")
    assert lz is not None
    assert lz.net_minor == 3210


def test_changing_order_changes_net():
    orders = [dict(o) for o in GOLDEN["orders"]]
    book = settle_orders(orders)
    orders[0]["gross_minor"] = orders[0]["gross_minor"] + 1000
    changed = settle_orders(orders)
    assert changed.net_total() != book.net_total()
    assert changed.net_total() > book.net_total()
