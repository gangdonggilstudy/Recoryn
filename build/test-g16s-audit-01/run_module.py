"""TEST-G16S-AUDIT-01 (root, D05): BASE cf1e561 tree + overlays, run selected nodes.

usage: run_module.py LABEL lf|crlf OVERLAYS NODE... (OVERLAYS: comma list of fix,u2 or none)
env G16S_LIFETIME_NS: if set, loads the short_lifetime plugin (mechanism runs only).
Never overwrites an existing run directory.
"""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path

stage = Path(__file__).resolve().parent
build = stage.parent
label, eol, overlays, *nodes = sys.argv[1:]
assert eol in ("lf", "crlf") and nodes
ev = stage / "runs" / label
assert not ev.exists(), "new label required"
sha = lambda b: hashlib.sha256(b).hexdigest()
with tarfile.open(build / "g04-f3-hold-u2-implementation/stage-4-r3/base-cf1e561-lf.tar") as tar:
    tree = {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}
assert len(tree) == 469
applied = {}
for name in [o for o in overlays.split(",") if o != "none"]:
    if name == "u2":
        spec = json.loads(
            (build / "g04-f3-hold-u2-implementation/fix-r15/spec-exact23-r15.json").read_text("utf8")
        )
        files = spec["files"] if isinstance(spec.get("files"), dict) else None
        assert files is not None, sorted(spec)
        for rel, meta in files.items():
            src = Path("D:/project/Recoryn") / (meta["source"] if isinstance(meta, dict) else meta)
            data = src.read_bytes().replace(b"\r\n", b"\n")
            if isinstance(meta, dict) and "lf_sha256" in meta:
                assert sha(data) == meta["lf_sha256"], rel
            tree[rel] = data
            applied[rel] = sha(data)
    elif name == "fix":
        rel = "tests/ui/test_device_policy_ui.py"
        data = (stage / "candidate" / rel).read_bytes()
        assert b"\r" not in data
        tree[rel] = data
        applied[rel] = sha(data)
    else:
        raise SystemExit("unknown overlay " + name)
root = ev / "tree"
root.mkdir(parents=True)
for n, b in tree.items():
    p = root / n
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b.replace(b"\n", b"\r\n") if eol == "crlf" and n.endswith(".py") else b)
flags = []
if os.environ.get("G16S_LIFETIME_NS"):
    (root / "short_lifetime.py").write_bytes((stage / "short_lifetime.py").read_bytes())
    flags = ["-p", "short_lifetime"]
if os.environ.get("G16S_TRACE_PLUGIN"):  # diagnosis only: trace_audits
    plugin = os.environ["G16S_TRACE_PLUGIN"]
    (root / (plugin + ".py")).write_bytes((stage / (plugin + ".py")).read_bytes())
    flags += ["-p", plugin]
    os.environ["G16S_TRACE"] = str(ev / "trace.json")
tmp =Path(os.environ.get("LOCALAPPDATA", "C:/Users/gangd/AppData/Local")) / "Temp" / ("g16s-" + label)
tmp.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, PYTHONPATH=str(root / "src"), TEMP=str(tmp), TMP=str(tmp))
env.pop("PYTEST_ADDOPTS", None)
cmd = [
    "D:/project/Recoryn/.venv/Scripts/python.exe", "-m", "pytest", "-q", "-p", "no:cacheprovider",
    *flags, "--junitxml=" + str(ev / "junit.xml"), *nodes,
]
started = time.time()
proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=3600)
wall = time.time() - started
(ev / "stdout.log").write_bytes(proc.stdout)
(ev / "stderr.log").write_bytes(proc.stderr)
summary = {
    "label": label, "eol": eol, "overlays": overlays, "nodes": nodes,
    "lifetime_ns": os.environ.get("G16S_LIFETIME_NS"), "returncode": proc.returncode,
    "wall_s": round(wall, 3), "applied_LF": applied,
    "tail": proc.stdout.decode("utf8", "replace").splitlines()[-3:],
}
(ev / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", "utf8")
print(json.dumps({k: summary[k] for k in ("label", "returncode", "wall_s", "tail")}))
