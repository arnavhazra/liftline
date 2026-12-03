import random

import pytest

from liftline.incrementality import (
    Experiment,
    IllegalTransition,
    cuped,
    estimate_did,
    estimate_geo_lift,
)
from liftline.incrementality.stats import shuffle_copy
from liftline.types import ExperimentState


def _series(n: int, base: float, lift: float, noise: float, rng: random.Random) -> list[float]:
    return [base + lift + rng.gauss(0, noise) for _ in range(n)]


def test_experiment_transitions():
    exp = Experiment("geo-1", "Harbor SG vs MY", ["SG"], ["MY"])
    exp.transition(ExperimentState.RUNNING)
    exp.transition(ExperimentState.COOLDOWN)
    exp.transition(ExperimentState.READOUT)
    with pytest.raises(IllegalTransition):
        exp.transition(ExperimentState.RUNNING)
    assert exp.history == ["draft", "running", "cooldown", "readout"]


def test_geo_lift_moves_toward_injected_and_shuffle_collapses():
    rng = random.Random(7)
    injected = 12.0
    treatment = _series(40, 50.0, injected, 2.5, rng)
    control = _series(40, 50.0, 0.0, 2.5, rng)
    est = estimate_geo_lift(treatment, control)
    assert abs(est.lift - injected) < 3.0
    mixed = treatment + control
    labels = [1] * 40 + [0] * 40
    rng.shuffle(labels)
    shuf_t = [v for v, lab in zip(mixed, labels, strict=True) if lab]
    shuf_c = [v for v, lab in zip(mixed, labels, strict=True) if not lab]
    shuf = estimate_geo_lift(shuf_t, shuf_c)
    assert abs(shuf.lift) < abs(est.lift)
    assert abs(shuf.lift) < 4.0


def test_cuped_reduces_variance():
    rng = random.Random(3)
    x = [10 + rng.gauss(0, 2) for _ in range(50)]
    y = [30 + 1.4 * (xi - 10) + rng.gauss(0, 1) for xi in x]
    result = cuped(y, x)
    assert result.adjusted_var < result.raw_var


def test_did_recovers_injected_shift():
    rng = random.Random(11)
    pre_t = _series(20, 40.0, 0.0, 1.0, rng)
    post_t = _series(20, 40.0, 8.0, 1.0, rng)
    pre_c = _series(20, 40.0, 0.0, 1.0, rng)
    post_c = _series(20, 40.0, 1.0, 1.0, rng)
    est = estimate_did(pre_t, post_t, pre_c, post_c)
    assert abs(est.did - 7.0) < 2.0
    shuffled_post = shuffle_copy(post_t + post_c, rng)
    mid = len(shuffled_post) // 2
    shuf = estimate_did(pre_t, shuffled_post[:mid], pre_c, shuffled_post[mid:])
    assert abs(shuf.did) < abs(est.did)
