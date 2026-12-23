"""GS-P01a root recheck R2 runner (reviewer-owned, independent of the author's run_tests.py).

usage: rv2_run.py <label> <lf|crlf> <base|cand> <final|attempt1|attempt1b> [--repeat N] -- <pytest args...>
- Tree: git archive ddbb909 (core.autocrlf=false), every member checked against its git blob id.
- Product: base = ddbb909 privacy.py; cand = build/gs-p01a/r2/candidate privacy.py.
- tests/ui/test_secret_lifetime_ui.py = review-root-r2/work/variants/test_secret_lifetime_ui.<helper>.py
  (final is byte-identical to the r2 candidate file).
- crlf: every .py in the tree converted to CRLF.
- L34 memory gate before each pytest process (RAM >= 6 GB, commit free >= 2 GB); one process at a time.
- Tree and TEMP under build/gs-p01a/review-root-r2/{trees,tmp}/<label>, removed at the end.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01a"
RV = UNIT / "review-root-r2"
BASE = "ddbb909"
SRC_REL = "src/recoryn/ui/privacy.py"
TEST_REL = "tests/ui/test_secret_lifetime_ui.py"
PY = REPO / ".venv/Scripts/python.exe"


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def memory() -> dict:
    ps = (
        "$o=Get-CimInstance Win32_OperatingSystem; "
        "'{0} {1}' -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)"
    )
    out = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True
    ).stdout.split()
    return {"ram_gb": round(float(out[0]), 2), "commit_free_gb": round(float(out[1]), 2)}


def build(tree: Path, eol: str, product: str, helper: str) -> dict:
    ls = subprocess.run(
        ["git", "-C", str(REPO), "ls-tree", "-r", BASE], capture_output=True, text=True, check=True
    ).stdout
    blobs = {ln.split("\t", 1)[1]: ln.split()[2] for ln in ls.splitlines() if ln.split()[1] == "blob"}
    tar_bytes = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE],
        capture_output=True,
        check=True,
    ).stdout
    over: dict[str, bytes] = {
        TEST_REL: (RV / "work/variants" / f"test_secret_lifetime_ui.{helper}.py").read_bytes()
    }
    if product == "cand":
        over[SRC_REL] = (UNIT / "r2/candidate" / SRC_REL).read_bytes()
    elif product != "base":
        raise SystemExit(product)
    pending = dict(over)
    count = 0
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for member in tar.getmembers():
            if not member.isfile():
                continue
            data = tar.extractfile(member).read()
            assert blob_id(data) == blobs[member.name], member.name
            data = pending.pop(member.name, data)
            if eol == "crlf" and member.name.endswith(".py"):
                data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            path = tree / member.name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            count += 1
    assert not pending, pending.keys()
    hashes = {rel: hashlib.sha256((tree / rel).read_bytes()).hexdigest() for rel in (SRC_REL, TEST_REL)}
    lf_hashes = {
        rel: hashlib.sha256((tree / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for rel in (SRC_REL, TEST_REL)
    }
    return {"archive_files": count, "sha256": hashes, "sha256_lf": lf_hashes}


def parse_junit(path: Path) -> list[dict]:
    root = ET.parse(path).getroot()
    cases = []
    for case in root.iter("testcase"):
        outcome, message = "passed", None
        for child in case:
            if child.tag in ("failure", "error"):
                outcome, message = child.tag, (child.get("message") or "")[:400]
            elif child.tag == "skipped":
                outcome = "skipped"
        cases.append(
            {"name": case.get("name"), "outcome": outcome, "time": float(case.get("time") or 0), "message": message}
        )
    return cases


def main() -> int:
    argv = sys.argv[1:]
    sep = argv.index("--")
    head, pytest_args = argv[:sep], argv[sep + 1 :]
    label, eol, product, helper, *rest = head
    repeat = int(rest[rest.index("--repeat") + 1]) if "--repeat" in rest else 1
    out = RV / "runs" / label
    out.mkdir(parents=True, exist_ok=True)
    tree = RV / "trees" / label
    tmp = RV / "tmp" / label
    for path in (tree, tmp):
        if path.exists():
            shutil.rmtree(path)
    tmp.mkdir(parents=True)
    info = build(tree, eol, product, helper)
    env = dict(
        os.environ,
        PYTHONPATH=os.pathsep.join([str(tree / "src"), str(tree)]),
        TEMP=str(tmp),
        TMP=str(tmp),
        QT_QPA_PLATFORM="offscreen",
        PYTHONDONTWRITEBYTECODE="1",
    )
    env.pop("PYTEST_ADDOPTS", None)
    runs = []
    for n in range(repeat):
        mem = memory()
        if not (mem["ram_gb"] >= 6 and mem["commit_free_gb"] >= 2):
            runs.append({"n": n, "memory": mem, "held": True})
            break
        suffix = f"-{n}" if repeat > 1 else ""
        junit = out / f"junit{suffix}.xml"
        cmd = [
            str(PY), "-m", "pytest", "-q", "-p", "no:cacheprovider",
            "-W", "error::ResourceWarning", f"--basetemp={tmp / f'bt{n}'}", f"--junitxml={junit}",
            *pytest_args,
        ]
        t0 = time.time()
        proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=900)
        wall = round(time.time() - t0, 1)
        (out / f"stdout{suffix}.log").write_bytes(proc.stdout)
        (out / f"stderr{suffix}.log").write_bytes(proc.stderr)
        cases = parse_junit(junit) if junit.exists() else []
        runs.append(
            {
                "n": n,
                "memory": mem,
                "returncode": proc.returncode,
                "wall_s": wall,
                "cases": cases,
                "tail": proc.stdout.decode("utf-8", "replace").strip().splitlines()[-1:],
            }
        )
    summary = {
        "label": label,
        "eol": eol,
        "product": product,
        "helper": helper,
        "tree": info,
        "pytest_args": pytest_args,
        "runs": runs,
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.rmtree(tree, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    brief = [
        {
            "n": r.get("n"),
            "mem": r.get("memory"),
            "rc": r.get("returncode"),
            "wall": r.get("wall_s"),
            "cases": [(c["name"][-40:], c["outcome"], round(c["time"], 2), (c["message"] or "")[:120]) for c in r.get("cases", [])],
        }
        for r in runs
    ]
    print(json.dumps({"label": label, "runs": brief}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
