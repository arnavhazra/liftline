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
    recon: dict[str, Any] | None = None
    design: dict[str, Any] | None = None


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
    method = lift.get("method") or "synthetic_control"
    lines.append(
        f"- Synthetic-control ATT: {lift.get('lift', 0):.3f} "
        f"(p={lift.get('p_value', 'n/a')}; CI {lift.get('ci_low', 0):.3f} … {lift.get('ci_high', 0):.3f}; method {method})"
    )
    if inputs.design:
        powered = "powered" if inputs.design.get("powered") else "underpowered"
        lines.append(
            f"- MDE {inputs.design.get('mde', 'n/a')} on "
            f"{inputs.design.get('n_treatment')}/{inputs.design.get('n_control')} geos · "
            f"{inputs.design.get('geos_needed')} geos/arm needed · {powered}"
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
    if inputs.recon:
        tot = inputs.recon.get("totals") or {}
        lines += ["", "## Recon"]
        lines.append(f"- Contribution {_sgd(int(tot.get('contribution_minor') or 0))}")
        mer = tot.get("mer")
        lines.append(f"- MER {mer if mer is not None else 'n/a'}")
        lines.append(f"- Unexplained {_sgd(int(tot.get('unexplained_minor') or 0))}")
        lines.append(f"- Gap rows {len(inputs.recon.get('gap_rows') or [])}")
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
