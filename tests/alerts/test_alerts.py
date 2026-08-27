from liftline.alerts import collect_alerts, detect_settlement_mismatch
from liftline.fatigue import fit_change_point
from liftline.incrementality import estimate_geo_lift
from liftline.pacing import BudgetPlan, PacingMachine
from liftline.settlement import settle_orders
from liftline.types import PacingState


def test_mismatch_and_overspend_and_fee_jump():
    mismatch = detect_settlement_mismatch(50_000, 10_000)
    assert mismatch is not None
    plan = BudgetPlan("c1", "meta", 5, 1000, spent_minor=900, day_index=1)
    machine = PacingMachine(plan)
    machine.evaluate()
    assert machine.state is PacingState.OVERSPEND
    book = settle_orders(
        [
            {
                "order_id": "a",
                "channel": "shopee",
                "gross_minor": 10000,
                "currency": "SGD",
                "platform_commission_minor": 500,
            },
            {
                "order_id": "b",
                "channel": "shopee",
                "gross_minor": 10000,
                "currency": "SGD",
                "platform_commission_minor": 4000,
            },
        ]
    )
    estimate = estimate_geo_lift([10.0, 11.0, 9.5], [10.2, 9.8, 10.1])
    alerts = collect_alerts(
        ads_spend_minor=50_000,
        commerce_gross_minor=10_000,
        machines=[machine],
        estimate=estimate,
        experiment_id="geo-1",
        link_count=20,
        node_count=10,
        book=book,
    )
    kinds = {a.kind.value for a in alerts}
    assert "settlement_mismatch" in kinds
    assert "pacing_overspend" in kinds
    assert "lift_ci_zero" in kinds
    assert "fee_rung_jump" in kinds
    assert "identity_merge_storm" in kinds


def test_fatigue_change_point():
    freq = [1, 2, 3, 4, 5, 6, 7, 8]
    ctr = [0.04, 0.039, 0.038, 0.037, 0.028, 0.022, 0.018, 0.015]
    curve = fit_change_point(freq, ctr)
    assert 2 <= curve.change_index <= 6
    assert curve.post_slope < curve.pre_slope
