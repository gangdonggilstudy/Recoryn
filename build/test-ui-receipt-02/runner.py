"""TEST-UI-RECEIPT-02 runner: copy of TEST-UI-RECEIPT-SWEEP-01 sweep.py (TEMP_ROOT and this docstring
changed). Only `queue`/`child` are used here; trees and specs come from build_runs.py. Parent never imports
product.

usage:
  sweep.py trees                      build trees/base (BASE 469) and trees/u2 (BASE + exact25 overlay)
  sweep.py plan                       write runs/<label>/spec.json for 12 modules x {base,u2} x {normal,6s}
  sweep.py queue Q1.json [Q2.json..]  run the listed specs sequentially (one process at a time)
  sweep.py child SPEC                 (internal) physical child
"""
import hashlib
import json
import os
import platform
import subprocess
import sys
import tarfile
import time
from pathlib import Path

H = Path(__file__).resolve().parent
repo = H.parents[1]
TEMP_ROOT = Path(r"C:\Users\gangd\AppData\Local\Temp\recoryn-pb-receipt02")
SITE = str(repo / ".venv/Lib/site-packages")
PLUGINS = H / "plugins"
sha = lambda b: hashlib.sha256(b).hexdigest()
MODULES = [
    "tests/ui/test_resource_policy_ui.py", "tests/ui/test_device_policy_ui.py", "tests/ui/test_basis_a11y_ui.py",
    "tests/ui/test_blocked_reason_ui.py", "tests/ui/test_capture_start_ui.py", "tests/ui/test_gpu_runtime_ui.py",
    "tests/ui/test_live_ui.py", "tests/ui/test_manual_model_ui.py", "tests/ui/test_pending_deletion_ui.py",
    "tests/ui/test_recovery_ui.py", "tests/ui/test_secret_lifetime_ui.py", "tests/ui/test_track_health_ui.py",
]
SHORT_NS = 6_000_000_000


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2) + "\n").encode())


def digest(p):
    return sha(Path(p).read_bytes())


def trees():
    tar = repo / "build/g04-f3-hold-u2-product-review/base.tar"
    assert digest(tar) == "0551662909720f5234a13aca3204a74c12954ece13c0cd5005d4b452819d73ee"
    with tarfile.open(tar) as t:
        base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
    assert len(base) == 469
    specpath = repo / "build/g04-f3-hold-u2-implementation/fix-r15/spec-exact25-r15-audit.json"
    assert digest(specpath) == "cbc6436b670e0767ffdae24d233b9fece5da6a5a73506ae925aa070035938621"
    spec = json.loads(specpath.read_bytes())
    overlay = {}
    skipped = {}
    for name, meta in spec["files"].items():
        raw = (repo / meta["source"]).read_bytes()
        if name.startswith("docs/") and sha(raw) != meta["lf_sha256"]:
            # Observed 2026-12-22: the doc source changed after the exact25 spec was pinned.
            # Docs never affect a test run; record and leave the doc at BASE bytes.
            skipped[name] = {"spec_lf_sha256": meta["lf_sha256"], "actual_sha256": sha(raw), "actual_bytes": len(raw)}
            continue
        assert b"\r" not in raw and sha(raw) == meta["lf_sha256"], name
        overlay[name] = raw
    assert len(overlay) + len(skipped) == 25 and all(n.startswith("docs/") for n in skipped)
    manifest = {}
    for label, data in (("base", base), ("u2", {**base, **overlay})):
        root = H / "trees" / label
        root.mkdir(parents=True)
        for n, b in data.items():
            p = root / n
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b)
        manifest[label] = {n: sha(b) for n, b in data.items()}
    ui_diff = sorted(n for n in manifest["u2"] if n.startswith("tests/ui/") and manifest["u2"][n] != manifest["base"].get(n))
    save(H / "trees-manifest.json", {"base_tar_sha256": digest(tar), "spec_exact25_sha256": digest(specpath),
                                     "counts": {k: len(v) for k, v in manifest.items()}, "ui_files_differing": ui_diff,
                                     "exact25_docs_skipped_hash_mismatch": skipped, "files": manifest})
    print(json.dumps({"counts": {k: len(v) for k, v in manifest.items()}, "ui_files_differing": ui_diff}))


def plan(suffix=""):
    specs = []
    for tree in ("u2", "base"):
        for mode in ("normal", "short6"):
            for module in MODULES:
                label = f"{tree}-{mode}-{Path(module).stem.removeprefix('test_').removesuffix('_ui')}{suffix}"
                ev = H / "runs" / label
                ev.mkdir(parents=True)
                spec = {"label": label, "tree": str(H / "trees" / tree), "evidence": str(ev), "module": module,
                        "lifetime_ns": SHORT_NS if mode == "short6" else None, "timeout": 1500,
                        "plugins_sha256": {p.name: digest(p) for p in sorted(PLUGINS.glob("*.py"))}}
                save(ev / "spec.json", spec)
                specs.append(str(ev / "spec.json"))
    save(H / f"plan-specs{suffix}.json", specs)
    print(len(specs))


