"""R3 checker runner (written fresh for this recheck; not the author's or R2's runner).

usage: run.py <label> <nox1|x1>
- Tree: `git -c core.autocrlf=false archive e76cf56`, every file checked against its blob id.
- Overlay (LF): r2b candidate ai_bridge.py, G11b test module, case document.
  'x1' also overlays the X1 r2 candidate main.py.
- Memory gate (RAM >= 6 GB, commit free >= 2 GB) right before the single pytest process.
- Tree and TEMP live under the session scratchpad and are deleted afterwards.
- Results: build/g11b-live-tick-defense/review-root-r3/runs/<label>/.
"""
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
R3 = REPO / "build/g11b-live-tick-defense/review-root-r3"
CAND = REPO / "build/g11b-live-tick-defense/r2b/candidate"
X1_MAIN = REPO / "build/gs-p01-x1-tick-fix/r2/candidate/src/recoryn/ui/main.py"
SCRATCH = Path(
    "C:/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/"
    "f22df8c0-e8c7-4912-85b0-0b1a919f47c1/scratchpad"
)
BASE = "e76cf56"
SRC_REL = "src/recoryn/ui/ai_bridge.py"
MAIN_REL = "src/recoryn/ui/main.py"
TEST_REL = "tests/ui/test_g11b_live_tick_defense_ui.py"
DOC_REL = "docs/testing/g11-resource-policy-cases.md"
EXPECT = {
    SRC_REL: "1327f9e2d96bfa3b7770cb55c46d7afd86a70abdaf10f1295f5bac835727c279",
    TEST_REL: "9e8efd523ef2c7e82d4d3ceab6ce94b95c6ddd82675577fb348277f10caa25ab",
    DOC_REL: "7efea562b1ef2d591befacdf60a6b1ca5d823e38fdb772054fa95995c325647e",
    MAIN_REL: "03105b52c5753b4d48367ef2470332c3d69c4f2f3f69abcbc1d753e570a270cc",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def memory() -> dict:
    ps = "$o=Get-CimInstance Win32_OperatingSystem; $o.FreePhysicalMemory/1MB; $o.FreeVirtualMemory/1MB"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split()
    return {"ram_gb": round(float(out[0]), 2), "commit_free_gb": round(float(out[1]), 2)}


def git(*args: str, binary: bool = False):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, check=True, text=not binary).stdout


def build(tree: Path, x1: bool) -> dict:
    commit = git("rev-parse", BASE).strip()
    blobs = {}
    for line in git("ls-tree", "-r", commit).splitlines():
        meta, path = line.split("\t", 1)
        if meta.split()[1] == "blob":
            blobs[path] = meta.split()[2]
    tar_bytes = git("-c", "core.autocrlf=false", "archive", "--format=tar", commit, binary=True)
    overlay = {rel: (CAND / rel).read_bytes() for rel in (SRC_REL, TEST_REL, DOC_REL)}
    if x1:
        overlay[MAIN_REL] = X1_MAIN.read_bytes()
    for rel, data in overlay.items():
        assert sha(data) == EXPECT[rel], (rel, sha(data))
        assert b"\r" not in data, rel
    files, crlf_files, replaced, added = 0, 0, [], []
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for member in tar.getmembers():
            if not member.isfile():
                continue
            data = tar.extractfile(member).read()
            assert blob_id(data) == blobs[member.name], member.name
            if member.name in overlay:
                data = overlay.pop(member.name)
                replaced.append(member.name)
            if b"\r\n" in data and member.name.endswith(".py"):
                crlf_files += 1
            path = tree / member.name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            files += 1
    for rel, data in overlay.items():
        path = tree / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        added.append(rel)
    assert files == len(blobs), (files, len(blobs))
    return {
        "commit": commit,
        "archive_files": files,
        "py_files_with_crlf": crlf_files,
        "replaced": replaced,
        "added": added,
        "sha256": {rel: sha((tree / rel).read_bytes()) for rel in (SRC_REL, MAIN_REL, TEST_REL, DOC_REL)},
    }


def junit(path: Path) -> dict:
    root = ET.parse(path).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    cases = []
    for case in suite.iter("testcase"):
        outcome = "passed"
        for tag in ("failure", "error", "skipped"):
            if case.find(tag) is not None:
                outcome = tag
        cases.append({"name": case.get("name"), "outcome": outcome, "time": case.get("time")})
    return {k: suite.get(k) for k in ("tests", "failures", "errors", "skipped", "time")} | {"cases": cases}


def main() -> int:
    label, mode = sys.argv[1:3]
    assert mode in ("nox1", "x1")
    out = R3 / "runs" / label
    out.mkdir(parents=True, exist_ok=True)
    work = SCRATCH / f"r3-{label}"
    if work.exists():
        shutil.rmtree(work)
    tree, tmp = work / "tree", work / "tmp"
    tree.mkdir(parents=True)
    tmp.mkdir(parents=True)
    try:
        info = build(tree, mode == "x1")
        mem = memory()
        if mem["ram_gb"] < 6 or mem["commit_free_gb"] < 2:
            (out / "summary.json").write_text(json.dumps({"label": label, "held": mem}) + "\n", encoding="utf-8")
            print("MEMORY HOLD", mem)
            return 2
        env = dict(
            os.environ,
            PYTHONPATH=os.pathsep.join([str(tree / "src"), str(R3 / "probe")]),
            TEMP=str(tmp),
            TMP=str(tmp),
            QT_QPA_PLATFORM="offscreen",
            R3_PROBE_OUT=str(out / "probe.json"),
        )
        env.pop("PYTEST_ADDOPTS", None)
        env.pop("COVERAGE_PROCESS_START", None)
        cmd = [
            str(REPO / ".venv/Scripts/python.exe"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
            "-p", "r3probe", "-W", "error::ResourceWarning", f"--basetemp={tmp / 'bt'}",
            f"--junitxml={out / 'junit.xml'}", TEST_REL,
        ]
        t0 = time.time()
        proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=1800)
        wall = round(time.time() - t0, 1)
        (out / "stdout.log").write_bytes(proc.stdout)
        (out / "stderr.log").write_bytes(proc.stderr)
        mem_after = memory()
        summary = {
            "label": label, "mode": mode, "memory_before": mem, "memory_after": mem_after, "tree": info,
            "cmd": cmd[1:], "returncode": proc.returncode, "wall_s": wall,
            "tail": proc.stdout.decode("utf-8", "replace").strip().splitlines()[-1:],
            "junit": junit(out / "junit.xml"),
        }
        (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        brief = {k: summary[k] for k in ("label", "returncode", "wall_s", "tail", "memory_before", "memory_after")}
        print(json.dumps(brief, ensure_ascii=False))
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
