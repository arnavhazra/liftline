"""Probabilistic match on hashed tokens. Score is evidence overlap, not a lookup table."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MatchEvidence:
    left: str
    right: str
    score: float
    reasons: tuple[str, ...]


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    union = a | b
    if not union:
        return 0.0
    return len(a & b) / len(union)


def match_records(
    left_tokens: set[str],
    right_tokens: set[str],
    *,
    shared_order: str | None = None,
    shared_geo: str | None = None,
) -> MatchEvidence:
    reasons: list[str] = []
    score = jaccard(left_tokens, right_tokens)
    overlap = left_tokens & right_tokens
    if overlap:
        reasons.append(f"shared_tokens:{len(overlap)}")
        score = min(1.0, score + 0.25 * len(overlap))
    if shared_order:
        reasons.append("shared_order")
        score = min(1.0, score + 0.35)
    if shared_geo:
        reasons.append(f"geo:{shared_geo}")
        score = min(1.0, score + 0.05)
    return MatchEvidence(
        left="|".join(sorted(left_tokens)),
        right="|".join(sorted(right_tokens)),
        score=round(score, 4),
        reasons=tuple(reasons),
    )


def should_link(evidence: MatchEvidence, threshold: float = 0.45) -> bool:
    return evidence.score >= threshold
