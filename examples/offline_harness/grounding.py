"""Sentence-level hallucination & citation grounding verifier for offline RAG evaluations."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from typing import Dict, List, Sequence, Set

_WORD_RE = re.compile(r"[a-z0-9]{3,}")
_NUM_RE = re.compile(r"\b\d+(?:\.\d+)?%?")
_STOPWORDS: Set[str] = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "into", "about", "using", "their", "they",
}


@dataclass(frozen=True)
class ClaimVerdict:
    """Grounding evaluation result for a single sentence/claim in a model answer."""

    claim: str
    supported: bool
    lexical_overlap: float
    unverified_numbers: List[str]

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class GroundingReport:
    """Aggregate faithfulness and hallucination audit across all claims in an answer."""

    total_claims: int
    supported_claims: int
    faithfulness_score: float
    hallucination_rate: float
    verdicts: List[ClaimVerdict]
    digest_sha256: str

    def to_dict(self) -> Dict[str, object]:
        data = asdict(self)
        data["verdicts"] = [v.to_dict() for v in self.verdicts]
        return data


def _content_tokens(text: str) -> Set[str]:
    return {w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS}


def verify_grounding(
    answer: str,
    context_passages: Sequence[str],
    min_overlap: float = 0.50,
) -> GroundingReport:
    """Verify each claim in answer against retrieved context passages."""
    if not (0.0 < min_overlap <= 1.0):
        raise ValueError("min_overlap must be in (0.0, 1.0].")

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", answer.strip()) if s.strip()]
    joined_ctx = "\n".join(context_passages)
    ctx_tokens = _content_tokens(joined_ctx)
    ctx_numbers = set(_NUM_RE.findall(joined_ctx))

    verdicts: List[ClaimVerdict] = []
    supported_count = 0

    for sent in sentences:
        toks = _content_tokens(sent)
        nums = _NUM_RE.findall(sent)
        unverified_nums = [n for n in nums if n not in ctx_numbers]
        overlap = (len(toks & ctx_tokens) / len(toks)) if toks else 1.0
        supported = overlap >= min_overlap and not unverified_nums
        if supported:
            supported_count += 1
        verdicts.append(
            ClaimVerdict(
                claim=sent,
                supported=supported,
                lexical_overlap=round(overlap, 3),
                unverified_numbers=unverified_nums,
            )
        )

    total = len(verdicts)
    faithfulness = round(supported_count / total, 4) if total else 1.0
    hallucination = round(1.0 - faithfulness, 4)
    sig = json.dumps({"total": total, "supported": supported_count, "faith": faithfulness}, sort_keys=True)
    digest = hashlib.sha256(sig.encode("utf-8")).hexdigest()

    return GroundingReport(
        total_claims=total,
        supported_claims=supported_count,
        faithfulness_score=faithfulness,
        hallucination_rate=hallucination,
        verdicts=verdicts,
        digest_sha256=digest,
    )
