"""Channel fee rules. Parsed fee columns override defaults; nothing is skipped."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.types import Channel

RUNGS = (
    "gross",
    "platform_commission",
    "shipping_fee",
    "seller_voucher_subsidy",
    "payment_fee",
    "withholding_tax",
    "net_payout",
)

DEDUCTION_RUNGS = (
    "platform_commission",
    "shipping_fee",
    "seller_voucher_subsidy",
    "payment_fee",
    "withholding_tax",
)


@dataclass(frozen=True, slots=True)
class ChannelRules:
    commission_bps: int
    payment_fee_bps: int
    payment_fee_fixed_minor: int
    withholding_bps: int
    shipping_minor: int = 0


DEFAULT_RULES: dict[str, ChannelRules] = {
    Channel.SHOPIFY.value: ChannelRules(
        commission_bps=0, payment_fee_bps=290, payment_fee_fixed_minor=30, withholding_bps=0
    ),
    Channel.SHOPEE.value: ChannelRules(
        commission_bps=1200, payment_fee_bps=250, payment_fee_fixed_minor=0, withholding_bps=0
    ),
    Channel.LAZADA.value: ChannelRules(
        commission_bps=800, payment_fee_bps=200, payment_fee_fixed_minor=0, withholding_bps=100
    ),
    Channel.META.value: ChannelRules(
        commission_bps=0, payment_fee_bps=0, payment_fee_fixed_minor=0, withholding_bps=0
    ),
}


def bps(minor: int, points: int) -> int:
    return int(round(minor * points / 10_000))


def apply_defaults(channel: str, gross_minor: int, overrides: dict[str, int | None]) -> dict[str, int]:
    rules = DEFAULT_RULES.get(channel, DEFAULT_RULES[Channel.SHOPIFY.value])
    commission = overrides.get("platform_commission")
    shipping = overrides.get("shipping_fee")
    voucher = overrides.get("seller_voucher_subsidy")
    payment = overrides.get("payment_fee")
    tax = overrides.get("withholding_tax")
    return {
        "gross": gross_minor,
        "platform_commission": commission if commission is not None else bps(gross_minor, rules.commission_bps),
        "shipping_fee": shipping if shipping is not None else rules.shipping_minor,
        "seller_voucher_subsidy": voucher if voucher is not None else 0,
        "payment_fee": payment
        if payment is not None
        else bps(gross_minor, rules.payment_fee_bps) + rules.payment_fee_fixed_minor,
        "withholding_tax": tax if tax is not None else bps(gross_minor, rules.withholding_bps),
    }
