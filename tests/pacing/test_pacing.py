from liftline.pacing import BudgetPlan, PacingMachine, apply_tick
from liftline.types import PacingState


def test_even_pace_and_behind_overspend_exhausted():
    plan = BudgetPlan("c-meta", "meta", period_days=10, budget_minor=10_000)
    machine = PacingMachine(plan)
    # Day 1: spend far below even line (1000 expected)
    tick = apply_tick(machine, 100)
    assert tick.state == PacingState.BEHIND.value
    # Catch up then overspend
    for _ in range(3):
        apply_tick(machine, 2500)
    assert machine.state in {PacingState.OVERSPEND, PacingState.EXHAUSTED}
    machine.plan.spent_minor = machine.plan.budget_minor
    machine.evaluate()
    assert machine.state is PacingState.EXHAUSTED


def test_circuit_open_transition():
    plan = BudgetPlan("c-meta", "meta", period_days=5, budget_minor=5000)
    machine = PacingMachine(plan)
    apply_tick(machine, 1000)
    machine.open_circuit()
    assert machine.state is PacingState.CIRCUIT_OPEN
    machine.close_circuit()
    assert machine.state is not PacingState.CIRCUIT_OPEN
