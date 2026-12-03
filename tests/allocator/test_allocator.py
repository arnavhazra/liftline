import pytest

from liftline.allocator import (
    ChannelPoint,
    Constraints,
    evaluate_scenario,
    greedy_allocate,
    shift_mix,
)
from liftline.allocator.greedy import Allocation
from liftline.settlement import settle_orders


def test_greedy_respects_min_max_and_repair():
    points = [
        ChannelPoint("meta", 4000, 8000, 40),
        ChannelPoint("shopee", 3000, 9000, 90),
        ChannelPoint("lazada", 2000, 3000, 10),
    ]
    cons = Constraints(
        total_budget_minor=10_000,
        min_share={"meta": 0.2, "shopee": 0.2, "lazada": 0.1},
        max_share={"meta": 0.6, "shopee": 0.5, "lazada": 0.3},
        min_roas=0.5,
    )
    alloc = greedy_allocate(points, cons)
    assert alloc.total == 10_000
    assert alloc.mix["meta"] >= 2000
    assert alloc.mix["shopee"] >= 2000
    assert alloc.mix["lazada"] <= 3000


def _shift_result(**kwargs):
    points = [
        ChannelPoint("shopify", 5000, 12000, 20),
        ChannelPoint("shopee", 5000, 11000, 50),
    ]
    mix = shift_mix(points, "shopify", "shopee", 0.2)
    orders = [
        {"order_id": "a", "channel": "shopify", "gross_minor": 10000, "currency": "SGD"},
        {"order_id": "b", "channel": "shopee", "gross_minor": 8000, "currency": "SGD"},
    ]
    defaults = dict(
        name="shift 20% Shopify → Shopee",
        allocation=Allocation(mix=mix, total=sum(mix.values()), notes=[]),
        orders=orders,
        current_spend={"shopify": 5000, "shopee": 5000},
        att=9.0,
        pre_mean=42.0,
        treated_channel="shopee",
    )
    defaults.update(kwargs)
    return evaluate_scenario(**defaults), orders, mix


def test_shift_and_evaluate_changes_net_and_contribution():
    result, orders, mix = _shift_result()
    baseline = settle_orders(orders).net_total()
    assert result.baseline_net_minor == baseline
    assert result.scenario_net_minor != 0
    assert result.baseline_contribution_minor == result.baseline_net_minor - result.baseline_spend_minor
    assert result.scenario_contribution_minor == result.scenario_net_minor - result.scenario_spend_minor
    assert "scenario_lift" not in result.as_dict()
    assert "delta_lift" not in result.as_dict()
    att_rel = 9.0 / 42.0
    share = mix["shopee"] / sum(mix.values())
    assert result.incremental_net_minor == int(round(att_rel * result.scenario_net_minor * share))
    assert result.icac is not None


def test_evaluate_rejects_lift_nudge():
    with pytest.raises(TypeError, match="lift_scale"):
        _shift_result(lift_scale={"shopee": 0.1, "shopify": -0.05})
    with pytest.raises(TypeError, match="treatment/control"):
        _shift_result(treatment=[1.0], control=[1.0])
