"""CLI entrypoint for evalFrameworks offline evaluation harness."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from examples.offline_harness.__version__ import __version__
from examples.offline_harness.eval_harness import (
    check_release_gates,
    evaluate_agent_runs,
    main as run_demo,
    sample_cases,
)
from examples.offline_harness.judge_calibration import sample_judge_calibration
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
from examples.offline_harness.reporters import (
    render_github_step_summary,
    render_junit_xml,
    render_sarif_report,
)
from examples.offline_harness.trajectory import (
    check_trajectory_gates,
    evaluate_trajectories,
    sample_trajectory_cases,
)
from examples.owasp_asi01.agentic_redteam import evaluate_agentic_redteam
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
    sub.add_parser("judge-check", help="Run LLM-as-a-Judge Cohen's kappa, Spearman, and position-bias calibration")
    sub.add_parser("redteam", help="Run multi-category OWASP ASI01/02/03/09 offline red-team suite")
    p_rep = sub.add_parser("report", help="Export offline eval run as JUnit XML, GitHub Markdown, or SARIF 2.1.0")
    p_rep.add_argument("--format", choices=["junit", "markdown", "sarif"], default="markdown")
    p_rep.add_argument("--suite", default="agentic-eval-gates")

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

    if args.command == "judge-check":
        res = sample_judge_calibration()
        print(json.dumps(res, indent=2))
        return 0 if res["calibrated"] else 1

    if args.command == "redteam":
        res = evaluate_agentic_redteam()
        print(json.dumps(res, indent=2))
        return 0 if res["all_categories_passed"] else 1

    if args.command == "report":
        summary = evaluate_agent_runs(sample_cases())
        failures = check_release_gates(summary)
        if args.format == "junit":
            print(render_junit_xml(args.suite, summary, failures), end="")
        elif args.format == "sarif":
            print(json.dumps(render_sarif_report(args.suite, failures), indent=2))
        else:
            print(render_github_step_summary(args.suite, summary, failures), end="")
        return 0 if not failures else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
