from liftline.incrementality import estimate_geo_lift
from liftline.money import Money, parse_major


def test_fx_roundtrip_and_parse():
    sgd = parse_major("10.00", "SGD")
    assert sgd.minor == 1000
    myr = Money(12000, "MYR").convert("SGD")
    assert myr.currency == "SGD"
    assert myr.minor == 3720


def test_lift_moves_when_treatment_changes():
    control = [10.0] * 20
    low = estimate_geo_lift([10.5] * 20, control)
    high = estimate_geo_lift([18.0] * 20, control)
    assert high.lift > low.lift
    assert abs(high.lift - 8.0) < 0.01
