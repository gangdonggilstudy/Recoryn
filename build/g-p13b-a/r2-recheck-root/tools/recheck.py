"""G-P13b-a r2 recheck (root non-author): git archive 8a11ecf (LF: autocrlf=false, blob-checked;
CRLF: autocrlf=true, each file checked to normalise back to its blob) + the r2 candidate (5 files,
sha-checked against the author report), optionally one mutant (exact replacement, count == 1).
One pytest process (python -I), junit parsed, tree and temp deleted afterwards.

usage: recheck.py <label> <lf|crlf> [--mutant ID] [-- <pytest selection...>]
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
ROOT = REPO / "build/g-p13b-a/r2-recheck-root"
CAND = REPO / "build/g-p13b-a/r2/candidate"
BASE = "8a11ecf1c45e804c5082c29add30bee4d969d938"
PY = REPO / ".venv/Scripts/python.exe"
AIO = "src/recoryn/models/_artifact_io.py"
UIM = "src/recoryn/ui/models.py"
CANDIDATE = {  # r2 report.md section 4
    AIO: "332b1d308c4a1b26a8c2a9feab06226f17cbcc415362314fde70a6f1f43f533c",
    UIM: "5687c8946cd7ae942bbe7a40851b2ed69562b4aaee87a2771cb128387cf9b3d6",
    "tests/unit/test_manual_models.py": "d5ead0c6b3ec837cfb150da0a60d9de8086f0103aa1caa4492c7576ee7440fca",
    "tests/ui/test_manual_model_ui.py": "cfc9eecd6808ddd7102fa17dcbee3c457af0a764100651c3a3fc4d45bc2acbd2",
    "docs/testing/g13-manual-model-cases.md": "73f079bdab61ffccf6efad437f6617b029dae8bdbc54efc2795cd2f3a81415d7",
}
MODULES = ["tests/unit/test_manual_models.py", "tests/ui/test_manual_model_ui.py"]
ORDER = ("        release_low_space()  # first, so its failed cleanups are counted below\n"
         "        count = cleanup_pending()\n")
MUTANTS = {
    # reviewer pB definition (review-pb-r1/tools/prepare.py:58-63): count before release
    "PB-O1": (UIM, ORDER,
              "        count = cleanup_pending()\n"
              "        release_low_space()  # first, so its failed cleanups are counted below\n"),
    # root recheck: the low-space release closes without registering a failed cleanup as pending
    "RC-NOPEND": (AIO,
                  "    for bundle in chosen:\n        _close_now(bundle)\n    return len(chosen)\n",
                  "    for bundle in chosen:\n        bundle.close()\n    return len(chosen)\n"),
    # root recheck: the tick skips the low-space release while any cleanup is pending
    "RC-SKIP": (UIM, ORDER,
                "        if not cleanup_pending():\n"
                "            release_low_space()  # first, so its failed cleanups are counted below\n"
                "        count = cleanup_pending()\n"),
}
sha = lambda b: hashlib.sha256(b).hexdigest()
blob_id = lambda b: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def memory() -> dict:
    ps = "$o=Get-CimInstance Win32_OperatingSystem; $o.FreePhysicalMemory/1MB; $o.FreeVirtualMemory/1MB"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split()
    return {"ram_gb": round(float(out[0]), 2), "commit_free_gb": round(float(out[1]), 2)}


def git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, check=True).stdout


def to_crlf(b: bytes) -> bytes:
    return b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def build(tree: Path, eol: str, mutant: str | None) -> dict:
    blobs = {}
    for line in git("ls-tree", "-r", BASE).decode().splitlines():
        meta, name = line.split("\t", 1)
        if meta.split()[1] == "blob":
            blobs[name] = meta.split()[2]
    raw = git("-c", f"core.autocrlf={'true' if eol == 'crlf' else 'false'}", "archive", "--format=tar", BASE)
    overlay = {}
    for rel, digest in CANDIDATE.items():
        data = (CAND / rel).read_bytes()
        assert sha(data) == digest and b"\r" not in data, rel
        overlay[rel] = data
    mutant_sha = None
    if mutant:
        rel, old, new = MUTANTS[mutant]
        text = overlay[rel].decode("utf-8")
        assert text.count(old) == 1, (mutant, "count", text.count(old))
        data = text.replace(old, new).encode("utf-8")
        compile(data, mutant, "exec")
        overlay[rel] = data
        mutant_sha = sha(data)
    count, crlf_files = 0, 0
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            if not m.isfile():
                continue
            data = tar.extractfile(m).read()
            if eol == "lf":
                assert blob_id(data) == blobs[m.name], m.name
            else:  # autocrlf=true: either verbatim (-text / binary) or CRLF that normalises back
                if blob_id(data) != blobs[m.name]:  # -text files with CRLF blobs stay verbatim
                    crlf_files += 1
                    assert blob_id(data.replace(b"\r\n", b"\n")) == blobs[m.name], m.name
            if m.name in overlay:
                data = overlay.pop(m.name)
                if eol == "crlf":
                    data = to_crlf(data)
            p = tree / m.name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            count += 1
    assert count == len(blobs), (count, len(blobs))
    assert not overlay, sorted(overlay)  # every candidate path exists in BASE
    info = {"archive_files": count, "crlf_files": crlf_files, "mutant_sha256": mutant_sha,
            "tree_sha256": {rel: sha((tree / rel).read_bytes()) for rel in CANDIDATE}}
    if eol == "crlf":
        for rel in [*MODULES, AIO, UIM, "tests/resource_fakes.py"]:
            b = (tree / rel).read_bytes()
            assert b.count(b"\r\n") == b.count(b"\n") > 0, rel
    return info


def junit(path: Path) -> dict:
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    cases, failed, skipped = [], [], []
    for s in suites:
        for c in s.iter("testcase"):
            name = f"{c.get('classname')}::{c.get('name')}"
            cases.append(name)
            if c.find("failure") is not None or c.find("error") is not None:
                el = c.find("failure") if c.find("failure") is not None else c.find("error")
                failed.append({"case": name, "message": (el.get("message") or "")[:300]})
            if c.find("skipped") is not None:
                skipped.append(name)
    ids = sorted({n.split("[", 1)[1].rstrip("]") for n in cases if "[G13B-A-" in n})
    return {"tests": len(cases), "failed": failed, "skipped": skipped, "g13b_a_ids": ids,
            "passed": len(cases) - len(failed) - len(skipped)}


def main(argv: list[str]) -> int:
    sel = argv[argv.index("--") + 1:] if "--" in argv else list(MODULES)
    head = argv[:argv.index("--")] if "--" in argv else argv
    label, eol = head[0], head[1]
    mutant = head[head.index("--mutant") + 1] if "--mutant" in head else None
    out = ROOT / "runs" / label
    out.mkdir(parents=True, exist_ok=False)
    mem = memory()
    if mem["ram_gb"] < 6 or mem["commit_free_gb"] < 2:
        (out / "summary.json").write_text(json.dumps({"label": label, "hold": mem}) + "\n", encoding="utf-8")
        print("HOLD", mem)
        return 2
    work = ROOT / f"w-{label}"
    tree, tmp = work / "tree", work / "tmp"
    tree.mkdir(parents=True)
    tmp.mkdir(parents=True)
    try:
        info = build(tree, eol, mutant)
        env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", "PYTHONPATH")}
        env.update(QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1", TEMP=str(tmp), TMP=str(tmp))
        args = ["-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
                f"--basetemp={tmp / 'bt'}", f"--junitxml={out / 'junit.xml'}", *sel]
        boot = ("import sys; sys.path[:0] = [sys.argv[1], sys.argv[2]]; import pytest; "
                "sys.exit(pytest.main(sys.argv[3:]))")
        cmd = [str(PY), "-I", "-B", "-c", boot, str(tree / "src"), str(tree), *args]
        t0 = time.time()
        proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=1800)
        wall = round(time.time() - t0, 1)
        (out / "stdout.log").write_bytes(proc.stdout)
        (out / "stderr.log").write_bytes(proc.stderr)
        res = junit(out / "junit.xml")
        summary = {"label": label, "eol": eol, "mutant": mutant, "selection": sel, "memory_before": mem,
                   "tree": info, "returncode": proc.returncode, "wall_s": wall, "result": res,
                   "tail": proc.stdout.decode("utf-8", "replace").strip().splitlines()[-1:]}
        (out / "summary.json").write_bytes((json.dumps(summary, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
        print(json.dumps({"label": label, "rc": proc.returncode, "wall_s": wall, "tests": res["tests"],
                          "passed": res["passed"], "failed": [f["case"] for f in res["failed"]],
                          "skipped": len(res["skipped"]), "ids": f"{len(res['g13b_a_ids'])}"
                          f" {res['g13b_a_ids'][:1]}..{res['g13b_a_ids'][-1:]}"}, ensure_ascii=False))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
