"""Apply a daily spend tick onto a pacing machine and emit a ledger payload."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

from liftline.pacing.flight import FlightWindow
from liftline.pacing.machine import PacingMachine
from liftline.types import EventType


@dataclass(frozen=True, slots=True)
class PacingTick:
    campaign_id: str
    day_index: int
    spend_minor: int
    state: str
    even_pace_minor: int
    spent_minor: int
    skipped: bool = False
    skip_reason: str | None = None

    def as_event_payload(self) -> dict[str, object]:
        return {
            "event_type": EventType.PACING_TICK.value,
            "campaign_id": self.campaign_id,
            "day_index": self.day_index,
            "spend_minor": self.spend_minor,
            "state": self.state,
            "even_pace_minor": self.even_pace_minor,
            "spent_minor": self.spent_minor,
            "skipped": self.skipped,
            "skip_reason": self.skip_reason,
        }


def apply_tick(
    machine: PacingMachine,
    spend_minor: int,
    *,
    as_of: date | datetime | str | None = None,
    flight: FlightWindow | None = None,
) -> PacingTick:
    if flight is not None:
        if as_of is None:
            raise ValueError("as_of is required when a flight window is set")
        if not flight.contains(as_of):
            return PacingTick(
                campaign_id=machine.plan.campaign_id,
                day_index=machine.plan.day_index,
                spend_minor=0,
                state=machine.state.value,
                even_pace_minor=machine.plan.even_pace_line(),
                spent_minor=machine.plan.spent_minor,
                skipped=True,
                skip_reason="outside_flight",
            )
    machine.advance_day()
    state = machine.tick_spend(spend_minor)
    return PacingTick(
        campaign_id=machine.plan.campaign_id,
        day_index=machine.plan.day_index,
        spend_minor=spend_minor,
        state=state.value,
        even_pace_minor=machine.plan.even_pace_line(),
        spent_minor=machine.plan.spent_minor,
    )
