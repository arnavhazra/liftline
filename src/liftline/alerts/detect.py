"""Run deterministic detectors against workspace snapshots."""

from __future__ import annotations

from liftline.alerts.rules import Alert, AlertKind
from liftline.incrementality.geolift import GeoLiftEstimate
from liftline.pacing.machine import PacingMachine
from liftline.settlement.waterfall import WaterfallBook
from liftline.types import PacingState


def detect_settlement_mismatch(
    ads_spend_minor: int, commerce_gross_minor: int, *, ratio_floor: float = 0.15
) -> Alert | None:
    if commerce_gross_minor <= 0:
        return None
    ratio = ads_spend_minor / commerce_gross_minor
    if ratio > 1.0 + ratio_floor or ratio < 1.0 - 0.6:
        return Alert(
            alert_id="settlement-mismatch",
            kind=AlertKind.SETTLEMENT_MISMATCH,
            severity="high",
            title="Ads spend vs commerce gross mismatch",
            body=f"Spend {ads_spend_minor} vs gross {commerce_gross_minor} (ratio {ratio:.2f}).",
            deep_link="/waterfall",
            payload={"ads_spend_minor": ads_spend_minor, "commerce_gross_minor": commerce_gross_minor},
        )
    return None


def detect_overspend(machines: list[PacingMachine]) -> list[Alert]:
    alerts: list[Alert] = []
    for machine in machines:
        if machine.state is PacingState.OVERSPEND:
            alerts.append(
                Alert(
                    alert_id=f"overspend-{machine.plan.campaign_id}",
                    kind=AlertKind.PACING_OVERSPEND,
                    severity="high",
                    title=f"{machine.plan.campaign_id} overspend",
                    body="Cumulative spend is above the even-pace band.",
                    deep_link="/pacing",
                    payload=machine.as_dict(),
                )
            )
    return alerts


def detect_lift_ci(estimate: GeoLiftEstimate, experiment_id: str) -> Alert | None:
    if estimate.crosses_zero():
        return Alert(
            alert_id=f"lift-zero-{experiment_id}",
            kind=AlertKind.LIFT_CI_ZERO,
            severity="medium",
            title="Lift CI crosses zero",
            body="Geo-lift confidence interval includes zero; readout is not yet decisive.",
            deep_link="/experiments",
            payload=estimate.as_dict(),
        )
    return None


def detect_merge_storm(link_count: int, node_count: int, *, ratio: float = 0.8) -> Alert | None:
    if node_count >= 8 and link_count / max(node_count, 1) >= ratio:
        return Alert(
            alert_id="identity-storm",
            kind=AlertKind.IDENTITY_MERGE_STORM,
            severity="medium",
            title="Identity merge storm",
            body=f"{link_count} links across {node_count} nodes in this window.",
            deep_link="/identity",
            payload={"link_count": link_count, "node_count": node_count},
        )
    return None


def detect_fee_jumps(book: WaterfallBook, *, jump: float = 0.35) -> list[Alert]:
    alerts: list[Alert] = []
    by_channel: dict[str, list[float]] = {}
    for item in book.items:
        commission = next((r.minor for r in item.rungs if r.name == "platform_commission"), 0)
        if item.rungs[0].minor <= 0:
            continue
        rate = commission / item.rungs[0].minor
        by_channel.setdefault(item.channel, []).append(rate)
    for channel, rates in by_channel.items():
        if len(rates) < 2:
            continue
        lo, hi = min(rates), max(rates)
        if hi - lo >= jump:
            alerts.append(
                Alert(
                    alert_id=f"fee-jump-{channel}",
                    kind=AlertKind.FEE_RUNG_JUMP,
                    severity="medium",
                    title=f"{channel} commission rung jumped",
                    body=f"Commission rate moved from {lo:.2%} to {hi:.2%}.",
                    deep_link="/waterfall",
                    payload={"channel": channel, "low": lo, "high": hi},
                )
            )
    return alerts


def collect_alerts(
    *,
    ads_spend_minor: int,
    commerce_gross_minor: int,
    machines: list[PacingMachine],
    estimate: GeoLiftEstimate | None,
    experiment_id: str,
    link_count: int,
    node_count: int,
    book: WaterfallBook,
    fatigue: Alert | None = None,
) -> list[Alert]:
    out: list[Alert] = []
    mismatch = detect_settlement_mismatch(ads_spend_minor, commerce_gross_minor)
    if mismatch:
        out.append(mismatch)
    out.extend(detect_overspend(machines))
    if estimate is not None:
        zero = detect_lift_ci(estimate, experiment_id)
        if zero:
            out.append(zero)
    storm = detect_merge_storm(link_count, node_count)
    if storm:
        out.append(storm)
    out.extend(detect_fee_jumps(book))
    if fatigue:
        out.append(fatigue)
    return out
