import pytest

from liftline.parsers.common import ParserError
from liftline.parsers.shopee import parse_shopee
from liftline.parsers.shopee_ads import parse_shopee_ads
from liftline.types import EventType


def test_shopee_ads_is_not_the_payout_parser():
    ads = parse_shopee_ads(
        {
            "code": 0,
            "request_id": "ads-1",
            "response": {
                "info_list": [
                    {
                        "campaign_id": "8811",
                        "ad_id": "22",
                        "date": "2026-07-01",
                        "expense": "18.40",
                        "currency": "SGD",
                        "impression": "4200",
                        "click": "90",
                        "gmv": "64.00",
                        "conversion": [
                            {"conversion_type": "web_purchase", "conversion": "3"},
                            {"conversion_type": "add_to_cart", "conversion": "11"},
                        ],
                    },
                    {"date": "2026-07-01", "expense": "1.00"},
                ]
            },
        }
    )
    assert len(ads.accepted) == 1
    row = ads.accepted[0]
    assert row["event_type"] == EventType.SPEND_POSTED.value
    assert row["source"] == "shopee_ads"
    assert row["spend_minor"] == 1840
    assert row["purchases"] == 3
    assert row["external_id"].startswith("ads:")
    assert any(q.reason == "missing_campaign_date_or_spend" for q in ads.quarantine)
    assert "nested" in ads.states_visited

    payout = parse_shopee(
        {
            "error": "",
            "request_id": "payout-1",
            "sign": "0123456789abcdef0123456789abcdef",
            "response": {
                "payout_list": [
                    {
                        "order_sn": "SP1",
                        "currency": "SGD",
                        "escrow_amount": "10.00",
                        "payout_amount": "8.00",
                    }
                ]
            },
        }
    )
    assert payout.accepted[0]["external_id"] == "SP1"
    assert payout.accepted[0].get("event_type") != EventType.SPEND_POSTED.value


def test_shopee_ads_envelope_error():
    with pytest.raises(ParserError):
        parse_shopee_ads({"code": 15, "message": "sign error", "response": {}})
