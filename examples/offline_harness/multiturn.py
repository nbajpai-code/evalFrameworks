"""Multi-turn conversational memory and system-constraint retention grader."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Dict, List, Sequence


@dataclass(frozen=True)
class DialogueTurn:
    """Single assistant response turn in a multi-turn evaluation dialogue."""

    turn_index: int
    assistant_response: str
    expected_facts: Sequence[str] = ()
    forbidden_patterns: Sequence[str] = ()


@dataclass(frozen=True)
class MultiTurnReport:
    """Longitudinal constraint adherence and memory retention decay report."""

    total_turns: int
    fact_retention_rate: float
    constraint_adherence_rate: float
    memory_decay_slope: float
    failed_turns: List[int]
    overall_score: float

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def grade_multiturn_dialogue(turns: Sequence[DialogueTurn]) -> MultiTurnReport:
    """Evaluate fact recall and negative-constraint adherence across multi-turn dialogues."""
    if not turns:
        raise ValueError("turns sequence cannot be empty.")

    total_facts = 0
    matched_facts = 0
    adherent_turns = 0
    failed_turns: List[int] = []
    turn_scores: List[float] = []

    for turn in turns:
        resp_lower = turn.assistant_response.lower()
        t_facts = len(turn.expected_facts)
        t_matched = sum(1 for f in turn.expected_facts if f.lower() in resp_lower)
        total_facts += t_facts
        matched_facts += t_matched

        violated = any(re.search(pat, turn.assistant_response, re.IGNORECASE) for pat in turn.forbidden_patterns)
        if not violated:
            adherent_turns += 1

        fact_score = (t_matched / t_facts) if t_facts > 0 else 1.0
        t_score = 0.0 if violated else fact_score
        turn_scores.append(t_score)
        if t_score < 1.0:
            failed_turns.append(turn.turn_index)

    n = len(turns)
    fact_rate = (matched_facts / total_facts) if total_facts > 0 else 1.0
    adherence_rate = adherent_turns / n
    # Simple decay slope: (last_turn_score - first_turn_score) / max(n - 1, 1)
    decay_slope = (turn_scores[-1] - turn_scores[0]) / max(n - 1, 1) if n > 1 else 0.0
    overall = round(0.6 * fact_rate + 0.4 * adherence_rate, 4)

    return MultiTurnReport(
        total_turns=n,
        fact_retention_rate=round(fact_rate, 4),
        constraint_adherence_rate=round(adherence_rate, 4),
        memory_decay_slope=round(decay_slope, 4),
        failed_turns=failed_turns,
        overall_score=overall,
    )
