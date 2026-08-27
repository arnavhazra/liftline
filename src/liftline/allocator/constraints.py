"""Allocation constraints: min/max share, ROAS / incremental-CAC floors, remaining budget."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ChannelPoint:
    channel: str
    spend_minor: int
    revenue_minor: int
    incremental_minor: int

    @property
    def roas(self) -> float:
        if self.spend_minor <= 0:
            return 0.0
        return self.revenue_minor / self.spend_minor

    @property
    def incremental_cac(self) -> float:
        if self.incremental_minor <= 0:
            return float("inf")
        return self.spend_minor / self.incremental_minor


@dataclass
class Constraints:
    total_budget_minor: int
    min_share: dict[str, float] = field(default_factory=dict)
    max_share: dict[str, float] = field(default_factory=dict)
    min_roas: float = 0.0
    max_incremental_cac: float = float("inf")

    def min_minor(self, channel: str) -> int:
        return int(round(self.total_budget_minor * self.min_share.get(channel, 0.0)))

    def max_minor(self, channel: str) -> int:
        return int(round(self.total_budget_minor * self.max_share.get(channel, 1.0)))
