"""Build the TEST-CODEC-ORDER-S3 candidate from BASE b1ad8f3 blobs (exact, asserted edits only).

1. src/recoryn/schema.py:933 - codec-free UTF-16 length, line count preserved.
2. native-memory fixture - rebinding stage: prior = G1U final (fixture 0d16599b, schema da01c7a7).
3. tests/unit/test_schema_catalog.py - loader pins + one more restore link (G1U fixture).
The new subprocess test is hand-written in candidate/tests/integration/ and only checked here.
"""
import hashlib
import json
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
SEAL = json.loads((H / "precode-seal.json").read_bytes())
assert sha((H / "case-space.md").read_bytes()) == SEAL["case_space_md"]["sha256"], "case space changed after seal"
with tarfile.open(H / "base-b1ad8f3-blobs.tar") as t:
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
SRC, FIX, UNIT = ("src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
                  "tests/unit/test_schema_catalog.py")
G1U_SCHEMA = "da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb"
G1U_FIXTURE = "0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34"
D27_FIXTURE = "de7490be20520ac5cf7356abb99a28884c18dcd85eb84e512700f90f4a283d15"
D27_SCHEMA = "ceaab4a3c982cee82851f1d19443bff151faa1958d0b0a4061068492f7c9b578"
assert sha(base[SRC]) == G1U_SCHEMA and sha(base[FIX]) == G1U_FIXTURE


def once(text, old, new, label):
    assert text.count(old) == 1, (label, text.count(old))
    return text.replace(old, new, 1)


# 1. schema.py line 933 in place
src = base[SRC].decode("utf8")
lines = src.split("\n")
old_line = '        or (len(value.encode("utf-16-le")) > 510)'
new_line = "        or (2 * (len(value) + sum(ord(c) > 0xFFFF for c in value)) > 510)"
assert lines[932] == old_line
schema = once(src, old_line + "\n", new_line + "\n", "schema933")
assert schema.count("\n") == src.count("\n")
changed = [i + 1 for i, (a, b) in enumerate(zip(src.split("\n"), schema.split("\n"), strict=True)) if a != b]
assert changed == [933], changed
assert "utf-16" not in schema.split("\n")[932]
schema_raw = schema.encode("utf8")
NEW_SCHEMA = sha(schema_raw)

# 2. fixture rebinding stage
fixture = json.loads(base[FIX])
assert (json.dumps(fixture, ensure_ascii=False, indent=2) + "\n").encode("utf8") == base[FIX]
rebinding = fixture["source_metadata"]["rebinding"]
assert (rebinding["prior_fixture_sha256"], rebinding["prior_source_sha256"], rebinding["current_source_sha256"]) == (
    D27_FIXTURE, D27_SCHEMA, G1U_SCHEMA)
rebinding["prior_fixture_sha256"] = G1U_FIXTURE
rebinding["prior_source_sha256"] = G1U_SCHEMA
rebinding["current_source_sha256"] = NEW_SCHEMA
assert fixture["literals"]["source_binding"]["current_source_SHA256"] == G1U_SCHEMA
fixture["literals"]["source_binding"]["current_source_SHA256"] = NEW_SCHEMA
fixture_raw = (json.dumps(fixture, ensure_ascii=False, indent=2) + "\n").encode("utf8")
assert len(fixture_raw) == len(base[FIX]) == 183259
NEW_FIXTURE = sha(fixture_raw)

# 3. test_schema_catalog.py loader
unit = base[UNIT].decode("utf8")
unit = once(unit, f'        == "{G1U_FIXTURE}"\n    )\n    data = json.loads(raw)\n',
            f'        == "{NEW_FIXTURE}"\n    )\n    data = json.loads(raw)\n', "loader-sha")
unit = once(
    unit,
    '    assert rebinding == {\n'
    '        "format": "recoryn.inventory-native-source-rebinding.v1",\n'
    f'        "prior_fixture_sha256": "{D27_FIXTURE}",\n'
    f'        "prior_source_sha256": "{D27_SCHEMA}",\n'
    f'        "current_source_sha256": "{G1U_SCHEMA}",\n',
    '    assert rebinding == {\n'
    '        "format": "recoryn.inventory-native-source-rebinding.v1",\n'
    f'        "prior_fixture_sha256": "{G1U_FIXTURE}",\n'
    f'        "prior_source_sha256": "{G1U_SCHEMA}",\n'
    f'        "current_source_sha256": "{NEW_SCHEMA}",\n',
    "loader-rebinding",
)
unit = once(
    unit,
    '    assert data["literals"]["source_binding"] == {\n'
    f'        "current_source_SHA256": "{G1U_SCHEMA}",\n',
    '    assert data["literals"]["source_binding"] == {\n'
    f'        "current_source_SHA256": "{NEW_SCHEMA}",\n',
    "loader-binding",
)
link = (
    "    # TEST-CODEC-ORDER-S3: restore the G1U fixture (schema.py:933 codec-free length) first.\n"
    "    g1u_fixture = json.loads(json.dumps(data))\n"
    '    g1u_fixture["source_metadata"]["rebinding"] = {\n'
    '        "format": "recoryn.inventory-native-source-rebinding.v1",\n'
    f'        "prior_fixture_sha256": "{D27_FIXTURE}",\n'
    f'        "prior_source_sha256": "{D27_SCHEMA}",\n'
    f'        "current_source_sha256": "{G1U_SCHEMA}",\n'
    '        "coordinates": rebinding["coordinates"],\n'
    '        "effective_call_canonical_sha256": rebinding["effective_call_canonical_sha256"],\n'
    "    }\n"
    '    g1u_fixture["literals"]["source_binding"]["current_source_SHA256"] = (\n'
    f'        "{G1U_SCHEMA}"\n'
    "    )\n"
    '    g1u_raw = (json.dumps(g1u_fixture, ensure_ascii=False, indent=2) + "\\n").encode("utf8")\n'
    "    assert len(g1u_raw) == 183259\n"
    "    assert (\n"
    "        hashlib.sha256(g1u_raw).hexdigest()\n"
    f'        == "{G1U_FIXTURE}"\n'
    "    )\n"
)
unit = once(unit, "    d27_fixture = json.loads(json.dumps(data))\n",
            link + "    d27_fixture = json.loads(json.dumps(data))\n", "restore-link")
unit_raw = unit.encode("utf8")

NEW_TEST = H / "candidate/tests/integration/test_management_codec_no_io.py"
new_test = NEW_TEST.read_bytes()
assert b"\r" not in new_test and NEW_TEST.name not in {Path(n).name for n in base}
out = {SRC: schema_raw, FIX: fixture_raw, UNIT: unit_raw}
for rel, data in out.items():
    p = H / "candidate" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
manifest = {rel: {"bytes": len(d), "lf_sha256": sha(d)} for rel, d in out.items()}
manifest["tests/integration/test_management_codec_no_io.py"] = {"bytes": len(new_test), "lf_sha256": sha(new_test)}
manifest["_rebinding"] = {"prior_fixture": G1U_FIXTURE, "prior_source": G1U_SCHEMA, "current_source": NEW_SCHEMA,
                          "new_fixture": NEW_FIXTURE}
(H / "candidate-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", "utf8", newline="\n")
print(json.dumps(manifest, indent=1))
