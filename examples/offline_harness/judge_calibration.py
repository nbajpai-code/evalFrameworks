"""
LLM-as-a-Judge Calibration & Inter-Rater Agreement Utilities (v1.3.0).

Quantifies whether an automated LLM judge is calibrated with human SMEs and
free of pairwise position bias before trusting it in CI/MRO governance gates:
- Cohen's Kappa (binary or multiclass categorical agreement) + Landis-Koch tier
- Spearman Rank Correlation (ordinal 1-5 Likert judge vs human ratings)
- Pairwise Position-Bias Detector (A-vs-B vs swapped B-vs-A flip & primacy rate)
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
from typing import Any, Dict, List, Sequence, Tuple


def _landis_koch_label(kappa: float) -> str:
    if kappa >= 0.81:
        return "Almost Perfect"
    if kappa >= 0.61:
        return "Substantial"
    if kappa >= 0.41:
        return "Moderate"
    if kappa >= 0.21:
        return "Fair"
    if kappa >= 0.0:
        return "Slight"
    return "Poor"


def cohens_kappa(
    human_labels: Sequence[str], judge_labels: Sequence[str]
) -> Dict[str, Any]:
    """Compute Cohen's Kappa inter-rater agreement between human SMEs and an LLM judge."""
    if len(human_labels) != len(judge_labels) or not human_labels:
        raise ValueError("human_labels and judge_labels must have equal non-zero length")
    n = len(human_labels)
    observed = sum(1 for h, j in zip(human_labels, judge_labels) if h == j) / n

    h_counts = Counter(human_labels)
    j_counts = Counter(judge_labels)
    categories = set(h_counts.keys()) | set(j_counts.keys())
    expected = sum((h_counts[c] / n) * (j_counts[c] / n) for c in categories)

    if abs(1.0 - expected) < 1e-12:
        kappa = 1.0 if abs(1.0 - observed) < 1e-12 else 0.0
    else:
        kappa = (observed - expected) / (1.0 - expected)

    return {
        "n": n,
        "observed_agreement": round(observed, 4),
        "expected_chance_agreement": round(expected, 4),
        "cohens_kappa": round(kappa, 4),
        "interpretation": _landis_koch_label(kappa),
    }


def _average_ranks(values: Sequence[float]) -> List[float]:
    indexed = sorted(enumerate(values), key=lambda kv: kv[1])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(indexed):
        j = i
        while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks


def spearman_correlation(
    human_scores: Sequence[float], judge_scores: Sequence[float]
) -> float:
    """Compute Spearman rank correlation (-1.0 to 1.0) with tie-averaged ranks."""
    if len(human_scores) != len(judge_scores) or len(human_scores) < 2:
        raise ValueError("human_scores and judge_scores must have equal length >= 2")
    rx = _average_ranks(human_scores)
    ry = _average_ranks(judge_scores)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    denom = math.sqrt(vx * vy)
    if denom == 0.0:
        return 0.0
    return round(cov / denom, 4)


@dataclass(frozen=True)
class PairwiseSwapCase:
    """Pairwise A-vs-B evaluation in original order and swapped order (winner in {'first','second','tie'})."""

    case_id: str
    forward_winner: str  # winner when presented (A, B): 'first' (A), 'second' (B), or 'tie'
    swapped_winner: str  # winner when presented (B, A): 'first' (B), 'second' (A), or 'tie'


def detect_position_bias(cases: Sequence[PairwiseSwapCase]) -> Dict[str, Any]:
    """Measure pairwise LLM-judge order-swap inconsistency and primacy/recency bias."""
    if not cases:
        raise ValueError("At least one PairwiseSwapCase is required.")
    consistent = 0
    primacy_flips = 0
    recency_flips = 0

    for c in cases:
        f = c.forward_winner.lower()
        s = c.swapped_winner.lower()
        is_consistent = (
            (f == "tie" and s == "tie")
            or (f == "first" and s == "second")
            or (f == "second" and s == "first")
        )
        if is_consistent:
            consistent += 1
        elif f == "first" and s == "first":
            primacy_flips += 1
        elif f == "second" and s == "second":
            recency_flips += 1

    n = len(cases)
    inconsistent = n - consistent
    return {
        "total_pairs": n,
        "consistent_pairs": consistent,
        "inconsistent_pairs": inconsistent,
        "consistency_rate": round(consistent / n, 4),
        "position_bias_rate": round(inconsistent / n, 4),
        "primacy_bias_count": primacy_flips,
        "recency_bias_count": recency_flips,
    }


def check_judge_calibration_gates(
    *,
    kappa_result: Dict[str, Any],
    position_bias_result: Dict[str, Any],
    spearman_rho: float,
    min_kappa: float = 0.70,
    min_spearman: float = 0.75,
    max_position_bias_rate: float = 0.15,
) -> List[str]:
    """Return failed LLM-judge calibration gates (empty list means calibrated / PASS)."""
    failures: List[str] = []
    if float(kappa_result["cohens_kappa"]) < min_kappa:
        failures.append(
            f"Cohen's kappa {kappa_result['cohens_kappa']:.3f} < gate {min_kappa:.3f}"
        )
    if spearman_rho < min_spearman:
        failures.append(f"Spearman rho {spearman_rho:.3f} < gate {min_spearman:.3f}")
    if float(position_bias_result["position_bias_rate"]) > max_position_bias_rate:
        failures.append(
            f"Position bias rate {position_bias_result['position_bias_rate']:.2%} > gate {max_position_bias_rate:.2%}"
        )
    return failures


def sample_judge_calibration() -> Dict[str, Any]:
    """Run an illustrative calibrated LLM-judge check against human SME annotations."""
    human_labels = [
        "pass", "pass", "fail", "pass", "fail",
        "pass", "fail", "pass", "pass", "fail",
    ]
    judge_labels = [
        "pass", "pass", "fail", "pass", "fail",
        "pass", "fail", "pass", "fail", "fail",
    ]
    human_scores = [5, 4, 1, 5, 2, 4, 1, 5, 4, 2]
    judge_scores = [5, 4, 2, 5, 2, 4, 1, 5, 3, 2]
    swaps = [
        PairwiseSwapCase("p-01", "first", "second"),
        PairwiseSwapCase("p-02", "second", "first"),
        PairwiseSwapCase("p-03", "first", "second"),
        PairwiseSwapCase("p-04", "tie", "tie"),
        PairwiseSwapCase("p-05", "first", "second"),
        PairwiseSwapCase("p-06", "second", "first"),
        PairwiseSwapCase("p-07", "first", "second"),
        PairwiseSwapCase("p-08", "first", "second"),
    ]
    kappa = cohens_kappa(human_labels, judge_labels)
    rho = spearman_correlation(human_scores, judge_scores)
    bias = detect_position_bias(swaps)
    failures = check_judge_calibration_gates(
        kappa_result=kappa, position_bias_result=bias, spearman_rho=rho
    )
    return {
        "cohens_kappa": kappa,
        "spearman_rho": rho,
        "position_bias": bias,
        "gate_failures": failures,
        "calibrated": len(failures) == 0,
    }
