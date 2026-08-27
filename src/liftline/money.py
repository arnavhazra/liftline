"""Minor-unit money and workspace FX. Amounts never float across rungs."""

from __future__ import annotations

from dataclasses import dataclass

# Units of the reporting currency (SGD) per 1 unit of the named currency.
# Synthetic Harbor rates; not a live feed.
DEFAULT_RATES: dict[str, float] = {
    "SGD": 1.0,
    "MYR": 0.31,
    "THB": 0.039,
    "IDR": 0.000084,
    "PHP": 0.023,
    "VND": 0.000053,
    "USD": 1.34,
    "EUR": 1.48,
}


@dataclass(frozen=True, slots=True)
class Money:
    minor: int
    currency: str

    def __post_init__(self) -> None:
        if not self.currency or len(self.currency) != 3:
            raise ValueError(f"currency must be ISO-3, got {self.currency!r}")
        object.__setattr__(self, "currency", self.currency.upper())

    def major(self) -> float:
        return self.minor / 100.0

    def convert(self, target: str, rates: dict[str, float] | None = None) -> Money:
        table = rates or DEFAULT_RATES
        target = target.upper()
        if self.currency not in table or target not in table:
            raise ValueError(f"missing FX for {self.currency}->{target}")
        if self.currency == target:
            return self
        sgd = self.minor * table[self.currency]
        out = int(round(sgd / table[target]))
        return Money(minor=out, currency=target)

    def __add__(self, other: Money) -> Money:
        if self.currency != other.currency:
            raise ValueError("cannot add mixed currencies; convert first")
        return Money(self.minor + other.minor, self.currency)

    def __sub__(self, other: Money) -> Money:
        if self.currency != other.currency:
            raise ValueError("cannot subtract mixed currencies; convert first")
        return Money(self.minor - other.minor, self.currency)

    def __neg__(self) -> Money:
        return Money(-self.minor, self.currency)


def parse_major(value: str | int | float, currency: str) -> Money:
    if isinstance(value, str):
        value = value.replace(",", "").strip()
        if value == "":
            raise ValueError("empty money string")
        major = float(value)
    else:
        major = float(value)
    return Money(minor=int(round(major * 100)), currency=currency)
