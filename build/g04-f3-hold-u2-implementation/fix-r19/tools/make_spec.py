"""FIX-R19 (pA author): spec-exact23-r19.json for the exact-tree QA (root runs it on remote CI).

usage: python -I make_spec.py [--out NAME]
19 code files from fix-r19/candidate (LF asserted); the 4 documents keep the sources and LF
hashes of fix-r18/spec-exact23-r18.json. BASE is main ddbb909 (full sha); the 23 paths have
the same blobs at 4d7b297 and ddbb909. Refuses to
overwrite an existing spec.
"""

import argparse
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
STAGE = REPO / "build/g04-f3-hold-u2-implementation/fix-r19"
SPEC16 = REPO / "build/g04-f3-hold-u2-implementation/fix-r18/spec-exact23-r18.json"
BASE = "ddbb909b317856a22ee072577b5ae7ff1dd95aa2"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="spec-exact23-r19.json")
    a = ap.parse_args()
    out = STAGE / a.out
    assert not out.exists(), "spec already written"
    spec16 = json.loads(SPEC16.read_text("utf8"))
    files = {}
    for rel, meta in spec16["files"].items():
        candidate = STAGE / "candidate" / rel
        if candidate.exists():
            data = candidate.read_bytes()
            assert b"\r" not in data, rel
            source = candidate.relative_to(REPO).as_posix()
        else:
            data = (REPO / meta["source"]).read_bytes().replace(b"\r\n", b"\n")
            assert hashlib.sha256(data).hexdigest() == meta["lf_sha256"], rel
            source = meta["source"]
        files[rel] = {"source": source, "lf_sha256": hashlib.sha256(data).hexdigest()}
    assert len(files) == 23
    code = [rel for rel in files if (STAGE / "candidate" / rel).exists()]
    assert len(code) == 19, len(code)
    spec = {
        "unit": "G04-F3-HOLD-U2",
        "base": BASE,
        "files": files,
        "purpose": "FIX-R19 author gate (pA): exact23 on main ddbb909; root runs the full "
        "suite + coverage budgets + offline wheel on remote CI",
    }
    out.write_bytes((json.dumps(spec, indent=2) + "\n").encode("utf8"))
    changed = [
        rel
        for rel, meta in files.items()
        if meta["lf_sha256"] != spec16["files"][rel]["lf_sha256"]
    ]
    print(hashlib.sha256(out.read_bytes()).hexdigest(), "changed vs R18:", changed)


if __name__ == "__main__":
    main()
