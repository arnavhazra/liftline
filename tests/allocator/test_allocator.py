from liftline.allocator import (
    ChannelPoint,
    Constraints,
    evaluate_scenario,
    greedy_allocate,
    shift_mix,
)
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


def test_shift_and_evaluate_changes_net():
    points = [
        ChannelPoint("shopify", 5000, 12000, 20),
        ChannelPoint("shopee", 5000, 11000, 50),
    ]
    mix = shift_mix(points, "shopify", "shopee", 0.2)
    from liftline.allocator.greedy import Allocation

    orders = [
        {"order_id": "a", "channel": "shopify", "gross_minor": 10000, "currency": "SGD"},
        {"order_id": "b", "channel": "shopee", "gross_minor": 8000, "currency": "SGD"},
    ]
    result = evaluate_scenario(
        name="shift 20% Shopify → Shopee",
        allocation=Allocation(mix=mix, total=sum(mix.values()), notes=[]),
        orders=orders,
        current_spend={"shopify": 5000, "shopee": 5000},
        treatment=[12.0, 13.0, 14.0],
        control=[10.0, 10.5, 9.5],
        lift_scale={"shopee": 0.1, "shopify": -0.05},
    )
    baseline = settle_orders(orders).net_total()
    assert result.baseline_net_minor == baseline
    assert result.scenario_net_minor != 0
