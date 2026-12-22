"""Root QA: build an exact tree from frozen LF files, check it out like Windows CI (CRLF), run CI steps.

Usage: python -I qa_crlf_tree.py <spec.json> <outdir> [--steps static,pytest,coverage,wheel]
spec uses the unit_publish format (base, files{path:{source,lf_sha256}}).
A dangling QA commit is created (no ref is updated); the clone is `git clone --shared` under outdir.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / ".venv" / "Scripts" / "python.exe"


def git(*args, cwd=REPO, env=None, input=None):
    return subprocess.run(
        ["git", *args], cwd=cwd, env=env, input=input, capture_output=True, check=True
    ).stdout


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out = (REPO / sys.argv[2]).resolve()
steps = "static,pytest,coverage,wheel"
if "--steps" in sys.argv:
    steps = sys.argv[sys.argv.index("--steps") + 1]
steps = set(steps.split(","))
out.mkdir(parents=True, exist_ok=False)
record: dict = {"spec": sys.argv[1], "base": spec["base"], "started": time.time()}

index = Path(tempfile.mkdtemp(prefix="recoryn-qa-index-")) / "index"
env = {**os.environ, "GIT_INDEX_FILE": str(index)}
git("read-tree", spec["base"], env=env)
for path, item in spec["files"].items():
    frozen = (REPO / item["source"]).read_bytes()
    assert b"\r" not in frozen and sha(frozen) == item["lf_sha256"], path
    blob = git("hash-object", "-w", "--no-filters", "--stdin", input=frozen).decode().strip()
    git("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, path), env=env)
tree = git("write-tree", env=env).decode().strip()
changed = git("diff", "--name-only", spec["base"], tree).decode().splitlines()
assert set(changed) == set(spec["files"]), changed
commit = git("commit-tree", tree, "-p", spec["base"], "-m", "qa only").decode().strip()
record.update({"tree": tree, "qa_commit": commit, "changed": sorted(changed)})

clone = out / "clone"
git("clone", "-q", "--shared", "--no-checkout", str(REPO), str(clone))
git("-c", "advice.detachedHead=false", "checkout", "-q", commit, cwd=clone)
assert git("rev-parse", "HEAD^{tree}", cwd=clone).decode().strip() == tree
eol = {}
for path in spec["files"]:
    raw = (clone / path).read_bytes()
    eol[path] = {
        "crlf": raw.count(b"\r\n"),
        "lf_equal": sha(raw.replace(b"\r\n", b"\n")) == spec["files"][path]["lf_sha256"],
    }
record["checkout_eol"] = eol

# TEMP on the system temp volume (C:), like the D19 QA runtime: D: does not create 8.3 names.
tmp = Path(tempfile.mkdtemp(prefix="recoryn-qa-tmp-"))
record["tmp"] = str(tmp)
# Children (subprocess tests, pytest-cov subprocess hook) must import the clone, not the
# editable install of the shared working tree; CI installs its own checkout with `-e .`.
run_env = {
    **os.environ,
    "QT_QPA_PLATFORM": "offscreen",
    "HF_HUB_OFFLINE": "1",
    "HF_HUB_DISABLE_TELEMETRY": "1",
    "TEMP": str(tmp),
    "TMP": str(tmp),
    "MYPYPATH": "src",
    "PYTHONPATH": str(clone / "src"),
}
origin = subprocess.run(
    [str(PY), "-c", "import recoryn; print(recoryn.__file__)"],
    cwd=tmp, env=run_env, capture_output=True, text=True, check=True,
).stdout.strip()
assert Path(origin).resolve().is_relative_to((clone / "src").resolve()), origin
record["child_import_origin"] = origin


def step(name, args):
    start = time.time()
    proc = subprocess.run(args, cwd=clone, env=run_env, capture_output=True)
    (out / (name + ".stdout.log")).write_bytes(proc.stdout)
    (out / (name + ".stderr.log")).write_bytes(proc.stderr)
    record.setdefault("steps", {})[name] = {
        "exit": proc.returncode,
        "seconds": round(time.time() - start, 3),
        "tail": proc.stdout.decode("utf-8", "replace").strip().splitlines()[-3:],
    }
    (out / "qa.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", "utf-8")
    return proc.returncode


if "static" in steps:
    step("ruff-check", [str(PY), "-m", "ruff", "check", "src", "tests", "scripts", "packaging"])
    step("ruff-format", [str(PY), "-m", "ruff", "format", "--check", "src", "tests", "scripts", "packaging"])
    step("mypy", [str(PY), "-m", "mypy", "src/recoryn", "scripts", "packaging"])
if "pytest" in steps:
    args = [str(PY), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
            "--basetemp", str(tmp / "bt"), "--junitxml", str(out / "junit.xml")]
    if "coverage" in steps:
        args += ["--cov=recoryn", "--cov-branch", "--cov-report=term-missing",
                 "--cov-report=json:" + str(out / "coverage.json"), "--cov-fail-under=85"]
    step("pytest", args)
    if "coverage" in steps:
        step("coverage-budgets", [str(PY), "scripts/check_coverage.py", str(out / "coverage.json")])
if "wheel" in steps:
    step("wheel", [str(PY), "-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "--no-index",
                   "--wheel-dir", str(out / "dist"), "."])
record["finished"] = time.time()
record["all_exit_zero"] = all(s["exit"] == 0 for s in record.get("steps", {}).values())
(out / "qa.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", "utf-8")
print(json.dumps({k: record[k] for k in ("tree", "qa_commit", "all_exit_zero")}, indent=2))
