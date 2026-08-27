from liftline.cli import main
from liftline.demo import seed_harbor, workspace_view


def test_cli_report_contains_net(capsys):
    assert main(["report"]) == 0
    out = capsys.readouterr().out
    assert "analyst brief" in out.lower()
    assert "Net payout" in out or "net" in out.lower()


def test_seed_has_four_channels_and_nonzero_net():
    ws = seed_harbor()
    ws.settle()
    view = workspace_view(ws)
    assert view["channels"] == ["meta", "shopify", "shopee", "lazada"]
    assert view["waterfall"]["net_payout_minor"] > 0
    assert view["experiments"]["geo_lift"]["lift"] != 0
    assert view["experiments"]["synthetic_control"]["att"] != 0
    assert set(view["experiments"]["geo_series"]) == {"SG", "MY", "TH", "ID", "VN"}
    assert abs(sum(view["experiments"]["synthetic_control"]["weights"].values()) - 1.0) < 1e-5
    assert any(m["state"] for m in view["pacing"])
    assert view["alerts"] is not None
    assert view["brief"]["markdown"]
