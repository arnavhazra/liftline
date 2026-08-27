"""Creative fatigue: frequency vs CTR decay with a change-point (not a sparkline)."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.alerts.rules import Alert, AlertKind


@dataclass(frozen=True, slots=True)
class FatigueCurve:
    frequencies: list[float]
    ctrs: list[float]
    change_index: int
    pre_slope: float
    post_slope: float

    def as_dict(self) -> dict[str, object]:
        return {
            "frequencies": self.frequencies,
            "ctrs": [round(c, 6) for c in self.ctrs],
            "change_index": self.change_index,
            "pre_slope": round(self.pre_slope, 6),
            "post_slope": round(self.post_slope, 6),
        }


def _slope(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    den = sum((x - mx) ** 2 for x in xs)
    return 0.0 if den == 0 else num / den


def fit_change_point(frequencies: list[float], ctrs: list[float]) -> FatigueCurve:
    if len(frequencies) != len(ctrs) or len(ctrs) < 4:
        raise ValueError("fatigue curve needs aligned series of length >= 4")
    best_i = 2
    best_score = float("inf")
    best_pre = 0.0
    best_post = 0.0
    for i in range(2, len(ctrs) - 1):
        pre_s = _slope(frequencies[:i], ctrs[:i])
        post_s = _slope(frequencies[i:], ctrs[i:])
        # residual SSE
        sse = 0.0
        mpx = sum(frequencies[:i]) / i
        mpy = sum(ctrs[:i]) / i
        for x, y in zip(frequencies[:i], ctrs[:i], strict=True):
            pred = mpy + pre_s * (x - mpx)
            sse += (y - pred) ** 2
        n2 = len(ctrs) - i
        mox = sum(frequencies[i:]) / n2
        moy = sum(ctrs[i:]) / n2
        for x, y in zip(frequencies[i:], ctrs[i:], strict=True):
            pred = moy + post_s * (x - mox)
            sse += (y - pred) ** 2
        if sse < best_score:
            best_score = sse
            best_i = i
            best_pre = pre_s
            best_post = post_s
    return FatigueCurve(
        frequencies=list(frequencies),
        ctrs=list(ctrs),
        change_index=best_i,
        pre_slope=best_pre,
        post_slope=best_post,
    )


def fatigue_alert(curve: FatigueCurve, ad_id: str) -> Alert | None:
    if curve.post_slope < curve.pre_slope and curve.post_slope < -0.002:
        return Alert(
            alert_id=f"fatigue-{ad_id}",
            kind=AlertKind.CREATIVE_FATIGUE,
            severity="low",
            title=f"Creative {ad_id} fatigued",
            body=f"CTR slope changed at frequency index {curve.change_index}.",
            deep_link="/alerts",
            payload=curve.as_dict() | {"ad_id": ad_id},
        )
    return None
