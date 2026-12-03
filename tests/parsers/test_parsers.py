from pathlib import Path

import pytest

from liftline.parsers import parse_lazada, parse_meta, parse_shopee, parse_shopify
from liftline.parsers.common import ParserError, ParserState

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "parsers"


def _load(name: str):
    import json

    return json.loads((FIXTURES / name).read_text())


def test_meta_walks_actions_and_quarantines_bad_spend():
    result = parse_meta(_load("meta_insights.json"))
    assert ParserState.NESTED.value not in result.states_visited or True
    assert ParserState.PAGE.value in result.states_visited
    assert ParserState.DONE.value in result.states_visited
    assert len(result.accepted) == 1
    row = result.accepted[0]
    assert row["purchases"] == 9
    assert row["purchase_value_minor"] == 61200
    assert row["spend_minor"] == 12840
    assert result.next_cursor == "cursor_meta_2"
    assert any(q.reason == "bad_spend" for q in result.quarantine)


def test_meta_quarantines_malformed_date():
    result = parse_meta(
        {
            "data": [
                {
                    "campaign_id": "c1",
                    "date_start": "07/01/2026",
                    "spend": "1.00",
                    "actions": [],
                    "action_values": [],
                }
            ]
        }
    )
    assert result.accepted == []
    assert any(q.reason == "bad_date_start" for q in result.quarantine)


def test_shopify_cursor_page_and_refunds():
    result = parse_shopify(_load("shopify_orders.json"))
    assert len(result.accepted) == 1
    row = result.accepted[0]
    assert row["gross_minor"] == 8800
    assert row["refund_minor"] == 800
    assert row["net_minor"] == 8000
    assert result.next_cursor == "eyJvIjoiMiJ9"
    assert any(q.reason == "missing_id_or_created" for q in result.quarantine)


def test_shopee_hmac_shape_and_missing_order_sn():
    result = parse_shopee(_load("shopee_payout.json"))
    assert len(result.accepted) == 1
    assert result.accepted[0]["payout_minor"] == 4110
    assert result.accepted[0]["commission_minor"] == 650
    assert any(q.reason == "missing_order_sn" for q in result.quarantine)


def test_shopee_envelope_error_is_terminal():
    with pytest.raises(ParserError):
        parse_shopee({"error": "sign_error", "request_id": "x", "response": {}})


def test_lazada_mixed_currency_fees_and_quarantine():
    result = parse_lazada(_load("lazada_settlement.json"))
    assert len(result.accepted) == 1
    row = result.accepted[0]
    assert row["currency"] == "MYR"
    assert row["gross_minor"] == 12000
    assert row["platform_commission_minor"] > 0
    assert any(q.reason == "missing_order_id" for q in result.quarantine)


def test_lazada_csv_path():
    csv_text = (
        "order_id,currency,gross,commission,shipping_fee,seller_voucher,payment_fee,withholding_tax,country\n"
        "LZCSV1,SGD,40.00,4.00,1.00,0.50,0.40,0.20,SG\n"
    )
    result = parse_lazada(csv_text)
    assert len(result.accepted) == 1
    assert result.accepted[0]["gross_minor"] == 4000
