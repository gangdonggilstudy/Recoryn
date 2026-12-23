"""G11b-LIVE-TICK-DEFENSE r2b author runner (r2 runner, candidate root r2b) (r1 runner + G11B_BASE + G11B_X1_MAIN overlay) (adapted from build/gs-p01a/r2/work/run_tests.py).

usage: run_tests.py <label> <base|cand> <lf|crlf> [--mutant FILE] -- <pytest args...>
- Tree: git archive ddbb909 (core.autocrlf=false), each file checked against its git blob id.
  'cand' overlays the candidate ai_bridge.py; both overlay the new test module.
  --mutant overlays a mutant ai_bridge.py instead. CRLF converts every .py.
- One pytest process. TEMP under C:. Results: build/g11b-live-tick-defense/runs/<label>/.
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
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g11b-live-tick-defense/r2b"
X1_MAIN_REL = "src/recoryn/ui/main.py"
BASE = "ddbb909b317856a22ee072577b5ae7ff1dd95aa2"
BASE = os.environ.get("G11B_BASE", BASE)  # re-check on a later main (same ai_bridge.py bytes)
TEST_REL = "tests/ui/test_g11b_live_tick_defense_ui.py"
SRC_REL = "src/recoryn/ui/ai_bridge.py"


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def memory() -> dict:
    ps = ("$o=Get-CimInstance Win32_OperatingSystem; "
          "'{0:N1} {1:N1}' -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)")
    out = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split()
    return {"ram_gb": float(out[0]), "commit_free_gb": float(out[1])}


def build(tree: Path, kind: str, eol: str, mutant: Path | None) -> dict:
    ls = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", BASE], capture_output=True, text=True, check=True).stdout
    blobs = {line.split("\t", 1)[1]: line.split()[2] for line in ls.splitlines() if line.split()[1] == "blob"}
    tar_bytes = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE],
                               capture_output=True, check=True).stdout
    overlay = {TEST_REL: (UNIT / "candidate" / TEST_REL).read_bytes()}
    if kind == "cand":
        overlay[SRC_REL] = (UNIT / "candidate" / SRC_REL).read_bytes()
    if mutant is not None:
        overlay[SRC_REL] = mutant.read_bytes()
    x1_main = os.environ.get("G11B_X1_MAIN")  # the X1-TICK-FIX candidate main.py (combined tree)
    if x1_main:
        overlay[X1_MAIN_REL] = Path(x1_main).read_bytes()
    count = 0
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for m in tar.getmembers():
            if not m.isfile():
                continue
            data = tar.extractfile(m).read()
            assert blob_id(data) == blobs[m.name], m.name
            data = overlay.pop(m.name, data)
            if eol == "crlf" and m.name.endswith(".py"):
                data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            p = tree / m.name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            count += 1
    for rel, data in overlay.items():  # the new test module is not in BASE
        if eol == "crlf" and rel.endswith(".py"):
            data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        p = tree / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    return {"files": count, "src_sha256": hashlib.sha256((tree / SRC_REL).read_bytes()).hexdigest(), "base": BASE,
            "main_sha256": hashlib.sha256((tree / X1_MAIN_REL).read_bytes()).hexdigest(),
            "test_sha256": hashlib.sha256((tree / TEST_REL).read_bytes()).hexdigest()}


def main() -> int:
    argv = sys.argv[1:]
    sep = argv.index("--")
    label, kind, eol, *rest = argv[:sep]
    pytest_args = argv[sep + 1:]
    mutant = Path(rest[rest.index("--mutant") + 1]) if "--mutant" in rest else None
    out = UNIT / "runs" / label
    out.mkdir(parents=True, exist_ok=True)
    tree = out / "tree"
    if tree.exists():
        shutil.rmtree(tree)
    mem = memory()
    assert mem["ram_gb"] >= 6 and mem["commit_free_gb"] >= 2, ("L34 hold", mem)
    info = build(tree, kind, eol, mutant)
    tmp = Path("C:/Users/gangd/AppData/Local/Temp") / f"rcy-p9-g11b-r2b-{label}"
    tmp.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=str(tree / "src") + os.pathsep + str(tree), TEMP=str(tmp), TMP=str(tmp),
               QT_QPA_PLATFORM="offscreen")
    env.pop("PYTEST_ADDOPTS", None)
    cmd = [str(REPO / ".venv/Scripts/python.exe"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
           "-W", "error::ResourceWarning", f"--basetemp={tmp / 'bt'}", f"--junitxml={out / 'junit.xml'}", *pytest_args]
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=3600)
    (out / "stdout.log").write_bytes(proc.stdout)
    (out / "stderr.log").write_bytes(proc.stderr)
    summary = {"label": label, "kind": kind, "eol": eol, "mutant": str(mutant) if mutant else None, "memory": mem,
               "tree": info, "cmd": cmd[3:], "returncode": proc.returncode, "wall_s": round(time.time() - t0, 1),
               "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-1:]}
    (out / "summary.json").write_bytes((json.dumps(summary, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    shutil.rmtree(tree)
    shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps({k: summary[k] for k in ("label", "returncode", "wall_s", "tail")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
