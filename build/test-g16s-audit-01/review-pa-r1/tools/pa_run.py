"""review-pa-r1 (w5:pA, non-author) runner. One pytest process per call, never parallel.

usage: python -I pa_run.py LABEL TREE [--lifetime NS] [--delay S] [--mutant NAME]
                            [--collect] [--no-harness] NODE...
Writes only review-pa-r1/runs/LABEL/ (must not exist). TEMP/TMP live on C: under the
session scratchpad. PYTHONPATH = the private tree's src + review-pa-r1/tools.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path("D:/project/Recoryn/build/test-g16s-audit-01/review-pa-r1")
PY = "D:/project/Recoryn/.venv/Scripts/python.exe"
SCRATCH = Path(
    "C:/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/"
    "bc6f0863-aa71-4766-a04d-beca6103dbe0/scratchpad"
)

ap = argparse.ArgumentParser()
ap.add_argument("label")
ap.add_argument("tree")
ap.add_argument("--lifetime")
ap.add_argument("--delay")
ap.add_argument("--mutant")
ap.add_argument("--collect", action="store_true")
ap.add_argument("--no-harness", action="store_true")
ap.add_argument("nodes", nargs="+")
a = ap.parse_args()

out = HERE / "runs" / a.label
assert not out.exists(), "new label required"
tree = HERE / "trees" / a.tree
assert (tree / "src/recoryn/__init__.py").is_file()
out.mkdir(parents=True)
tmp = SCRATCH / ("pa-tmp-" + a.label)
tmp.mkdir(parents=True, exist_ok=False)

env = {k: v for k, v in os.environ.items() if not k.startswith(("PA_", "PYTEST_", "G16S_"))}
env.update(
    PYTHONPATH=os.pathsep.join([str(tree / "src"), str(HERE / "tools")]),
    TEMP=str(tmp),
    TMP=str(tmp),
    PYTHONDONTWRITEBYTECODE="1",
)
cmd = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly"]
if not a.no_harness:
    cmd += ["-p", "pa_harness"]
    env["PA_TRACE"] = str(out / "trace.json")
    if a.lifetime:
        env["PA_LIFETIME_NS"] = a.lifetime
    if a.delay:
        env["PA_DELAY_S"] = a.delay
    if a.mutant:
        env["PA_MUTANT"] = a.mutant
if a.collect:
    cmd += ["--collect-only"]
else:
    cmd += ["--junitxml=" + str(out / "junit.xml")]
cmd += a.nodes

started = time.time()
proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=3600)
wall = time.time() - started
(out / "stdout.log").write_bytes(proc.stdout)
(out / "stderr.log").write_bytes(proc.stderr)
tool_hashes = {
    p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((HERE / "tools").glob("*.py"))
}
summary = {
    "label": a.label,
    "tree": a.tree,
    "cmd": cmd,
    "env": {k: env[k] for k in sorted(env) if k.startswith("PA_") or k in ("PYTHONPATH", "TEMP")},
    "returncode": proc.returncode,
    "wall_s": round(wall, 3),
    "tail": proc.stdout.decode("utf8", "replace").splitlines()[-3:],
    "tool_sha256": tool_hashes,
    "started_epoch": started,
}
(out / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", "utf8")
print(json.dumps({k: summary[k] for k in ("label", "returncode", "wall_s", "tail")}, ensure_ascii=False))
sys.exit(0)
