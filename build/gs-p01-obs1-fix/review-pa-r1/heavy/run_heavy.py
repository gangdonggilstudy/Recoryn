"""Root-approved HEAVY run (pA, once): tests/ui/test_basis_a11y_ui.py on the candidate tree, LF.

usage: python -I run_heavy.py
Tree: `git -c core.autocrlf=false archive 4d7b297` + candidate 3 files (LF, hashes asserted).
One pytest process, foreground. Records memory before/after, timings and junit totals.
Writes only review-pa-r1/heavy/; the tree and pytest temp are removed afterwards.
"""

import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("D:/project/Recoryn")
HERE = REPO / "build/gs-p01-obs1-fix/review-pa-r1/heavy"
CAND = REPO / "build/gs-p01-obs1-fix/candidate"
PY = str(REPO / ".venv/Scripts/python.exe")
TMP = Path("C:/Users/gangd/AppData/Local/Temp/rcy-pa-obs1-heavy")
OVERLAY = {
    "src/recoryn/ui/main.py": "a738307cad3d2929302980fb8b9ac43e14f2d18e229f14412db8b3f792a9e368",
    "tests/ui/test_operation_busy_ui.py": "e7283087a7405ddcaf39a4aced5f26f3bef6e653d716b15e79d31d42743a0681",
    "docs/testing/gs-p01-obs1-cases.md": "72ce1eb301bc3c6ae19a25f1ffe1faa3594f58d19b876509a17ea8215cc10770",
}
MODULE = "tests/ui/test_basis_a11y_ui.py"


def memory() -> str:
    return subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command",
         "$o=Get-CimInstance Win32_OperatingSystem; 'RAM {0:N1} GB, commit {1:N1} GB' -f "
         "($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)"],
        capture_output=True, text=True,
    ).stdout.strip()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main() -> None:
    record: dict = {"module": MODULE, "tree": "4d7b297 + candidate 3 files, LF"}
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", "4d7b297"],
        check=True, capture_output=True,
    ).stdout
    root = TMP / "tree"
    assert not TMP.exists()
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(root, filter="data")
    for rel, sha in OVERLAY.items():
        data = (CAND / rel).read_bytes()
        assert hashlib.sha256(data).hexdigest() == sha, rel
        assert b"\r" not in data, rel
        (root / rel).write_bytes(data)
    record["module_sha256"] = hashlib.sha256((root / MODULE).read_bytes()).hexdigest()
    tmp = TMP / "tmp"
    tmp.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
    env.update(PYTHONPATH=str(root / "src"), TEMP=str(tmp), TMP=str(tmp),
               QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1")
    record["memory_before"] = memory()
    record["started"] = now()
    started = time.monotonic()
    proc = subprocess.run(
        [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
         "--basetemp", str(tmp / "bt"), "--junitxml=" + str(HERE / "junit.xml"), MODULE],
        cwd=root, env=env, capture_output=True, timeout=560,
    )
    record["seconds"] = round(time.monotonic() - started, 1)
    record["ended"] = now()
    record["memory_after"] = memory()
    record["exit"] = proc.returncode
    (HERE / "pytest.log").write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
    record["tail"] = proc.stdout.decode("utf8", "replace").strip().splitlines()[-3:]
    if (HERE / "junit.xml").exists():
        suite = ET.parse(HERE / "junit.xml").getroot()
        suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
        record["junit"] = {k: suite.get(k) for k in ("tests", "failures", "errors", "skipped", "time")}
        bad = []
        for case in suite.iter("testcase"):
            for tag in ("failure", "error"):
                node = case.find(tag)
                if node is not None:
                    bad.append({"name": case.get("name"), "kind": tag,
                                "message": (node.get("message") or "")[:300]})
        record["not_passed"] = bad[:50]
    shutil.rmtree(TMP, ignore_errors=True)
    record["temp_removed"] = not TMP.exists()
    (HERE / "summary.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", "utf8")
    print(json.dumps(record, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
