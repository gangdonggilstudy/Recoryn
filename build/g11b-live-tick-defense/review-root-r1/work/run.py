"""G11B-R1 reviewer runner (root's non-author reviewer; independent of the author's runner).

usage: run.py <label> <commit> <variant> <lf|crlf> [--x1] -- <pytest args...>
  variant: base | cand | <path to a mutant ai_bridge.py>
  LF tree  : git -c core.autocrlf=false archive <commit>; each file == its git blob.
  CRLF tree: git -c core.autocrlf=true  archive <commit> (the same conversion a Windows
             clone applies); each text file normalised back to LF == its git blob.
  The candidate test module is always overlaid (CRLF-converted for crlf).
  --x1: run build/x1-live-tick/test_x1_live_tick.py from a sibling folder with
        -I -c <tree>/pyproject.toml (same shape as build/x1-live-tick/run.sh).
One pytest process. TEMP/basetemp inside review-root-r1/t. The tree is deleted afterwards.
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
UNIT = REPO / "build/g11b-live-tick-defense"
ME = UNIT / "review-root-r1"
TEST_REL = "tests/ui/test_g11b_live_tick_defense_ui.py"
SRC_REL = "src/recoryn/ui/ai_bridge.py"
X1_TEST = REPO / "build/x1-live-tick/test_x1_live_tick.py"


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def memory() -> dict:
    ps = "$o=Get-CimInstance Win32_OperatingSystem; $o.FreePhysicalMemory/1MB; $o.FreeVirtualMemory/1MB"
    out = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True
    ).stdout.split()
    return {"ram_gb": round(float(out[0]), 2), "commit_free_gb": round(float(out[1]), 2)}


def crlf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def build(tree: Path, commit: str, variant: str, eol: str, extra: dict | None = None) -> dict:
    ls = subprocess.run(
        ["git", "-C", str(REPO), "ls-tree", "-r", commit], capture_output=True, text=True, check=True
    ).stdout
    blobs = {l.split("\t", 1)[1]: l.split()[2] for l in ls.splitlines() if l.split()[1] == "blob"}
    auto = "false" if eol == "lf" else "true"
    tar_bytes = subprocess.run(
        ["git", "-C", str(REPO), "-c", f"core.autocrlf={auto}", "archive", "--format=tar", commit],
        capture_output=True,
        check=True,
    ).stdout
    overlay = {TEST_REL: (UNIT / "candidate" / TEST_REL).read_bytes()}
    if variant == "cand":
        overlay[SRC_REL] = (UNIT / "candidate" / SRC_REL).read_bytes()
    elif variant != "base":
        overlay[SRC_REL] = Path(variant).read_bytes()
    for rel, path in (extra or {}).items():  # e.g. the X1 candidate main.py (combination)
        overlay[rel] = Path(path).read_bytes()
    count = crlf_files = 0
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for m in tar.getmembers():
            if not m.isfile():
                continue
            data = tar.extractfile(m).read()
            if blob_id(data) != blobs[m.name]:
                assert eol == "crlf" and blob_id(data.replace(b"\r\n", b"\n")) == blobs[m.name], m.name
                crlf_files += 1
            if m.name in overlay:
                data = overlay.pop(m.name)
                if eol == "crlf":
                    data = crlf(data)
            p = tree / m.name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            count += 1
    for rel, data in overlay.items():  # the new test module is not in the commit
        p = tree / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(crlf(data) if eol == "crlf" else data)
    src = (tree / SRC_REL).read_bytes()
    return {
        "files": count,
        "crlf_converted_files": crlf_files,
        "src_sha256_as_written": hashlib.sha256(src).hexdigest(),
        "src_sha256_lf": hashlib.sha256(src.replace(b"\r\n", b"\n")).hexdigest(),
        "src_has_crlf": b"\r\n" in src,
        "test_sha256_lf": hashlib.sha256(
            (tree / TEST_REL).read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest(),
    }


def junit_rows(path: Path) -> dict:
    if not path.exists():
        return {}
    rows = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        name = case.get("name")
        verdict = "PASS"
        for tag in ("failure", "error", "skipped"):
            node = case.find(tag)
            if node is not None:
                verdict = tag.upper()
                rows[name] = {"verdict": verdict, "message": (node.get("message") or "")[:300]}
                break
        else:
            rows[name] = {"verdict": verdict}
    return rows


def main() -> int:
    argv = sys.argv[1:]
    sep = argv.index("--")
    label, commit, variant, eol, *rest = argv[:sep]
    pytest_args = argv[sep + 1 :]
    x1 = "--x1" in rest
    out = ME / "runs" / label
    out.mkdir(parents=True, exist_ok=True)
    tree = ME / "t" / (label + "-tree")
    tmp = ME / "t" / (label + "-tmp")
    for d in (tree, tmp):
        if d.exists():
            shutil.rmtree(d)
    mem = memory()
    if mem["ram_gb"] < 6 or mem["commit_free_gb"] < 2:
        (out / "summary.json").write_text(json.dumps({"label": label, "held": mem}) + "\n")
        print("L34 HOLD", mem)
        return 3
    extra = dict(a.split("=", 1) for a in rest if "=" in a)  # rel=path overlays
    info = build(tree, commit, variant, eol, extra)
    info["extra_overlay_sha256"] = {
        rel: hashlib.sha256((tree / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for rel in extra
    }
    tmp.mkdir(parents=True)
    env = dict(os.environ, TEMP=str(tmp), TMP=str(tmp), QT_QPA_PLATFORM="offscreen")
    env.pop("PYTEST_ADDOPTS", None)
    py = str(REPO / ".venv/Scripts/python.exe")
    junit = out / "junit.xml"
    if x1:
        x1dir = ME / "t" / (label + "-x1")
        if x1dir.exists():
            shutil.rmtree(x1dir)
        x1dir.mkdir(parents=True)
        shutil.copyfile(X1_TEST, x1dir / X1_TEST.name)
        env.update(X1_LABEL=label, X1_OUT=str(out / "observations"))
        cmd = [py, "-I", "-X", "utf8", "-m", "pytest", "-c", str(tree / "pyproject.toml"),
               "-p", "no:cacheprovider", f"--basetemp={tmp / 'bt'}", f"--junitxml={junit}",
               "-q", "-rA", *[X1_TEST.name + "::" + a for a in pytest_args]]
        cwd = x1dir
    else:
        env["PYTHONPATH"] = str(tree / "src") + os.pathsep + str(tree)
        cmd = [py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
               f"--basetemp={tmp / 'bt'}", f"--junitxml={junit}", *pytest_args]
        cwd = tree
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, timeout=1800)
    wall = round(time.time() - t0, 1)
    (out / "stdout.log").write_bytes(proc.stdout)
    (out / "stderr.log").write_bytes(proc.stderr)
    rows = junit_rows(junit)
    counts: dict[str, int] = {}
    for row in rows.values():
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    summary = {
        "label": label, "commit": commit, "variant": variant, "eol": eol, "x1": x1,
        "memory_before": mem, "tree": info, "cmd": cmd[1:], "returncode": proc.returncode,
        "wall_s": wall, "counts": counts, "rows": rows,
        "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-1:],
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.rmtree(tree, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    if x1:
        shutil.rmtree(x1dir, ignore_errors=True)
    print(json.dumps({k: summary[k] for k in ("label", "returncode", "wall_s", "counts", "tail")}, ensure_ascii=False))
    print("memory_before", mem)
    return 0


if __name__ == "__main__":
    sys.exit(main())
