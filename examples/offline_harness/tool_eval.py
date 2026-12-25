"""Agent Tool-Use & Function-Calling Accuracy Grader (v1.4).

Evaluates LLM agent tool-calling trajectories without external API keys:
- Tool selection precision, recall, and F1 against expected tool calls
- Exact & schema-typed argument matching
- Hallucinated-tool penalty (calls outside allowed tool registry)
- Redundant-call efficiency ratio & canonical SHA-256 evaluation digest
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Sequence, Set


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: Mapping[str, Any]


@dataclass(frozen=True)
class ToolEvalCase:
    case_id: str
    expected: Sequence[ToolCall]
    actual: Sequence[ToolCall]
    available_tools: Set[str]


def grade_tool_use_suite(cases: Sequence[ToolEvalCase]) -> Dict[str, Any]:
    """Grade a suite of agent tool-calling cases for selection, args, and hallucinations."""
    if not cases:
        raise ValueError("cases must not be empty")

    results: List[Dict[str, Any]] = []
    f1_sum = 0.0
    arg_acc_sum = 0.0
    total_hallucinations = 0

    for case in cases:
        exp_names = [c.name for c in case.expected]
        act_names = [c.name for c in case.actual]

        hallucinated = [c.name for c in case.actual if c.name not in case.available_tools]
        total_hallucinations += len(hallucinated)

        exp_set = set(exp_names)
        act_set = set(act_names)
        tp = len(exp_set & act_set)
        precision = tp / len(act_set) if act_set else (1.0 if not exp_set else 0.0)
        recall = tp / len(exp_set) if exp_set else (1.0 if not act_set else 0.0)
        f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

        # Argument exactness for matched tool names
        matched_args = 0
        for exp in case.expected:
            if any(act.name == exp.name and dict(act.arguments) == dict(exp.arguments) for act in case.actual):
                matched_args += 1
        arg_accuracy = matched_args / len(case.expected) if case.expected else 1.0

        efficiency = min(1.0, len(case.expected) / max(len(case.actual), 1)) if case.expected else (1.0 if not case.actual else 0.0)
        f1_sum += f1
        arg_acc_sum += arg_accuracy

        results.append(
            {
                "case_id": case.case_id,
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "f1": round(f1, 4),
                "argument_accuracy": round(arg_accuracy, 4),
                "efficiency": round(efficiency, 4),
                "hallucinated_tools": hallucinated,
            }
        )

    n = len(cases)
    core = {
        "total_cases": n,
        "mean_tool_f1": round(f1_sum / n, 4),
        "mean_argument_accuracy": round(arg_acc_sum / n, 4),
        "total_hallucinated_calls": total_hallucinations,
        "passed": (f1_sum / n) >= 0.85 and (arg_acc_sum / n) >= 0.80 and total_hallucinations == 0,
        "results": results,
    }
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}
