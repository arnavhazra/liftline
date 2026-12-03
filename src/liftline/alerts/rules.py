"""Deterministic alert rule definitions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class AlertKind(StrEnum):
    SETTLEMENT_MISMATCH = "settlement_mismatch"
    PACING_OVERSPEND = "pacing_overspend"
    LIFT_CI_ZERO = "lift_ci_zero"
    IDENTITY_MERGE_STORM = "identity_merge_storm"
    FEE_RUNG_JUMP = "fee_rung_jump"
    CREATIVE_FATIGUE = "creative_fatigue"


@dataclass(frozen=True, slots=True)
class Alert:
    alert_id: str
    kind: AlertKind
    severity: str
    title: str
    body: str
    deep_link: str
    payload: dict[str, object]

    def as_dict(self) -> dict[str, object]:
        return {
            "alert_id": self.alert_id,
            "kind": self.kind.value,
            "severity": self.severity,
            "title": self.title,
            "body": self.body,
            "deep_link": self.deep_link,
            "payload": self.payload,
        }
