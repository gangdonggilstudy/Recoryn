"""GS-P03b reviewer runner with an audit hook (network/UNC event record); see run.py.

usage: run.py <label> <lf|crlf> [--mutant FILE] -- <pytest args...>
- Tree: `git archive e76cf56`; lf uses core.autocrlf=false, crlf uses core.autocrlf=true (the
  same conversion a Windows checkout gets, .gitattributes -text honoured). Every LF member is
  checked against its git blob id; for crlf the LF-normalised bytes are checked.
- Overlay: the two candidate test modules only (converted to CRLF for crlf). --mutant overlays
  src/recoryn/cli.py (converted for crlf).
- L34: free RAM >= 6 GB and free commit >= 2 GB, else no start. One pytest process.
- TEMP/TMP and --basetemp live in build/gs-p03b/review-root-r1/t/<label>; tree in w/<label>.
  Both are deleted afterwards. Records go to runs/<label>/.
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
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p03b"
HERE = UNIT / "review-root-r1"
BASE = "e76cf5630f30049a5f2cb3e741fb73016c19607a"
TESTS = ("tests/e2e/test_gsp03b_cli_output.py", "tests/ui/test_gsp03b_output_ui.py")
CLI = "src/recoryn/cli.py"


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def memory() -> dict:
    cmd = "$o=Get-CimInstance Win32_OperatingSystem; $o.FreePhysicalMemory/1MB; $o.FreeVirtualMemory/1MB"
    out = subprocess.run(
        ["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, check=True
    ).stdout.split()
    return {"ram_gb": round(float(out[0]), 2), "commit_free_gb": round(float(out[1]), 2)}


def to_crlf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def build(tree: Path, eol: str, mutant: Path | None) -> dict:
    listing = subprocess.run(
        ["git", "-C", str(REPO), "ls-tree", "-r", BASE], capture_output=True, text=True, check=True
    ).stdout
    blobs = {}
    for line in listing.splitlines():
        meta, name = line.split("\t", 1)
        if meta.split()[1] == "blob":
            blobs[name] = meta.split()[2]
    autocrlf = "true" if eol == "crlf" else "false"
    tar_bytes = subprocess.run(
        ["git", "-C", str(REPO), "-c", f"core.autocrlf={autocrlf}", "archive", "--format=tar", BASE],
        capture_output=True,
        check=True,
    ).stdout
    overlay = {rel: (UNIT / "candidate" / rel).read_bytes() for rel in TESTS}
    if mutant is not None:
        overlay[CLI] = mutant.read_bytes()
    files = crlf_files = 0
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for member in tar.getmembers():
            if not member.isfile():
                continue
            data = tar.extractfile(member).read()
            normalised = data if eol == "lf" else data.replace(b"\r\n", b"\n")
            if blob_id(normalised) != blobs[member.name] and blob_id(data) != blobs[member.name]:
                raise AssertionError(f"blob mismatch {member.name}")
            crlf_files += b"\r\n" in data
            target = tree / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            files += 1
    for rel, data in overlay.items():
        if eol == "crlf":
            data = to_crlf(data)
        target = tree / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return {
        "archive_files": files,
        "archive_files_with_crlf": crlf_files,
        "cli_sha256": hashlib.sha256((tree / CLI).read_bytes()).hexdigest(),
        "tests_sha256": {rel: hashlib.sha256((tree / rel).read_bytes()).hexdigest() for rel in TESTS},
        "tests_crlf": {rel: (tree / rel).read_bytes().count(b"\r\n") for rel in TESTS},
    }


def main() -> int:
    argv = sys.argv[1:]
    sep = argv.index("--")
    label, eol, *rest = argv[:sep]
    assert eol in {"lf", "crlf"}
    pytest_args = argv[sep + 1 :]
    mutant = Path(rest[rest.index("--mutant") + 1]) if "--mutant" in rest else None
    out = HERE / "runs" / label
    out.mkdir(parents=True, exist_ok=True)
    tree = HERE / "w" / label
    tmp = HERE / "t" / label
    for folder in (tree, tmp):
        if folder.exists():
            shutil.rmtree(folder)
    mem = memory()
    if mem["ram_gb"] < 6 or mem["commit_free_gb"] < 2:
        (out / "summary.json").write_text(json.dumps({"label": label, "held": mem}) + "\n", "utf-8")
        print(json.dumps({"label": label, "held": mem}))
        return 3
    info = build(tree, eol, mutant)
    tmp.mkdir(parents=True)
    env = dict(os.environ)
    for key in ("PYTEST_ADDOPTS", "PYTHONPATH", "PYTHONHOME"):
        env.pop(key, None)
    env.update(
        PYTHONPATH=os.pathsep.join((str(tree / "src"), str(tree))),
        TEMP=str(tmp),
        TMP=str(tmp),
        QT_QPA_PLATFORM="offscreen",
        PYTHONDONTWRITEBYTECODE="1",
        HF_HUB_OFFLINE="1",
        HF_HUB_DISABLE_TELEMETRY="1",
    )
    python = str(REPO / ".venv/Scripts/python.exe")
    where = subprocess.run(
        [python, "-c", "import recoryn.cli, sys; print(recoryn.cli.__file__)"],
        cwd=tree,
        env=env,
        capture_output=True,
        text=True,
    ).stdout.strip()
    env["GSP03B_AUDIT_OUT"] = str(out / "audit.json")
    cmd = [
        python, str(HERE / "scripts" / "audit" / "audit_pytest.py"), "-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
        f"--basetemp={tmp / 'bt'}", f"--junitxml={out / 'junit.xml'}", *pytest_args,
    ]
    started = time.time()
    proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=1800)
    wall = round(time.time() - started, 1)
    (out / "stdout.log").write_bytes(proc.stdout)
    (out / "stderr.log").write_bytes(proc.stderr)
    summary = {
        "label": label, "eol": eol, "mutant": str(mutant) if mutant else None,
        "mutant_sha256": hashlib.sha256(mutant.read_bytes()).hexdigest() if mutant else None,
        "memory_before": mem, "tree": info, "recoryn_cli_imported_from": where,
        "cmd": cmd[1:], "returncode": proc.returncode, "wall_s": wall,
        "tail": proc.stdout.decode("utf-8", "replace").strip().splitlines()[-1:],
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", "utf-8")
    shutil.rmtree(tree)
    shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps({k: summary[k] for k in ("label", "returncode", "wall_s", "tail", "memory_before")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
