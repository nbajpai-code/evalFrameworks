"""Unit tests for examples.offline_harness.grounding."""

import pytest

from examples.offline_harness.grounding import verify_grounding


def test_verify_grounding_flags_hallucinated_numbers_and_claims() -> None:
    ctx = [
        "OpenRAN 6G Near-RT RIC processes E2 telemetry in under 10 milliseconds.",
        "The cluster operates at 99.95% availability across 3 zones.",
    ]
    answer = (
        "OpenRAN 6G Near-RT RIC processes E2 telemetry in under 10 milliseconds. "
        "The cluster guarantees 99.999% uptime across 12 lunar regions."
    )
    report = verify_grounding(answer, ctx)
    assert report.total_claims == 2
    assert report.supported_claims == 1
    assert report.faithfulness_score == 0.5
    assert report.hallucination_rate == 0.5
    assert "99.999%" in report.verdicts[1].unverified_numbers
    assert len(report.digest_sha256) == 64


def test_verify_grounding_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        verify_grounding("hello", ["hello"], min_overlap=0.0)
