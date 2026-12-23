"""Root R2 reviewer: build the review trees from git archive + candidate files.

Independent of the author's scripts. Trees go under review-root-r2/trees/.
usage: python make_trees.py
"""
from __future__ import annotations

import hashlib
import io
import json
import pathlib
import shutil
import subprocess
import sys
import tarfile

REPO = pathlib.Path("D:/project/Recoryn")
FIX = REPO / "build/gs-p01-obs1-fix"
OUT = FIX / "review-root-r2"
TREES = OUT / "trees"
BASE = "4d7b29756915d7a9b3be243be53d34a90f6e2546"

R2 = FIX / "r2/candidate"
R1 = FIX / "candidate"
MAIN = "src/recoryn/ui/main.py"
TEST = "tests/ui/test_operation_busy_ui.py"
DOC = "docs/testing/gs-p01-obs1-cases.md"
EXPECT = {
    ("r2", MAIN): "91d9ee8f64dad57161f73133c688bf406ebba9051ce9dd5b5e9c361d376ff549",
    ("r2", TEST): "9fef4fc36779a89cab680f21ac957aa3b36dcd8d2515f9a6ba6091d0c8191d0f",
    ("r2", DOC): "438d02d5382b2d880c737eb5e4e833c6d63f194d4ce49f7fbbe4afb752dea3ae",
    ("r1", MAIN): "a738307cad3d2929302980fb8b9ac43e14f2d18e229f14412db8b3f792a9e368",
    ("base", MAIN): "47dc60f4bf0c06271aa2c9f80da95467715bf6220bfabba4027ed51a8643cb40",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def archive(dest: pathlib.Path, autocrlf: str) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    raw = subprocess.run(
        ["git", "-c", f"core.autocrlf={autocrlf}", "archive", "--format=tar", BASE],
        cwd=REPO, check=True, capture_output=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(dest, filter="data")


def crlf(data: bytes) -> bytes:
    assert b"\r" not in data
    return data.replace(b"\n", b"\r\n")


def main() -> None:
    src = {
        "r2": {p: (R2 / p).read_bytes() for p in (MAIN, TEST, DOC)},
        "r1": {MAIN: (R1 / MAIN).read_bytes()},
    }
    for (tag, path), digest in EXPECT.items():
        if tag == "base":
            continue
        assert sha(src[tag][path]) == digest, (tag, path)
    record: dict[str, dict[str, str]] = {}
    plans = {
        "base-lf": ("false", {TEST: src["r2"][TEST]}, False),
        "r1-lf": ("false", {TEST: src["r2"][TEST], MAIN: src["r1"][MAIN]}, False),
        "r2-lf": ("false", dict(src["r2"]), False),
        "r2-crlf": ("true", dict(src["r2"]), True),
    }
    only = set(sys.argv[1:])
    for name, (autocrlf, files, to_crlf) in plans.items():
        if only and name not in only:
            continue
        tree = TREES / name
        archive(tree, autocrlf)
        if name == "base-lf":
            assert sha((tree / MAIN).read_bytes()) == EXPECT[("base", MAIN)]
        for path, data in files.items():
            (tree / path).write_bytes(crlf(data) if to_crlf else data)
        entry = {p: sha((tree / p).read_bytes()) for p in (MAIN, TEST)}
        pys = list((tree / "src").rglob("*.py")) + list((tree / "tests").rglob("*.py"))
        with_cr = sum(1 for p in pys if b"\r\n" in p.read_bytes())
        entry["py_files"] = str(len(pys))
        entry["py_files_with_crlf"] = str(with_cr)
        entry["main_lf_sha"] = sha((tree / MAIN).read_bytes().replace(b"\r\n", b"\n"))
        record[name] = entry
        print(name, json.dumps(entry))
    (OUT / "evidence").mkdir(parents=True, exist_ok=True)
    log = OUT / "evidence/trees.json"
    old = json.loads(log.read_text()) if log.exists() else {}
    old.update(record)
    log.write_text(json.dumps(old, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
