"""Reviewer static gate: ruff check / format --check inside an e76cf56 + candidate LF tree.

Runs the CI lint scope (src tests scripts packaging) and the two new files; deletes the tree.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import run as runner  # noqa: E402

FILES = list(runner.TESTS)


def main() -> int:
    tree = runner.HERE / "w" / "static"
    if tree.exists():
        shutil.rmtree(tree)
    info = runner.build(tree, "lf", None)
    ruff = [str(runner.REPO / ".venv/Scripts/python.exe"), "-m", "ruff"]
    results = {}
    for name, args in {
        "check_new": ["check", "--no-cache", *FILES],
        "format_new": ["format", "--no-cache", "--check", *FILES],
        "check_ci_scope": ["check", "--no-cache", "src", "tests", "scripts", "packaging"],
        "format_ci_scope": ["format", "--no-cache", "--check", "src", "tests", "scripts", "packaging"],
    }.items():
        proc = subprocess.run([*ruff, *args], cwd=tree, capture_output=True, text=True)
        results[name] = {"rc": proc.returncode, "tail": (proc.stdout + proc.stderr).strip().splitlines()[-3:]}
    shutil.rmtree(tree)
    out = runner.HERE / "runs" / "static"
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps({"tree": info, **results}, indent=1) + "\n", "utf-8")
    print(json.dumps(results, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
