"""Holdout power analysis: MDE and geos needed for a geo-lift readout."""

from __future__ import annotations

import math

from liftline.incrementality.stats import stdev


def mde(
    control: list[float],
    *,
    n_treatment: int,
    n_control: int | None = None,
    alpha: float = 0.05,
    power: float = 0.8,
) -> float:
    """Approximate two-sample MDE using the control series as the variance source.

    z_alpha + z_beta times pooled se. Not a lookup table.
    """
    if len(control) < 2:
        raise ValueError("control series too short for a variance estimate")
    n_c = n_control if n_control is not None else len(control)
    if n_treatment < 1 or n_c < 1:
        raise ValueError("need at least one geo per arm")
    sigma = stdev(control)
    z_a = _z(1 - alpha / 2)
    z_b = _z(power)
    se = sigma * math.sqrt(1 / n_treatment + 1 / n_c)
    return (z_a + z_b) * se


def geos_for_mde(
    control: list[float],
    target_mde: float,
    *,
    alpha: float = 0.05,
    power: float = 0.8,
    max_geos: int = 80,
) -> int:
    """Smallest equal-arm geo count whose MDE is at or below `target_mde`."""
    if target_mde <= 0:
        raise ValueError("target_mde must be > 0")
    for n in range(2, max_geos + 1):
        if mde(control, n_treatment=n, n_control=n, alpha=alpha, power=power) <= target_mde:
            return n
    raise ValueError(f"could not hit MDE {target_mde} with {max_geos} geos per arm")


def _z(p: float) -> float:
    """Acklam inverse-normal approximation."""
    if not 0 < p < 1:
        raise ValueError("p must be in (0, 1)")
    a = [
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577509590705e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    ]
    b = [
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    ]
    c = [
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464858e00,
        2.938163982698783e00,
    ]
    d = [
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    ]
    plow = 0.02425
    phigh = 1 - plow
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
        )
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(
            (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5])
            / (((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1))
        )
    q = p - 0.5
    r = q * q
    return (
        (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5])
        * q
        / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    )
