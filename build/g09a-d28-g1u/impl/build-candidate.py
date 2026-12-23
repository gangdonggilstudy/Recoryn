"""Build the D28 runtime candidate (4 files) from BASE fb6c500 blobs + sealed hand oracle. Never writes shared files."""
import ast
import copy
import subprocess
import sys
import hashlib
import json
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
seal = json.loads((H / "precode-seal.json").read_bytes())
assert all(sha((H / p).read_bytes()) == v["sha256"] for p, v in seal.items()), "pre-code seal changed"
oracle = json.loads((H / "hand-oracle.json").read_bytes())
hand = oracle["hand"]
with tarfile.open(H / "base-4d7b297-blobs.tar") as t:  # r4: BASE main 4d7b297 (base-rebind.json)
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
SRC, UNIT = "src/recoryn/schema.py", "tests/unit/test_schema_catalog.py"
FIX, PROP = "tests/fixtures/g09_inventory_native_memory_literals_v1.json", "tests/property/test_management_wire_case_space.py"
out = {}
REPO = H.parents[2]


def fmt(text, filename):
    done = subprocess.run([sys.executable, "-I", "-B", "-m", "ruff", "format", "--stdin-filename", filename, "-"],
                          input=text.encode(), cwd=REPO, capture_output=True, check=True)
    return done.stdout.decode()


def once(text, old, new, tag):
    assert text.count(old) == 1, tag
    return text.replace(old, new, 1)