def available_gb():
    import ctypes

    class MemoryStatus(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

    status = MemoryStatus()
    status.dwLength = ctypes.sizeof(MemoryStatus)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return status.ullAvailPhys / 2**30, status.ullAvailPageFile / 2**30


def run(specpath):
    specpath = Path(specpath).resolve()
    s = json.loads(specpath.read_bytes())
    ev, tree = Path(s["evidence"]), Path(s["tree"])
    assert not (ev / "launch.json").exists(), "No automatic retry"
    # Operations notice 2026-12-23 rule 4: wait until >= 3 GB physical memory is available.
    waited = []
    while True:
        phys, commit = available_gb()
        if phys >= 3.0:
            break
        waited.append({"t": time.time(), "avail_phys_gb": round(phys, 2), "avail_commit_gb": round(commit, 2)})
        print(json.dumps({"label": s["label"], "memory_wait": waited[-1]}), flush=True)
        time.sleep(30)
    (ev / "memory-gate.json").write_text(json.dumps({"start_avail_phys_gb": round(phys, 2),
                                                     "start_avail_commit_gb": round(commit, 2), "waits": waited}), "utf8")
    temp = TEMP_ROOT / s["label"] / "temp"
    temp.mkdir(parents=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", QT_QPA_PLATFORM="offscreen", TEMP=str(temp), TMP=str(temp),
               PIP_NO_INDEX="1", RCPT_TRACE=str(ev / "receipt-trace.json"))
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("G16S_LIFETIME_NS", None)
    if s["lifetime_ns"]:
        env["G16S_LIFETIME_NS"] = str(s["lifetime_ns"])
    env.pop("SLOW_ROWS_MS", None)
    if s.get("slow_rows_ms"):
        env["SLOW_ROWS_MS"] = str(s["slow_rows_ms"])
    command = [sys._base_executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()), "child", str(specpath)]
    save(ev / "launch.json", {"argv": command, "parent_pid": os.getpid(), "runner_sha256": digest(__file__),
                              "spec_sha256": digest(specpath), "cwd": str(tree),
                              "env": {k: env.get(k) for k in ("QT_QPA_PLATFORM", "TEMP", "G16S_LIFETIME_NS", "RCPT_TRACE")}})
    start = time.monotonic()
    with (ev / "stdout.log").open("xb") as out, (ev / "stderr.log").open("xb") as err:
        p = subprocess.Popen(command, cwd=tree, env=env, stdout=out, stderr=err)
        try:
            code = p.wait(timeout=s["timeout"])
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            code = "TIMEOUT"
    save(ev / "process.json", {"exit": code, "wall": time.monotonic() - start})
    # Operations notice 2026-12-23 (memory): drop this run's pytest-temp; evidence stays in ev.
    import shutil

    shutil.rmtree(TEMP_ROOT / s["label"], ignore_errors=True)
    print(json.dumps({"label": s["label"], "exit": code, "wall": round(time.monotonic() - start, 2)}), flush=True)


def child(specpath):
    s = json.loads(Path(specpath).read_bytes())
    ev, tree = Path(s["evidence"]), Path(s["tree"])
    assert Path.cwd() == tree
    launch = json.loads((ev / "launch.json").read_bytes())
    assert os.getppid() == launch["parent_pid"] and digest(__file__) == launch["runner_sha256"]
    assert {p.name: digest(p) for p in sorted(PLUGINS.glob("*.py"))} == s["plugins_sha256"]
    sys.path[:0] = [str(tree / "src"), str(tree), str(PLUGINS), SITE]
    platform.uname()

    def offline(event, args):
        if event.startswith("socket."):
            raise RuntimeError("REVIEW_NETWORK_FORBIDDEN:" + event)

    sys.addaudithook(offline)
    import pytest

    plugins = ["-p", "receipt_trace"] + (["-p", "short_lifetime"] if s["lifetime_ns"] else [])
    plugins += ["-p", "slow_rows"] if s.get("slow_rows_ms") else []
    flags = ["-q", "-p", "no:cacheprovider", *plugins, "--basetemp=" + str(TEMP_ROOT / s["label"] / "basetemp"),
             "--junitxml=" + str(ev / "results.xml")]
    before = {n: digest(tree / n) for n in (s["module"], "src/recoryn/storage/library.py",
                                             "src/recoryn/storage/deletion_history.py")}
    start = time.monotonic()
    code = pytest.main(flags + s.get("extra", []) + s.get("selection", [s["module"]]))
    origins = {n: str(m.__file__) for n, m in sys.modules.items()
               if (n == "recoryn" or n.startswith("recoryn.")) and getattr(m, "__file__", None)}
    assert origins and all(Path(p).resolve().is_relative_to(tree / "src") for p in origins.values())
    after = {n: digest(tree / n) for n in before}
    save(ev / "audit.json", {"exit": int(code), "child_wall": time.monotonic() - start, "flags": flags,
                             "files_unchanged": before == after, "file_hashes": before,
                             "origins_in_tree": True, "origin_count": len(origins)})
    return int(code)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "trees":
        trees()
    elif cmd == "plan":
        plan(sys.argv[2] if len(sys.argv) > 2 else "")
    elif cmd == "queue":
        for q in sys.argv[2:]:
            for spec in json.loads(Path(q).read_bytes()):
                run(spec)
        print(json.dumps({"queue_done": sys.argv[2:]}), flush=True)
    elif cmd == "child":
        sys.exit(child(sys.argv[2]))
