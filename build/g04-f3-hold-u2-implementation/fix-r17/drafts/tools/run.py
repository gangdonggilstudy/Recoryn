"""FIX-R17 drafts runner (rcy-claude-pa sub-agent; drafts only, never a candidate).

usage: python -I run.py GROUP LABEL lf|crlf [--node NODE ...] [--patch FILE ...]
           [--replace JSON ...] [--extra FILE ...] [--pytest-arg A ...] [--env K=V ...]
           [--repeat N] [--timeout S]

tree = `git archive 4d7b297` raw blobs (core.autocrlf=false)
     + the 19 code files of fix-r17/candidate (LF, read only)
     + draft patches applied in order with `git apply` (LF)
     + optional exact-once replacements {"file","old","new"} (diagnostic copies only)
     + optional extra files copied raw into the tree root (drivers, plugins)
CRLF converts only *.py after all of the above. Tree, TEMP and basetemp live under
C:/Users/gangd/AppData/Local/Temp/rcy-pa-r17-drafts/LABEL and are removed afterwards;
the evidence (logs, junit, summary, observation JSON) stays in drafts/GROUP/runs/LABEL.
One pytest process at a time, foreground; a memory gate runs before each process.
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
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path("D:/project/Recoryn")
STAGE = REPO / "build/g04-f3-hold-u2-implementation/fix-r17"
# The live fix-r17/candidate is being edited by pA (U2P-R-12) while these drafts are made.
# Default overlay = the frozen R17 starting point: fix-r16/candidate, whose 19 files were
# byte-identical to fix-r17/candidate at FIX-R17 start (checkpoint "출발점", re-verified
# by this sub-agent at 2026-12-23 start). `--candidate live` uses fix-r17/candidate.
FROZEN = STAGE.parent / "fix-r16" / "candidate"
LIVE = STAGE / "candidate"
FROZEN_SHA256 = {
    "src/recoryn/app/recording.py": "d2895f8b3338d87994c7592121d258e4391a774b3ba1cac7f16dbb9400092b0d",
    "src/recoryn/content/store.py": "2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451",
    "src/recoryn/jobs/__init__.py": "80fb17bdc05d7eea6b0b4abff689937a85e9a6c5141eb33ef3254b9a4fe66251",
    "src/recoryn/storage/_coordination.py": "cf235ba8a6cdea0c0796acf294b33b6be0a6177d2a70180d6ec7ce114f6ec003",
    "src/recoryn/storage/_library_db.py": "b5c9e8a6ac922612d9a61180c66410bb736386d9140fe75c98a4f3d28996dd67",
    "src/recoryn/storage/chunks.py": "788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844",
    "src/recoryn/storage/library.py": "f4eb9a660bcf764ded54925dc971420831f1c70199e1a98e04b9907e55b81c29",
    "tests/integration/test_append_fencing.py": "74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665",
    "tests/integration/test_blocked_reason_flow.py": "6f316141d98a53abe167e992b4c0bf5c8d9bd5ed86c48340cb3f42d93f933fa3",
    "tests/integration/test_commit_publish_races.py": "7ab6a6c4373b9379caae370b2315698ddef4b7def9b1341379379c6dedce713d",
    "tests/integration/test_deletion_history_authority.py": "3feca6ed4bdc5a14a6a93aab6f2ae448776126e5bf2e1a677db273a33861cbad",
    "tests/integration/test_management_commit_isolation.py": "a41ae2b7d5f71ac54737ff2572d3b1dd7b52ad553adb5151397a0d9a3355c3bb",
    "tests/integration/test_pending_deletion_restart.py": "e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c",
    "tests/integration/test_track_health.py": "37420926e89e27dbcaf7c61541f375fa410739bbd624847bd6158496d6df05cc",
    "tests/integration/test_unfinished_recovery.py": "6d8744c1b2f6f70f85db8b8643a2d5534cc5de8ce840201907e419b5d22f336b",
    "tests/property/test_publication_case_space.py": "ce8f6a8943c65b742ed3bc58f3d958313e000c297c67158fc967ada0b43e3a39",
    "tests/unit/test_deletion_history_index.py": "2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b",
    "tests/unit/test_library_db_lanes.py": "7bd3096a823402bbd2c42b4a6944da15f18e5c90ab93dcbe7b637b5c608a55fb",
    "tests/unit/test_storage.py": "8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca",
}
DRAFTS = STAGE / "drafts"
BASE = "4d7b297"
PY = str(REPO / ".venv/Scripts/python.exe")
TMPROOT = Path("C:/Users/gangd/AppData/Local/Temp/rcy-pa-r17-drafts")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def memory() -> tuple[float, float]:
    out = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "$o=Get-CimInstance Win32_OperatingSystem; '{0} {1}' -f $o.FreePhysicalMemory,$o.FreeVirtualMemory"],
        capture_output=True, check=True, text=True,
    ).stdout.split()
    return int(out[0]) / 1024 / 1024, int(out[1]) / 1024 / 1024


def memory_gate(log: list) -> None:
    ram, commit = memory()
    entry = {"at": time.strftime("%H:%M:%S"), "ram_gb": round(ram, 2), "commit_free_gb": round(commit, 2)}
    if ram >= 6 and commit >= 2:
        log.append({**entry, "decision": "start"})
        return
    log.append({**entry, "decision": "wait"})
    for _ in range(120):  # at most one hour
        time.sleep(30)
        ram, commit = memory()
        if ram >= 8 and commit >= 3:
            log.append({"at": time.strftime("%H:%M:%S"), "ram_gb": round(ram, 2),
                        "commit_free_gb": round(commit, 2), "decision": "resume"})
            return
    raise SystemExit("memory gate: still low after one hour")


def junit_counts(path: Path) -> dict:
    if not path.exists():
        return {"missing": True}
    root = ET.parse(path).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    cases = []
    for case in suite.iter("testcase"):
        state = "passed"
        for tag in ("failure", "error", "skipped"):
            if case.find(tag) is not None:
                state = tag
        cases.append({"node": case.get("classname") + "::" + case.get("name"),
                      "time": float(case.get("time")), "state": state})
    return {k: int(suite.get(k, 0)) for k in ("tests", "failures", "errors", "skipped")} | {
        "cases": cases}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("group", choices=("r11", "r13", "r14", "combined"))
    ap.add_argument("label")
    ap.add_argument("eol", choices=("lf", "crlf"))
    ap.add_argument("--node", action="append", default=[])
    ap.add_argument("--nodes-json")
    ap.add_argument("--patch", action="append", default=[])
    ap.add_argument("--replace", action="append", default=[])
    ap.add_argument("--extra", action="append", default=[])
    ap.add_argument("--pytest-arg", action="append", default=[])
    ap.add_argument("--env", action="append", default=[])
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--candidate", choices=("frozen", "live"), default="frozen")
    ap.add_argument("--apply-check-only", action="store_true")
    ap.add_argument("--static", nargs="*", default=None,
                    help="ruff check + ruff format --check on these tree paths; mypy if 'mypy' given")
    a = ap.parse_args()
    CANDIDATE = FROZEN if a.candidate == "frozen" else LIVE
    if a.nodes_json:
        a.node = a.node + json.loads(Path(a.nodes_json).read_text("utf8"))
        assert len(a.node) == len(set(a.node))
    out = DRAFTS / a.group / "runs" / a.label
    assert not out.exists(), "new label required"
    tmp = TMPROOT / a.label
    assert not tmp.exists(), tmp
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE],
        check=True, capture_output=True,
    ).stdout
    tree: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            if m.isfile():
                tree[m.name] = tar.extractfile(m).read()  # type: ignore[union-attr]
    candidate = {}
    for path in sorted(CANDIDATE.rglob("*")):
        if path.is_file():
            rel = path.relative_to(CANDIDATE).as_posix()
            data = path.read_bytes()
            assert b"\r" not in data, rel
            tree[rel] = data
            candidate[rel] = sha(data)
    assert len(candidate) == 19, len(candidate)
    if a.candidate == "frozen":
        assert candidate == FROZEN_SHA256, "frozen R17 starting point changed"
    root = tmp / "tree"
    root.mkdir(parents=True)
    for name, data in tree.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    patches = {}
    for patch in a.patch:
        data = Path(patch).read_bytes()
        patches[patch] = sha(data)
        # core.autocrlf=false: the global Windows setting would write CRLF into an "LF" tree.
        git = ["git", "-c", "core.autocrlf=false", "-c", "core.eol=lf", "apply"]
        proc = subprocess.run([*git, "--check", "--verbose", str(Path(patch).resolve())],
                              cwd=root, capture_output=True)
        assert proc.returncode == 0, proc.stderr.decode("utf8", "replace")
        subprocess.run([*git, str(Path(patch).resolve())], cwd=root, check=True,
                       capture_output=True)
    if a.apply_check_only:
        shutil.rmtree(tmp, ignore_errors=True)
        print(json.dumps({"label": a.label, "candidate": a.candidate, "applied": patches,
                          "candidate_lf_sha256": candidate}, indent=1))
        return
    replacements = []
    for spec in a.replace:
        r = json.loads(Path(spec).read_text("utf8"))
        p = root / r["file"]
        text = p.read_bytes().decode("utf8")
        assert text.count(r["old"]) == 1, ("replacement must occur exactly once", spec)
        p.write_bytes(text.replace(r["old"], r["new"]).encode("utf8"))
        replacements.append({"spec": spec, "sha256": sha(Path(spec).read_bytes()), "file": r["file"]})
    for extra in a.extra:
        data = Path(extra).read_bytes()
        assert b"\r" not in data, extra
        (root / Path(extra).name).write_bytes(data)
    for p in root.rglob("*.py"):
        assert b"\r" not in p.read_bytes(), ("tree must be LF before EOL conversion", p)
    lf_hashes = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            data = p.read_bytes()
            if rel in candidate or any(rel == Path(x).name for x in a.extra) or rel.startswith("src/recoryn/") or rel.startswith("tests/"):
                lf_hashes[rel] = sha(data)
            if a.eol == "crlf" and rel.endswith(".py"):
                assert b"\r" not in data, rel
                p.write_bytes(data.replace(b"\n", b"\r\n"))
    out.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "COVERAGE_"))}
    env.update(PYTHONPATH=str(root / "src"), TEMP=str(tmp), TMP=str(tmp),
               PYTHONDONTWRITEBYTECODE="1", QT_QPA_PLATFORM="offscreen")
    for item in a.env:
        key, _, value = item.partition("=")
        env[key] = value
    origin = subprocess.run([PY, "-c", "import recoryn; print(recoryn.__file__)"], cwd=root,
                            env=env, capture_output=True, text=True).stdout.strip()
    assert Path(origin).resolve().is_relative_to(root.resolve()), origin
    gate_log: list = []
    static = {}
    if a.static is not None:
        memory_gate(gate_log)
        files = [x for x in a.static if x != "mypy"]
        commands = [("ruff-check", [PY, "-m", "ruff", "check", "--no-cache", *files]),
                    ("ruff-format", [PY, "-m", "ruff", "format", "--no-cache", "--check", *files])]
        if "mypy" in a.static:
            commands.append(("mypy", [PY, "-m", "mypy", "--no-incremental", "--cache-dir",
                                      str(tmp / "mypy"), "src/recoryn"]))
        for name, cmd in commands:
            t0 = time.time()
            proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=a.timeout)
            (out / f"{name}.log").write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
            static[name] = {"exit": proc.returncode, "seconds": round(time.time() - t0, 2),
                            "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-2:]}
            print(json.dumps({name: static[name]}), flush=True)
    iterations = []
    for i in range(a.repeat if a.node else 0):
        memory_gate(gate_log)
        suffix = "" if a.repeat == 1 else f"-{i + 1:02d}"
        bt = tmp / f"bt{suffix}"
        junit = out / f"junit{suffix}.xml"
        cmd = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
               "--basetemp", str(bt), "--junitxml=" + str(junit), *a.pytest_arg, *a.node]
        t0 = time.time()
        try:
            proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=a.timeout)
            code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as error:
            code, stdout, stderr = "timeout", error.stdout or b"", error.stderr or b""
        seconds = round(time.time() - t0, 2)
        (out / f"pytest{suffix}.log").write_bytes(stdout + b"\n--stderr--\n" + stderr)
        kept = 0
        if bt.exists():
            for path in bt.rglob("*.json"):
                target = out / f"evidence{suffix}" / path.relative_to(bt)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
                kept += 1
        counts = junit_counts(junit)
        iterations.append({"iteration": i + 1, "exit": code, "seconds": seconds,
                           "tail": stdout.decode("utf8", "replace").strip().splitlines()[-2:],
                           "junit": {k: v for k, v in counts.items() if k != "cases"},
                           "cases": counts.get("cases"), "evidence_json_kept": kept})
        print(json.dumps({"iteration": i + 1, "exit": code, "seconds": seconds,
                          "tail": iterations[-1]["tail"][-1:]}), flush=True)
    shutil.rmtree(tmp, ignore_errors=True)
    summary = {
        "label": a.label, "group": a.group, "eol": a.eol, "base": BASE,
        "candidate_overlay": str(CANDIDATE),
        "archive_sha256": sha(raw), "candidate_lf_sha256": candidate,
        "patches_sha256": patches, "replacements": replacements,
        "extras": {Path(x).name: sha(Path(x).read_bytes()) for x in a.extra},
        "tree_lf_sha256_selected": {k: v for k, v in lf_hashes.items()
                                     if k in candidate or k.startswith("src/recoryn/storage/library")
                                     or k in {Path(x).name for x in a.extra}},
        "recoryn_import_origin": origin, "nodes": a.node, "pytest_args": a.pytest_arg,
        "env_extra": a.env, "repeat": a.repeat, "memory_gate": gate_log,
        "static": static, "iterations": iterations, "temp_removed": not tmp.exists(),
        "passed_all": all(it["exit"] == 0 for it in iterations)
        and all(s["exit"] == 0 for s in static.values()),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf8")
    print(json.dumps({"label": a.label, "passed_all": summary["passed_all"],
                      "exits": [it["exit"] for it in iterations]}))


if __name__ == "__main__":
    main()
