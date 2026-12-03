"""Meta Ads insights parser. Walks nested actions[] / action_values[], not a json.loads wrapper."""

from __future__ import annotations

import re
from typing import Any

from liftline.money import parse_major
from liftline.parsers.common import ParseResult, ParserState, require_list, require_mapping
from liftline.types import Channel

_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class MetaInsightsParser:
    source = Channel.META.value

    def parse(self, payload: Any) -> ParseResult:
        result = ParseResult()
        state = ParserState.INIT
        result.states_visited.append(state.value)

        root = require_mapping(payload, "$")
        state = ParserState.ENVELOPE
        result.states_visited.append(state.value)

        data = require_list(root.get("data"), "$.data")
        paging = root.get("paging") or {}
        if isinstance(paging, dict):
            cursors = paging.get("cursors") or {}
            if isinstance(cursors, dict):
                after = cursors.get("after")
                if isinstance(after, str) and after:
                    result.next_cursor = after

        state = ParserState.PAGE
        result.states_visited.append(state.value)

        for index, row in enumerate(data):
            path = f"$.data[{index}]"
            if not isinstance(row, dict):
                result.quarantine_row(
                    self.source, "row_not_object", path, {"value": row}, ParserState.ROW
                )
                continue
            state = ParserState.ROW
            parsed = self._parse_row(row, path, result)
            if parsed is None:
                continue
            result.accepted.append(parsed)

        state = ParserState.DONE
        result.states_visited.append(state.value)
        return result

    def _parse_row(self, row: dict[str, Any], path: str, result: ParseResult) -> dict[str, Any] | None:
        campaign_id = row.get("campaign_id") or row.get("campaign_id".upper())
        ad_id = row.get("ad_id")
        date_start = row.get("date_start")
        spend_raw = row.get("spend")
        if not campaign_id or not date_start or spend_raw is None:
            result.quarantine_row(
                self.source,
                "missing_campaign_date_or_spend",
                path,
                row,
                ParserState.ROW,
            )
            return None
        if not _ISO_DATE.match(str(date_start)):
            result.quarantine_row(
                self.source, "bad_date_start", path, row, ParserState.ROW
            )
            return None
        try:
            spend = parse_major(spend_raw, "SGD")
        except (TypeError, ValueError):
            result.quarantine_row(self.source, "bad_spend", path, row, ParserState.ROW)
            return None

        impressions = _as_int(row.get("impressions"), 0)
        clicks = _as_int(row.get("clicks"), 0)
        reach = _as_int(row.get("reach"), 0)
        frequency = _as_float(row.get("frequency"), 0.0)

        actions = self._index_pairs(row.get("actions"), f"{path}.actions", result)
        action_values = self._index_pairs(
            row.get("action_values"), f"{path}.action_values", result
        )
        purchases = _as_int(actions.get("purchase") or actions.get("omni_purchase"), 0)
        purchase_value = parse_major(
            action_values.get("purchase") or action_values.get("omni_purchase") or 0,
            "SGD",
        )

        return {
            "channel": self.source,
            "external_id": f"{campaign_id}:{ad_id or 'campaign'}:{date_start}",
            "campaign_id": str(campaign_id),
            "ad_id": str(ad_id) if ad_id else None,
            "date": str(date_start),
            "spend_minor": spend.minor,
            "currency": spend.currency,
            "impressions": impressions,
            "clicks": clicks,
            "reach": reach,
            "frequency": frequency,
            "purchases": purchases,
            "purchase_value_minor": purchase_value.minor,
            "actions": actions,
            "action_values": action_values,
        }

    def _index_pairs(
        self, raw: Any, path: str, result: ParseResult
    ) -> dict[str, str]:
        indexed: dict[str, str] = {}
        if raw is None:
            return indexed
        if not isinstance(raw, list):
            result.quarantine_row(
                self.source, "nested_not_array", path, {"value": raw}, ParserState.NESTED
            )
            return indexed
        for i, item in enumerate(raw):
            item_path = f"{path}[{i}]"
            if not isinstance(item, dict):
                result.quarantine_row(
                    self.source, "action_not_object", item_path, {"value": item}, ParserState.NESTED
                )
                continue
            action_type = item.get("action_type")
            value = item.get("value")
            if not action_type or value is None:
                result.quarantine_row(
                    self.source, "action_missing_type_or_value", item_path, item, ParserState.NESTED
                )
                continue
            indexed[str(action_type)] = str(value)
        return indexed


def _as_int(value: Any, default: int) -> int:
    if value is None or value == "":
        return default
    try:
        return int(float(str(value).replace(",", "")))
    except (TypeError, ValueError):
        return default


def _as_float(value: Any, default: float) -> float:
    if value is None or value == "":
        return default
    try:
        return float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return default


def parse_meta(payload: Any) -> ParseResult:
    return MetaInsightsParser().parse(payload)
