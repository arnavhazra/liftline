"""Small-sample stats without numpy."""

from __future__ import annotations

import math
import random


def mean(xs: list[float]) -> float:
    if not xs:
        return 0.0
    return sum(xs) / len(xs)


def variance(xs: list[float], *, sample: bool = True) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mu = mean(xs)
    denom = n - 1 if sample else n
    return sum((x - mu) ** 2 for x in xs) / denom


def stdev(xs: list[float]) -> float:
    return math.sqrt(variance(xs))


def covariance(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n != len(ys) or n < 2:
        return 0.0
    mx, my = mean(xs), mean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / (n - 1)


def se_diff(a: list[float], b: list[float]) -> float:
    na, nb = len(a), len(b)
    if na < 1 or nb < 1:
        return 0.0
    return math.sqrt(variance(a) / na + variance(b) / nb)


def shuffle_copy(xs: list[float], rng: random.Random) -> list[float]:
    out = list(xs)
    rng.shuffle(out)
    return out
