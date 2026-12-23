"""FIX-R21 (pA author): spec-exact25-r21.json (proposal, root decision pending) for the exact-tree QA (root runs it on remote CI).

usage: python -I make_spec.py [--out NAME]
19 code files from fix-r20/candidate (LF asserted); the 4 documents keep the sources and LF
hashes of fix-r19/spec-exact23-r19.json (+ the 24th file, decision-r20 3_split). BASE is main ddbb909 (full sha); the 23 paths have
the same blobs at 4d7b297 and ddbb909. Refuses to
overwrite an existing spec.
"""

import argparse
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
STAGE = REPO / "build/g04-f3-hold-u2-implementation/fix-r21"
SPEC16 = REPO / "build/g04-f3-hold-u2-implementation/fix-r19/spec-exact23-r19.json"
BASE = "ddbb909b317856a22ee072577b5ae7ff1dd95aa2"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="spec-exact25-r21.json")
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
    extra = "tests/property/test_pending_deletion_case_space.py"  # decision-r20 3_split
    data = (STAGE / "candidate" / extra).read_bytes()
    assert b"\r" not in data
    files[extra] = {
        "source": (STAGE / "candidate" / extra).relative_to(REPO).as_posix(),
        "lf_sha256": hashlib.sha256(data).hexdigest(),
    }
    extra2 = "tests/integration/test_append_durability_crash.py"  # FIX-R21 proposal
    data2 = (STAGE / "candidate" / extra2).read_bytes()
    assert data2.count(bytes([13])) == 0
    files[extra2] = {
        "source": (STAGE / "candidate" / extra2).relative_to(REPO).as_posix(),
        "lf_sha256": hashlib.sha256(data2).hexdigest(),
    }
    assert len(files) == 25
    code = [rel for rel in files if (STAGE / "candidate" / rel).exists()]
    assert len(code) == 21, len(code)
    spec = {
        "unit": "G04-F3-HOLD-U2",
        "base": BASE,
        "files": files,
        "purpose": "FIX-R21 proposal (pA): exact25 (G17 oracle, decision pending) on main ddbb909; root runs the full "
        "suite + coverage budgets + offline wheel on remote CI",
    }
    out.write_bytes((json.dumps(spec, indent=2) + "\n").encode("utf8"))
    changed = [
        rel
        for rel, meta in files.items()
        if rel not in spec16["files"] or meta["lf_sha256"] != spec16["files"][rel]["lf_sha256"]
    ]
    print(hashlib.sha256(out.read_bytes()).hexdigest(), "changed vs R20(19-gate base files):", changed)


if __name__ == "__main__":
    main()
