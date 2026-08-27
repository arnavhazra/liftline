"""Live connector interfaces. CI uses recorded payloads; nothing hits the network."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from liftline.parsers import ParseResult, parse_lazada, parse_meta, parse_shopee, parse_shopify
from liftline.types import Channel, WorkspaceMode


class ConnectorError(Exception):
    """Live connector refused a call (missing mode, empty recording, etc.)."""


class ChannelConnector(Protocol):
    channel: Channel

    def fetch(self, cursor: str | None = None) -> dict[str, Any]: ...

    def parse(self, payload: dict[str, Any]) -> ParseResult: ...


@dataclass
class RecordedConnector:
    """Playback of a captured dump. `fetch` never opens a socket."""

    channel: Channel
    recording: dict[str, Any]
    mode: WorkspaceMode = WorkspaceMode.LIVE

    def fetch(self, cursor: str | None = None) -> dict[str, Any]:
        if self.mode is WorkspaceMode.DEMO:
            raise ConnectorError("recorded connector is live-mode only; use fixtures in demo")
        if not self.recording:
            raise ConnectorError("empty recording")
        payload = dict(self.recording)
        if cursor is not None:
            payload["_requested_cursor"] = cursor
        return payload

    def parse(self, payload: dict[str, Any]) -> ParseResult:
        if self.channel is Channel.META:
            return parse_meta(payload)
        if self.channel is Channel.SHOPIFY:
            return parse_shopify(payload)
        if self.channel is Channel.SHOPEE:
            return parse_shopee(payload)
        if self.channel is Channel.LAZADA:
            return parse_lazada(payload)
        raise ConnectorError(f"no parser for {self.channel}")
