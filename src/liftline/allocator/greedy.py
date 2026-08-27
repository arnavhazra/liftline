"""Greedy reallocation + repair. Not an NLP package."""

from __future__ import annotations

from dataclasses import dataclass

from liftline.allocator.constraints import ChannelPoint, Constraints


@dataclass
class Allocation:
    mix: dict[str, int]
    total: int
    notes: list[str]


def _score(point: ChannelPoint) -> float:
    """Higher is better: incremental per dollar, with ROAS as a tie-break."""
    if point.spend_minor <= 0:
        return 0.0
    return (point.incremental_minor / point.spend_minor) + 0.01 * point.roas


def greedy_allocate(points: list[ChannelPoint], constraints: Constraints) -> Allocation:
    channels = [p.channel for p in points]
    mix = {ch: constraints.min_minor(ch) for ch in channels}
    notes: list[str] = []
    remaining = constraints.total_budget_minor - sum(mix.values())
    if remaining < 0:
        # Repair: scale mins down proportionally
        total_min = sum(mix.values()) or 1
        mix = {
            ch: int(constraints.total_budget_minor * mix[ch] / total_min) for ch in channels
        }
        remaining = constraints.total_budget_minor - sum(mix.values())
        notes.append("scaled_min_shares_to_fit_budget")

    ranked = sorted(points, key=_score, reverse=True)
    step = max(1, constraints.total_budget_minor // 100)
    while remaining > 0:
        progressed = False
        for point in ranked:
            if remaining <= 0:
                break
            cap = constraints.max_minor(point.channel)
            room = cap - mix[point.channel]
            if room <= 0:
                continue
            if point.roas < constraints.min_roas and mix[point.channel] >= constraints.min_minor(
                point.channel
            ):
                notes.append(f"roas_floor_blocked:{point.channel}")
                continue
            if point.incremental_cac > constraints.max_incremental_cac:
                notes.append(f"cac_floor_blocked:{point.channel}")
                continue
            take = min(step, room, remaining)
            mix[point.channel] += take
            remaining -= take
            progressed = True
        if not progressed:
            # dump leftover onto highest-score channel under max
            for point in ranked:
                room = constraints.max_minor(point.channel) - mix[point.channel]
                if room > 0:
                    take = min(room, remaining)
                    mix[point.channel] += take
                    remaining -= take
                    notes.append("repaired_leftover")
                    break
            break
    drift = constraints.total_budget_minor - sum(mix.values())
    if drift:
        # pin remainder on first channel with room
        for ch in channels:
            room = constraints.max_minor(ch) - mix[ch]
            if room > 0:
                add = min(room, drift) if drift > 0 else max(-mix[ch], drift)
                mix[ch] += add
                notes.append("repaired_rounding")
                break
    return Allocation(mix=mix, total=sum(mix.values()), notes=sorted(set(notes)))
