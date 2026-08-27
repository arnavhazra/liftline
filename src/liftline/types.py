"""Shared enumerations and workspace identifiers."""

from __future__ import annotations

from enum import StrEnum


class Channel(StrEnum):
    META = "meta"
    SHOPIFY = "shopify"
    SHOPEE = "shopee"
    LAZADA = "lazada"
    TIKTOK = "tiktok"
    GOOGLE = "google"


class EventType(StrEnum):
    SPEND_POSTED = "SpendPosted"
    ORDER_CAPTURED = "OrderCaptured"
    FEE_ASSESSED = "FeeAssessed"
    PAYOUT_RELEASED = "PayoutReleased"
    IDENTITY_LINKED = "IdentityLinked"
    EXPERIMENT_TRANSITIONED = "ExperimentTransitioned"
    PACING_TICK = "PacingTick"
    ALERT_RAISED = "AlertRaised"
    SCENARIO_EVALUATED = "ScenarioEvaluated"
    RECON_GAP = "ReconGap"


class WorkspaceMode(StrEnum):
    DEMO = "demo"
    LIVE = "live"


class PacingState(StrEnum):
    BEHIND = "behind"
    ON_TRACK = "on_track"
    OVERSPEND = "overspend"
    EXHAUSTED = "exhausted"
    CIRCUIT_OPEN = "circuit_open"


class ExperimentState(StrEnum):
    DRAFT = "draft"
    RUNNING = "running"
    COOLDOWN = "cooldown"
    READOUT = "readout"
