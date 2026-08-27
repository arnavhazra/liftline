import pytest

from liftline.demo import (
    HARBOR_DONORS,
    HARBOR_INJECTED_ATT,
    HARBOR_PRE_END,
    harbor_geo_series,
)
from liftline.incrementality.geolift import holdout_design
from liftline.incrementality.power import geos_for_mde, mde


def test_mde_shrinks_with_more_geos():
    control = [40.0 + (i % 5) * 0.8 for i in range(30)]
    wide = mde(control, n_treatment=4, n_control=4)
    tight = mde(control, n_treatment=20, n_control=20)
    assert tight < wide
    n = geos_for_mde(control, target_mde=wide)
    assert n <= 4


def test_power_rejects_empty_control():
    with pytest.raises(ValueError):
        mde([1.0], n_treatment=2)


def test_harbor_geo_split_is_powered_for_injected_att():
    series = harbor_geo_series()
    donor_pre: list[float] = []
    for geo in HARBOR_DONORS:
        donor_pre.extend(series[geo][:HARBOR_PRE_END])
    design = holdout_design(
        donor_pre,
        n_treatment=1,
        n_control=len(HARBOR_DONORS),
        target_att=HARBOR_INJECTED_ATT,
    )
    assert design["powered"] is True
    assert design["mde"] < HARBOR_INJECTED_ATT
    assert design["geos_needed"] >= 2
    assert geos_for_mde(donor_pre, HARBOR_INJECTED_ATT) == design["geos_needed"]
