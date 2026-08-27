import pytest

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
