"""Review probe runner (pA): BASE 4d7b297 vs candidate, one pytest process per side.

usage: python -I run_probe.py
Trees from `git -c core.autocrlf=false archive 4d7b297` + overlays; the probe file goes
to the tree root. Writes only review-pa-r1/probe/; trees and pytest-temp are removed after.
"""

import io
import json
import os
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

REPO = Path("D:/project/Recoryn")
HERE = REPO / "build/gs-p01-obs1-fix/review-pa-r1/probe"
CAND = REPO / "build/gs-p01-obs1-fix/candidate"
PY = str(REPO / ".venv/Scripts/python.exe")
TMP = Path("C:/Users/gangd/AppData/Local/Temp/rcy-pa-obs1-probe")
PROBES = ["test_review_deferred_stop.py", "test_review_interrupted.py"]


def tree(label: str, overlay: list[str]) -> Path:
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", "4d7b297"],
        check=True, capture_output=True,
    ).stdout
    root = HERE / ("tree-" + label)
    assert not root.exists()
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(root, filter="data")
    for rel in overlay:
        (root / rel).write_bytes((CAND / rel).read_bytes())
    for name in PROBES:
        shutil.copyfile(HERE / name, root / name)
    return root


def main() -> None:
    sides = {
        "base": ["tests/ui/test_operation_busy_ui.py"],
        "candidate": ["tests/ui/test_operation_busy_ui.py", "src/recoryn/ui/main.py"],
    }
    summary = {}
    for label, overlay in sides.items():
        root = tree(label, overlay)
        out = HERE / ("out-" + label)
        out.mkdir()
        tmp = TMP / label
        tmp.mkdir(parents=True, exist_ok=False)
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
        env.update(PYTHONPATH=str(root / "src"), TEMP=str(tmp), TMP=str(tmp),
                   PROBE_OUT=str(out), QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1")
        started = time.time()
        proc = subprocess.run(
            [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-s", "--basetemp", str(tmp / "bt"),
             "--junitxml=" + str(out / "junit.xml"), *PROBES],
            cwd=root, env=env, capture_output=True, timeout=600,
        )
        (out / "pytest.log").write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
        summary[label] = {
            "exit": proc.returncode,
            "seconds": round(time.time() - started, 1),
            "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-2:],
            "records": {
                name: json.loads((out / name).read_text("utf8"))
                for name in ("deferred-stop.json", "interrupted.json")
                if (out / name).exists()
            },
        }
        shutil.rmtree(root, ignore_errors=True)
        shutil.rmtree(tmp, ignore_errors=True)
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", "utf8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
