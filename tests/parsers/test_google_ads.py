from liftline.parsers.google_ads import parse_google_ads


def test_google_ads_micros_and_quarantine():
    result = parse_google_ads(
        {
            "results": [
                {
                    "campaign": {"id": "g-1"},
                    "segments": {"date": "2026-07-01"},
                    "metrics": {"cost_micros": 1_250_000, "impressions": 4000, "clicks": 80},
                },
                {"campaign": {"id": "g-2"}, "metrics": {"cost_micros": 100}},
            ]
        }
    )
    assert len(result.accepted) == 1
    # 1_250_000 micros = 1.25 currency units = 125 minor
    assert result.accepted[0]["spend_minor"] == 125
    assert any(q.reason == "missing_campaign_or_date" for q in result.quarantine)
