"""Workspace FX and rung currency conversion."""

from __future__ import annotations

from liftline.money import DEFAULT_RATES, Money

REPORTING_CURRENCY = "SGD"


def to_reporting(
    minor: int,
    currency: str,
    *,
    reporting: str = REPORTING_CURRENCY,
    rates: dict[str, float] | None = None,
) -> Money:
    return Money(minor=minor, currency=currency).convert(reporting, rates or DEFAULT_RATES)
