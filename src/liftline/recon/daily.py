"""Daily ads vs waterfall vs captured GMV recon."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from liftline.settlement.waterfall import WaterfallBook


def _mer(net_minor: int, spend_minor: int) -> float | None:
    if spend_minor == 0:
        return None
    return net_minor / spend_minor


@dataclass(frozen=True, slots=True)
class ReconRow:
    date: str
    channel: str
    spend_minor: int
    gmv_minor: int
    net_payout_minor: int
    fees_minor: int
    contribution_minor: int
    mer: float | None
    unexplained_minor: int

    def as_dict(self) -> dict[str, Any]:
        return {
            "date": self.date,
            "channel": self.channel,
            "spend_minor": self.spend_minor,
            "gmv_minor": self.gmv_minor,
            "net_payout_minor": self.net_payout_minor,
            "fees_minor": self.fees_minor,
            "contribution_minor": self.contribution_minor,
            "mer": None if self.mer is None else round(self.mer, 6),
            "unexplained_minor": self.unexplained_minor,
        }


@dataclass
class ReconBook:
    rows: list[ReconRow] = field(default_factory=list)
    gap_threshold_minor: int = 50

    def totals(self) -> ReconRow:
        spend = sum(r.spend_minor for r in self.rows)
        gmv = sum(r.gmv_minor for r in self.rows)
        net = sum(r.net_payout_minor for r in self.rows)
        fees = sum(r.fees_minor for r in self.rows)
        contrib = net - spend
        unexplained = gmv - net - fees
        return ReconRow(
            date="*",
            channel="workspace",
            spend_minor=spend,
            gmv_minor=gmv,
            net_payout_minor=net,
            fees_minor=fees,
            contribution_minor=contrib,
            mer=_mer(net, spend),
            unexplained_minor=unexplained,
        )

    def by_channel(self) -> dict[str, ReconRow]:
        buckets: dict[str, list[ReconRow]] = {}
        for row in self.rows:
            buckets.setdefault(row.channel, []).append(row)
        out: dict[str, ReconRow] = {}
        for channel, items in buckets.items():
            spend = sum(r.spend_minor for r in items)
            gmv = sum(r.gmv_minor for r in items)
            net = sum(r.net_payout_minor for r in items)
            fees = sum(r.fees_minor for r in items)
            out[channel] = ReconRow(
                date="*",
                channel=channel,
                spend_minor=spend,
                gmv_minor=gmv,
                net_payout_minor=net,
                fees_minor=fees,
                contribution_minor=net - spend,
                mer=_mer(net, spend),
                unexplained_minor=gmv - net - fees,
            )
        return out

    def gap_rows(self) -> list[ReconRow]:
        return [r for r in self.rows if abs(r.unexplained_minor) > self.gap_threshold_minor]

    def as_dict(self) -> dict[str, Any]:
        totals = self.totals()
        return {
            "rows": [r.as_dict() for r in self.rows],
            "totals": totals.as_dict(),
            "by_channel": {k: v.as_dict() for k, v in self.by_channel().items()},
            "gap_rows": [r.as_dict() for r in self.gap_rows()],
            "gap_threshold_minor": self.gap_threshold_minor,
        }


def reconcile(
    *,
    spend: list[dict[str, Any]],
    orders: list[dict[str, Any]],
    book: WaterfallBook,
    gap_threshold_minor: int = 50,
) -> ReconBook:
    """Join SpendPosted vs waterfall net vs OrderCaptured at workspace-day × channel."""
    buckets: dict[tuple[str, str], dict[str, int]] = {}

    def cell(day: str, channel: str) -> dict[str, int]:
        key = (day, channel)
        if key not in buckets:
            buckets[key] = {
                "spend_minor": 0,
                "gmv_minor": 0,
                "net_payout_minor": 0,
                "fees_minor": 0,
            }
        return buckets[key]

    for row in spend:
        day = str(row["date"])
        channel = str(row["channel"])
        cell(day, channel)["spend_minor"] += int(row["spend_minor"])

    payouts = {item.order_id: item for item in book.items}
    for order in orders:
        day = str(order.get("captured_date") or "")
        if not day:
            continue
        channel = str(order["channel"])
        bucket = cell(day, channel)
        payout = payouts.get(str(order["order_id"]))
        if payout is not None:
            bucket["gmv_minor"] += payout.gross_minor
            bucket["net_payout_minor"] += payout.net_minor
            bucket["fees_minor"] += payout.fees_minor
        else:
            bucket["gmv_minor"] += int(order.get("gross_minor") or 0)

    rows: list[ReconRow] = []
    for day, channel in sorted(buckets):
        raw = buckets[(day, channel)]
        net = raw["net_payout_minor"]
        spend_m = raw["spend_minor"]
        gmv = raw["gmv_minor"]
        fees = raw["fees_minor"]
        rows.append(
            ReconRow(
                date=day,
                channel=channel,
                spend_minor=spend_m,
                gmv_minor=gmv,
                net_payout_minor=net,
                fees_minor=fees,
                contribution_minor=net - spend_m,
                mer=_mer(net, spend_m),
                unexplained_minor=gmv - net - fees,
            )
        )
    return ReconBook(rows=rows, gap_threshold_minor=gap_threshold_minor)
