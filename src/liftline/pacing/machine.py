"""Pacing states: behind, on_track, overspend, exhausted, circuit_open."""

from __future__ import annotations

from dataclasses import dataclass, field

from liftline.pacing.budget import BudgetPlan
from liftline.types import PacingState

# Relative to even-pace line
BEHIND_RATIO = 0.85
OVERSPEND_RATIO = 1.12


ALLOWED: dict[PacingState, frozenset[PacingState]] = {
    PacingState.ON_TRACK: frozenset(
        {
            PacingState.BEHIND,
            PacingState.OVERSPEND,
            PacingState.EXHAUSTED,
            PacingState.CIRCUIT_OPEN,
        }
    ),
    PacingState.BEHIND: frozenset(
        {
            PacingState.ON_TRACK,
            PacingState.OVERSPEND,
            PacingState.EXHAUSTED,
            PacingState.CIRCUIT_OPEN,
        }
    ),
    PacingState.OVERSPEND: frozenset(
        {
            PacingState.ON_TRACK,
            PacingState.BEHIND,
            PacingState.EXHAUSTED,
            PacingState.CIRCUIT_OPEN,
        }
    ),
    PacingState.EXHAUSTED: frozenset({PacingState.CIRCUIT_OPEN, PacingState.ON_TRACK}),
    PacingState.CIRCUIT_OPEN: frozenset({PacingState.ON_TRACK, PacingState.BEHIND}),
}


class IllegalPacingTransition(Exception):
    pass


def classify(plan: BudgetPlan, *, circuit_open: bool = False) -> PacingState:
    """Map spent vs even-pace line onto an explicit state.

    behind: spent/even < 0.85; overspend: spent/even > 1.12; exhausted: spent >= budget.
    """
    if circuit_open:
        return PacingState.CIRCUIT_OPEN
    if plan.spent_minor >= plan.budget_minor:
        return PacingState.EXHAUSTED
    if plan.day_index <= 0:
        return PacingState.ON_TRACK
    even = plan.even_pace_line()
    if even <= 0:
        return PacingState.ON_TRACK
    ratio = _pace_ratio(plan.spent_minor, even)
    if ratio > OVERSPEND_RATIO:
        return PacingState.OVERSPEND
    if ratio < BEHIND_RATIO:
        return PacingState.BEHIND
    return PacingState.ON_TRACK


def _pace_ratio(spent_minor: int, even_minor: int) -> float:
    if even_minor <= 0:
        return 0.0
    return spent_minor / even_minor


@dataclass
class PacingMachine:
    plan: BudgetPlan
    state: PacingState = PacingState.ON_TRACK
    circuit_open: bool = False
    history: list[str] = field(default_factory=list)

    def evaluate(self) -> PacingState:
        target = classify(self.plan, circuit_open=self.circuit_open)
        if target is not self.state:
            if target not in ALLOWED[self.state] and self.state is not target:
                # allow first classification from default on_track
                if not (self.state is PacingState.ON_TRACK and not self.history):
                    if target not in ALLOWED[self.state]:
                        raise IllegalPacingTransition(f"{self.state.value} -> {target.value}")
            self.state = target
        self.history.append(self.state.value)
        return self.state

    def tick_spend(self, amount_minor: int) -> PacingState:
        self.plan.spent_minor += amount_minor
        return self.evaluate()

    def advance_day(self) -> PacingState:
        self.plan.day_index += 1
        return self.evaluate()

    def open_circuit(self) -> PacingState:
        self.circuit_open = True
        return self.evaluate()

    def close_circuit(self) -> PacingState:
        self.circuit_open = False
        return self.evaluate()

    def as_dict(self) -> dict[str, object]:
        return {
            "campaign_id": self.plan.campaign_id,
            "channel": self.plan.channel,
            "state": self.state.value,
            "budget_minor": self.plan.budget_minor,
            "spent_minor": self.plan.spent_minor,
            "remaining_minor": self.plan.remaining(),
            "day_index": self.plan.day_index,
            "period_days": self.plan.period_days,
            "even_pace_minor": self.plan.even_pace_line(),
            "circuit_open": self.circuit_open,
        }
