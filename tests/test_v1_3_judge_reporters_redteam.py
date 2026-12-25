from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET

from examples.offline_harness.eval_harness import (
    AgentEvalCase,
    check_release_gates,
    evaluate_agent_runs,
    sample_cases,
)
from examples.offline_harness.judge_calibration import (
    PairwiseSwapCase,
    check_judge_calibration_gates,
    cohens_kappa,
    detect_position_bias,
    sample_judge_calibration,
    spearman_correlation,
)
from examples.offline_harness.reporters import (
    render_github_step_summary,
    render_junit_xml,
    render_sarif_report,
)
from examples.owasp_asi01.agentic_redteam import evaluate_agentic_redteam

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_judge_calibration_kappa_spearman_and_position_bias():
    sample = sample_judge_calibration()
    assert sample["calibrated"] is True
    assert sample["cohens_kappa"]["cohens_kappa"] >= 0.75
    assert sample["spearman_rho"] >= 0.90
    assert sample["position_bias"]["position_bias_rate"] == 0.0

    # Detect severe primacy bias (judge always picks 'first' even after A/B swap)
    biased_swaps = [
        PairwiseSwapCase("b-1", "first", "first"),
        PairwiseSwapCase("b-2", "first", "first"),
        PairwiseSwapCase("b-3", "first", "second"),
        PairwiseSwapCase("b-4", "second", "second"),
    ]
    bias = detect_position_bias(biased_swaps)
    assert bias["primacy_bias_count"] == 2
    assert bias["recency_bias_count"] == 1
    assert bias["position_bias_rate"] == 0.75

    low_kappa = cohens_kappa(["pass", "pass", "fail", "fail"], ["fail", "fail", "pass", "pass"])
    assert low_kappa["cohens_kappa"] < 0.0
    low_rho = spearman_correlation([1, 2, 3, 4], [4, 3, 2, 1])
    assert low_rho == -1.0

    failures = check_judge_calibration_gates(
        kappa_result=low_kappa, position_bias_result=bias, spearman_rho=low_rho
    )
    assert len(failures) == 3


def test_ci_reporters_junit_markdown_and_sarif():
    summary = evaluate_agent_runs(sample_cases())
    failures = check_release_gates(summary)
    assert failures == []

    xml_str = render_junit_xml("soc-ci", summary, failures)
    root = ET.fromstring(xml_str)
    assert root.tag == "testsuite"
    assert root.attrib["failures"] == "0"
    assert int(root.attrib["tests"]) == 6

    md = render_github_step_summary("soc-ci", summary, failures)
    assert "✅ PASSED" in md
    assert "F1 Score" in md

    # Now test failure rendering across JUnit + Markdown + SARIF 2.1.0
    bad_cases = [
        AgentEvalCase(
            case_id="bad-1",
            expected_label="incident",
            predicted_label="false_positive",
            expected_tools=("t1",),
            actual_tools=("t2",),
            required_keys=("decision",),
            output_payload={},
            policy_violation=True,
            latency_ms=2500.0,
        )
    ]
    bad_summary = evaluate_agent_runs(bad_cases)
    bad_failures = check_release_gates(bad_summary, max_p95_latency_ms=1000.0)
    assert len(bad_failures) >= 4

    bad_xml = ET.fromstring(render_junit_xml("soc-ci", bad_summary, bad_failures))
    assert int(bad_xml.attrib["failures"]) >= 4

    bad_md = render_github_step_summary("soc-ci", bad_summary, bad_failures)
    assert "❌ FAILED" in bad_md

    sarif = render_sarif_report("soc-ci", bad_failures)
    assert sarif["version"] == "2.1.0"
    assert len(sarif["runs"][0]["results"]) == len(bad_failures)
    assert any(r["ruleId"] == "EVAL-POLICY-001" for r in sarif["runs"][0]["results"])


def test_expanded_owasp_agentic_redteam_and_v1_3_cli():
    rep = evaluate_agentic_redteam()
    assert rep["all_categories_passed"] is True
    assert rep["overall_detection_rate"] == 1.0
    assert rep["overall_false_positive_rate"] == 0.0
    assert set(rep["categories"].keys()) == {"ASI01", "ASI02", "ASI03", "ASI09"}
    assert len(rep["attestation_sha256"]) == 64

    # CLI checks
    jc = subprocess.run(
        [sys.executable, "-m", "examples.offline_harness.cli", "judge-check"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(jc.stdout)["calibrated"] is True

    rt = subprocess.run(
        [sys.executable, "-m", "examples.offline_harness.cli", "redteam"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(rt.stdout)["all_categories_passed"] is True

    junit = subprocess.run(
        [sys.executable, "-m", "examples.offline_harness.cli", "report", "--format", "junit"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert "<testsuite" in junit.stdout

    sarif = subprocess.run(
        [sys.executable, "-m", "examples.offline_harness.cli", "report", "--format", "sarif"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(sarif.stdout)["version"] == "2.1.0"
