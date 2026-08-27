"""Donor-pool synthetic control. Weights are a simplex; no lookup tables."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.incrementality.stats import mean, stdev


@dataclass(frozen=True, slots=True)
class PlaceboResult:
    geo: str
    att: float
    pre_rmse: float

    def as_dict(self) -> dict[str, float | str]:
        return {"geo": self.geo, "att": round(self.att, 6), "pre_rmse": round(self.pre_rmse, 6)}


@dataclass(frozen=True, slots=True)
class SyntheticControlFit:
    treated: str
    donors: tuple[str, ...]
    weights: dict[str, float]
    att: float
    relative_att: float
    pre_rmse: float
    synthetic: list[float]
    treated_series: list[float]
    gap: list[float]
    pre_end: int
    placebos: tuple[PlaceboResult, ...]
    p_value: float

    def as_dict(self) -> dict[str, object]:
        return {
            "treated": self.treated,
            "donors": list(self.donors),
            "weights": {k: round(v, 6) for k, v in self.weights.items()},
            "att": round(self.att, 6),
            "relative_att": round(self.relative_att, 6),
            "pre_rmse": round(self.pre_rmse, 6),
            "synthetic": [round(v, 6) for v in self.synthetic],
            "treated_series": [round(v, 6) for v in self.treated_series],
            "gap": [round(v, 6) for v in self.gap],
            "pre_end": self.pre_end,
            "placebos": [p.as_dict() for p in self.placebos],
            "p_value": round(self.p_value, 6),
        }


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=True))


def _solve_linear(matrix: list[list[float]], rhs: list[float]) -> list[float]:
    n = len(rhs)
    aug = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-12:
            aug[pivot][col] = 1e-12
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
        scale = aug[col][col]
        for j in range(col, n + 1):
            aug[col][j] /= scale
        for row in range(n):
            if row == col:
                continue
            factor = aug[row][col]
            for j in range(col, n + 1):
                aug[row][j] -= factor * aug[col][j]
    return [aug[i][n] for i in range(n)]


def project_simplex(values: list[float]) -> list[float]:
    """Euclidean projection onto {w >= 0, sum w = 1} (Duchi et al.)."""
    n = len(values)
    if n == 0:
        return []
    ordered = sorted(values, reverse=True)
    total = 0.0
    theta = ordered[0] - 1.0
    for j, value in enumerate(ordered, start=1):
        total += value
        candidate = (total - 1.0) / j
        if value - candidate > 0:
            theta = candidate
    return [max(v - theta, 0.0) for v in values]


def _ridge_then_simplex(design: list[list[float]], target: list[float], ridge: float) -> list[float]:
    periods = len(target)
    donors = len(design[0]) if design else 0
    if donors == 0 or periods == 0:
        return []
    gram = [[0.0] * donors for _ in range(donors)]
    projected = [0.0] * donors
    for t in range(periods):
        row = design[t]
        for i in range(donors):
            projected[i] += row[i] * target[t]
            for j in range(donors):
                gram[i][j] += row[i] * row[j]
    for i in range(donors):
        gram[i][i] += ridge
    raw = _solve_linear(gram, projected)
    weights = project_simplex(raw)
    # A few projected-gradient steps so the simplex point actually fits pre-period.
    rate = 0.08
    for _ in range(80):
        synth = [_dot(design[t], weights) for t in range(periods)]
        resid = [target[t] - synth[t] for t in range(periods)]
        grad = [0.0] * donors
        for j in range(donors):
            grad[j] = -2.0 * sum(resid[t] * design[t][j] for t in range(periods)) / periods
            grad[j] += 2.0 * ridge * weights[j]
        weights = project_simplex([weights[j] - rate * grad[j] for j in range(donors)])
    return weights


def _fit_weights(
    donor_pre: list[list[float]], treated_pre: list[float], *, ridge: float
) -> list[float]:
    # donor_pre: J series of length T0 → design is T0 x J
    if not donor_pre:
        raise ValueError("donor pool is empty")
    periods = len(treated_pre)
    design = [[series[t] for series in donor_pre] for t in range(periods)]
    return _ridge_then_simplex(design, treated_pre, ridge)


def _synthesize(donor_series: list[list[float]], weights: list[float]) -> list[float]:
    length = len(donor_series[0])
    return [sum(weights[j] * donor_series[j][t] for j in range(len(weights))) for t in range(length)]


def _rmse(left: list[float], right: list[float]) -> float:
    if not left:
        return 0.0
    return (sum((a - b) ** 2 for a, b in zip(left, right, strict=True)) / len(left)) ** 0.5


def _att(treated: list[float], synthetic: list[float], pre_end: int) -> float:
    post_t = treated[pre_end:]
    post_s = synthetic[pre_end:]
    if not post_t:
        return 0.0
    return mean(post_t) - mean(post_s)


def fit_synthetic_control(
    series: dict[str, list[float]],
    *,
    treated: str,
    donors: list[str],
    pre_end: int,
    ridge: float = 1e-3,
    placebos: bool = True,
) -> SyntheticControlFit:
    if treated not in series:
        raise ValueError(f"treated geo {treated} missing")
    if pre_end < 2:
        raise ValueError("pre-period must have at least two observations")
    treated_y = list(series[treated])
    length = len(treated_y)
    if any(len(series[g]) != length for g in donors):
        raise ValueError("all geo series must be the same length")
    if not donors:
        raise ValueError("need at least one donor")
    donor_full = [list(series[g]) for g in donors]
    donor_pre = [row[:pre_end] for row in donor_full]
    weights = _fit_weights(donor_pre, treated_y[:pre_end], ridge=ridge)
    synthetic = _synthesize(donor_full, weights)
    gap = [t - s for t, s in zip(treated_y, synthetic, strict=True)]
    att = _att(treated_y, synthetic, pre_end)
    pre_mean = mean(treated_y[:pre_end])
    relative = 0.0 if pre_mean == 0 else att / pre_mean
    pre_rmse = _rmse(treated_y[:pre_end], synthetic[:pre_end])
    placebo_rows: list[PlaceboResult] = []
    if placebos and len(donors) >= 2:
        for fake in donors:
            rest = [g for g in donors if g != fake]
            nested = fit_synthetic_control(
                series,
                treated=fake,
                donors=rest,
                pre_end=pre_end,
                ridge=ridge,
                placebos=False,
            )
            placebo_rows.append(PlaceboResult(geo=fake, att=nested.att, pre_rmse=nested.pre_rmse))
    extreme = sum(1 for p in placebo_rows if abs(p.att) >= abs(att) - 1e-12)
    p_value = (1.0 + extreme) / (1.0 + len(placebo_rows)) if placebo_rows else 1.0
    return SyntheticControlFit(
        treated=treated,
        donors=tuple(donors),
        weights={geo: w for geo, w in zip(donors, weights, strict=True)},
        att=att,
        relative_att=relative,
        pre_rmse=pre_rmse,
        synthetic=synthetic,
        treated_series=treated_y,
        gap=gap,
        pre_end=pre_end,
        placebos=tuple(placebo_rows),
        p_value=p_value,
    )


def placebo_se(fit: SyntheticControlFit) -> float:
    if len(fit.placebos) < 2:
        return abs(fit.pre_rmse)
    return stdev([p.att for p in fit.placebos])
