"""Exact-tree verification for a Recoryn push unit (C00).

Usage: python exact_tree.py <repo> <tree-sha> <label>
Extracts the tree with core.autocrlf=false, checks bytes against the index blobs,
then runs full pytest (--runxfail, coverage), the coverage budgets, ruff and mypy
from the extracted tree with forward-slash import paths and an origin probe.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

repo, tree_sha, label = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
python = str(repo / ".venv" / "Scripts" / "python.exe")
work = Path(tempfile.mkdtemp(prefix=f"recoryn-{label}-tree-"))
tree = work / "tree"
tree.mkdir()
archive = subprocess.run(
    ["git", "-c", "core.autocrlf=false", "archive", "--format=tar", tree_sha],
    cwd=repo, check=True, capture_output=True,
).stdout
with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
    tar.extractall(tree, filter="data")

listing = subprocess.run(
    ["git", "ls-tree", "-r", tree_sha], cwd=repo, check=True, capture_output=True, text=True
).stdout.splitlines()
mismatch = []
for line in listing:
    meta, path = line.split("\t", 1)
    blob = meta.split()[2]
    data = (tree / path).read_bytes()
    actual = subprocess.run(
        ["git", "hash-object", "--stdin"], input=data, cwd=work, check=True, capture_output=True
    ).stdout.decode().strip()
    if actual != blob:
        mismatch.append(path)

fwd = tree.as_posix()
env = dict(os.environ)
env.update(
    {
        "PYTHONPATH": f"{fwd}/src;{fwd}/packaging",
        "MYPYPATH": f"{fwd}/src",
        "QT_QPA_PLATFORM": "offscreen",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
)
origin = subprocess.run(
    [python, "-c", "import recoryn, release_manager; print(recoryn.__file__); print(release_manager.__file__)"],
    cwd=tree, env=env, capture_output=True, text=True,
).stdout.split()
report: dict[str, object] = {
    "tree": tree_sha,
    "work": str(work),
    "files": len(listing),
    "byte_mismatch": mismatch,
    "origin": origin,
    "origin_ok": all(Path(item).resolve().is_relative_to(tree.resolve()) for item in origin)
    and len(origin) == 2,
}


def run(name: str, command: list[str]) -> int:
    start = time.time()
    with (work / f"{name}.log").open("w", encoding="utf-8") as log:
        code = subprocess.run(command, cwd=tree, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    report[name] = {"exit": code, "seconds": round(time.time() - start, 1)}
    return code


run(
    "pytest",
    [
        python, "-B", "-W", "error::ResourceWarning", "-m", "pytest", "-q", "-p", "no:cacheprovider",
        "--runxfail", "--basetemp", f"{work.as_posix()}/pytest-temp", "-o", f"pythonpath={fwd}/src",
        "--cov=recoryn", "--cov-branch", f"--cov-report=json:{work.as_posix()}/coverage.json",
        f"--junitxml={work.as_posix()}/pytest.xml",
    ],
)
run("coverage_budgets", [python, "scripts/check_coverage.py", f"{work.as_posix()}/coverage.json"])
run("ruff_check", [python, "-m", "ruff", "check", "src", "tests", "scripts", "packaging"])
run("ruff_format", [python, "-m", "ruff", "format", "--check", "src", "tests", "scripts", "packaging"])
run("mypy", [python, "-m", "mypy", "src/recoryn", "scripts", "packaging"])
coverage = json.loads((work / "coverage.json").read_text(encoding="utf-8"))
files = list(coverage["files"])
report["coverage"] = {
    "lines": [coverage["totals"]["covered_lines"], coverage["totals"]["num_statements"]],
    "branches": [coverage["totals"]["covered_branches"], coverage["totals"]["num_branches"]],
    "measured_files": len(files),
    "all_from_tree": all(
        Path(name if os.path.isabs(name) else tree / name).resolve().is_relative_to(tree.resolve())
        for name in files
    ),
}
tail = (work / "pytest.log").read_text(encoding="utf-8").strip().splitlines()[-1:]
report["pytest_tail"] = tail
(work / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
