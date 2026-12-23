"""BASE b1ad8f3 raw git blob tar for the codec unit (read-only git). Verifies every blob id."""
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
repo = H.parents[2]
REV = "b1ad8f3facc060e37ecac454305e6602db9f2235"
git = lambda *a, **k: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, check=True, **k).stdout
blobs = {}
for line in git("ls-tree", "-r", REV).decode().splitlines():
    meta, name = line.split("\t", 1)
    mode, kind, oid = meta.split()
    assert kind == "blob", line
    blobs[name] = oid
batch = git("cat-file", "--batch", input="".join(o + "\n" for o in blobs.values()).encode())
data, pos = {}, 0
for name, oid in blobs.items():
    end = batch.index(b"\n", pos)
    got, kind, size = batch[pos:end].decode().split()
    size = int(size)
    body = batch[end + 1:end + 1 + size]
    assert got == oid and kind == "blob"
    assert hashlib.sha1(b"blob %d\0" % size + body).hexdigest() == oid, name
    data[name] = body
    pos = end + 1 + size + 1
assert pos == len(batch)
target = H / "base-b1ad8f3-blobs.tar"
with target.open("xb") as raw, tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as t:
    for name in sorted(data):
        info = tarfile.TarInfo(name)
        info.size = len(data[name])
        t.addfile(info, io.BytesIO(data[name]))
sha = lambda b: hashlib.sha256(b).hexdigest()
pins = {p: sha(data[p]) for p in ("src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
                                   "tests/unit/test_schema_catalog.py")}
assert pins["src/recoryn/schema.py"] == "da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb"
assert pins["tests/fixtures/g09_inventory_native_memory_literals_v1.json"] == "0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34"
out = {"rev": REV, "blobs": len(data), "tar_sha256": sha(target.read_bytes()), "pins": pins}
(H / "base.json").open("x").write(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=1))
