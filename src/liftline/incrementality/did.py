"""Difference-in-differences: (post_t - pre_t) - (post_c - pre_c)."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.incrementality.stats import mean, se_diff


@dataclass(frozen=True, slots=True)
class DidEstimate:
    did: float
    treatment_delta: float
    control_delta: float
    se: float
    ci_low: float
    ci_high: float

    def as_dict(self) -> dict[str, float]:
        return {
            "did": round(self.did, 6),
            "treatment_delta": round(self.treatment_delta, 6),
            "control_delta": round(self.control_delta, 6),
            "se": round(self.se, 6),
            "ci_low": round(self.ci_low, 6),
            "ci_high": round(self.ci_high, 6),
        }


def estimate_did(
    pre_t: list[float],
    post_t: list[float],
    pre_c: list[float],
    post_c: list[float],
    z: float = 1.96,
) -> DidEstimate:
    for name, series in (
        ("pre_t", pre_t),
        ("post_t", post_t),
        ("pre_c", pre_c),
        ("post_c", post_c),
    ):
        if not series:
            raise ValueError(f"{name} empty")
    t_delta = mean(post_t) - mean(pre_t)
    c_delta = mean(post_c) - mean(pre_c)
    did = t_delta - c_delta
    # Approximate SE on the four-group difference of means
    se = (
        se_diff(post_t, pre_t) ** 2 + se_diff(post_c, pre_c) ** 2
    ) ** 0.5
    return DidEstimate(
        did=did,
        treatment_delta=t_delta,
        control_delta=c_delta,
        se=se,
        ci_low=did - z * se,
        ci_high=did + z * se,
    )
