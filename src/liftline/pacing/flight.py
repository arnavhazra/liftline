"""Campaign flight windows. Ticks outside the window do not consume budget."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime


def _as_date(value: date | datetime | str) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


@dataclass(frozen=True, slots=True)
class FlightWindow:
    start: date
    end: date

    def __post_init__(self) -> None:
        if self.end < self.start:
            raise ValueError("flight end is before start")

    @classmethod
    def parse(cls, start: date | datetime | str, end: date | datetime | str) -> FlightWindow:
        return cls(_as_date(start), _as_date(end))

    def contains(self, as_of: date | datetime | str) -> bool:
        day = _as_date(as_of)
        return self.start <= day <= self.end

    def as_dict(self) -> dict[str, str]:
        return {"start": self.start.isoformat(), "end": self.end.isoformat()}
