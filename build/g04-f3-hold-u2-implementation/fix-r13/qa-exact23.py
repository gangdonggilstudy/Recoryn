"""Root QA: build an exact tree from frozen LF files, check it out like Windows CI (CRLF), run CI steps.

Usage: python -I qa_crlf_tree.py <spec.json> <outdir> [--steps static,pytest,coverage,wheel]
spec uses the unit_publish format (base, files{path:{source,lf_sha256}}).
A dangling QA commit and all new objects are created only in an initialized repository under outdir.
Read-only object alternates borrow source objects without clone transport or upload-pack.
The source repository is read-only; no source ref or index is updated.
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

REPO = Path('D:/project/Recoryn')
PY = REPO / ".venv" / "Scripts" / "python.exe"


def git(*args, cwd=REPO, env=None, input=None):
    try:
        return subprocess.run(
            ["git", *args], cwd=cwd, env=env, input=input, capture_output=True, check=True
        ).stdout
    except subprocess.CalledProcessError as error:
        if error.stderr:
            sys.stderr.buffer.write(error.stderr)
            sys.stderr.buffer.flush()
        record.setdefault("git_failures", []).append({
            "command": error.cmd, "cwd": str(cwd), "exit": error.returncode,
            "stdout": (error.stdout or b"").decode("utf-8", "replace"),
            "stderr": (error.stderr or b"").decode("utf-8", "replace"),
        })
        try:
            (out / "qa.json").write_text(
                json.dumps(record, ensure_ascii=False, indent=2) + "\n", "utf-8"
            )
        except OSError as logging_error:
            print(f"QA failure record could not be written: {logging_error}", file=sys.stderr)
        raise


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out = (REPO / sys.argv[2]).resolve()
steps = "static,pytest,coverage,wheel"
if "--steps" in sys.argv:
    steps = sys.argv[sys.argv.index("--steps") + 1]
steps = set(steps.split(","))
out.mkdir(parents=True, exist_ok=False)
record: dict = {"spec": sys.argv[1], "base": spec["base"], "started": time.time(),
                "tool": "qa_crlf_tree_v2", "shared_repo_writes": 0}

clone = out / "clone"
git("init", "-q", str(clone), cwd=out)
(clone / ".git" / "objects" / "info" / "alternates").write_text(
    (REPO / ".git" / "objects").resolve().as_posix() + "\n", encoding="utf-8", newline="\n"
)

index = Path(tempfile.mkdtemp(prefix="recoryn-qa-index-", dir=clone / ".git")) / "index"
env = {**os.environ, "GIT_INDEX_FILE": str(index)}
git("read-tree", spec["base"], cwd=clone, env=env)
for path, item in spec["files"].items():
    frozen = (REPO / item["source"]).read_bytes()
    assert b"\r" not in frozen and sha(frozen) == item["lf_sha256"], path
    blob = git("hash-object", "-w", "--no-filters", "--stdin", cwd=clone, env=env, input=frozen).decode().strip()
    git("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, path), cwd=clone, env=env)
tree = git("write-tree", cwd=clone, env=env).decode().strip()
if "expected_tree" in spec:
    assert tree == spec["expected_tree"], (tree, spec["expected_tree"])
changed = git("diff", "--name-only", spec["base"], tree, cwd=clone, env=env).decode().splitlines()
assert set(changed) == set(spec["files"]), changed
commit = git("commit-tree", tree, "-p", spec["base"], "-m", "qa only", cwd=clone, env=env).decode().strip()
record.update({"tree": tree, "qa_commit": commit, "changed": sorted(changed)})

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

# R6 scope: TEMP and tool caches remain in the owned output.
# Any actual D: path limitation remains infrastructure evidence, never product PASS.
tmp = out / "t"
tmp.mkdir()
record["tmp"] = str(tmp)
# Children (subprocess tests, pytest-cov subprocess hook) must import the clone, not the
# editable install of the shared working tree; CI installs its own checkout with `-e .`.
run_env = {
    **os.environ,
    "QT_QPA_PLATFORM": "offscreen",
    "HF_HUB_OFFLINE": "1",
    "RUFF_CACHE_DIR": str(out / "ruff-cache"),
    "MYPY_CACHE_DIR": str(out / "mypy-cache"),
    "PIP_CACHE_DIR": str(out / "pip-cache"),
    "PYTHONDONTWRITEBYTECODE": "1",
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
    record["active_step"] = name
    with (out / (name + ".stdout.log")).open("wb") as stdout, (out / (name + ".stderr.log")).open("wb") as stderr:
        child = subprocess.Popen(args, cwd=clone, env=run_env, stdout=stdout, stderr=stderr)
        record.setdefault("step_launches", {})[name] = {"pid": child.pid, "parent_pid": os.getpid(),
            "argv": args, "cwd": str(clone), "started": start,
            "PYTHONPATH": run_env["PYTHONPATH"], "TEMP": run_env["TEMP"]}
        (out / "qa.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", "utf-8")
        result = child.wait()
    record.setdefault("steps", {})[name] = {
        "exit": result, "seconds": round(time.time() - start, 3),
        "tail": (out / (name + ".stdout.log")).read_text("utf-8", errors="replace").strip().splitlines()[-3:],
    }
    record["active_step"] = None
    (out / "qa.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", "utf-8")
    return result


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
