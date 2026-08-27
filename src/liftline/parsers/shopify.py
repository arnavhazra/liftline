"""Shopify GraphQL-style cursor pages of orders and refunds."""

from __future__ import annotations

from typing import Any

from liftline.money import parse_major
from liftline.parsers.common import ParseResult, ParserState, require_list, require_mapping
from liftline.types import Channel


class ShopifyOrdersParser:
    source = Channel.SHOPIFY.value

    def parse(self, payload: Any) -> ParseResult:
        result = ParseResult()
        result.states_visited.append(ParserState.INIT.value)
        root = require_mapping(payload, "$")
        result.states_visited.append(ParserState.ENVELOPE.value)

        data = require_mapping(root.get("data"), "$.data")
        orders = require_mapping(data.get("orders"), "$.data.orders")
        edges = require_list(orders.get("edges"), "$.data.orders.edges")
        page_info = orders.get("pageInfo") or {}
        if isinstance(page_info, dict) and page_info.get("hasNextPage"):
            cursor = page_info.get("endCursor")
            if isinstance(cursor, str) and cursor:
                result.next_cursor = cursor
        result.states_visited.append(ParserState.PAGE.value)

        for index, edge in enumerate(edges):
            path = f"$.data.orders.edges[{index}]"
            if not isinstance(edge, dict):
                result.quarantine_row(
                    self.source, "edge_not_object", path, {"value": edge}, ParserState.ROW
                )
                continue
            node = edge.get("node")
            cursor = edge.get("cursor")
            if not isinstance(node, dict):
                result.quarantine_row(
                    self.source, "node_missing", path, edge, ParserState.ROW
                )
                continue
            parsed = self._parse_order(node, f"{path}.node", result, cursor=str(cursor or ""))
            if parsed is not None:
                result.accepted.append(parsed)

        result.states_visited.append(ParserState.DONE.value)
        return result

    def _parse_order(
        self,
        node: dict[str, Any],
        path: str,
        result: ParseResult,
        *,
        cursor: str,
    ) -> dict[str, Any] | None:
        order_id = node.get("id") or node.get("legacyResourceId")
        created = node.get("createdAt") or node.get("processedAt")
        if not order_id or not created:
            result.quarantine_row(self.source, "missing_id_or_created", path, node, ParserState.ROW)
            return None
        price_set = node.get("totalPriceSet") or {}
        shop_money = {}
        if isinstance(price_set, dict):
            shop_money = price_set.get("shopMoney") or price_set.get("presentmentMoney") or {}
        if not isinstance(shop_money, dict) or shop_money.get("amount") is None:
            result.quarantine_row(self.source, "missing_total_price", path, node, ParserState.ROW)
            return None
        currency = str(shop_money.get("currencyCode") or "SGD")
        try:
            gross = parse_major(shop_money["amount"], currency)
        except (TypeError, ValueError):
            result.quarantine_row(self.source, "bad_amount", path, node, ParserState.ROW)
            return None

        refunds_raw = node.get("refunds") or []
        refund_minor = 0
        if not isinstance(refunds_raw, list):
            result.quarantine_row(
                self.source, "refunds_not_array", f"{path}.refunds", node, ParserState.NESTED
            )
            refunds_raw = []
        for ri, refund in enumerate(refunds_raw):
            rpath = f"{path}.refunds[{ri}]"
            if not isinstance(refund, dict):
                result.quarantine_row(
                    self.source, "refund_not_object", rpath, {"value": refund}, ParserState.NESTED
                )
                continue
            total = refund.get("totalRefundedSet") or refund.get("amountSet") or {}
            money = {}
            if isinstance(total, dict):
                money = total.get("shopMoney") or {}
            if isinstance(money, dict) and money.get("amount") is not None:
                try:
                    refund_minor += parse_major(money["amount"], currency).minor
                except (TypeError, ValueError):
                    result.quarantine_row(
                        self.source, "bad_refund_amount", rpath, refund, ParserState.NESTED
                    )

        email_hash = node.get("emailHash") or node.get("customer", {}).get("emailHash")
        phone_hash = node.get("phoneHash") or node.get("customer", {}).get("phoneHash")
        geo = (node.get("shippingAddress") or {}).get("countryCode") or node.get("geo") or "SG"
        if isinstance(node.get("lineItems"), dict):
            line_count = len(node.get("lineItems", {}).get("edges") or [])
        else:
            line_count = int(node.get("lineItemCount") or 0)
        if refund_minor > gross.minor:
            result.quarantine_row(
                self.source, "refund_exceeds_gross", path, node, ParserState.NESTED
            )
        return {
            "channel": self.source,
            "external_id": str(order_id),
            "cursor": cursor,
            "created_at": str(created),
            "gross_minor": gross.minor,
            "refund_minor": refund_minor,
            "net_minor": gross.minor - refund_minor,
            "currency": currency,
            "email_hash": email_hash,
            "phone_hash": phone_hash,
            "geo": str(geo),
            "line_count": line_count,
        }


def parse_shopify(payload: Any) -> ParseResult:
    return ShopifyOrdersParser().parse(payload)
