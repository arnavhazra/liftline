"""CUPED variance reduction: Y_adj = Y - theta * (X - mean(X))."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.incrementality.stats import covariance, mean, variance


@dataclass(frozen=True, slots=True)
class CupedResult:
    theta: float
    raw_mean: float
    adjusted_mean: float
    raw_var: float
    adjusted_var: float
    adjusted: list[float]

    def as_dict(self) -> dict[str, float]:
        return {
            "theta": round(self.theta, 6),
            "raw_mean": round(self.raw_mean, 6),
            "adjusted_mean": round(self.adjusted_mean, 6),
            "raw_var": round(self.raw_var, 6),
            "adjusted_var": round(self.adjusted_var, 6),
        }


def cuped(outcome: list[float], covariate: list[float]) -> CupedResult:
    if len(outcome) != len(covariate) or len(outcome) < 3:
        raise ValueError("CUPED needs aligned series of length >= 3")
    var_x = variance(covariate)
    theta = 0.0 if var_x == 0 else covariance(outcome, covariate) / var_x
    mx = mean(covariate)
    adjusted = [y - theta * (x - mx) for y, x in zip(outcome, covariate, strict=True)]
    return CupedResult(
        theta=theta,
        raw_mean=mean(outcome),
        adjusted_mean=mean(adjusted),
        raw_var=variance(outcome),
        adjusted_var=variance(adjusted),
        adjusted=adjusted,
    )
