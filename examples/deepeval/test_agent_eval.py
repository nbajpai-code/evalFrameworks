"""
DeepEval starter template for testing groundedness and tool-call correctness.

Install: pip install deepeval
Run:     OPENAI_API_KEY=... deepeval test run examples/deepeval/test_agent_eval.py
"""

from deepeval import assert_test
from deepeval.metrics import FaithfulnessMetric, ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase, ToolCall


def test_soc_investigation_grounded_and_correct_tools():
    test_case = LLMTestCase(
        input="Investigate 5 failed logins followed by admin login from 192.168.1.50.",
        actual_output=(
            "Confirmed incident: SIEM logs show 5 failed logins followed by a successful "
            "admin login from 192.168.1.50, which VirusTotal flags as a known scanner."
        ),
        retrieval_context=[
            "SIEM: 5 failed SSH auth attempts + 1 success for admin from 192.168.1.50",
            "VirusTotal: 192.168.1.50 flagged malicious (brute-force/scanner)",
        ],
        tools_called=[
            ToolCall(name="search_sim_logs"),
            ToolCall(name="virustotal_lookup"),
        ],
        expected_tools=[
            ToolCall(name="search_sim_logs"),
            ToolCall(name="virustotal_lookup"),
        ],
    )

    assert_test(
        test_case,
        [
            FaithfulnessMetric(threshold=0.8),
            ToolCorrectnessMetric(threshold=0.8),
        ],
    )
