import json
from pathlib import Path

from liftline.cli import main
from liftline.demo import harbor_geo_series, harbor_recon_week, seed_harbor, workspace_view

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "brands" / "sea-demo"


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
    assert "Synthetic-control ATT" in view["brief"]["markdown"]
    assert "## Recon" in view["brief"]["markdown"]


def test_harbor_geos_match_inspectable_fixture():
    fixture = json.loads((FIXTURE / "geos.json").read_text())
    series = harbor_geo_series()
    assert series == fixture["series"]
    assert fixture["injected_att"] == 9.0
    assert fixture["treated"] == "SG"
    assert fixture["donors"] == ["MY", "TH", "ID", "VN"]
    sg_pre = series["SG"][: fixture["pre_end"]]
    sg_post = series["SG"][fixture["pre_end"] :]
    assert max(sg_post) - max(sg_pre) >= 8.0


def test_harbor_recon_week_matches_inspectable_fixture():
    fixture = json.loads((FIXTURE / "recon_days.json").read_text())
    payload = harbor_recon_week(seed_harbor())
    assert payload["rows"] == fixture["rows"]
    assert payload["totals"] == fixture["totals"]
    assert payload["by_channel"] == fixture["by_channel"]
