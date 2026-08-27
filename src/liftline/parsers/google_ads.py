"""Google Ads spend ingest. Campaign rows with micros or major units."""

from __future__ import annotations

from typing import Any

from liftline.money import parse_major
from liftline.parsers.common import ParseResult, ParserState, require_list, require_mapping
from liftline.types import Channel


class GoogleAdsSpendParser:
    source = Channel.GOOGLE.value

    def parse(self, payload: Any) -> ParseResult:
        result = ParseResult()
        result.states_visited.append(ParserState.INIT.value)
        if isinstance(payload, list):
            rows = payload
            result.states_visited.append(ParserState.PAGE.value)
        else:
            root = require_mapping(payload, "$")
            result.states_visited.append(ParserState.ENVELOPE.value)
            rows = require_list(root.get("results") or root.get("rows") or root.get("data"), "$.results")
            result.states_visited.append(ParserState.PAGE.value)
        for index, row in enumerate(rows):
            path = f"$.results[{index}]"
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
        campaign = row.get("campaign") if isinstance(row.get("campaign"), dict) else {}
        campaign_id = campaign.get("id") or row.get("campaign_id")
        metrics = row.get("metrics") if isinstance(row.get("metrics"), dict) else row
        segments = row.get("segments") if isinstance(row.get("segments"), dict) else {}
        day = segments.get("date") or row.get("date") or row.get("segments.date")
        micros = metrics.get("cost_micros") or row.get("cost_micros")
        major = metrics.get("cost") or row.get("cost") or row.get("spend")
        if not campaign_id or not day:
            result.quarantine_row(
                self.source, "missing_campaign_or_date", path, row, ParserState.ROW
            )
            return None
        currency = str(row.get("currency") or metrics.get("currency") or "SGD")
        try:
            if micros is not None:
                spend_minor = int(round(int(micros) / 10_000))
            elif major is not None:
                spend_minor = parse_major(major, currency).minor
            else:
                result.quarantine_row(self.source, "missing_cost", path, row, ParserState.ROW)
                return None
        except (TypeError, ValueError):
            result.quarantine_row(self.source, "bad_cost", path, row, ParserState.ROW)
            return None
        return {
            "channel": self.source,
            "external_id": f"{campaign_id}:{day}",
            "campaign_id": str(campaign_id),
            "date": str(day),
            "spend_minor": spend_minor,
            "currency": currency,
            "impressions": int(metrics.get("impressions") or row.get("impressions") or 0),
            "clicks": int(metrics.get("clicks") or row.get("clicks") or 0),
        }


def parse_google_ads(payload: Any) -> ParseResult:
    return GoogleAdsSpendParser().parse(payload)
