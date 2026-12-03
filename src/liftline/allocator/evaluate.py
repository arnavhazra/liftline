"""Replay waterfall on a proposed mix and apply synthetic-control ATT. No lift nudge."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.allocator.constraints import ChannelPoint
from liftline.allocator.greedy import Allocation
from liftline.settlement.waterfall import WaterfallBook, settle_orders


def _mer(net_minor: int, spend_minor: int) -> float | None:
    if spend_minor == 0:
        return None
    return net_minor / spend_minor


@dataclass
class ScenarioResult:
    name: str
    allocation: Allocation
    baseline_net_minor: int
    scenario_net_minor: int
    delta_net_minor: int
    baseline_spend_minor: int
    scenario_spend_minor: int
    baseline_contribution_minor: int
    scenario_contribution_minor: int
    delta_contribution_minor: int
    baseline_mer: float | None
    scenario_mer: float | None
    att: float
    att_relative: float
    incremental_net_minor: int
    icac: float | None
    treated_channel: str
    treated_share: float

    def as_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "mix": self.allocation.mix,
            "notes": self.allocation.notes,
            "baseline_net_minor": self.baseline_net_minor,
            "scenario_net_minor": self.scenario_net_minor,
            "delta_net_minor": self.delta_net_minor,
            "baseline_spend_minor": self.baseline_spend_minor,
            "scenario_spend_minor": self.scenario_spend_minor,
            "baseline_contribution_minor": self.baseline_contribution_minor,
            "scenario_contribution_minor": self.scenario_contribution_minor,
            "delta_contribution_minor": self.delta_contribution_minor,
            "baseline_mer": None if self.baseline_mer is None else round(self.baseline_mer, 6),
            "scenario_mer": None if self.scenario_mer is None else round(self.scenario_mer, 6),
            "att": round(self.att, 6),
            "att_relative": round(self.att_relative, 6),
            "incremental_net_minor": self.incremental_net_minor,
            "icac": None if self.icac is None else round(self.icac, 6),
            "treated_channel": self.treated_channel,
            "treated_share": round(self.treated_share, 6),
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
    att: float,
    pre_mean: float,
    treated_channel: str = "meta",
    **kwargs: object,
) -> ScenarioResult:
    """Scale mix, re-run waterfall, apply SC ATT × channel share. lift_scale is rejected."""
    if "lift_scale" in kwargs:
        raise TypeError("lift_scale was removed; scenarios use synthetic-control ATT")
    if "treatment" in kwargs or "control" in kwargs:
        raise TypeError("treatment/control series are not a scenario input; pass att and pre_mean")
    baseline_book: WaterfallBook = settle_orders(orders)
    scaled = _scale_orders(orders, allocation.mix, current_spend)
    scenario_book = settle_orders(scaled)
    base_spend = sum(current_spend.values())
    scen_spend = sum(allocation.mix.values())
    base_net = baseline_book.net_total()
    scen_net = scenario_book.net_total()
    att_rel = 0.0 if pre_mean == 0 else att / pre_mean
    total = scen_spend or 1
    share = allocation.mix.get(treated_channel, 0) / total
    incremental_net = int(round(att_rel * scen_net * share))
    extra_spend = scen_spend - base_spend
    if extra_spend == 0:
        extra_spend = allocation.mix.get(treated_channel, 0) - current_spend.get(treated_channel, 0)
    icac = None if incremental_net == 0 else extra_spend / incremental_net
    return ScenarioResult(
        name=name,
        allocation=allocation,
        baseline_net_minor=base_net,
        scenario_net_minor=scen_net,
        delta_net_minor=scen_net - base_net,
        baseline_spend_minor=base_spend,
        scenario_spend_minor=scen_spend,
        baseline_contribution_minor=base_net - base_spend,
        scenario_contribution_minor=scen_net - scen_spend,
        delta_contribution_minor=(scen_net - scen_spend) - (base_net - base_spend),
        baseline_mer=_mer(base_net, base_spend),
        scenario_mer=_mer(scen_net, scen_spend),
        att=att,
        att_relative=att_rel,
        incremental_net_minor=incremental_net,
        icac=icac,
        treated_channel=treated_channel,
        treated_share=share,
    )


def shift_mix(points: list[ChannelPoint], src: str, dst: str, fraction: float) -> dict[str, int]:
    current = {p.channel: p.spend_minor for p in points}
    move = int(round(current.get(src, 0) * fraction))
    current[src] = current.get(src, 0) - move
    current[dst] = current.get(dst, 0) + move
    return current
