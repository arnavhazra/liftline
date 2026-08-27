"""Apply a daily spend tick onto a pacing machine and emit a ledger payload."""

from __future__ import annotations

from dataclasses import dataclass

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

    def as_event_payload(self) -> dict[str, object]:
        return {
            "event_type": EventType.PACING_TICK.value,
            "campaign_id": self.campaign_id,
            "day_index": self.day_index,
            "spend_minor": self.spend_minor,
            "state": self.state,
            "even_pace_minor": self.even_pace_minor,
            "spent_minor": self.spent_minor,
        }


def apply_tick(machine: PacingMachine, spend_minor: int) -> PacingTick:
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
