"""Geo-lift readout. Headline is synthetic-control ATT; mean-diff is diagnostic."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.incrementality.stats import mean, se_diff
from liftline.incrementality.synthetic_control import (
    SyntheticControlFit,
    fit_synthetic_control,
    placebo_se,
)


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
    method: str = "mean_diff"
    p_value: float | None = None
    pre_rmse: float | None = None

    def crosses_zero(self) -> bool:
        if self.p_value is not None and self.method == "synthetic_control":
            # Exact in-space p is at least 1/(1+J). The floor means treated is most extreme.
            floor = 1.0 / max(self.n_control + 1, 1)
            return self.p_value > floor + 1e-9
        return self.ci_low <= 0.0 <= self.ci_high

    def as_dict(self) -> dict[str, float | int | bool | str | None]:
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
            "method": self.method,
            "p_value": None if self.p_value is None else round(self.p_value, 6),
            "pre_rmse": None if self.pre_rmse is None else round(self.pre_rmse, 6),
        }


def estimate_geo_lift(treatment: list[float], control: list[float], z: float = 1.96) -> GeoLiftEstimate:
    """Two-sample mean difference. Diagnostic only; readout uses synthetic_control_lift."""
    if not treatment or not control:
        raise ValueError("treatment and control series must be non-empty")
    mu_t, mu_c = mean(treatment), mean(control)
    lift = mu_t - mu_c
    rel = 0.0 if mu_c == 0 else lift / mu_c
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
        method="mean_diff",
    )


def synthetic_control_lift(
    series: dict[str, list[float]],
    *,
    treated: str,
    donors: list[str],
    pre_end: int,
    z: float = 1.96,
) -> tuple[GeoLiftEstimate, SyntheticControlFit]:
    """Headline geo-lift: donor-pool synthetic control with in-space placebos."""
    fit = fit_synthetic_control(series, treated=treated, donors=donors, pre_end=pre_end)
    se = placebo_se(fit)
    synth_mean = mean(fit.synthetic[fit.pre_end :]) if fit.synthetic[fit.pre_end :] else 0.0
    treat_mean = mean(fit.treated_series[fit.pre_end :]) if fit.treated_series[fit.pre_end :] else 0.0
    estimate = GeoLiftEstimate(
        lift=fit.att,
        relative_lift=fit.relative_att,
        se=se,
        ci_low=fit.att - z * se,
        ci_high=fit.att + z * se,
        treatment_mean=treat_mean,
        control_mean=synth_mean,
        n_treatment=len(fit.treated_series) - fit.pre_end,
        n_control=len(fit.donors),
        method="synthetic_control",
        p_value=fit.p_value,
        pre_rmse=fit.pre_rmse,
    )
    return estimate, fit


def holdout_design(
    control: list[float],
    *,
    n_treatment: int,
    n_control: int,
    target_att: float,
) -> dict[str, float | int | bool]:
    """Is this geo split powered? MDE vs target ATT, plus geos needed at 80% power."""
    from liftline.incrementality.power import geos_for_mde, mde

    estimated = mde(control, n_treatment=n_treatment, n_control=n_control)
    needed = geos_for_mde(control, target_att)
    return {
        "mde": round(estimated, 6),
        "geos_needed": needed,
        "n_treatment": n_treatment,
        "n_control": n_control,
        "target_att": round(target_att, 6),
        "powered": bool(target_att >= estimated),
    }
