"""Shopee payout parser. HMAC-shaped envelope + payout detail rows."""

from __future__ import annotations

import hashlib
import hmac
import re
from typing import Any

from liftline.money import parse_major
from liftline.parsers.common import ParserError, ParseResult, ParserState, require_mapping
from liftline.types import Channel

_HEX = re.compile(r"^[0-9a-fA-F]{16,}$")


class ShopeePayoutParser:
    source = Channel.SHOPEE.value

    def parse(self, payload: Any, *, hmac_secret: str | None = None) -> ParseResult:
        result = ParseResult()
        result.states_visited.append(ParserState.INIT.value)
        root = require_mapping(payload, "$")
        result.states_visited.append(ParserState.ENVELOPE.value)

        error = root.get("error") or ""
        if error:
            raise ParserError(f"shopee envelope error: {error}")
        request_id = root.get("request_id")
        sign = root.get("sign") or root.get("signature")
        if not request_id:
            raise ParserError("$.request_id required")
        if not isinstance(sign, str) or not _HEX.match(sign):
            result.quarantine_row(
                self.source,
                "hmac_sign_malformed",
                "$.sign",
                {"sign": sign},
                ParserState.ENVELOPE,
            )
        elif hmac_secret:
            expected = hmac.new(
                hmac_secret.encode(), str(request_id).encode(), hashlib.sha256
            ).hexdigest()
            if expected.lower() != sign.lower():
                result.quarantine_row(
                    self.source,
                    "hmac_mismatch",
                    "$.sign",
                    {"sign": sign, "request_id": request_id},
                    ParserState.ENVELOPE,
                )

        response = require_mapping(root.get("response"), "$.response")
        rows = response.get("payout_list") or response.get("escrow_list") or []
        if not isinstance(rows, list):
            raise ParserError("$.response.payout_list must be an array")
        result.states_visited.append(ParserState.PAGE.value)

        for index, row in enumerate(rows):
            path = f"$.response.payout_list[{index}]"
            if not isinstance(row, dict):
                result.quarantine_row(
                    self.source, "row_not_object", path, {"value": row}, ParserState.ROW
                )
                continue
            parsed = self._parse_row(row, path, result)
            if parsed is not None:
                result.accepted.append(parsed)

        result.states_visited.append(ParserState.DONE.value)
        return result

    def _parse_row(self, row: dict[str, Any], path: str, result: ParseResult) -> dict[str, Any] | None:
        order_sn = row.get("order_sn") or row.get("ordersn")
        if not order_sn:
            result.quarantine_row(self.source, "missing_order_sn", path, row, ParserState.ROW)
            return None
        currency = str(row.get("currency") or row.get("payout_currency") or "SGD")
        try:
            escrow = parse_major(row.get("escrow_amount") or row.get("escrow") or 0, currency)
            payout = parse_major(row.get("payout_amount") or row.get("payout") or 0, currency)
            commission = parse_major(
                row.get("commission_fee") or row.get("service_fee") or 0, currency
            )
            shipping = parse_major(
                row.get("actual_shipping_fee") or row.get("shipping_fee") or 0, currency
            )
            voucher = parse_major(
                row.get("voucher_from_seller") or row.get("seller_voucher") or 0, currency
            )
            payment_fee = parse_major(
                row.get("buyer_transaction_fee") or row.get("payment_fee") or 0, currency
            )
        except (TypeError, ValueError):
            result.quarantine_row(self.source, "bad_money_field", path, row, ParserState.ROW)
            return None

        return {
            "channel": self.source,
            "external_id": str(order_sn),
            "order_sn": str(order_sn),
            "currency": currency,
            "escrow_minor": escrow.minor,
            "payout_minor": payout.minor,
            "commission_minor": commission.minor,
            "shipping_minor": shipping.minor,
            "voucher_minor": voucher.minor,
            "payment_fee_minor": payment_fee.minor,
            "geo": str(row.get("region") or row.get("country") or "SG"),
            "payout_date": str(row.get("payout_date") or row.get("escrow_release_date") or ""),
            "order_date": str(row.get("order_date") or "")[:10] or None,
            "buyer_hash": row.get("buyer_user_hash") or row.get("buyer_hash"),
        }


def parse_shopee(payload: Any, *, hmac_secret: str | None = None) -> ParseResult:
    return ShopeePayoutParser().parse(payload, hmac_secret=hmac_secret)
