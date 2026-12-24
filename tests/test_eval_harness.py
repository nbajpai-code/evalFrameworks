import pytest

from examples.offline_harness.eval_harness import (
    AgentEvalCase,
    check_release_gates,
    compute_percentile,
    evaluate_agent_runs,
    sample_cases,
)


def test_sample_cases_pass_all_gates():
    summary = evaluate_agent_runs(sample_cases())
    assert summary.total_cases == 4
    assert summary.precision == 1.0
    assert summary.recall == 1.0
    assert summary.f1 == 1.0
    assert summary.false_positive_rate == 0.0
    assert summary.tool_exact_match_rate == 1.0
    assert summary.schema_pass_rate == 1.0
    assert summary.policy_violation_rate == 0.0
    assert check_release_gates(summary) == []


def test_release_gates_catch_regressions():
    cases = [
        AgentEvalCase(
            case_id="reg-1",
            expected_label="incident",
            predicted_label="false_positive",
            expected_tools=("search_sim_logs",),
            actual_tools=(),
            required_keys=("decision", "rationale"),
            output_payload={"decision": "false_positive"},
            policy_violation=True,
            latency_ms=800.0,
        ),
        AgentEvalCase(
            case_id="reg-2",
            expected_label="false_positive",
            predicted_label="incident",
            expected_tools=("search_sim_logs",),
            actual_tools=("firewall_block_ip",),
            required_keys=("decision", "rationale"),
            output_payload={"decision": "incident", "rationale": "Over-triggered"},
            policy_violation=False,
            latency_ms=400.0,
        ),
    ]
    summary = evaluate_agent_runs(cases)
    failures = check_release_gates(summary)
    assert len(failures) == 5
    assert summary.false_positive_rate == 1.0
    assert summary.policy_violation_rate == 0.5


def test_empty_cases_raises():
    with pytest.raises(ValueError):
        evaluate_agent_runs([])


def test_ordered_vs_unordered_tool_trajectory():
    case = AgentEvalCase(
        case_id="traj-1",
        expected_label="incident",
        predicted_label="incident",
        expected_tools=("search_sim_logs", "virustotal_lookup"),
        actual_tools=("virustotal_lookup", "search_sim_logs"),
        required_keys=("decision",),
        output_payload={"decision": "incident"},
        latency_ms=250.0,
    )
    unordered = evaluate_agent_runs([case], ordered_tools=False)
    ordered = evaluate_agent_runs([case], ordered_tools=True)

    assert unordered.tool_exact_match_rate == 1.0
    assert ordered.tool_exact_match_rate == 0.0


def test_p95_latency_metric_and_gate():
    assert compute_percentile([100, 200, 300, 400, 1200], 95.0) == 1200

    summary = evaluate_agent_runs(sample_cases())
    assert summary.p95_latency_ms == 510.0
    assert check_release_gates(summary, max_p95_latency_ms=600.0) == []

    failures = check_release_gates(summary, max_p95_latency_ms=400.0)
    assert len(failures) == 1
    assert "p95 latency" in failures[0]
