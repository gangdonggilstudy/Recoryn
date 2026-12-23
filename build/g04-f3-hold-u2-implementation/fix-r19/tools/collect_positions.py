"""FIX-R19 (pA): map CI progress-character positions to node ids by collecting the same
commit locally (collection only; the CI ran 3.11, this collects on the local 3.13: the order
is assumed equal and the mapping is checked against the known depth-4 position).

usage: python -I collect_positions.py COMMIT OUT_JSON POS [POS ...]
"""

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

REPO = Path("D:/project/Recoryn")
PY = str(REPO / ".venv/Scripts/python.exe")
TMP = Path("C:/Users/gangd/AppData/Local/Temp/recoryn-pa-r19-collect")


def main() -> None:
    commit, out, *positions = sys.argv[1:]
    tree = TMP / commit
    assert not tree.exists()
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", commit],
        check=True,
        capture_output=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(tree, filter="data")
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
    env.update(PYTHONPATH=str(tree / "src"), PYTHONDONTWRITEBYTECODE="1", QT_QPA_PLATFORM="offscreen",
               TEMP=str(TMP / "t"), TMP=str(TMP / "t"))
    (TMP / "t").mkdir(parents=True, exist_ok=True)
    try:
        proc = subprocess.run(
            [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--collect-only"],
            cwd=tree, env=env, capture_output=True, timeout=900,
        )
        nodes = [line for line in proc.stdout.decode("utf8", "replace").splitlines() if "::" in line]
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    found = {int(p): (nodes[int(p)] if int(p) < len(nodes) else None) for p in positions}
    Path(out).write_text(
        json.dumps({"commit": commit, "collected": len(nodes), "positions": found}, indent=1),
        "utf8",
    )
    print(len(nodes))
    for position, node in found.items():
        print(position, node)


if __name__ == "__main__":
    main()
