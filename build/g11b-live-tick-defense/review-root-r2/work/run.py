"""G11B recheck r2 runner (root's non-author reviewer; not the author's runner).

usage: run.py <label> <commit> <variant> <lf|crlf> [rel=path ...] -- <pytest args...>
  variant: base (the commit's own ai_bridge.py) | cand (r2 candidate) | <path to a mutant>
  rel=path: extra overlay, e.g. src/recoryn/ui/main.py=<X1 candidate main.py>
  LF tree  : git -c core.autocrlf=false archive <commit>; each file == its git blob id.
  CRLF tree: git -c core.autocrlf=true archive <commit>; each text file back to LF == blob id;
             overlays are CRLF-converted too.
  The r2 candidate test module is always overlaid.
One pytest process, preceded by the L34 memory check (RAM >= 6 GB, commit free >= 2 GB).
TEMP/basetemp under review-root-r2/t; tree and tmp are deleted afterwards. The r2probe plugin
records the module files the pytest process actually imported.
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
ME = UNIT / "review-root-r2"
TEST_REL = "tests/ui/test_g11b_live_tick_defense_ui.py"
SRC_REL = "src/recoryn/ui/ai_bridge.py"
CAND = UNIT / "r2/candidate"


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


def lf_sha(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def build(tree: Path, commit: str, variant: str, eol: str, extra: dict) -> dict:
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
    overlay = {TEST_REL: (CAND / TEST_REL).read_bytes()}
    if variant == "cand":
        overlay[SRC_REL] = (CAND / SRC_REL).read_bytes()
    elif variant != "base":
        overlay[SRC_REL] = Path(variant).read_bytes()
    for rel, path in extra.items():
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
    assert count == len(blobs), (count, len(blobs))
    for rel, data in overlay.items():  # the new test module is not in the commit
        p = tree / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(crlf(data) if eol == "crlf" else data)
    src = (tree / SRC_REL).read_bytes()
    main = (tree / "src/recoryn/ui/main.py").read_bytes()
    test = (tree / TEST_REL).read_bytes()
    return {
        "files_from_archive": count,
        "blobs_in_commit": len(blobs),
        "crlf_converted_files": crlf_files,
        "ai_bridge_sha256_lf": lf_sha(src),
        "ai_bridge_has_crlf": b"\r\n" in src,
        "main_sha256_lf": lf_sha(main),
        "main_has_crlf": b"\r\n" in main,
        "test_sha256_lf": lf_sha(test),
        "test_has_crlf": b"\r\n" in test,
    }


def junit_rows(path: Path) -> dict:
    if not path.exists():
        return {}
    rows = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        name = case.get("name")
        for tag in ("failure", "error", "skipped"):
            node = case.find(tag)
            if node is not None:
                rows[name] = {"verdict": tag.upper(), "message": (node.get("message") or "")[:400]}
                break
        else:
            rows[name] = {"verdict": "PASS"}
    return rows


def main() -> int:
    argv = sys.argv[1:]
    sep = argv.index("--")
    label, commit, variant, eol, *rest = argv[:sep]
    pytest_args = argv[sep + 1 :]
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
    extra = dict(a.split("=", 1) for a in rest if "=" in a)
    info = build(tree, commit, variant, eol, extra)
    tmp.mkdir(parents=True)
    probe_out = out / "imported.json"
    env = dict(os.environ, TEMP=str(tmp), TMP=str(tmp), QT_QPA_PLATFORM="offscreen")
    env.pop("PYTEST_ADDOPTS", None)
    env["PYTHONPATH"] = os.pathsep.join([str(tree / "src"), str(tree), str(ME / "probe")])
    env["R2PROBE_OUT"] = str(probe_out)
    py = str(REPO / ".venv/Scripts/python.exe")
    junit = out / "junit.xml"
    cmd = [py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "r2probe",
           "-W", "error::ResourceWarning", f"--basetemp={tmp / 'bt'}", f"--junitxml={junit}",
           *pytest_args]
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=1800)
    wall = round(time.time() - t0, 1)
    (out / "stdout.log").write_bytes(proc.stdout)
    (out / "stderr.log").write_bytes(proc.stderr)
    rows = junit_rows(junit)
    counts: dict[str, int] = {}
    for row in rows.values():
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    imported = json.loads(probe_out.read_text(encoding="utf-8")) if probe_out.exists() else None
    tree_norm = str(tree).replace("\\", "/").lower()
    checks = None
    if imported:
        ab = imported.get("recoryn.ui.ai_bridge") or {}
        mn = imported.get("recoryn.ui.main") or {}
        checks = {
            "ai_bridge_from_tree": ab.get("file", "").replace("\\", "/").lower().startswith(tree_norm),
            "main_from_tree": mn.get("file", "").replace("\\", "/").lower().startswith(tree_norm),
            "ai_bridge_sha_matches_tree": ab.get("sha256_lf") == info["ai_bridge_sha256_lf"],
            "main_sha_matches_tree": mn.get("sha256_lf") == info["main_sha256_lf"],
        }
    summary = {
        "label": label, "commit": commit, "variant": variant, "eol": eol, "extra": extra,
        "memory_before": mem, "tree": info, "imported": imported, "import_checks": checks,
        "cmd": cmd[1:], "returncode": proc.returncode, "wall_s": wall, "counts": counts,
        "rows": rows,
        "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-1:],
    }
    (out / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    shutil.rmtree(tree, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps({k: summary[k] for k in ("label", "returncode", "wall_s", "counts", "tail",
                                               "import_checks")}, ensure_ascii=False))
    print("memory_before", mem, "tree", {k: info[k] for k in ("files_from_archive",
          "crlf_converted_files", "ai_bridge_sha256_lf", "main_sha256_lf", "test_sha256_lf")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
