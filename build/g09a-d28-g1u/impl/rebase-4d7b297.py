"""Rebind the D28 author gate from BASE fb6c500 to main 4d7b297 (root r16). Read-only git.

Writes base-4d7b297-blobs.tar (raw git blobs, `git cat-file --batch`) and base-rebind.json:
which paths differ between the two BASE trees, and proof that none of them is a candidate
file, a hand-oracle input (prepare-hand.py reads only BASE blobs from the tar), or a doc
the D28 unit appends to.
"""
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
repo = H.parents[2]
OLD, NEW = "fb6c500b7e314ba69c5c583af98741c73f3930ba", "4d7b297"
sha = lambda b: hashlib.sha256(b).hexdigest()


def tree_blobs(rev):
    out = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", rev], capture_output=True, check=True).stdout
    blobs = {}
    for line in out.decode().splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, oid = meta.split()
        assert kind == "blob", line
        blobs[name] = oid
    return blobs


full = subprocess.run(["git", "-C", str(repo), "rev-parse", NEW], capture_output=True, check=True).stdout.decode().strip()
new = tree_blobs(full)
batch = subprocess.run(["git", "-C", str(repo), "cat-file", "--batch"], input="".join(o + "\n" for o in new.values()).encode(),
                       capture_output=True, check=True).stdout
data, pos = {}, 0
for name, oid in new.items():
    header_end = batch.index(b"\n", pos)
    got_oid, kind, size = batch[pos:header_end].decode().split()
    assert got_oid == oid and kind == "blob", name
    size = int(size)
    body = batch[header_end + 1: header_end + 1 + size]
    assert hashlib.sha1(b"blob %d\0" % size + body).hexdigest() == oid, name
    data[name] = body
    pos = header_end + 1 + size + 1
assert pos == len(batch)
target = H / "base-4d7b297-blobs.tar"
with target.open("xb") as raw, tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as t:
    for name in sorted(data):
        info = tarfile.TarInfo(name)
        info.size = len(data[name])
        t.addfile(info, io.BytesIO(data[name]))
with tarfile.open(H / "base-fb6c500-blobs.tar") as t:
    old = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
assert {n: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() for n, b in old.items()} == tree_blobs(OLD)
changed = sorted(n for n in set(old) | set(data) if old.get(n) != data.get(n))
CANDIDATE = ["src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
             "tests/unit/test_schema_catalog.py", "tests/property/test_management_wire_case_space.py"]
DOCS = ["docs/testing/g09-migration-backup-cases.md", "docs/implementation/v1-gap-plan.md"]
hand_inputs = sorted({"tests/fixtures/g09_schema_v1.json", "tests/unit/test_schema_catalog.py", "src/recoryn/schema.py",
                      "tests/fixtures/g09_inventory_native_memory_literals_v1.json"})
overlap = sorted(set(changed) & set(CANDIDATE + DOCS + hand_inputs))
assert overlap == [], overlap
out = {"old_base": OLD, "new_base": full, "old_blob_count": len(old), "new_blob_count": len(data),
       "changed_paths": changed, "candidate_files_unchanged": CANDIDATE, "docs_unchanged": DOCS,
       "hand_inputs_unchanged": hand_inputs, "overlap": overlap,
       "new_tar_sha256": sha(target.read_bytes()),
       "note": "precode-seal.json (fb6c500) stays valid: every hand-oracle input and candidate base file is byte-identical in 4d7b297"}
(H / "base-rebind.json").open("x").write(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=1))
