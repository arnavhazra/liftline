"""Shopee Ads insights parser. Distinct from the Shopee settlement payout parser."""

from __future__ import annotations

import re
from typing import Any

from liftline.money import parse_major
from liftline.parsers.common import ParserError, ParseResult, ParserState, require_mapping
from liftline.types import Channel, EventType

_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ShopeeAdsInsightsParser:
    """Walks `response.info_list[]` plus nested `conversion[]`. Emits SpendPosted-shaped rows."""

    source = "shopee_ads"

    def parse(self, payload: Any) -> ParseResult:
        result = ParseResult()
        result.states_visited.append(ParserState.INIT.value)
        root = require_mapping(payload, "$")
        result.states_visited.append(ParserState.ENVELOPE.value)

        code = root.get("code")
        if code not in (0, "0", None, ""):
            raise ParserError(f"shopee ads envelope error: {root.get('message') or code}")
        if root.get("error"):
            raise ParserError(f"shopee ads envelope error: {root.get('error')}")

        response = require_mapping(root.get("response") or root.get("data"), "$.response")
        rows = response.get("info_list") or response.get("report_list") or response.get("list") or []
        if not isinstance(rows, list):
            raise ParserError("$.response.info_list must be an array")
        result.states_visited.append(ParserState.PAGE.value)

        paging = response.get("page_info") or {}
        if isinstance(paging, dict) and paging.get("has_next"):
            cursor = paging.get("next_offset") or paging.get("cursor")
            if cursor is not None:
                result.next_cursor = str(cursor)

        for index, row in enumerate(rows):
            path = f"$.response.info_list[{index}]"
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
        campaign_id = row.get("campaign_id") or row.get("campaignid")
        ad_id = row.get("ad_id") or row.get("adid")
        day = row.get("date") or row.get("stat_date") or row.get("impression_date")
        expense = row.get("expense") or row.get("spend") or row.get("cost")
        if not campaign_id or not day or expense is None:
            result.quarantine_row(
                self.source, "missing_campaign_date_or_spend", path, row, ParserState.ROW
            )
            return None
        if not _ISO.match(str(day)[:10]):
            result.quarantine_row(self.source, "bad_date", path, row, ParserState.ROW)
            return None
        currency = str(row.get("currency") or row.get("cost_currency") or "SGD")
        try:
            spend = parse_major(expense, currency)
        except (TypeError, ValueError):
            result.quarantine_row(self.source, "bad_spend", path, row, ParserState.ROW)
            return None

        conversions = self._index_conversions(row.get("conversion") or row.get("conversions"), path, result)
        purchases = _as_int(conversions.get("web_purchase") or conversions.get("purchase"), 0)
        return {
            "channel": Channel.SHOPEE.value,
            "source": self.source,
            "event_type": EventType.SPEND_POSTED.value,
            "external_id": f"ads:{campaign_id}:{ad_id or 'campaign'}:{str(day)[:10]}",
            "campaign_id": str(campaign_id),
            "ad_id": str(ad_id) if ad_id else None,
            "date": str(day)[:10],
            "spend_minor": spend.minor,
            "currency": spend.currency,
            "impressions": _as_int(row.get("impression") or row.get("impressions"), 0),
            "clicks": _as_int(row.get("click") or row.get("clicks"), 0),
            "purchases": purchases,
            "gmv_minor": parse_major(row.get("gmv") or 0, currency).minor,
            "conversions": conversions,
        }

    def _index_conversions(
        self, raw: Any, path: str, result: ParseResult
    ) -> dict[str, str]:
        indexed: dict[str, str] = {}
        if raw is None:
            return indexed
        if not isinstance(raw, list):
            result.quarantine_row(
                self.source, "conversion_not_array", f"{path}.conversion", {"value": raw}, ParserState.NESTED
            )
            return indexed
        result.states_visited.append(ParserState.NESTED.value)
        for i, item in enumerate(raw):
            item_path = f"{path}.conversion[{i}]"
            if not isinstance(item, dict):
                result.quarantine_row(
                    self.source, "conversion_not_object", item_path, {"value": item}, ParserState.NESTED
                )
                continue
            kind = item.get("conversion_type") or item.get("type")
            value = item.get("conversion") or item.get("value")
            if not kind or value is None:
                result.quarantine_row(
                    self.source, "conversion_missing_type_or_value", item_path, item, ParserState.NESTED
                )
                continue
            indexed[str(kind)] = str(value)
        return indexed


def _as_int(value: Any, default: int) -> int:
    if value is None or value == "":
        return default
    try:
        return int(float(str(value).replace(",", "")))
    except (TypeError, ValueError):
        return default


def parse_shopee_ads(payload: Any) -> ParseResult:
    return ShopeeAdsInsightsParser().parse(payload)
