"""FIX-R17 (pA): build a measurement tree = git archive BASE + optional code overlay (LF).

usage: python -I make_tree.py DEST [--overlay DIR] [--base 4d7b297] [--crlf]
DEST must not exist. Overlay files keep their relative paths (code only, LF asserted).
Prints the overlay sha256 list. The caller deletes DEST after use.
"""

import argparse
import hashlib
import io
import subprocess
import tarfile
from pathlib import Path

REPO = Path("D:/project/Recoryn")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dest")
    ap.add_argument("--overlay")
    ap.add_argument("--base", default="4d7b297")
    ap.add_argument("--crlf", action="store_true")
    a = ap.parse_args()
    dest = Path(a.dest)
    assert not dest.exists(), "DEST exists"
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", a.base],
        check=True, capture_output=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(dest, filter="data")
    if a.overlay:
        base = Path(a.overlay)
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            data = path.read_bytes()
            assert b"\r" not in data, path
            rel = path.relative_to(base)
            (dest / rel).write_bytes(data)
            print(hashlib.sha256(data).hexdigest()[:16], rel.as_posix())
    if a.crlf:
        for path in dest.rglob("*.py"):
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    print("tree", dest)


if __name__ == "__main__":
    main()
