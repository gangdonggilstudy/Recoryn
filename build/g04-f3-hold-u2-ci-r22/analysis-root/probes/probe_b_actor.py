"""Probe B: time-to-ready of the G17 crash actor (checkpoint_image) per tree.

Usage: python -I probe_b_actor.py <tree_dir> <work_dir> <repeats> <tracks:stage>...

Calls the tree's own tests/integration/test_append_durability_crash.checkpoint_image
with a fresh (directory, {}) cache per measurement, so the real CHILD script, the same
interpreter selection and the same 30 s deadline are used. Also times a bare child
import of the actor's imports (no Library/recording work) for the startup share.
Coverage is not active here (CI runs the child under coverage patch=subprocess).
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TREE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
REPEATS = int(sys.argv[3])
KEYS = [tuple(int(x) for x in key.split(":")) for key in sys.argv[4:]]

sys.path.insert(0, str(TREE))
sys.path.insert(0, str(TREE / "src"))
import recoryn  # noqa: E402

assert Path(recoryn.__file__).resolve().is_relative_to(TREE), recoryn.__file__
spec = importlib.util.spec_from_file_location(
    "probe_crash", TREE / "tests" / "integration" / "test_append_durability_crash.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def bare_import_seconds() -> float:
    interpreter = getattr(sys, "_base_executable", sys.executable)
    site = Path(sys.prefix) / "Lib/site-packages"
    code = (
        "import sys;from pathlib import Path;tree=Path(sys.argv[1]);"
        "sys.path[:0]=[str(tree/'src'),str(tree)];"
        "import recoryn.app.recording,recoryn.storage,recoryn.capture.queue,pytest;"
        "import tests.unit.test_append_durability"
    )
    started = time.perf_counter()
    subprocess.run(
        [interpreter, "-c", code, str(TREE)],
        cwd=TREE,
        env={
            **os.environ,
            "PYTHONPATH": os.pathsep.join((str(TREE / "src"), str(site))),
            "PYTHONDONTWRITEBYTECODE": "1",
            "QT_QPA_PLATFORM": "offscreen",
        },
        check=True,
    )
    return time.perf_counter() - started


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    rows = []
    for repeat in range(REPEATS):
        rows.append({"kind": "bare_import", "repeat": repeat, "seconds": round(bare_import_seconds(), 3)})
        for tracks, stage in KEYS:
            directory = Path(tempfile.mkdtemp(prefix=f"probeB-{tracks}-{stage}-", dir=WORK))
            started = time.perf_counter()
            try:
                _root, value = module.checkpoint_image((directory, {}), tracks, stage)
                status = "READY"
            except BaseException as error:  # noqa: BLE001
                status = f"{type(error).__name__}: {str(error)[:300]}"
                value = {}
            rows.append(
                {
                    "kind": "checkpoint_image",
                    "repeat": repeat,
                    "tracks": tracks,
                    "stage": stage,
                    "status": status,
                    "seconds": round(time.perf_counter() - started, 3),
                    "worker_alive": value.get("worker_alive"),
                }
            )
    print(json.dumps({"tree": str(TREE), "python": sys.version.split()[0], "rows": rows}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
