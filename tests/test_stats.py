from __future__ import annotations

from examples.offline_harness.stats import bootstrap_ci, mcnemar_test


def test_bootstrap_ci_bounds_contain_mean():
    mean, lo, hi = bootstrap_ci([1, 1, 1, 0, 1, 1, 0, 1, 1, 1], resamples=500, seed=7)
    assert lo <= mean <= hi
    assert mean == 0.8


def test_mcnemar_test_detects_significant_improvement_and_no_diff():
    same = mcnemar_test([True, False, True, True], [True, False, True, True])
    assert same["chi2"] == 0.0
    assert same["significant_at_05"] is False

    base = [False] * 12 + [True] * 8
    cand = [True] * 20
    diff = mcnemar_test(base, cand)
    assert diff["c"] == 12 and diff["b"] == 0
    assert diff["significant_at_05"] is True
