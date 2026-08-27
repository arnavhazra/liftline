"""Daily ticks vs remaining budget and expected even-pace line."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class BudgetPlan:
    campaign_id: str
    channel: str
    period_days: int
    budget_minor: int
    spent_minor: int = 0
    day_index: int = 0

    def remaining(self) -> int:
        return self.budget_minor - self.spent_minor

    def even_pace_line(self, day_index: int | None = None) -> int:
        """Expected cumulative spend if budget is spread evenly."""
        day = self.day_index if day_index is None else day_index
        if self.period_days <= 0:
            return self.budget_minor
        day = min(max(day, 0), self.period_days)
        return int(round(self.budget_minor * day / self.period_days))

    def expected_today(self) -> int:
        if self.period_days <= 0:
            return 0
        remaining_days = max(1, self.period_days - self.day_index)
        return int(round(self.remaining() / remaining_days))
