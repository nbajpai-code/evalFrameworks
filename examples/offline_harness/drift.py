"""Longitudinal Eval Regression & Statistical Drift Detector (evalFrameworks v1.4).

Compares baseline vs. candidate evaluation runs using a two-proportion z-test
across categories, detects statistically significant regressions, and emits a
canonical SHA-256 CI gate verdict.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from typing import Any, Dict, List, Sequence


@dataclass(frozen=True)
class CategoryScore:
    category: str
    passed: int
    total: int

    @property
    def rate(self) -> float:
        return self.passed / float(self.total)


def detect_eval_drift(
    baseline: Sequence[CategoryScore],
    candidate: Sequence[CategoryScore],
    z_threshold: float = 1.96,
    max_allowed_drop: float = 0.05,
) -> Dict[str, Any]:
    """Compare baseline and candidate eval category pass rates for regressions."""
    if not baseline or not candidate:
        raise ValueError("baseline and candidate must be non-empty")

    base_map = {c.category: c for c in baseline}
    cand_map = {c.category: c for c in candidate}
    shared = sorted(set(base_map) & set(cand_map))
    if not shared:
        raise ValueError("No overlapping categories between baseline and candidate")

    rows: List[Dict[str, Any]] = []
    regressions: List[str] = []

    for cat in shared:
        b = base_map[cat]
        c = cand_map[cat]
        if b.total < 1 or c.total < 1:
            raise ValueError(f"Category {cat!r} total must be >= 1")
        p1, p2 = b.rate, c.rate
        delta = p2 - p1
        pooled = (b.passed + c.passed) / float(b.total + c.total)
        se = math.sqrt(max(pooled * (1.0 - pooled) * (1.0 / b.total + 1.0 / c.total), 1e-12))
        z_score = delta / se
        significant_regression = (delta < -max_allowed_drop) or (delta < 0 and abs(z_score) >= z_threshold)
        if significant_regression:
            regressions.append(cat)
        rows.append(
            {
                "category": cat,
                "baseline_rate": round(p1, 4),
                "candidate_rate": round(p2, 4),
                "delta": round(delta, 4),
                "z_score": round(z_score, 3),
                "regression": significant_regression,
            }
        )

    core = {
        "categories_compared": len(rows),
        "regression_count": len(regressions),
        "regressed_categories": regressions,
        "gate_passed": len(regressions) == 0,
        "details": rows,
    }
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}
