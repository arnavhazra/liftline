from liftline.parsers.tiktok import parse_tiktok


def test_tiktok_nested_metrics_and_quarantine():
    result = parse_tiktok(
        {
            "data": [
                {
                    "campaign_id": "tt-prospect",
                    "stat_time_day": "2026-07-01",
                    "metrics": {
                        "spend": "44.00",
                        "currency": "SGD",
                        "impressions": "9000",
                        "clicks": "120",
                        "actions": [
                            {"action_type": "video_view", "value": "800"},
                            {"action_type": "purchase", "value": "4"},
                        ],
                    },
                },
                {"metrics": {"spend": "1.00"}},
            ]
        }
    )
    assert len(result.accepted) == 1
    assert result.accepted[0]["spend_minor"] == 4400
    assert result.accepted[0]["video_views"] == 800
    assert any(q.reason == "missing_campaign_date_or_spend" for q in result.quarantine)
