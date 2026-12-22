"""FIX-R14 (root, D05): build BASE cf1e561 + candidate19 tree (LF or CRLF) and run nodes.

usage: run_nodes.py LABEL NODES_JSON lf|crlf [timeout_s]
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
own = stage.parent
label, nodes_path, eol = sys.argv[1:4]
timeout = int(sys.argv[4]) if len(sys.argv) > 4 else 1800
ev = stage / "runs" / label
assert not ev.exists(), "new label required"
sha = lambda b: hashlib.sha256(b).hexdigest()
names = json.loads((own / "fix-r13/inputs.json").read_text("utf8"))["candidate19_initial"]
files = {n: (stage / "candidate" / n).read_bytes() for n in names}
assert len(files) == 19 and all(b"\r" not in b for b in files.values())
with tarfile.open(own / "stage-4-r3/base-cf1e561-lf.tar") as tar:
    base = {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}
assert len(base) == 469
nodes = json.loads(Path(nodes_path).read_text("utf8"))
assert len(nodes) == len(set(nodes))


def physical(n, b):
    if eol == "crlf" and n.endswith(".py"):
        return b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    return b


root = ev / "tree"
root.mkdir(parents=True)
for n, b in {**base, **files}.items():
    p = root / n
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(physical(n, b))
extra = os.environ.get("R14_EXTRA")
if extra:
    # Reviewer harness copied raw (e.g. pB GS02 test_review_gs02.py) into the tree root.
    (root / Path(extra).name).write_bytes(Path(extra).read_bytes())
tmp = Path(os.environ.get("LOCALAPPDATA", "C:/Users/gangd/AppData/Local")) / "Temp" / ("r14-" + label)
tmp.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, PYTHONPATH=str(root / "src"), TEMP=str(tmp), TMP=str(tmp))
env.pop("PYTEST_ADDOPTS", None)
cmd = [
    str(Path("D:/project/Recoryn/.venv/Scripts/python.exe")),
    "-m",
    "pytest",
    "-q",
    "-p",
    "no:cacheprovider",
    *os.environ.get("R14_FLAGS", "").split(),
    "--junitxml=" + str(ev / "junit.xml"),
    *nodes,
]
started = time.time()
proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=timeout)
wall = time.time() - started
(ev / "stdout.log").write_bytes(proc.stdout)
(ev / "stderr.log").write_bytes(proc.stderr)
summary = {
    "label": label,
    "eol": eol,
    "nodes": len(nodes),
    "returncode": proc.returncode,
    "wall_s": round(wall, 3),
    "candidate19_LF": {n: sha(b) for n, b in files.items()},
    "extra": {extra: sha(Path(extra).read_bytes())} if extra else None,
    "flags": os.environ.get("R14_FLAGS", ""),
    "tail": proc.stdout.decode("utf8", "replace").splitlines()[-3:],
}
(ev / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", "utf8")
print(json.dumps({k: summary[k] for k in ("label", "returncode", "wall_s", "tail")}))
