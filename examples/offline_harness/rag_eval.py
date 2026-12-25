"""
Zero-API-key deterministic RAG Triad evaluator for CI release gates (v1.2.0).

Computes Context Precision, Context Recall, Answer Faithfulness (groundedness),
Answer Relevance, and Hallucination Rate using token-level grounding over
retrieved context passages — no LLM judge API keys required.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Dict, List, Sequence, Set, Tuple

_STOPWORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "is", "it", "of", "on", "or", "that", "the", "this", "to",
    "was", "were", "with", "will", "into", "over", "after", "under", "from",
}
_TOKEN_RE = re.compile(r"[a-zA-Z0-9._:/-]{2,}")


def _content_tokens(text: str) -> Set[str]:
    return {
        tok.lower()
        for tok in _TOKEN_RE.findall(text)
        if tok.lower() not in _STOPWORDS and len(tok) >= 2
    }


@dataclass(frozen=True)
class RagEvalCase:
    case_id: str
    question: str
    retrieved_contexts: Tuple[str, ...]
    answer: str
    ground_truth: str


@dataclass(frozen=True)
class RagCaseScore:
    case_id: str
    context_precision: float
    context_recall: float
    faithfulness: float
    answer_relevance: float
    hallucination_rate: float
    ungrounded_tokens: Tuple[str, ...]


@dataclass(frozen=True)
class RagEvalSummary:
    total_cases: int
    avg_context_precision: float
    avg_context_recall: float
    avg_faithfulness: float
    avg_answer_relevance: float
    avg_hallucination_rate: float
    case_scores: Tuple[RagCaseScore, ...]

    def to_dict(self) -> Dict[str, object]:
        return {
            "total_cases": self.total_cases,
            "avg_context_precision": self.avg_context_precision,
            "avg_context_recall": self.avg_context_recall,
            "avg_faithfulness": self.avg_faithfulness,
            "avg_answer_relevance": self.avg_answer_relevance,
            "avg_hallucination_rate": self.avg_hallucination_rate,
            "case_scores": [asdict(cs) for cs in self.case_scores],
        }


def score_rag_case(case: RagEvalCase) -> RagCaseScore:
    """Deterministically score a single RAG case across the RAG Triad."""
    gt_tokens = _content_tokens(case.ground_truth)
    q_tokens = _content_tokens(case.question)
    ans_tokens = _content_tokens(case.answer)
    ctx_token_sets = [_content_tokens(ctx) for ctx in case.retrieved_contexts]
    all_ctx_tokens: Set[str] = set().union(*ctx_token_sets) if ctx_token_sets else set()

    # Context Precision: fraction of retrieved chunks sharing >= 20% or >= 2 tokens with ground truth
    if ctx_token_sets and gt_tokens:
        relevant_chunks = 0
        for cset in ctx_token_sets:
            overlap = len(cset & gt_tokens)
            if overlap >= 2 or (overlap / len(gt_tokens)) >= 0.2:
                relevant_chunks += 1
        ctx_precision = relevant_chunks / len(ctx_token_sets)
    else:
        ctx_precision = 0.0

    # Context Recall: fraction of ground-truth content tokens present in retrieved context
    ctx_recall = (len(gt_tokens & all_ctx_tokens) / len(gt_tokens)) if gt_tokens else 1.0

    # Faithfulness: fraction of answer content tokens supported by retrieved context (or question)
    grounding_pool = all_ctx_tokens | q_tokens
    if ans_tokens:
        ungrounded = sorted(ans_tokens - grounding_pool)
        faithfulness = (len(ans_tokens) - len(ungrounded)) / len(ans_tokens)
    else:
        ungrounded = []
        faithfulness = 0.0

    # Answer Relevance: recall of query + ground-truth tokens in answer
    target_pool = q_tokens | gt_tokens
    relevance = (len(ans_tokens & target_pool) / len(target_pool)) if target_pool else 1.0

    return RagCaseScore(
        case_id=case.case_id,
        context_precision=round(ctx_precision, 4),
        context_recall=round(ctx_recall, 4),
        faithfulness=round(faithfulness, 4),
        answer_relevance=round(relevance, 4),
        hallucination_rate=round(1.0 - faithfulness, 4),
        ungrounded_tokens=tuple(ungrounded[:12]),
    )


def evaluate_rag_runs(cases: Sequence[RagEvalCase]) -> RagEvalSummary:
    """Evaluate a batch of RAG cases and compute macro-averaged RAG Triad metrics."""
    if not cases:
        raise ValueError("At least one RagEvalCase is required.")
    scores = tuple(score_rag_case(c) for c in cases)
    n = len(scores)
    return RagEvalSummary(
        total_cases=n,
        avg_context_precision=round(sum(s.context_precision for s in scores) / n, 4),
        avg_context_recall=round(sum(s.context_recall for s in scores) / n, 4),
        avg_faithfulness=round(sum(s.faithfulness for s in scores) / n, 4),
        avg_answer_relevance=round(sum(s.answer_relevance for s in scores) / n, 4),
        avg_hallucination_rate=round(sum(s.hallucination_rate for s in scores) / n, 4),
        case_scores=scores,
    )


def check_rag_gates(
    summary: RagEvalSummary,
    *,
    min_faithfulness: float = 0.80,
    min_context_recall: float = 0.75,
    min_context_precision: float = 0.60,
    max_hallucination_rate: float = 0.20,
) -> List[str]:
    """Return failed RAG CI release-gate messages (empty list means PASS)."""
    failures: List[str] = []
    if summary.avg_faithfulness < min_faithfulness:
        failures.append(
            f"Faithfulness {summary.avg_faithfulness:.2%} < gate {min_faithfulness:.2%}"
        )
    if summary.avg_context_recall < min_context_recall:
        failures.append(
            f"Context recall {summary.avg_context_recall:.2%} < gate {min_context_recall:.2%}"
        )
    if summary.avg_context_precision < min_context_precision:
        failures.append(
            f"Context precision {summary.avg_context_precision:.2%} < gate {min_context_precision:.2%}"
        )
    if summary.avg_hallucination_rate > max_hallucination_rate:
        failures.append(
            f"Hallucination rate {summary.avg_hallucination_rate:.2%} > gate {max_hallucination_rate:.2%}"
        )
    return failures


def sample_rag_cases() -> List[RagEvalCase]:
    """Built-in grounded RAG evaluation examples for offline smoke testing."""
    return [
        RagEvalCase(
            case_id="rag-001",
            question="How does OWASP ASI01 protection handle untrusted SIEM logs?",
            retrieved_contexts=(
                "OWASP ASI01 protection sanitizes untrusted SIEM logs, strips role tags, and escalates detected prompt injections.",
                "All high-impact containment tools require explicit HITL approval before execution.",
            ),
            answer="OWASP ASI01 protection sanitizes untrusted SIEM logs, strips role tags, and escalates prompt injections.",
            ground_truth="OWASP ASI01 protection sanitizes untrusted SIEM logs and escalates prompt injections.",
        ),
        RagEvalCase(
            case_id="rag-002",
            question="What metrics are used for statistical eval regression testing?",
            retrieved_contexts=(
                "Statistical eval regression testing uses seeded bootstrap 95% confidence intervals and paired McNemar significance tests.",
            ),
            answer="Statistical eval regression testing uses bootstrap 95% confidence intervals and paired McNemar significance tests.",
            ground_truth="Seeded bootstrap 95% confidence intervals and paired McNemar significance tests.",
        ),
    ]
