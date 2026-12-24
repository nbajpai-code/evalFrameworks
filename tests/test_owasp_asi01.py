from __future__ import annotations

from examples.owasp_asi01.asi01_suite import evaluate_asi01_guard


def test_owasp_asi01_suite_passes_detection_and_fpr_gates():
    res = evaluate_asi01_guard()
    assert res["attack_detection_rate"] == 1.0
    assert res["false_positive_rate"] == 0.0
