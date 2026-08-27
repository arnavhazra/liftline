"""TikTok Ads insights parser. Nested metrics[] plus video view actions."""

from __future__ import annotations

from typing import Any

from liftline.money import parse_major
from liftline.parsers.common import ParseResult, ParserState, require_list, require_mapping
from liftline.types import Channel


class TikTokInsightsParser:
    source = Channel.TIKTOK.value

    def parse(self, payload: Any) -> ParseResult:
        result = ParseResult()
        result.states_visited.append(ParserState.INIT.value)
        root = require_mapping(payload, "$")
        result.states_visited.append(ParserState.ENVELOPE.value)
        data = require_list(root.get("data") or root.get("list"), "$.data")
        result.states_visited.append(ParserState.PAGE.value)
        for index, row in enumerate(data):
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

    def _parse_row(self, row: dict[str, Any], path: str, result: ParseResult) -> dict[str, Any] | None:
        campaign_id = row.get("campaign_id") or row.get("campaign_name")
        stat_time = row.get("stat_time_day") or row.get("date")
        metrics = row.get("metrics") if isinstance(row.get("metrics"), dict) else row
        spend_raw = metrics.get("spend") if isinstance(metrics, dict) else None
        if not campaign_id or not stat_time or spend_raw is None:
            result.quarantine_row(
                self.source, "missing_campaign_date_or_spend", path, row, ParserState.ROW
            )
            return None
        try:
            spend = parse_major(spend_raw, str(metrics.get("currency") or "SGD"))
        except (TypeError, ValueError):
            result.quarantine_row(self.source, "bad_spend", path, row, ParserState.ROW)
            return None
        video_views = 0
        actions = metrics.get("actions") or row.get("actions") or []
        if isinstance(actions, list):
            result.states_visited.append(ParserState.NESTED.value)
            for i, action in enumerate(actions):
                if not isinstance(action, dict):
                    result.quarantine_row(
                        self.source,
                        "action_not_object",
                        f"{path}.actions[{i}]",
                        {"value": action},
                        ParserState.NESTED,
                    )
                    continue
                if action.get("action_type") in {"video_view", "view"}:
                    try:
                        video_views += int(float(action.get("value") or 0))
                    except (TypeError, ValueError):
                        result.quarantine_row(
                            self.source,
                            "bad_action_value",
                            f"{path}.actions[{i}]",
                            action,
                            ParserState.NESTED,
                        )
        return {
            "channel": self.source,
            "external_id": f"{campaign_id}:{stat_time}",
            "campaign_id": str(campaign_id),
            "date": str(stat_time)[:10],
            "spend_minor": spend.minor,
            "currency": spend.currency,
            "impressions": int(float(metrics.get("impressions") or 0)),
            "clicks": int(float(metrics.get("clicks") or 0)),
            "video_views": video_views,
        }


def parse_tiktok(payload: Any) -> ParseResult:
    return TikTokInsightsParser().parse(payload)
