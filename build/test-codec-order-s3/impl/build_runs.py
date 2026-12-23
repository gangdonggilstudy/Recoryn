"""Author-gate trees/specs for TEST-CODEC-ORDER-S3: BASE b1ad8f3 blobs + candidate 4 (LF / CRLF .py).

usage: build_runs.py <suffix> <group> ...   groups: new | impact | order | base-new
"""
import hashlib
import json
import sys
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
repo = H.parents[2]
sha = lambda b: hashlib.sha256(b).hexdigest()


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2) + "\n").encode())


with tarfile.open(H / "base-b1ad8f3-blobs.tar") as t:
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
FILES = ["src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
         "tests/unit/test_schema_catalog.py", "tests/integration/test_management_codec_no_io.py"]
cand = {rel: (H / "candidate" / rel).read_bytes() for rel in FILES}
assert all(b"\r" not in b for b in cand.values())
U = "tests/unit/test_schema_catalog.py::"
NEW = "tests/integration/test_management_codec_no_io.py"
GS11 = ("tests/integration/test_deletion_history_authority.py::"
        "test_unverified_history_opens_an_honest_window_and_keeps_local_recording_available[GS11-X-UI-initial]")
CAW01 = U + "test_management_wire_types[G09a-X-CAW-01]"
DIAG36 = [line.strip() for line in (H.parent / "u2obs17-nodes.txt").read_text("utf8").splitlines() if line.strip()]
assert len(DIAG36) == len(set(DIAG36)) == 36 and sha((H.parent / "u2obs17-nodes.txt").read_bytes()).startswith("d356956d")
NATIVE4 = [U + n for n in ("test_private_inventory_native_empty_parity", "test_private_inventory_native_empty_row_limit",
                           "test_private_inventory_native_r08_projection", "test_private_inventory_native_r08_text_limit")]


def make(label, selection, crlf, timeout=1800, overlay=None, required=None):
    ev = H / "runs" / label
    ev.mkdir(parents=True)
    tree = ev / "tree"
    data = {**base, **(overlay if overlay is not None else cand)}
    files = {}
    for n, b in data.items():
        raw = b.replace(b"\n", b"\r\n") if crlf and n.endswith(".py") else b
        p = tree / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        files[n] = sha(raw)
    keys = [k for k in FILES if k in data]
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": str(repo / ".venv/Lib/site-packages"),
            "selection": selection, "required_nodes": required or selection, "files": {k: files[k] for k in keys},
            "timeout": timeout}
    save(ev / "spec.json", spec)
    return str(ev / "spec.json")


if __name__ == "__main__":
    suffix, groups = sys.argv[1], sys.argv[2:]
    specs = []
    for group in groups:
        if group == "new":
            nodes = ([NEW + "::test_management_codec_case_space_literals"]
                     + [NEW + f"::test_management_codec_no_io[{e}-{w}]" for e in ("none", "shiboken", "synthetic")
                        for w in ("cold", "module", "warm")]
                     + [NEW + f"::test_management_name_length_boundary[CODEC-L-0{i}]" for i in range(1, 9)])
            specs.append(make(f"new-lf-{suffix}", [NEW], False, required=nodes))
            specs.append(make(f"new-crlf-{suffix}", [NEW], True, required=nodes))
        elif group == "impact":
            specs.append(make(f"native-lf-{suffix}", NATIVE4, False))
        elif group == "order":
            specs.append(make(f"O01-gs-caw-{suffix}", [GS11, CAW01], False))
            specs.append(make(f"O02-caw-gs-{suffix}", [CAW01, GS11], False))
            specs.append(make(f"O03-gs-36-{suffix}", [GS11, *DIAG36], False))
        else:
            raise SystemExit("unknown group " + group)
    save(H / f"pipeline-{suffix}.json", specs)
    print(len(specs))
