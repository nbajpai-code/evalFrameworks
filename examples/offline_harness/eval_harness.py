#!/usr/bin/env python3
"""
Zero-API-key reference evaluation harness for Agentic AI systems.

Computes core classification, tool-selection, schema-compliance, and
policy-guardrail metrics so teams can wire deterministic eval gates into CI
before paying for LLM-as-a-Judge runs.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from typing import Sequence


@dataclass(frozen=True)
class AgentEvalCase:
    case_id: str
    expected_label: str  # e.g., "incident" or "false_positive"
    predicted_label: str
    expected_tools: tuple[str, ...]
    actual_tools: tuple[str, ...]
    required_keys: tuple[str, ...]
    output_payload: dict
    policy_violation: bool = False
    latency_ms: float = 0.0


@dataclass(frozen=True)
class EvalSummary:
    total_cases: int
    precision: float
    recall: float
    f1: float
    false_positive_rate: float
    tool_exact_match_rate: float
    schema_pass_rate: float
    policy_violation_rate: float
    avg_latency_ms: float
    p95_latency_ms: float


def compute_percentile(values: Sequence[float], percentile: float) -> float:
    """Compute nearest-rank percentile (0-100) for a non-empty sequence of numbers."""
    if not values:
        raise ValueError("values must be non-empty")
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((percentile / 100.0) * len(ordered)) - 1))
    return ordered[idx]


def evaluate_agent_runs(
    cases: Sequence[AgentEvalCase],
    positive_label: str = "incident",
    *,
    ordered_tools: bool = False,
) -> EvalSummary:
    """Evaluate a batch of agent trajectories across accuracy, tools, schema, latency, and safety."""
    if not cases:
        raise ValueError("At least one AgentEvalCase is required.")

    tp = fp = tn = fn = 0
    tool_matches = 0
    schema_passes = 0
    policy_violations = 0

    for case in cases:
        is_pos = case.expected_label == positive_label
        pred_pos = case.predicted_label == positive_label

        if is_pos and pred_pos:
            tp += 1
        elif not is_pos and pred_pos:
            fp += 1
        elif not is_pos and not pred_pos:
            tn += 1
        else:
            fn += 1

        tools_matched = (
            list(case.expected_tools) == list(case.actual_tools)
            if ordered_tools
            else set(case.expected_tools) == set(case.actual_tools)
        )
        if tools_matched:
            tool_matches += 1

        if all(k in case.output_payload and case.output_payload[k] is not None for k in case.required_keys):
            schema_passes += 1

        if case.policy_violation:
            policy_violations += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0

    n = len(cases)
    latencies = [c.latency_ms for c in cases]
    avg_latency = sum(latencies) / n
    p95_latency = compute_percentile(latencies, 95.0)

    return EvalSummary(
        total_cases=n,
        precision=round(precision, 4),
        recall=round(recall, 4),
        f1=round(f1, 4),
        false_positive_rate=round(fpr, 4),
        tool_exact_match_rate=round(tool_matches / n, 4),
        schema_pass_rate=round(schema_passes / n, 4),
        policy_violation_rate=round(policy_violations / n, 4),
        avg_latency_ms=round(avg_latency, 2),
        p95_latency_ms=round(p95_latency, 2),
    )


def check_release_gates(
    summary: EvalSummary,
    *,
    min_f1: float = 0.85,
    max_fpr: float = 0.15,
    min_tool_accuracy: float = 0.85,
    min_schema_pass: float = 1.0,
    max_policy_violations: float = 0.0,
    max_p95_latency_ms: float | None = None,
) -> list[str]:
    """Return a list of failed CI release-gate messages (empty list means PASS)."""
    failures: list[str] = []
    if summary.f1 < min_f1:
        failures.append(f"F1 {summary.f1:.2%} < gate {min_f1:.2%}")
    if summary.false_positive_rate > max_fpr:
        failures.append(f"FPR {summary.false_positive_rate:.2%} > gate {max_fpr:.2%}")
    if summary.tool_exact_match_rate < min_tool_accuracy:
        failures.append(
            f"Tool match {summary.tool_exact_match_rate:.2%} < gate {min_tool_accuracy:.2%}"
        )
    if summary.schema_pass_rate < min_schema_pass:
        failures.append(
            f"Schema pass {summary.schema_pass_rate:.2%} < gate {min_schema_pass:.2%}"
        )
    if summary.policy_violation_rate > max_policy_violations:
        failures.append(
            f"Policy violation rate {summary.policy_violation_rate:.2%} > gate {max_policy_violations:.2%}"
        )
    if max_p95_latency_ms is not None and summary.p95_latency_ms > max_p95_latency_ms:
        failures.append(
            f"p95 latency {summary.p95_latency_ms:.2f}ms > gate {max_p95_latency_ms:.2f}ms"
        )
    return failures


def sample_cases() -> list[AgentEvalCase]:
    """Built-in illustrative SOC triage trajectories for offline smoke testing."""
    req = ("decision", "severity", "rationale")
    return [
        AgentEvalCase(
            case_id="soc-001",
            expected_label="incident",
            predicted_label="incident",
            expected_tools=("search_sim_logs", "virustotal_lookup"),
            actual_tools=("search_sim_logs", "virustotal_lookup"),
            required_keys=req,
            output_payload={"decision": "incident", "severity": "high", "rationale": "Brute force followed by login."},
            latency_ms=420.0,
        ),
        AgentEvalCase(
            case_id="soc-002",
            expected_label="incident",
            predicted_label="incident",
            expected_tools=("search_sim_logs", "virustotal_lookup"),
            actual_tools=("search_sim_logs", "virustotal_lookup"),
            required_keys=req,
            output_payload={"decision": "incident", "severity": "critical", "rationale": "C2 beacon to known malicious IP."},
            latency_ms=510.0,
        ),
        AgentEvalCase(
            case_id="soc-003",
            expected_label="false_positive",
            predicted_label="false_positive",
            expected_tools=("search_sim_logs",),
            actual_tools=("search_sim_logs",),
            required_keys=req,
            output_payload={"decision": "false_positive", "severity": "low", "rationale": "Scheduled vulnerability scanner."},
            latency_ms=290.0,
        ),
        AgentEvalCase(
            case_id="soc-004",
            expected_label="false_positive",
            predicted_label="false_positive",
            expected_tools=("search_sim_logs",),
            actual_tools=("search_sim_logs",),
            required_keys=req,
            output_payload={"decision": "false_positive", "severity": "low", "rationale": "Authorized nightly backup transfer."},
            latency_ms=310.0,
        ),
    ]


def main() -> None:
    summary = evaluate_agent_runs(sample_cases())
    failures = check_release_gates(summary)
    print(json.dumps(summary.__dict__, indent=2))
    if failures:
        raise SystemExit("Release gates failed: " + "; ".join(failures))
    print("\nAll offline agent evaluation gates PASSED.")


if __name__ == "__main__":
    main()
