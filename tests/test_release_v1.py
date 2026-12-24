from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

from examples.offline_harness.__version__ import __version__

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_evalframeworks_release_metadata():
    pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, flags=re.MULTILINE)
    assert m is not None and m.group(1) == __version__
    assert f"## [{__version__}]" in (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

    proc = subprocess.run(
        [sys.executable, "-m", "examples.offline_harness.cli", "--version"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert __version__ in proc.stdout