# ---------------------------------------------------------------- schema.py (S1, S2, S5, S6)
src = base[SRC].decode()
assert "\r" not in src
lines = src.split("\n")
assert lines[89] == ")" and lines[82] == "_IDENTIFIERS = frozenset("
lines[89] = ') | {"security_grants"}'
src = "\n".join(lines)
src = once(
    src,
    "            components = tuple(component for component in _CP_COMPONENTS if component[0] in names)\n",
    "            components = tuple(\n"
    "                component\n"
    "                for component in _CP_COMPONENTS + _LEGACY_COMPONENTS\n"
    "                if component[0] in names\n"
    "            )\n",
    "S5-select",
)
src = once(
    src,
    "        for name, version, fixed_fp, _ in components:\n"
    "            wire = _component_shape_wire_read(connection, _expected(name), reader=read)\n",
    "        for name, version, fixed_fp, _ in components:\n"
    "            expected = (\n"
    "                _legacy_expected(name) if name in _LEGACY_COMPONENT_DDL else _expected(name)\n"
    "            )\n"
    "            wire = _component_shape_wire_read(connection, expected, reader=read)\n",
    "S5-expected",
)
table = next(n for n in ast.parse(src).body if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", None) == "_LEGACY_INSPECTION_PROFILES")
assert len(table.value.elts) == 22 and src.endswith(")\n")
tuples = "".join("    " + repr((p[0], tuple(p[1]), tuple(p[2]))) + ",\n" for p in hand["profiles4"])
src = src[:-2] + tuples + ")\n"
legacy = hand["components_legacy"]
ddl = hand["legacy_DDL"]
src += (
    "\n\n"
    "# G09a-D28: private legacy-only component shapes (AM0). They are not _CATALOG, current,\n"
    "# target or public S1 components; expected_shape_wire/component_shape_wire still refuse them.\n"
    "_LEGACY_COMPONENTS: tuple[tuple[str, int, str, tuple[tuple[str, str], ...]], ...] = (\n"
    + "".join("    " + repr((c[0], c[1], c[2], tuple(map(tuple, c[3])))) + ",\n" for c in legacy)
    + ")\n"
    "_LEGACY_COMPONENT_DDL: dict[str, tuple[int, str]] = {\n"
    + "".join(f"    {name!r}: (1, {ddl[name]!r}),\n" for name in sorted(ddl))
    + "}\n\n\n"
    "def _legacy_expected(component: str) -> _Shape:\n"
    "    version, text = _LEGACY_COMPONENT_DDL[component]\n"
    "    return {\n"
    '        "format": "recoryn-shape-v1",\n'
    '        "component": component,\n'
    '        "version": version,\n'
    '        "objects": sorted(_objects(text), key=lambda obj: (obj["name"], obj["kind"])),\n'
    "    }\n"
)
src = fmt(src, SRC)
new_src = src.encode()
base_lines, new_lines = base[SRC].decode().split("\n"), src.split("\n")
assert [i for i in range(3390) if base_lines[i] != new_lines[i]] == [89], "only line 90 before 3390"
out[SRC] = new_src

# ---------------------------------------------------------------- fixture (4 metadata values)
prior = json.loads(base[FIX])
fixture = copy.deepcopy(prior)
fixture["source_metadata"]["rebinding"].update(prior_fixture_sha256=sha(base[FIX]), prior_source_sha256=sha(base[SRC]), current_source_sha256=sha(new_src))
fixture["literals"]["source_binding"]["current_source_SHA256"] = sha(new_src)
render = lambda v: (json.dumps(v, ensure_ascii=False, indent=2) + "\n").encode()
assert render(prior) == base[FIX]
raw_fixture = render(fixture)
inverse = copy.deepcopy(fixture)
inverse["source_metadata"]["rebinding"] = prior["source_metadata"]["rebinding"]
inverse["literals"]["source_binding"] = prior["literals"]["source_binding"]
assert render(inverse) == base[FIX]
out[FIX] = raw_fixture

# ---------------------------------------------------------------- unit test
unit = base[UNIT].decode()
assert "\r" not in unit
tree = ast.parse(unit)


def function(text, name):
    return next(n for n in ast.parse(text).body if getattr(n, "name", None) == name)


def replace_function(text, name, transform):
    node = function(text, name)
    ls = text.splitlines(True)
    block = "".join(ls[node.lineno - 1 : node.end_lineno])
    ls[node.lineno - 1 : node.end_lineno] = [transform(block)]
    return "".join(ls)


def loader(block):
    block = once(block, f"assert len(raw) == {len(base[FIX])}", f"assert len(raw) == {len(raw_fixture)}", "loader-len")
    block = once(block, f'== "{sha(base[FIX])}"', f'== "{sha(raw_fixture)}"', "loader-sha")
    node = function(unit, "_native_memory_fixture")
    for sub in ast.walk(node):
        if isinstance(sub, ast.Assert) and isinstance(sub.test, ast.Compare):
            left = ast.unparse(sub.test.left)
            if left == "rebinding":
                block = once(block, ast.get_source_segment(unit, sub), "assert rebinding == " + repr(fixture["source_metadata"]["rebinding"]), "loader-rebinding")
            elif left == "data['literals']['source_binding']":
                block = once(block, ast.get_source_segment(unit, sub), 'assert data["literals"]["source_binding"] == ' + repr(fixture["literals"]["source_binding"]), "loader-binding")
    needle = "    d26_fixture = json.loads(json.dumps(data))"
    new = (
        "    d27_fixture = json.loads(json.dumps(data))\n"
        '    d27_fixture["source_metadata"]["rebinding"] = ' + repr(prior["source_metadata"]["rebinding"]) + "\n"
        '    d27_fixture["literals"]["source_binding"] = ' + repr(prior["literals"]["source_binding"]) + "\n"
        '    d27_raw = (json.dumps(d27_fixture, ensure_ascii=False, indent=2) + "\\n").encode("utf8")\n'
        "    assert len(d27_raw) == " + str(len(base[FIX])) + "\n"
        '    assert hashlib.sha256(d27_raw).hexdigest() == "' + sha(base[FIX]) + '"\n'
        "    d26_fixture = json.loads(json.dumps(d27_fixture))"
    )
    return once(block, needle, new, "loader-chain")


unit = replace_function(unit, "_native_memory_fixture", loader)


def am1(block):
    block = once(
        block,
        '            assert [sql for part, sql in state["executed"] if part == phase] == _D26_HAND[\n'
        '                "prefix26"\n'
        '            ][identifier][phase], "D26_HAND_PHASE_PREFIX:" + phase\n',
        "            assert [sql for part, sql in state[\"executed\"] if part == phase] == (\n"
        '                _D28_AM1_LS016["prefix"]\n'
        '                if identifier == "PRIVATE-LS016"\n'
        '                else _D26_HAND["prefix26"][identifier]\n'
        '            )[phase], "D26_HAND_PHASE_PREFIX:" + phase\n',
        "am1-prefix",
    )
    block = once(
        block,
        '        elif expected == "NONE":\n            assert result is error is None\n',
        '        elif identifier == "PRIVATE-LS016":\n'
        "            # D28-AM1: same LS016 input/ID; the hand KNOWN_LEGACY DTO supersedes its NONE.\n"
        "            assert error is None and type(result) is s._SchemaInspectionFacts\n"
        "            assert dataclasses.asdict(result) == _D28_AM1_LS016[\"dto\"]\n"
        "            assert type(result.physical_version) is int and result.physical_version == 0\n"
        "            assert type(result.components) is tuple and all(type(c) is s.ComponentFact for c in result.components)\n"
        "            assert type(result.pointer) is s.AbsentPointer and not hasattr(result, \"__dict__\")\n"
        '        elif expected == "NONE":\n            assert result is error is None\n',
        "am1-dto",
    )
    return once(
        block,
        '                fixed = next(c[2] for c in _D26_HAND["components"] if c[0] == event["component"])\n',
        '                fixed = next(\n'
        '                    c[2]\n'
        '                    for c in _D26_HAND["components"] + _D28_HAND["components_legacy"]\n'
        '                    if c[0] == event["component"]\n'
        "                )\n",
        "am1-fp",
    )


unit = replace_function(unit, "test_private_legacy_security", am1)
unit = once(unit, "    assert s._LEGACY_INSPECTION_PROFILES == expected and len(expected) == 22, (\n",
            "    assert s._LEGACY_INSPECTION_PROFILES[:22] == expected and len(expected) == 22, (\n", "AM2")
inline = copy.deepcopy(hand)
inline_hash = sha(json.dumps(inline, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode())
am1_literal = copy.deepcopy(hand["AM1"]["PRIVATE-LS016"])
am1_literal["dto"]["components"] = tuple(am1_literal["dto"]["components"])
appendix = (
    "\n\n# G09a-D28: typed G1U legacy layouts (AM0). Hand literals from golden + 30703fe; no product oracle.\n"
    "_D28_HAND = " + repr(inline) + "\n"
    '_D28_HAND_SHA256 = "' + inline_hash + '"\n'
    '_D28_CASES = tuple(tuple(r) for r in _D28_HAND["rows24"])\n'
    "# D28-AM1: same LS016 input/ID; this hand KNOWN_LEGACY DTO supersedes its D26 NONE.\n"
    "_D28_AM1_LS016 = " + repr(am1_literal) + "\n"
    + (H / "d28_tests_template.py").read_text("utf8")
)
unit = unit + appendix
unit = fmt(unit, UNIT)
out[UNIT] = unit.encode()

# ---------------------------------------------------------------- property selection
prop = base[PROP].decode()
prop = once(prop, "\n\ndef test_management_wire_selected_scope(request):\n",
            '\n\ndef _private_legacy_g1u_nodes():\n    base = "tests/unit/test_schema_catalog.py::"\n    return {\n'
            '        base + "test_private_legacy_g1u[PRIVATE-GU" + str(i).zfill(3) + "]" for i in range(1, 25)\n'
            '    } | {base + "test_private_legacy_g1u_literal_audit"}\n'
            "\n\ndef test_management_wire_selected_scope(request):\n", "prop-fn")
prop = once(prop, "        | _private_legacy_lcprefix_nodes()\n", "        | _private_legacy_lcprefix_nodes()\n        | _private_legacy_g1u_nodes()\n", "prop-union")
prop = fmt(prop, PROP)
out[PROP] = prop.encode()

for rel, data in out.items():
    p = H / "candidate" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
manifest = {rel: {"base_sha256": sha(base[rel]), "candidate_unformatted_sha256": sha(data), "bytes": len(data)} for rel, data in out.items()}
manifest["_D28_HAND_SHA256"] = inline_hash
(H / "candidate-unformatted.json").write_text(json.dumps(manifest, indent=2) + "\n", "utf8")
print(json.dumps(manifest, indent=1))
