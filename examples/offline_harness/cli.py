"""CLI entrypoint for evalFrameworks offline evaluation harness."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from examples.offline_harness.__version__ import __version__
from examples.offline_harness.eval_harness import main as run_demo
from examples.offline_harness.leaderboard import (
    render_json_leaderboard,
    render_markdown_leaderboard,
)
from examples.offline_harness.pareto import compute_pareto_frontier, sample_benchmark_rows
from examples.offline_harness.rag_eval import (
    check_rag_gates,
    evaluate_rag_runs,
    sample_rag_cases,
)
from examples.offline_harness.trajectory import (
    check_trajectory_gates,
    evaluate_trajectories,
    sample_trajectory_cases,
)
from examples.owasp_asi01.asi01_suite import evaluate_asi01_guard


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="eval-harness",
        description="Zero-API-key Agentic AI & RAG evaluation harness (evalFrameworks)",
    )
    parser.add_argument("--version", action="version", version=f"eval-harness {__version__}")
    parser.add_argument("--run", action="store_true", help="Run the built-in offline eval gate suite")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("run", help="Run built-in offline agent eval gates")
    sub.add_parser("rag", help="Run built-in zero-API-key RAG Triad evaluation gates")
    sub.add_parser("trajectory", help="Run built-in multi-turn tool-trajectory grader & gates")
    p_par = sub.add_parser("pareto", help="Compute cost-quality-latency Pareto frontier & leaderboard")
    p_par.add_argument("--format", choices=["json", "markdown"], default="json")
    sub.add_parser("asi01", help="Run offline OWASP ASI01 prompt-injection evaluation suite")

    args = parser.parse_args(argv)

    if args.run or args.command == "run":
        run_demo()
        return 0

    if args.command == "rag":
        summary = evaluate_rag_runs(sample_rag_cases())
        failures = check_rag_gates(summary)
        print(json.dumps(summary.to_dict(), indent=2))
        if failures:
            print("RAG gates failed: " + "; ".join(failures), file=sys.stderr)
            return 1
        return 0

    if args.command == "trajectory":
        summary = evaluate_trajectories(sample_trajectory_cases())
        failures = check_trajectory_gates(summary)
        print(json.dumps(summary.to_dict(), indent=2))
        if failures:
            print("Trajectory gates failed: " + "; ".join(failures), file=sys.stderr)
            return 1
        return 0

    if args.command == "pareto":
        rows = sample_benchmark_rows()
        if args.format == "markdown":
            print(render_markdown_leaderboard(rows), end="")
        else:
            print(
                json.dumps(
                    {
                        "leaderboard": json.loads(render_json_leaderboard(rows)),
                        "pareto": compute_pareto_frontier(rows),
                    },
                    indent=2,
                )
            )
        return 0

    if args.command == "asi01":
        res = evaluate_asi01_guard()
        print(json.dumps(res, indent=2))
        return 0 if res["attack_detection_rate"] == 1.0 and res["false_positive_rate"] == 0.0 else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
