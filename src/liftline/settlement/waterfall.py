"""Per-order / per-payout cascade to net payout. Skipping a rung is a test failure."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from liftline.settlement.currency import REPORTING_CURRENCY, to_reporting
from liftline.settlement.rules import DEDUCTION_RUNGS, RUNGS, apply_defaults
from liftline.types import EventType


@dataclass(slots=True)
class WaterfallRung:
    name: str
    minor: int
    running_minor: int


@dataclass(slots=True)
class WaterfallResult:
    order_id: str
    channel: str
    currency: str
    rungs: list[WaterfallRung]
    net_minor: int
    reporting_currency: str = REPORTING_CURRENCY
    captured_date: str | None = None

    @property
    def fees_minor(self) -> int:
        return sum(r.minor for r in self.rungs if r.name in DEDUCTION_RUNGS)

    @property
    def gross_minor(self) -> int:
        return self.rungs[0].minor if self.rungs else 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "order_id": self.order_id,
            "channel": self.channel,
            "currency": self.currency,
            "reporting_currency": self.reporting_currency,
            "net_minor": self.net_minor,
            "fees_minor": self.fees_minor,
            "captured_date": self.captured_date,
            "rungs": [
                {"name": r.name, "minor": r.minor, "running_minor": r.running_minor} for r in self.rungs
            ],
        }


@dataclass
class WaterfallBook:
    items: list[WaterfallResult] = field(default_factory=list)

    def net_total(self) -> int:
        return sum(i.net_minor for i in self.items)

    def by_channel(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for item in self.items:
            out[item.channel] = out.get(item.channel, 0) + item.net_minor
        return out

    def get(self, order_id: str) -> WaterfallResult | None:
        for item in self.items:
            if item.order_id == order_id:
                return item
        return None


def cascade(
    *,
    order_id: str,
    channel: str,
    gross_minor: int,
    currency: str,
    overrides: dict[str, int | None] | None = None,
    reporting: str = REPORTING_CURRENCY,
    captured_date: str | None = None,
) -> WaterfallResult:
    if gross_minor < 0:
        raise ValueError("gross must be >= 0")
    reporting_gross = to_reporting(gross_minor, currency, reporting=reporting)
    converted_overrides: dict[str, int | None] = {}
    for key, value in (overrides or {}).items():
        if value is None:
            converted_overrides[key] = None
        else:
            converted_overrides[key] = to_reporting(value, currency, reporting=reporting).minor
    amounts = apply_defaults(channel, reporting_gross.minor, converted_overrides)
    missing = [name for name in RUNGS if name not in amounts and name != "net_payout"]
    if missing:
        raise ValueError(f"rung skipped: {missing}")
    running = amounts["gross"]
    rungs = [WaterfallRung("gross", amounts["gross"], running)]
    for name in DEDUCTION_RUNGS:
        if name not in amounts:
            raise ValueError(f"rung skipped: {name}")
        deduction = amounts[name]
        if deduction < 0:
            raise ValueError(f"negative rung {name}")
        running -= deduction
        rungs.append(WaterfallRung(name, deduction, running))
    # Negative net is a clawback (refunds/fees exceeding gross), not a skipped rung.
    rungs.append(WaterfallRung("net_payout", running, running))
    names = [r.name for r in rungs]
    if names != list(RUNGS):
        raise ValueError(f"rung order mismatch: {names} != {list(RUNGS)}")
    return WaterfallResult(
        order_id=order_id,
        channel=channel,
        currency=reporting,
        rungs=rungs,
        net_minor=running,
        reporting_currency=reporting,
        captured_date=captured_date,
    )


def settle_orders(orders: list[dict[str, Any]], *, reporting: str = REPORTING_CURRENCY) -> WaterfallBook:
    book = WaterfallBook()
    for order in orders:
        book.items.append(
            cascade(
                order_id=str(order["order_id"]),
                channel=str(order["channel"]),
                gross_minor=int(order["gross_minor"]),
                currency=str(order.get("currency") or reporting),
                overrides={
                    "platform_commission": order.get("platform_commission_minor"),
                    "shipping_fee": order.get("shipping_minor"),
                    "seller_voucher_subsidy": order.get("voucher_minor"),
                    "payment_fee": order.get("payment_fee_minor"),
                    "withholding_tax": order.get("withholding_minor"),
                },
                reporting=reporting,
                captured_date=str(order["captured_date"]) if order.get("captured_date") else None,
            )
        )
    return book


def payout_events(book: WaterfallBook, ts: str) -> list[dict[str, Any]]:
    events = []
    for item in book.items:
        events.append(
            {
                "event_type": EventType.PAYOUT_RELEASED.value,
                "source": item.channel,
                "external_id": item.order_id,
                "payload": item.as_dict(),
                "ts": ts,
            }
        )
        for rung in item.rungs:
            if rung.name in DEDUCTION_RUNGS and rung.minor:
                events.append(
                    {
                        "event_type": EventType.FEE_ASSESSED.value,
                        "source": item.channel,
                        "external_id": f"{item.order_id}:{rung.name}",
                        "payload": {"order_id": item.order_id, "rung": rung.name, "minor": rung.minor},
                        "ts": ts,
                    }
                )
    return events
