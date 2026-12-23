"""TEST-CODEC-ORDER-S3-REVIEW-R1 (pA, non-author): run exact pytest node lists on a copy.

usage: python -I run.py LABEL COMMIT lf|crlf NODES_TXT [--mutant JSON] [--timeout S]
  COMMIT: git commit whose tree is the copy (b1ad8f3 = BASE G1U, d2c4f078 = exact candidate).
  NODES_TXT: one node id per line, run in that order (-p no:randomly).
  --mutant: {"file", "old", "new"} applied exactly once to the copy.
Writes only review-pa-r1/runs/LABEL/ (must not exist). Copy and TEMP are deleted afterwards.
"""

import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

REPO = Path("D:/project/Recoryn")
HERE = REPO / "build/test-codec-order-s3/review-pa-r1"
PY = str(REPO / ".venv/Scripts/python.exe")
TMPROOT = Path("C:/Users/gangd/AppData/Local/Temp/rcy-pa-codec")


def memory() -> str:
    return subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command",
         "$o=Get-CimInstance Win32_OperatingSystem; 'RAM {0:N1} GB, commit {1:N1} GB' -f "
         "($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)"],
        capture_output=True, text=True,
    ).stdout.strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("commit")
    ap.add_argument("eol", choices=("lf", "crlf"))
    ap.add_argument("nodes")
    ap.add_argument("--mutant")
    ap.add_argument("--timeout", type=int, default=560)
    a = ap.parse_args()
    out = HERE / "runs" / a.label
    assert not out.exists(), "new label required"
    out.mkdir(parents=True)
    nodes = [line.strip() for line in Path(a.nodes).read_text("utf8").splitlines() if line.strip()]
    assert len(nodes) == len(set(nodes))
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", a.commit],
        check=True, capture_output=True,
    ).stdout
    work = TMPROOT / a.label
    assert not work.exists()
    root = work / "tree"
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(root, filter="data")
    mutant = None
    if a.mutant:
        mutant = json.loads(Path(a.mutant).read_text("utf8"))
        target = root / mutant["file"]
        text = target.read_bytes().decode("utf8")
        assert text.count(mutant["old"]) == 1, "mutant span must occur exactly once"
        target.write_bytes(text.replace(mutant["old"], mutant["new"]).encode("utf8"))
    if a.eol == "crlf":
        for path in root.rglob("*.py"):
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    watched = ["src/recoryn/schema.py", "tests/unit/test_schema_catalog.py",
               "tests/integration/test_management_codec_no_io.py",
               "tests/fixtures/g09_inventory_native_memory_literals_v1.json"]
    hashes = {rel: hashlib.sha256((root / rel).read_bytes()).hexdigest()
              for rel in watched if (root / rel).exists()}
    tmp = work / "tmp"
    tmp.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "PYTHON"))}
    env.update(PYTHONPATH=str(root / "src"), TEMP=str(tmp), TMP=str(tmp),
               PYTHONDONTWRITEBYTECODE="1", QT_QPA_PLATFORM="offscreen")
    record = {"label": a.label, "commit": a.commit, "eol": a.eol, "nodes": len(nodes),
              "archive_sha256": hashlib.sha256(raw).hexdigest(), "files_sha256": hashes,
              "mutant": mutant, "memory_before": memory()}
    started = time.time()
    proc = subprocess.run(
        [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly",
         "-W", "error::ResourceWarning", "--basetemp", str(tmp / "bt"),
         "--junitxml=" + str(out / "junit.xml"), *nodes],
        cwd=root, env=env, capture_output=True, timeout=a.timeout,
    )
    record["seconds"] = round(time.time() - started, 1)
    record["exit"] = proc.returncode
    record["tail"] = proc.stdout.decode("utf8", "replace").strip().splitlines()[-3:]
    record["files_unchanged"] = all(
        hashlib.sha256((root / rel).read_bytes()).hexdigest() == sha for rel, sha in hashes.items())
    (out / "pytest.log").write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
    shutil.rmtree(work, ignore_errors=True)
    record["temp_removed"] = not work.exists()
    (out / "summary.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", "utf8")
    print(json.dumps({k: record[k] for k in ("label", "exit", "seconds", "tail", "files_unchanged")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
