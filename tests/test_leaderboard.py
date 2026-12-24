from __future__ import annotations

import json

from examples.offline_harness.leaderboard import (
    ModelBenchmarkRow,
    rank_models,
    render_json_leaderboard,
    render_markdown_leaderboard,
)


def test_leaderboard_ranks_safe_high_f1_models_first():
    rows = [
        ModelBenchmarkRow("unsafe-fast", 0.99, 0.98, 0.05, 120.0, 0.10),
        ModelBenchmarkRow("model-a", 0.92, 0.90, 0.0, 450.0, 0.40),
        ModelBenchmarkRow("model-b", 0.96, 0.95, 0.0, 380.0, 0.80),
    ]
    ranked = rank_models(rows)
    assert [r.model for r in ranked] == ["model-b", "model-a", "unsafe-fast"]

    md = render_markdown_leaderboard(rows)
    assert "| 1 | **model-b** |" in md
    parsed = json.loads(render_json_leaderboard(rows))
    assert parsed[0]["model"] == "model-b"
