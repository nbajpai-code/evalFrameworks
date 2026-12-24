"""CLI entrypoint for evalFrameworks offline evaluation harness."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from examples.offline_harness.__version__ import __version__
from examples.offline_harness.eval_harness import main as run_demo


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="eval-harness",
        description="Zero-API-key Agentic AI evaluation harness (evalFrameworks)",
    )
    parser.add_argument("--version", action="version", version=f"eval-harness {__version__}")
    parser.add_argument("--run", action="store_true", help="Run the built-in offline eval gate suite")
    args = parser.parse_args(argv)
    if args.run:
        run_demo()
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
