from fastapi.testclient import TestClient

from liftline_api.app import create_app
from liftline_api.demo import STATE


def test_health_and_seed_and_screens():
    STATE.workspace = None
    client = TestClient(create_app())
    assert client.get("/health").json()["status"] == "ok"
    seeded = client.post("/demo/seed").json()
    assert seeded["brand"] == "Harbor & Co"
    assert set(seeded["channels"]) == {"meta", "shopify", "shopee", "lazada"}
    assert seeded["waterfall"]["net_payout_minor"] != 0
    assert seeded["ledger"]["count"] > 10
    assert client.get("/ledger").json()["count"] == seeded["ledger"]["count"]
    assert client.get("/identity").json()["cluster_count"] >= 1
    water = client.get("/waterfall").json()
    assert water["items"]
    first = water["items"][0]["order_id"]
    assert client.get(f"/waterfall?order_id={first}").json()["items"]
    exp = client.get("/experiments").json()
    assert exp["geo_lift"]["lift"] != 0
    assert client.get("/pacing").json()["campaigns"]
    assert client.get("/scenarios").json()["shift"]
    scenario = client.post(
        "/scenarios", json={"source": "meta", "destination": "shopee", "fraction": 0.2}
    ).json()
    assert "requested" in scenario
    assert client.get("/alerts").json()["alerts"] is not None
    recon = client.get("/recon").json()
    assert recon["totals"]["spend_minor"] > 0
    assert "rows" in recon
    brief = client.get("/brief").json()
    assert "markdown" in brief
    ingest = client.post(
        "/ingest",
        json={
            "channel": "meta",
            "payload": {
                "data": [
                    {
                        "campaign_id": "extra",
                        "date_start": "2026-07-28",
                        "spend": "3.50",
                        "actions": [],
                        "action_values": [],
                    }
                ]
            },
        },
    ).json()
    assert ingest["accepted"] == 1
