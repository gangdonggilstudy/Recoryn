"""GS-P01a review root r1 runner (reviewer-owned, independent of the author's run_tests.py).

usage: rv_run.py <label> <eol lf|crlf> [--product base|cand|PATH] [--overlay REL=SRC ...]
                 [--repeat N] -- <pytest args...>
- Tree: git archive ddbb909 (core.autocrlf=false), every member checked against its git blob id.
- --product base: BASE privacy.py; cand: candidate privacy.py; PATH: that file as privacy.py.
- --overlay: extra files (REL path in tree = SRC file). The new test module is always overlaid.
- crlf: every .py in the tree is converted to CRLF (overlays included).
- L34 memory gate before each pytest process: free RAM >= 6 GB and commit free >= 2 GB.
- TEMP/TMP/basetemp under build/gs-p01a/review-root-r1/tmp/<label>; tree and tmp are removed at the end.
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
RV = UNIT / "review-root-r1"
BASE = "ddbb909"
SRC_REL = "src/recoryn/ui/privacy.py"
NEW_TEST = "tests/ui/test_gsp01a_consent_status_ui.py"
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


def build(tree: Path, eol: str, product: str, overlays: dict[str, Path]) -> dict:
    ls = subprocess.run(
        ["git", "-C", str(REPO), "ls-tree", "-r", BASE], capture_output=True, text=True, check=True
    ).stdout
    blobs = {ln.split("\t", 1)[1]: ln.split()[2] for ln in ls.splitlines() if ln.split()[1] == "blob"}
    tar_bytes = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE],
        capture_output=True,
        check=True,
    ).stdout
    over: dict[str, bytes] = {NEW_TEST: (UNIT / "candidate" / NEW_TEST).read_bytes()}
    if product == "cand":
        over[SRC_REL] = (UNIT / "candidate" / SRC_REL).read_bytes()
    elif product != "base":
        over[SRC_REL] = Path(product).read_bytes()
    for rel, src in overlays.items():
        over[rel] = src.read_bytes()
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
    for rel, data in pending.items():
        if eol == "crlf" and rel.endswith(".py"):
            data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        path = tree / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    hashes = {
        rel: hashlib.sha256((tree / rel).read_bytes()).hexdigest()
        for rel in sorted(set(over) | {SRC_REL})
    }
    crlf_py = sum(
        1 for p in tree.rglob("*.py") if b"\r\n" in p.read_bytes()
    )
    return {"archive_files": count, "sha256": hashes, "py_with_crlf": crlf_py}


def parse_junit(path: Path) -> dict:
    root = ET.parse(path).getroot()
    cases = []
    for case in root.iter("testcase"):
        outcome = "passed"
        for child in case:
            if child.tag in ("failure", "error"):
                outcome = child.tag
            elif child.tag == "skipped":
                outcome = "skipped"
        cases.append({"name": case.get("name"), "classname": case.get("classname"), "outcome": outcome})
    return {"cases": cases}


def main() -> int:
    argv = sys.argv[1:]
    sep = argv.index("--")
    head, pytest_args = argv[:sep], argv[sep + 1 :]
    label, eol, *rest = head
    product = "cand"
    overlays: dict[str, Path] = {}
    repeat = 1
    i = 0
    while i < len(rest):
        if rest[i] == "--product":
            product = rest[i + 1]
            i += 2
        elif rest[i] == "--overlay":
            rel, src = rest[i + 1].split("=", 1)
            overlays[rel] = Path(src)
            i += 2
        elif rest[i] == "--repeat":
            repeat = int(rest[i + 1])
            i += 2
        else:
            raise SystemExit(f"unknown option {rest[i]}")
    out = RV / "runs" / label
    out.mkdir(parents=True, exist_ok=True)
    tree = RV / "trees" / label
    tmp = RV / "tmp" / label
    for path in (tree, tmp):
        if path.exists():
            shutil.rmtree(path)
    tmp.mkdir(parents=True)
    info = build(tree, eol, product, overlays)
    env = dict(
        os.environ,
        PYTHONPATH=os.pathsep.join([str(tree / "src"), str(tree), str(RV / "work")]),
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
        junit = out / (f"junit-{n}.xml" if repeat > 1 else "junit.xml")
        audit = out / (f"audit-{n}.json" if repeat > 1 else "audit.json")
        env["RV_AUDIT_OUT"] = str(audit)
        cmd = [
            str(PY), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "rvaudit",
            "-W", "error::ResourceWarning", f"--basetemp={tmp / f'bt{n}'}", f"--junitxml={junit}",
            *pytest_args,
        ]
        t0 = time.time()
        proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=1800)
        wall = round(time.time() - t0, 1)
        suffix = f"-{n}" if repeat > 1 else ""
        (out / f"stdout{suffix}.log").write_bytes(proc.stdout)
        (out / f"stderr{suffix}.log").write_bytes(proc.stderr)
        parsed = parse_junit(junit) if junit.exists() else {"cases": []}
        outcomes: dict[str, int] = {}
        for case in parsed["cases"]:
            outcomes[case["outcome"]] = outcomes.get(case["outcome"], 0) + 1
        failed = sorted(c["name"] for c in parsed["cases"] if c["outcome"] in ("failure", "error"))
        runs.append(
            {
                "n": n,
                "memory": mem,
                "returncode": proc.returncode,
                "wall_s": wall,
                "outcomes": outcomes,
                "failed": failed,
                "tail": proc.stdout.decode("utf-8", "replace").strip().splitlines()[-1:],
                "audit": json.loads(audit.read_text(encoding="utf-8"))["events"] if audit.exists() else None,
            }
        )
    summary = {
        "label": label,
        "eol": eol,
        "product": product,
        "overlays": {k: str(v) for k, v in overlays.items()},
        "tree": info,
        "pytest_args": pytest_args,
        "runs": runs,
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.rmtree(tree, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    brief = [
        {k: r.get(k) for k in ("n", "returncode", "wall_s", "outcomes", "tail")} | {"nfail": len(r.get("failed", []))}
        for r in runs
    ]
    print(json.dumps({"label": label, "runs": brief}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
