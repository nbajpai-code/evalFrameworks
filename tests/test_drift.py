"""Tests for evalFrameworks v1.4 longitudinal eval drift detector."""

from __future__ import annotations

import pytest

from examples.offline_harness.drift import CategoryScore, detect_eval_drift


def test_detects_significant_regression_and_passes_stable_run() -> None:
    base = [CategoryScore("rag", 92, 100), CategoryScore("safety", 98, 100)]
    stable = [CategoryScore("rag", 93, 100), CategoryScore("safety", 97, 100)]
    ok = detect_eval_drift(base, stable)
    assert ok["gate_passed"] is True
    assert len(ok["attestation_sha256"]) == 64

    regressed = [CategoryScore("rag", 75, 100), CategoryScore("safety", 98, 100)]
    fail = detect_eval_drift(base, regressed)
    assert fail["gate_passed"] is False
    assert fail["regressed_categories"] == ["rag"]


def test_disjoint_categories_rejected() -> None:
    with pytest.raises(ValueError):
        detect_eval_drift([CategoryScore("a", 1, 2)], [CategoryScore("b", 1, 2)])
