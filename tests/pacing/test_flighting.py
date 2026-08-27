from datetime import date

import pytest

from liftline.pacing import BudgetPlan, FlightWindow, PacingMachine, apply_tick


def test_pre_flight_tick_skips_spend_and_does_not_advance_day():
    plan = BudgetPlan("c-meta", "meta", period_days=10, budget_minor=10_000)
    machine = PacingMachine(plan)
    flight = FlightWindow.parse("2026-07-10", "2026-07-20")
    tick = apply_tick(machine, 2_000, as_of="2026-07-01", flight=flight)
    assert tick.skipped is True
    assert tick.skip_reason == "outside_flight"
    assert tick.spend_minor == 0
    assert tick.spent_minor == 0
    assert machine.plan.spent_minor == 0
    assert machine.plan.day_index == 0


def test_mid_flight_tick_applies_spend():
    plan = BudgetPlan("c-meta", "meta", period_days=10, budget_minor=10_000)
    machine = PacingMachine(plan)
    flight = FlightWindow(start=date(2026, 7, 10), end=date(2026, 7, 20))
    tick = apply_tick(machine, 2_000, as_of=date(2026, 7, 15), flight=flight)
    assert tick.skipped is False
    assert tick.spend_minor == 2_000
    assert machine.plan.spent_minor == 2_000
    assert machine.plan.day_index == 1
    assert flight.contains("2026-07-10")
    assert flight.contains("2026-07-20")
    assert not flight.contains("2026-07-21")


def test_post_flight_and_missing_as_of():
    plan = BudgetPlan("c-meta", "meta", period_days=10, budget_minor=10_000)
    machine = PacingMachine(plan)
    flight = FlightWindow.parse("2026-07-10", "2026-07-20")
    apply_tick(machine, 500, as_of="2026-07-12", flight=flight)
    skipped = apply_tick(machine, 500, as_of="2026-07-22", flight=flight)
    assert skipped.skipped is True
    assert machine.plan.spent_minor == 500
    assert machine.plan.day_index == 1
    with pytest.raises(ValueError, match="as_of"):
        apply_tick(machine, 100, flight=flight)
    with pytest.raises(ValueError, match="before start"):
        FlightWindow.parse("2026-07-20", "2026-07-10")
