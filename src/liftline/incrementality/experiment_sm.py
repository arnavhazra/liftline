"""Experiment state machine: draft → running → cooldown → readout."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from liftline.types import ExperimentState

ALLOWED: dict[ExperimentState, frozenset[ExperimentState]] = {
    ExperimentState.DRAFT: frozenset({ExperimentState.RUNNING}),
    ExperimentState.RUNNING: frozenset({ExperimentState.COOLDOWN, ExperimentState.DRAFT}),
    ExperimentState.COOLDOWN: frozenset({ExperimentState.READOUT, ExperimentState.RUNNING}),
    ExperimentState.READOUT: frozenset({ExperimentState.DRAFT}),
}


class IllegalTransition(Exception):
    """State machine rejected the transition."""


@dataclass
class Experiment:
    experiment_id: str
    name: str
    treatment_geos: list[str]
    control_geos: list[str]
    state: ExperimentState = ExperimentState.DRAFT
    history: list[str] = field(default_factory=lambda: [ExperimentState.DRAFT.value])
    metric: str = "net_payout"
    design: dict[str, Any] = field(default_factory=dict)

    def transition(self, target: ExperimentState) -> None:
        if target not in ALLOWED[self.state]:
            raise IllegalTransition(f"{self.state.value} -> {target.value} not allowed")
        self.state = target
        self.history.append(target.value)

    def as_dict(self) -> dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "name": self.name,
            "state": self.state.value,
            "treatment_geos": self.treatment_geos,
            "control_geos": self.control_geos,
            "history": list(self.history),
            "metric": self.metric,
            "design": dict(self.design),
        }
