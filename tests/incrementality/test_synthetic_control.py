from liftline.incrementality import fit_synthetic_control, synthetic_control_lift
from liftline.incrementality.synthetic_control import project_simplex


def _harbor_like(n: int = 45, injected: float = 9.0, pre_end: int = 15) -> dict[str, list[float]]:
    geos = ("SG", "MY", "TH", "ID", "VN")
    level = {"SG": 0.0, "MY": -0.6, "TH": 0.9, "ID": -1.2, "VN": 0.5}
    season_scale = {"SG": 1.0, "MY": 0.92, "TH": 1.04, "ID": 0.96, "VN": 1.01}
    series: dict[str, list[float]] = {g: [] for g in geos}
    for i in range(n):
        base = 42.0 + (i % 5) * 0.4
        for geo in geos:
            season = ((i % 7) - 3) * 0.18 * season_scale[geo]
            rank = geos.index(geo)
            noise = ((i * (rank + 3) + rank * 5) % 7 - 3) * 0.12
            att = injected if geo == "SG" and i >= pre_end else 0.0
            series[geo].append(base + level[geo] + season + noise + att)
    return series


def test_simplex_projection_sums_to_one():
    out = project_simplex([0.4, -0.2, 1.3, 0.1])
    assert all(w >= -1e-9 for w in out)
    assert abs(sum(out) - 1.0) < 1e-9


def test_synthetic_control_recovers_injected_att():
    series = _harbor_like()
    donors = ["MY", "TH", "ID", "VN"]
    estimate, fit = synthetic_control_lift(series, treated="SG", donors=donors, pre_end=15)
    assert abs(fit.att - 9.0) < 1.5
    assert abs(estimate.lift - fit.att) < 1e-9
    assert all(w >= -1e-9 for w in fit.weights.values())
    assert abs(sum(fit.weights.values()) - 1.0) < 1e-6
    assert fit.pre_rmse < 1.5
    assert estimate.method == "synthetic_control"
    assert fit.p_value <= 1.0 / len(donors) + 1e-9


def test_shuffled_treated_geo_does_not_recover_injected():
    series = _harbor_like()
    donors = ["MY", "TH", "ID", "VN"]
    real = fit_synthetic_control(series, treated="SG", donors=donors, pre_end=15)
    fake = fit_synthetic_control(
        series, treated="TH", donors=["SG", "MY", "ID", "VN"], pre_end=15, placebos=False
    )
    assert abs(fake.att) < abs(real.att)
    assert abs(fake.att) < 3.0
