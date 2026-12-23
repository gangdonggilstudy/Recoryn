"""Root HEAVY run for G09a-D28-G1U: three-module B 1112 on LF and CRLF copies (sequential, one process)."""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g09a-d28-g1u"
OUT = UNIT / "gate/b1112-r5"
OUT.mkdir(parents=True, exist_ok=True)
sha = lambda b: hashlib.sha256(b).hexdigest()
tar_path = UNIT / "impl/base-4d7b297-blobs.tar"
assert sha(tar_path.read_bytes()) == "b3a84b5151739e899fe105fe003225989737d2c75d37404a478ea6042e5109eb"
cand = {r: (UNIT / "impl/r5/candidate" / r).read_bytes() for r in [
    "src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
    "tests/unit/test_schema_catalog.py", "tests/property/test_management_wire_case_space.py"]}
expect = {"src/recoryn/schema.py": "da01c7a7", "tests/fixtures/g09_inventory_native_memory_literals_v1.json": "0d16599b",
          "tests/unit/test_schema_catalog.py": "d2604d08", "tests/property/test_management_wire_case_space.py": "2697734f"}
for r, b in cand.items():
    assert sha(b).startswith(expect[r]), r
MODULES = ["tests/property/test_management_wire_case_space.py", "tests/unit/test_schema_catalog.py",
           "tests/unit/test_management_wire_api.py"]
results = {}
for eol in ["lf", "crlf"]:
    tree = OUT / f"tree-{eol}"
    assert not tree.exists()
    with tarfile.open(tar_path) as tar:
        for m in tar.getmembers():
            if m.isfile():
                data = tar.extractfile(m).read()
                data = cand.get(m.name, data)
                if eol == "crlf" and m.name.endswith(".py"):
                    data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                p = tree / m.name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
    tmp = Path("C:/Users/gangd/AppData/Local/Temp") / f"g1u-b1112-r5-{eol}"
    tmp.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=str(tree / "src"), TEMP=str(tmp), TMP=str(tmp), QT_QPA_PLATFORM="offscreen")
    env.pop("PYTEST_ADDOPTS", None)
    cmd = [str(REPO / ".venv/Scripts/python.exe"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
           "-W", "error::ResourceWarning", f"--junitxml={OUT / f'junit-{eol}.xml'}", *MODULES]
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=10800)
    (OUT / f"stdout-{eol}.log").write_bytes(proc.stdout)
    (OUT / f"stderr-{eol}.log").write_bytes(proc.stderr)
    tail = proc.stdout.decode("utf8", "replace").strip().splitlines()[-1:]
    results[eol] = {"returncode": proc.returncode, "wall_s": round(time.time() - t0, 1), "tail": tail}
    print(eol, results[eol], flush=True)
(OUT / "summary.json").write_text(json.dumps(results, indent=2) + "\n", "utf8")
