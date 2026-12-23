"""FIX-R20 HEAVY (root-approved, decision-r20): CI-like depth-4 measurement, one tree.

The CI core step runs `pytest -W error::ResourceWarning --cov=recoryn --cov-branch` with the
tree's pyproject coverage settings (branch, patch = subprocess: every worker child is
traced). Here: the same flags, PYTHON_CPU_COUNT=4 (CI 4 vCPU -> 4 workers per node), LF.

usage: python -I heavy_depth4.py LABEL base|r19|r20 [--timeout S]
  base: git archive ddbb909           node G05-TRACE-depth-4
  r19 : git archive f94c67f (gate)    node G05-TRACE-depth-4
  r20 : git archive ddbb909 + fix-r20/candidate (24 files)   4 shard nodes
Writes only fix-r20/runs/heavy-LABEL/ (must not exist); its TEMP tree is removed after.
"""

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

REPO = Path("D:/project/Recoryn")
STAGE = REPO / "build/g04-f3-hold-u2-implementation/fix-r20"
PY = str(REPO / ".venv/Scripts/python.exe")
TMPROOT = Path("C:/Users/gangd/AppData/Local/Temp/recoryn-pa-r20-heavy")
MODULE = "tests/property/test_pending_deletion_case_space.py"
NODE = MODULE + "::test_bounded_command_sequences_follow_the_model"
TREES = {
    "base": ("ddbb909b317856a22ee072577b5ae7ff1dd95aa2", False),
    "r19": ("f94c67fc459ca9d3fb58183d58ec7b8ee38a2aed", False),
    "r20": ("ddbb909b317856a22ee072577b5ae7ff1dd95aa2", True),
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("tree", choices=sorted(TREES))
    ap.add_argument("--timeout", type=int, default=560)
    a = ap.parse_args()
    out = STAGE / "runs" / f"heavy-{a.label}"
    assert not out.exists(), "new label required"
    out.mkdir(parents=True)
    commit, overlay = TREES[a.tree]
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", commit],
        check=True,
        capture_output=True,
    ).stdout
    work = TMPROOT / a.label
    tree = work / "tree"
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(tree, filter="data")
    overlaid = []
    if overlay:
        base = STAGE / "candidate"
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            data = path.read_bytes()
            assert b"\r" not in data, path
            rel = path.relative_to(base)
            (tree / rel).write_bytes(data)
            overlaid.append(rel.as_posix())
        nodes = [f"{NODE}[G05-TRACE-depth-4-shard-{k}of4]" for k in range(1, 5)]
    else:
        nodes = [f"{NODE}[G05-TRACE-depth-4]"]
    temp = work / "t"
    temp.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "COV_", "COVERAGE_"))}
    env.update(
        PYTHONPATH=str(tree / "src"),
        PYTHON_CPU_COUNT="4",
        QT_QPA_PLATFORM="offscreen",
        HF_HUB_OFFLINE="1",
        TEMP=str(temp),
        TMP=str(temp),
        PYTHONDONTWRITEBYTECODE="1",
    )
    cmd = [
        PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
        "--cov=recoryn", "--cov-branch", "--cov-report=", "--durations=0", "-rA", "-s",
        "--basetemp", str(temp / "bt"), *nodes,
    ]
    started = time.time()
    try:
        proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=a.timeout)
        exit_code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as expired:
        exit_code, stdout, stderr = "TIMEOUT", expired.stdout or b"", expired.stderr or b""
    wall = round(time.time() - started, 1)
    (out / "pytest.log").write_bytes(stdout + b"\n--stderr--\n" + stderr)
    text = stdout.decode("utf8", "replace")
    durations = [
        {"seconds": float(m.group(1)), "node": m.group(2)}
        for m in re.finditer(r"^([0-9.]+)s call\s+(\S+)$", text, re.M)
    ]
    printed = [json.loads(line) for line in text.splitlines() if line.startswith('{"depth"')]
    summary = {
        "label": a.label, "tree": a.tree, "commit": commit, "overlay": overlaid,
        "nodes": nodes, "exit": exit_code, "wall_s": wall, "durations": durations,
        "node_prints": printed, "tail": text.strip().splitlines()[-3:],
        "env": {"PYTHON_CPU_COUNT": "4"}, "cmd": cmd[1:],
    }
    shutil.rmtree(work, ignore_errors=True)
    summary["temp_removed"] = not work.exists()
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", "utf8")
    print(json.dumps({k: summary[k] for k in ("label", "exit", "wall_s", "durations", "node_prints", "tail")}))


if __name__ == "__main__":
    main()
