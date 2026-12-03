from liftline.connectors import ConnectorError, RecordedConnector
from liftline.types import Channel, WorkspaceMode


def test_recorded_connector_does_not_need_network():
    rec = RecordedConnector(
        channel=Channel.META,
        recording={
            "data": [
                {
                    "campaign_id": "c1",
                    "date_start": "2026-07-01",
                    "spend": "1.00",
                    "actions": [],
                    "action_values": [],
                }
            ]
        },
    )
    payload = rec.fetch()
    parsed = rec.parse(payload)
    assert len(parsed.accepted) == 1


def test_recorded_connector_refuses_demo_mode():
    rec = RecordedConnector(channel=Channel.META, recording={"data": []}, mode=WorkspaceMode.DEMO)
    try:
        rec.fetch()
        raise AssertionError("should refuse")
    except ConnectorError:
        pass
