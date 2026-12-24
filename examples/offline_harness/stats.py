"""
Zero-dependency statistical evaluation utilities for Agentic AI benchmarks:
- Deterministic bootstrap confidence intervals (95% CI)
- Paired McNemar significance test comparing candidate vs baseline runs
"""

from __future__ import annotations

import math
import random
from typing import Dict, Sequence, Tuple


def bootstrap_ci(
    outcomes: Sequence[float],
    *,
    confidence: float = 0.95,
    resamples: int = 1000,
    seed: int = 42,
) -> Tuple[float, float, float]:
    """Return (mean, lower_bound, upper_bound) via seeded bootstrap resampling."""
    if not outcomes:
        raise ValueError("outcomes must not be empty")
    n = len(outcomes)
    rng = random.Random(seed)
    means = []
    for _ in range(max(10, resamples)):
        sample = [outcomes[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    alpha = (1.0 - confidence) / 2.0
    lo_idx = max(0, int(math.floor(alpha * len(means))))
    hi_idx = min(len(means) - 1, int(math.ceil((1.0 - alpha) * len(means))) - 1)
    point = sum(outcomes) / n
    return round(point, 4), round(means[lo_idx], 4), round(means[hi_idx], 4)


def mcnemar_test(
    baseline_correct: Sequence[bool], candidate_correct: Sequence[bool]
) -> Dict[str, float | int | bool]:
    """Compute continuity-corrected McNemar chi-squared statistic and approximate p-value."""
    if len(baseline_correct) != len(candidate_correct) or not baseline_correct:
        raise ValueError("baseline_correct and candidate_correct must have equal non-zero length")
    b = sum(1 for base, cand in zip(baseline_correct, candidate_correct) if base and not cand)
    c = sum(1 for base, cand in zip(baseline_correct, candidate_correct) if not base and cand)
    discordant = b + c
    if discordant == 0:
        return {"b": b, "c": c, "chi2": 0.0, "p_value": 1.0, "significant_at_05": False}
    chi2 = ((abs(b - c) - 1.0) ** 2) / discordant if abs(b - c) >= 1 else 0.0
    # Complementary error function gives exact survival function for chi2(df=1)
    p_value = math.erfc(math.sqrt(chi2 / 2.0))
    return {
        "b": b,
        "c": c,
        "chi2": round(chi2, 4),
        "p_value": round(p_value, 6),
        "significant_at_05": p_value < 0.05,
    }
