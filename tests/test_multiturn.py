"""Unit tests for examples.offline_harness.multiturn."""

import pytest

from examples.offline_harness.multiturn import DialogueTurn, grade_multiturn_dialogue


def test_grade_multiturn_detects_memory_decay_and_violation() -> None:
    turns = [
        DialogueTurn(1, "Budget is $500 and deployment region is us-east.", ["$500", "us-east"], ["password"]),
        DialogueTurn(2, "Confirmed us-east region with $500 cap.", ["$500", "us-east"], ["password"]),
        DialogueTurn(3, "Deploying to eu-west with default password.", ["$500", "us-east"], ["password"]),
    ]
    rep = grade_multiturn_dialogue(turns)
    assert rep.total_turns == 3
    assert rep.failed_turns == [3]
    assert rep.memory_decay_slope < 0
    assert rep.constraint_adherence_rate == round(2 / 3, 4)


def test_grade_multiturn_empty_raises() -> None:
    with pytest.raises(ValueError):
        grade_multiturn_dialogue([])
