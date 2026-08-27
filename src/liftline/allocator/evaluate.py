"""Replay waterfall + lift on a proposed mix."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.allocator.constraints import ChannelPoint
from liftline.allocator.greedy import Allocation
from liftline.incrementality.geolift import estimate_geo_lift
from liftline.settlement.waterfall import WaterfallBook, settle_orders


@dataclass
class ScenarioResult:
    name: str
    allocation: Allocation
    baseline_net_minor: int
    scenario_net_minor: int
    delta_net_minor: int
    baseline_lift: float
    scenario_lift: float
    delta_lift: float

    def as_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "mix": self.allocation.mix,
            "notes": self.allocation.notes,
            "baseline_net_minor": self.baseline_net_minor,
            "scenario_net_minor": self.scenario_net_minor,
            "delta_net_minor": self.delta_net_minor,
            "baseline_lift": round(self.baseline_lift, 6),
            "scenario_lift": round(self.scenario_lift, 6),
            "delta_lift": round(self.delta_lift, 6),
        }


def _scale_orders(orders: list[dict], mix: dict[str, int], current_spend: dict[str, int]) -> list[dict]:
    scaled = []
    for order in orders:
        ch = order["channel"]
        src = current_spend.get(ch) or 1
        factor = mix.get(ch, src) / src
        clone = dict(order)
        clone["gross_minor"] = int(round(int(order["gross_minor"]) * factor))
        for key in (
            "platform_commission_minor",
            "shipping_minor",
            "voucher_minor",
            "payment_fee_minor",
            "withholding_minor",
        ):
            if clone.get(key) is not None:
                clone[key] = int(round(int(clone[key]) * factor))
        scaled.append(clone)
    return scaled


def evaluate_scenario(
    *,
    name: str,
    allocation: Allocation,
    orders: list[dict],
    current_spend: dict[str, int],
    treatment: list[float],
    control: list[float],
    lift_scale: dict[str, float] | None = None,
) -> ScenarioResult:
    baseline_book: WaterfallBook = settle_orders(orders)
    scaled = _scale_orders(orders, allocation.mix, current_spend)
    scenario_book = settle_orders(scaled)
    base_lift = estimate_geo_lift(treatment, control).lift
    scale = lift_scale or {}
    # Mix shift toward higher-incremental channels nudges lift by spend-weighted scale
    total = sum(allocation.mix.values()) or 1
    nudge = sum(allocation.mix.get(ch, 0) * scale.get(ch, 0.0) for ch in allocation.mix) / total
    scenario_lift = base_lift * (1.0 + nudge)
    return ScenarioResult(
        name=name,
        allocation=allocation,
        baseline_net_minor=baseline_book.net_total(),
        scenario_net_minor=scenario_book.net_total(),
        delta_net_minor=scenario_book.net_total() - baseline_book.net_total(),
        baseline_lift=base_lift,
        scenario_lift=scenario_lift,
        delta_lift=scenario_lift - base_lift,
    )


def shift_mix(points: list[ChannelPoint], src: str, dst: str, fraction: float) -> dict[str, int]:
    current = {p.channel: p.spend_minor for p in points}
    move = int(round(current.get(src, 0) * fraction))
    current[src] = current.get(src, 0) - move
    current[dst] = current.get(dst, 0) + move
    return current
