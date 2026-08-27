"""Geo-lift: treatment vs control geos. No lookup tables."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.incrementality.stats import mean, se_diff


@dataclass(frozen=True, slots=True)
class GeoLiftEstimate:
    lift: float
    relative_lift: float
    se: float
    ci_low: float
    ci_high: float
    treatment_mean: float
    control_mean: float
    n_treatment: int
    n_control: int

    def crosses_zero(self) -> bool:
        return self.ci_low <= 0.0 <= self.ci_high

    def as_dict(self) -> dict[str, float | int | bool]:
        return {
            "lift": round(self.lift, 6),
            "relative_lift": round(self.relative_lift, 6),
            "se": round(self.se, 6),
            "ci_low": round(self.ci_low, 6),
            "ci_high": round(self.ci_high, 6),
            "treatment_mean": round(self.treatment_mean, 6),
            "control_mean": round(self.control_mean, 6),
            "n_treatment": self.n_treatment,
            "n_control": self.n_control,
            "crosses_zero": self.crosses_zero(),
        }


def estimate_geo_lift(treatment: list[float], control: list[float], z: float = 1.96) -> GeoLiftEstimate:
    if not treatment or not control:
        raise ValueError("treatment and control series must be non-empty")
    # Unequal lengths are valid (short control holdout); do not silently truncate.
    mu_t, mu_c = mean(treatment), mean(control)
    lift = mu_t - mu_c
    if mu_c == 0:
        rel = 0.0
    else:
        rel = lift / mu_c
    se = se_diff(treatment, control)
    return GeoLiftEstimate(
        lift=lift,
        relative_lift=rel,
        se=se,
        ci_low=lift - z * se,
        ci_high=lift + z * se,
        treatment_mean=mu_t,
        control_mean=mu_c,
        n_treatment=len(treatment),
        n_control=len(control),
    )
