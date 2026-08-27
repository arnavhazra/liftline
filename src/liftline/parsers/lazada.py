"""Lazada mixed settlement rows: fees in separate columns and currencies."""

from __future__ import annotations

import csv
import io
from typing import Any

from liftline.money import parse_major
from liftline.parsers.common import ParseResult, ParserState, require_mapping
from liftline.types import Channel

FEE_COLUMNS = (
    ("commission", "platform_commission_minor"),
    ("shipping_fee", "shipping_minor"),
    ("seller_voucher", "voucher_minor"),
    ("payment_fee", "payment_fee_minor"),
    ("withholding_tax", "withholding_minor"),
)


class LazadaSettlementParser:
    source = Channel.LAZADA.value

    def parse(self, payload: Any) -> ParseResult:
        result = ParseResult()
        result.states_visited.append(ParserState.INIT.value)

        if isinstance(payload, str):
            return self._parse_csv(payload, result)

        root = require_mapping(payload, "$")
        result.states_visited.append(ParserState.ENVELOPE.value)
        rows = root.get("data") or root.get("settlement_rows") or root.get("rows") or []
        if not isinstance(rows, list):
            result.quarantine_row(
                self.source, "rows_not_array", "$.data", root, ParserState.PAGE
            )
            result.states_visited.append(ParserState.DONE.value)
            return result
        result.states_visited.append(ParserState.PAGE.value)
        for index, row in enumerate(rows):
            path = f"$.data[{index}]"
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

    def _parse_csv(self, text: str, result: ParseResult) -> ParseResult:
        result.states_visited.append(ParserState.ENVELOPE.value)
        reader = csv.DictReader(io.StringIO(text))
        result.states_visited.append(ParserState.PAGE.value)
        for index, row in enumerate(reader):
            path = f"csv[{index}]"
            parsed = self._parse_row(dict(row), path, result)
            if parsed is not None:
                result.accepted.append(parsed)
        result.states_visited.append(ParserState.DONE.value)
        return result

    def _parse_row(self, row: dict[str, Any], path: str, result: ParseResult) -> dict[str, Any] | None:
        order_id = row.get("order_id") or row.get("orderId") or row.get("trade_order_id")
        if not order_id:
            result.quarantine_row(self.source, "missing_order_id", path, row, ParserState.ROW)
            return None
        currency = str(row.get("currency") or row.get("settlement_currency") or "SGD")
        fee_currency = str(row.get("fee_currency") or currency)
        try:
            gross = parse_major(row.get("gross") or row.get("item_price") or 0, currency)
        except (TypeError, ValueError):
            result.quarantine_row(self.source, "bad_gross", path, row, ParserState.ROW)
            return None

        fees: dict[str, int] = {}
        for col, key in FEE_COLUMNS:
            raw = row.get(col) or row.get(col.upper()) or 0
            try:
                money = parse_major(raw, fee_currency)
                if fee_currency != currency:
                    money = money.convert(currency)
                fees[key] = money.minor
            except (TypeError, ValueError):
                result.quarantine_row(
                    self.source, f"bad_fee_{col}", path, row, ParserState.NESTED
                )
                fees[key] = 0

        payout_raw = row.get("net_payout") or row.get("payout") or row.get("settlement_amount")
        payout_minor: int | None
        if payout_raw in (None, ""):
            payout_minor = None
        else:
            try:
                payout_minor = parse_major(payout_raw, currency).minor
            except (TypeError, ValueError):
                result.quarantine_row(self.source, "bad_payout", path, row, ParserState.ROW)
                payout_minor = None

        return {
            "channel": self.source,
            "external_id": str(order_id),
            "order_id": str(order_id),
            "currency": currency,
            "gross_minor": gross.minor,
            "payout_minor": payout_minor,
            "geo": str(row.get("country") or row.get("geo") or "SG"),
            "payout_date": str(row.get("payout_date") or row.get("transaction_date") or ""),
            "order_date": str(row.get("order_date") or "")[:10] or None,
            "buyer_hash": row.get("buyer_hash") or row.get("customer_hash"),
            **fees,
        }


def parse_lazada(payload: Any) -> ParseResult:
    return LazadaSettlementParser().parse(payload)
