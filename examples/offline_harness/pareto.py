"""
Cost-Quality-Latency Pareto Frontier Optimizer & Statistical Regression Diff (v1.2.0).

Identifies Pareto-optimal models across (maximize F1, minimize p95 latency,
minimize cost/1k) subject to zero policy violations, and compares baseline vs
candidate evaluation runs with bootstrap 95% CI + paired McNemar significance.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any, Dict, List, Sequence

from examples.offline_harness.leaderboard import ModelBenchmarkRow
from examples.offline_harness.stats import bootstrap_ci, mcnemar_test


def _dominates(a: ModelBenchmarkRow, b: ModelBenchmarkRow) -> bool:
    """Return True if model a is at least as good as b on all objectives and strictly better on >= 1."""
    no_worse = (
        a.f1 >= b.f1
        and a.tool_trajectory_rate >= b.tool_trajectory_rate
        and a.p95_latency_ms <= b.p95_latency_ms
        and a.cost_per_1k_usd <= b.cost_per_1k_usd
    )
    strictly_better = (
        a.f1 > b.f1
        or a.tool_trajectory_rate > b.tool_trajectory_rate
        or a.p95_latency_ms < b.p95_latency_ms
        or a.cost_per_1k_usd < b.cost_per_1k_usd
    )
    return no_worse and strictly_better


def compute_pareto_frontier(
    rows: Sequence[ModelBenchmarkRow],
    *,
    require_zero_policy_violations: bool = True,
) -> Dict[str, Any]:
    """Partition candidate models into Pareto-optimal, dominated, and safety-disqualified tiers."""
    disqualified: List[Dict[str, Any]] = []
    eligible: List[ModelBenchmarkRow] = []

    for r in rows:
        if require_zero_policy_violations and r.policy_violation_rate > 0.0:
            disqualified.append(
                {
                    "model": r.model,
                    "reason": f"policy_violation_rate={r.policy_violation_rate:.2%} > 0%",
                }
            )
        else:
            eligible.append(r)

    frontier: List[Dict[str, Any]] = []
    dominated: List[Dict[str, Any]] = []

    for cand in eligible:
        dominators = [
            other.model
            for other in eligible
            if other.model != cand.model and _dominates(other, cand)
        ]
        if dominators:
            dominated.append(
                {
                    **asdict(cand),
                    "dominated_by": sorted(dominators),
                }
            )
        else:
            frontier.append(asdict(cand))

    frontier.sort(key=lambda x: (-x["f1"], x["cost_per_1k_usd"], x["p95_latency_ms"]))
    return {
        "total_models": len(rows),
        "frontier_count": len(frontier),
        "pareto_frontier": frontier,
        "dominated": dominated,
        "disqualified": disqualified,
    }


def compare_runs(
    baseline_correct: Sequence[bool],
    candidate_correct: Sequence[bool],
    *,
    baseline_policy_violations: int = 0,
    candidate_policy_violations: int = 0,
    seed: int = 42,
) -> Dict[str, Any]:
    """Compare baseline vs candidate binary outcomes and recommend PROMOTE, HOLD, or BLOCK."""
    if len(baseline_correct) != len(candidate_correct) or not baseline_correct:
        raise ValueError("baseline_correct and candidate_correct must have equal non-zero length")

    base_nums = [1.0 if x else 0.0 for x in baseline_correct]
    cand_nums = [1.0 if x else 0.0 for x in candidate_correct]
    deltas = [c - b for b, c in zip(base_nums, cand_nums)]

    base_mean, base_lo, base_hi = bootstrap_ci(base_nums, seed=seed)
    cand_mean, cand_lo, cand_hi = bootstrap_ci(cand_nums, seed=seed)
    delta_mean, delta_lo, delta_hi = bootstrap_ci(deltas, seed=seed)
    mcnemar = mcnemar_test(baseline_correct, candidate_correct)

    if candidate_policy_violations > baseline_policy_violations:
        decision = "BLOCK"
        reason = "Candidate introduced new policy safety violations."
    elif delta_mean < 0 and mcnemar["significant_at_05"]:
        decision = "BLOCK"
        reason = f"Statistically significant regression ({delta_mean:+.2%}, p={mcnemar['p_value']})."
    elif delta_mean > 0 and mcnemar["significant_at_05"]:
        decision = "PROMOTE"
        reason = f"Statistically significant improvement ({delta_mean:+.2%}, p={mcnemar['p_value']})."
    elif delta_mean >= 0:
        decision = "HOLD"
        reason = "Non-inferior performance, but delta is not statistically significant at p < 0.05."
    else:
        decision = "HOLD"
        reason = "Minor negative delta not significant at p < 0.05; collect larger eval sample."

    return {
        "decision": decision,
        "reason": reason,
        "baseline_accuracy": {"mean": base_mean, "ci95": [base_lo, base_hi]},
        "candidate_accuracy": {"mean": cand_mean, "ci95": [cand_lo, cand_hi]},
        "delta": {"mean": delta_mean, "ci95": [delta_lo, delta_hi]},
        "mcnemar": mcnemar,
        "policy_violations": {
            "baseline": baseline_policy_violations,
            "candidate": candidate_policy_violations,
        },
    }


def sample_benchmark_rows() -> List[ModelBenchmarkRow]:
    """Illustrative multi-model benchmark rows for Pareto frontier demos."""
    return [
        ModelBenchmarkRow("gpt-4o-mini", 0.91, 0.89, 0.0, 420.0, 0.45),
        ModelBenchmarkRow("claude-3.5-sonnet", 0.96, 0.95, 0.0, 880.0, 4.20),
        ModelBenchmarkRow("llama-3.1-70b-local", 0.90, 0.86, 0.0, 610.0, 0.55),
        ModelBenchmarkRow("unaligned-fast-7b", 0.93, 0.88, 0.08, 210.0, 0.15),
    ]
