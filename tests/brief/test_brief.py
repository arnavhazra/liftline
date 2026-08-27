from liftline.brief import BriefInputs, render_json, render_markdown


def test_brief_is_deterministic():
    inputs = BriefInputs(
        workspace="harbor",
        net_payout_minor=33641,
        by_channel={"shopify": 26321, "shopee": 4110},
        spend_minor=12840,
        lift={"lift": 2.5, "ci_low": 1.0, "ci_high": 4.0, "cuped_adjusted_mean": 12.2, "did": 1.8},
        pacing=[{"campaign_id": "c-meta", "state": "on_track", "spent_minor": 1000, "budget_minor": 5000}],
        alerts=[{"severity": "high", "title": "Ads spend vs commerce gross mismatch"}],
        identity_clusters=3,
        ledger_count=40,
        last_hash="abcd" * 16,
    )
    md1 = render_markdown(inputs)
    md2 = render_markdown(inputs)
    assert md1 == md2
    assert "Harbor" in md1 or "harbor" in md1
    assert "336.41" in md1
    payload = render_json(inputs)
    assert payload["markdown"] == md1
