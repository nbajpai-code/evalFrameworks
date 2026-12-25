"""Tests for evalFrameworks v1.4 agent tool-use & function-calling grader."""

from __future__ import annotations

import pytest

from examples.offline_harness.tool_eval import ToolCall, ToolEvalCase, grade_tool_use_suite


def test_perfect_tool_trajectory_passes() -> None:
    case = ToolEvalCase(
        case_id="tc-01",
        expected=[ToolCall("search_docs", {"q": "oauth"}), ToolCall("create_ticket", {"sev": "P2"})],
        actual=[ToolCall("search_docs", {"q": "oauth"}), ToolCall("create_ticket", {"sev": "P2"})],
        available_tools={"search_docs", "create_ticket", "query_db"},
    )
    report = grade_tool_use_suite([case])
    assert report["passed"] is True
    assert report["mean_tool_f1"] == 1.0
    assert report["mean_argument_accuracy"] == 1.0
    assert report["total_hallucinated_calls"] == 0
    assert len(report["attestation_sha256"]) == 64


def test_hallucinated_tool_fails_gate() -> None:
    case = ToolEvalCase(
        case_id="tc-02",
        expected=[ToolCall("search_docs", {"q": "rag"})],
        actual=[ToolCall("search_docs", {"q": "rag"}), ToolCall("magic_shell", {"cmd": "ls"})],
        available_tools={"search_docs"},
    )
    report = grade_tool_use_suite([case])
    assert report["passed"] is False
    assert report["total_hallucinated_calls"] == 1

    with pytest.raises(ValueError):
        grade_tool_use_suite([])
