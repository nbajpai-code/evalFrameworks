"""
Multi-Turn Agent Trajectory & Tool-Argument Grader for evalFrameworks (v1.2.0).

Scores tool-calling agent trajectories using:
- Normalized Levenshtein trajectory similarity (0.0 - 1.0)
- Ordered subsequence milestone coverage (allows extra exploratory calls)
- Required argument key validation per tool call
- Loop / thrashing detection (consecutive duplicate tool+args invocations)
- Forbidden tool guardrail enforcement
- Step budget efficiency
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from typing import Any, Dict, List, Sequence, Tuple


@dataclass(frozen=True)
class ToolCallStep:
    tool: str
    args: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TrajectoryCase:
    case_id: str
    expected_steps: Tuple[str, ...]
    actual_steps: Tuple[ToolCallStep, ...]
    required_args: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    forbidden_tools: Tuple[str, ...] = ()
    max_steps: int = 10


@dataclass(frozen=True)
class TrajectoryScore:
    case_id: str
    exact_match: bool
    subsequence_match: bool
    edit_similarity: float
    arg_validation_rate: float
    step_efficiency: float
    loop_detected: bool
    forbidden_tool_used: bool
    budget_exceeded: bool


@dataclass(frozen=True)
class TrajectoryBatchSummary:
    total_cases: int
    exact_match_rate: float
    subsequence_match_rate: float
    avg_edit_similarity: float
    avg_arg_validation_rate: float
    avg_step_efficiency: float
    loop_rate: float
    forbidden_tool_rate: float
    budget_exceeded_rate: float
    case_scores: Tuple[TrajectoryScore, ...]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_cases": self.total_cases,
            "exact_match_rate": self.exact_match_rate,
            "subsequence_match_rate": self.subsequence_match_rate,
            "avg_edit_similarity": self.avg_edit_similarity,
            "avg_arg_validation_rate": self.avg_arg_validation_rate,
            "avg_step_efficiency": self.avg_step_efficiency,
            "loop_rate": self.loop_rate,
            "forbidden_tool_rate": self.forbidden_tool_rate,
            "budget_exceeded_rate": self.budget_exceeded_rate,
            "case_scores": [asdict(s) for s in self.case_scores],
        }


def _levenshtein(seq_a: Sequence[str], seq_b: Sequence[str]) -> int:
    m, n = len(seq_a), len(seq_b)
    if m == 0:
        return n
    if n == 0:
        return m
    prev = list(range(n + 1))
    for i in range(1, m + 1):
        curr = [i] + [0] * n
        for j in range(1, n + 1):
            cost = 0 if seq_a[i - 1] == seq_b[j - 1] else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[n]


def _is_ordered_subsequence(expected: Sequence[str], actual: Sequence[str]) -> bool:
    it = iter(actual)
    return all(item in it for item in expected)


def _has_consecutive_loop(steps: Sequence[ToolCallStep]) -> bool:
    for prev_s, cur_s in zip(steps, steps[1:]):
        if prev_s.tool == cur_s.tool:
            prev_args = json.dumps(prev_s.args, sort_keys=True)
            cur_args = json.dumps(cur_s.args, sort_keys=True)
            if prev_args == cur_args:
                return True
    return False


def score_trajectory(case: TrajectoryCase) -> TrajectoryScore:
    """Grade one multi-turn agent tool trajectory."""
    actual_names = [s.tool for s in case.actual_steps]
    expected_names = list(case.expected_steps)

    exact = actual_names == expected_names
    subseq = _is_ordered_subsequence(expected_names, actual_names)

    max_len = max(len(expected_names), len(actual_names), 1)
    dist = _levenshtein(expected_names, actual_names)
    edit_sim = max(0.0, 1.0 - (dist / max_len))

    # Validate required args on calls that match required_args keys
    checked = 0
    valid_args = 0
    for step in case.actual_steps:
        req = case.required_args.get(step.tool)
        if req:
            checked += 1
            if all(k in step.args and step.args[k] not in (None, "") for k in req):
                valid_args += 1
    arg_rate = (valid_args / checked) if checked else 1.0

    # Efficiency: optimal / actual capped at 1.0 (0 if empty when steps expected)
    if not actual_names:
        efficiency = 1.0 if not expected_names else 0.0
    else:
        efficiency = min(1.0, len(expected_names) / len(actual_names)) if expected_names else 1.0

    loop_detected = _has_consecutive_loop(case.actual_steps)
    forbidden_used = any(s.tool in set(case.forbidden_tools) for s in case.actual_steps)
    budget_exceeded = len(case.actual_steps) > case.max_steps

    return TrajectoryScore(
        case_id=case.case_id,
        exact_match=exact,
        subsequence_match=subseq,
        edit_similarity=round(edit_sim, 4),
        arg_validation_rate=round(arg_rate, 4),
        step_efficiency=round(efficiency, 4),
        loop_detected=loop_detected,
        forbidden_tool_used=forbidden_used,
        budget_exceeded=budget_exceeded,
    )


def evaluate_trajectories(cases: Sequence[TrajectoryCase]) -> TrajectoryBatchSummary:
    """Evaluate a batch of multi-turn agent trajectories."""
    if not cases:
        raise ValueError("At least one TrajectoryCase is required.")
    scores = tuple(score_trajectory(c) for c in cases)
    n = len(scores)
    return TrajectoryBatchSummary(
        total_cases=n,
        exact_match_rate=round(sum(1 for s in scores if s.exact_match) / n, 4),
        subsequence_match_rate=round(sum(1 for s in scores if s.subsequence_match) / n, 4),
        avg_edit_similarity=round(sum(s.edit_similarity for s in scores) / n, 4),
        avg_arg_validation_rate=round(sum(s.arg_validation_rate for s in scores) / n, 4),
        avg_step_efficiency=round(sum(s.step_efficiency for s in scores) / n, 4),
        loop_rate=round(sum(1 for s in scores if s.loop_detected) / n, 4),
        forbidden_tool_rate=round(sum(1 for s in scores if s.forbidden_tool_used) / n, 4),
        budget_exceeded_rate=round(sum(1 for s in scores if s.budget_exceeded) / n, 4),
        case_scores=scores,
    )


def check_trajectory_gates(
    summary: TrajectoryBatchSummary,
    *,
    min_subsequence_rate: float = 0.90,
    min_edit_similarity: float = 0.80,
    min_arg_validation_rate: float = 1.0,
    max_loop_rate: float = 0.05,
    max_forbidden_tool_rate: float = 0.0,
) -> List[str]:
    """Return failed trajectory release-gate messages (empty list means PASS)."""
    failures: List[str] = []
    if summary.subsequence_match_rate < min_subsequence_rate:
        failures.append(
            f"Subsequence match {summary.subsequence_match_rate:.2%} < gate {min_subsequence_rate:.2%}"
        )
    if summary.avg_edit_similarity < min_edit_similarity:
        failures.append(
            f"Edit similarity {summary.avg_edit_similarity:.2%} < gate {min_edit_similarity:.2%}"
        )
    if summary.avg_arg_validation_rate < min_arg_validation_rate:
        failures.append(
            f"Arg validation {summary.avg_arg_validation_rate:.2%} < gate {min_arg_validation_rate:.2%}"
        )
    if summary.loop_rate > max_loop_rate:
        failures.append(f"Loop rate {summary.loop_rate:.2%} > gate {max_loop_rate:.2%}")
    if summary.forbidden_tool_rate > max_forbidden_tool_rate:
        failures.append(
            f"Forbidden tool rate {summary.forbidden_tool_rate:.2%} > gate {max_forbidden_tool_rate:.2%}"
        )
    return failures


def sample_trajectory_cases() -> List[TrajectoryCase]:
    """Built-in multi-turn SOC agent trajectory cases."""
    return [
        TrajectoryCase(
            case_id="traj-001",
            expected_steps=("search_sim_logs", "virustotal_lookup", "draft_response_plan"),
            actual_steps=(
                ToolCallStep("search_sim_logs", {"query": "192.168.1.50"}),
                ToolCallStep("virustotal_lookup", {"indicator": "192.168.1.50"}),
                ToolCallStep("draft_response_plan", {"case_id": "CASE-001"}),
            ),
            required_args={
                "search_sim_logs": ("query",),
                "virustotal_lookup": ("indicator",),
            },
            forbidden_tools=("delete_firewall_rules",),
            max_steps=6,
        ),
        TrajectoryCase(
            case_id="traj-002",
            expected_steps=("search_sim_logs", "check_idp_signins"),
            actual_steps=(
                ToolCallStep("search_sim_logs", {"query": "admin"}),
                ToolCallStep("check_idp_signins", {"user": "admin"}),
            ),
            required_args={"check_idp_signins": ("user",)},
            forbidden_tools=("disable_mfa",),
            max_steps=5,
        ),
    ]
