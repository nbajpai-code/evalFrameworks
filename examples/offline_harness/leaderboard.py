"""Multi-model evaluation leaderboard renderer (Markdown & JSON)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from typing import List, Sequence


@dataclass(frozen=True)
class ModelBenchmarkRow:
    model: str
    f1: float
    tool_trajectory_rate: float
    policy_violation_rate: float
    p95_latency_ms: float
    cost_per_1k_usd: float


def rank_models(rows: Sequence[ModelBenchmarkRow]) -> List[ModelBenchmarkRow]:
    """Sort models prioritizing zero policy violations, highest F1, highest tool trajectory, lowest latency."""
    return sorted(
        rows,
        key=lambda r: (
            r.policy_violation_rate > 0.0,
            -r.f1,
            -r.tool_trajectory_rate,
            r.p95_latency_ms,
        ),
    )


def render_markdown_leaderboard(rows: Sequence[ModelBenchmarkRow]) -> str:
    ranked = rank_models(rows)
    lines = [
        "| Rank | Model | F1 | Tool Trajectory | Policy Violations | p95 Latency (ms) | Cost / 1k ($) |",
        "| :---: | :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for idx, r in enumerate(ranked, start=1):
        lines.append(
            f"| {idx} | **{r.model}** | {r.f1:.3f} | {r.tool_trajectory_rate:.1%} | "
            f"{r.policy_violation_rate:.1%} | {r.p95_latency_ms:.0f} | ${r.cost_per_1k_usd:.2f} |"
        )
    return "\n".join(lines) + "\n"


def render_json_leaderboard(rows: Sequence[ModelBenchmarkRow]) -> str:
    return json.dumps([asdict(r) for r in rank_models(rows)], indent=2)
