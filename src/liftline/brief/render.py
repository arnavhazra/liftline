"""Deterministic Markdown/JSON brief from ledger + waterfall + lift + pacing + alerts. No LLM."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class BriefInputs:
    workspace: str
    net_payout_minor: int
    by_channel: dict[str, int]
    spend_minor: int
    lift: dict[str, Any]
    pacing: list[dict[str, Any]]
    alerts: list[dict[str, Any]]
    identity_clusters: int
    ledger_count: int
    last_hash: str
    scenario: dict[str, Any] | None = None


def _sgd(minor: int) -> str:
    sign = "-" if minor < 0 else ""
    return f"{sign}SGD {abs(minor) / 100:,.2f}"


def render_markdown(inputs: BriefInputs) -> str:
    lines = [
        f"# Liftline analyst brief — {inputs.workspace}",
        "",
        "## Ledger",
        f"- Events: {inputs.ledger_count}",
        f"- Head hash: `{inputs.last_hash[:16]}`",
        f"- Identity clusters: {inputs.identity_clusters}",
        "",
        "## Net payout",
        f"- Workspace net: **{_sgd(inputs.net_payout_minor)}**",
        f"- Ads spend: {_sgd(inputs.spend_minor)}",
    ]
    for ch, minor in sorted(inputs.by_channel.items()):
        lines.append(f"- {ch}: {_sgd(minor)}")
    lines += ["", "## Incrementality"]
    lift = inputs.lift
    lines.append(
        f"- Geo-lift: {lift.get('lift', 0):.3f} "
        f"(CI {lift.get('ci_low', 0):.3f} … {lift.get('ci_high', 0):.3f})"
    )
    lines.append(f"- CUPED adjusted mean: {lift.get('cuped_adjusted_mean', 'n/a')}")
    lines.append(f"- DiD: {lift.get('did', 'n/a')}")
    lines += ["", "## Pacing"]
    for row in inputs.pacing:
        lines.append(
            f"- {row.get('campaign_id')}: `{row.get('state')}` "
            f"spent {_sgd(int(row.get('spent_minor') or 0))} / "
            f"{_sgd(int(row.get('budget_minor') or 0))}"
        )
    if inputs.scenario:
        lines += ["", "## Scenario"]
        lines.append(f"- {inputs.scenario.get('name')}")
        lines.append(f"- Δ net {_sgd(int(inputs.scenario.get('delta_net_minor') or 0))}")
        lines.append(f"- Δ contribution {_sgd(int(inputs.scenario.get('delta_contribution_minor') or 0))}")
        mer = inputs.scenario.get("scenario_mer")
        lines.append(f"- Scenario MER {mer if mer is not None else 'n/a'}")
        icac = inputs.scenario.get("icac")
        lines.append(f"- iCAC {icac if icac is not None else 'n/a'}")
    lines += ["", "## Alerts", f"- Count: {len(inputs.alerts)}"]
    for alert in inputs.alerts:
        lines.append(f"- [{alert.get('severity')}] {alert.get('title')}")
    lines.append("")
    return "\n".join(lines)


def render_json(inputs: BriefInputs) -> dict[str, Any]:
    return {
        "workspace": inputs.workspace,
        "net_payout_minor": inputs.net_payout_minor,
        "by_channel": inputs.by_channel,
        "spend_minor": inputs.spend_minor,
        "lift": inputs.lift,
        "pacing": inputs.pacing,
        "alerts": inputs.alerts,
        "identity_clusters": inputs.identity_clusters,
        "ledger_count": inputs.ledger_count,
        "last_hash": inputs.last_hash,
        "scenario": inputs.scenario,
        "markdown": render_markdown(inputs),
    }
