"""p9 review runner for G-P16b-1 (BASE 8a11ecf + overlay kind cand|prod|tests).

usage: run_tests.py <label> <base|cand> <lf|crlf> [--mutant REL=FILE] -- <pytest args...>
- Tree: git archive 8a11ecf (core.autocrlf=false), every file checked against its git blob id.
  Both kinds overlay the four candidate code/test files (and the case document when present).
  CRLF converts every .py.
- One pytest process. TEMP under C:. Candidate build/g-p13b-a/r2/candidate/, results build/g-p13b-a/r2/runs/<label>/.
- --mutant REL=FILE overlays one mutant file (REL is its repository path) over the candidate.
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
UNIT = REPO / "build/g-p16b-1"
OUT_ROOT = UNIT / "review-p9-r1"
PROBE = os.environ.get("P9_PROBE") == "1"
BASE = "8a11ecf1c45e804c5082c29add30bee4d969d938"
TEST_RELS = (
    "src/recoryn/app/device_policy.py",
    "tests/unit/test_device_policy.py",
    "tests/integration/test_device_policy.py",
    "tests/ui/test_device_policy_ui.py",
)
KINDS = {"cand": TEST_RELS, "prod": TEST_RELS[:1], "tests": TEST_RELS[1:]}
DOC_REL = "docs/testing/g16-device-policy-cases.md"
SRC_REL = "src/recoryn/app/device_policy.py"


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
    overlay = {rel: (UNIT / "candidate" / rel).read_bytes() for rel in KINDS[kind]}
    if kind != "prod" and (UNIT / "candidate" / DOC_REL).exists():
        overlay[DOC_REL] = (UNIT / "candidate" / DOC_REL).read_bytes()
    if PROBE:
        overlay["tests/integration/test_p9_probe.py"] = (OUT_ROOT / "probe/test_p9_probe.py").read_bytes()
    if mutant is not None:
        rel, _, source = str(mutant).partition("=")
        assert rel == SRC_REL, rel
        overlay[rel] = Path(source).read_bytes()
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
    tree_files = sum(1 for path in tree.rglob("*") if path.is_file())
    return {"archive_files": count, "tree_files": tree_files, "src_sha256": hashlib.sha256((tree / SRC_REL).read_bytes()).hexdigest(), "base": BASE,
            "test_sha256": {rel: hashlib.sha256((tree / rel).read_bytes()).hexdigest() for rel in TEST_RELS}}


def main() -> int:
    argv = sys.argv[1:]
    sep = argv.index("--")
    label, kind, eol, *rest = argv[:sep]
    pytest_args = argv[sep + 1:]
    mutant = rest[rest.index("--mutant") + 1] if "--mutant" in rest else None
    out = OUT_ROOT / "runs" / label
    out.mkdir(parents=True, exist_ok=True)
    tree = out / "tree"
    if tree.exists():
        shutil.rmtree(tree)
    mem = memory()
    assert mem["ram_gb"] >= 6 and mem["commit_free_gb"] >= 2, ("L34 hold", mem)
    info = build(tree, kind, eol, mutant)
    tmp = Path("C:/Users/gangd/AppData/Local/Temp") / f"rcy-p9-gp16b1-rv-{label}"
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
