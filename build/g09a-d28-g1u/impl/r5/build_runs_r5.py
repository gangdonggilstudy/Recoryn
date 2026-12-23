"""r5 author gate (P9G-04): BASE 4d7b297 blobs + r5 candidate 4. Author-gate trees/specs: BASE fb6c500 blobs + candidate 4 (LF / CRLF .py). new25 LF+CRLF, impact LF."""
import hashlib
import json
import sys
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parents[1]  # impl/
R5 = H / "r5"
repo = H.parents[2]
sha = lambda b: hashlib.sha256(b).hexdigest()
label_suffix = sys.argv[1] if len(sys.argv) > 1 else "r1"


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2) + "\n").encode())


with tarfile.open(H / "base-4d7b297-blobs.tar") as t:  # r4: BASE main 4d7b297 (base-rebind.json)
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
FILES = ["src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
         "tests/unit/test_schema_catalog.py", "tests/property/test_management_wire_case_space.py"]
cand = {rel: (R5 / "candidate" / rel).read_bytes() for rel in FILES}
assert all(b"\r" not in b for b in cand.values())
U = "tests/unit/test_schema_catalog.py::"
NEW25 = [U + f"test_private_legacy_g1u[PRIVATE-GU{i:03}]" for i in range(1, 25)] + [U + "test_private_legacy_g1u_literal_audit"]
IMPACT = (
    [U + f"test_private_legacy_security[PRIVATE-LS{i:03}]" for i in range(1, 27)]
    + [U + "test_private_legacy_security_literal_audit"]
    + [U + f"test_private_legacy_lcprefix[PRIVATE-LC{i:03}]" for i in (1, 2, 3, 4, *range(8, 21))]
    + [U + "test_private_legacy_lcprefix_literal_audit"]
    + [U + f"test_private_legacy_desktop[PRIVATE-LD{i:03}]" for i in (17, 18, 19, 20, 30)]
    + [U + "test_private_legacy_desktop_literal_audit", U + "test_private_legacy_library_literal_audit",
       U + "test_private_legacy_jobs_literal_audit", U + "test_private_profile_shape_literal_audit"]
    + [U + n for n in ("test_private_inventory_native_empty_parity", "test_private_inventory_native_empty_row_limit",
                       "test_private_inventory_native_r08_projection", "test_private_inventory_native_r08_text_limit")]
    + ["tests/property/test_management_wire_case_space.py::test_management_wire_selected_scope"]
)
assert len(NEW25) == 25 and len(set(IMPACT)) == len(IMPACT)


def make(label, selection, crlf, timeout=1800):
    ev = R5 / "runs" / label
    ev.mkdir(parents=True)
    tree = ev / "tree"
    data = {**base, **cand}
    files = {}
    for n, b in data.items():
        raw = b.replace(b"\n", b"\r\n") if crlf and n.endswith(".py") else b
        p = tree / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        files[n] = sha(raw)
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": str(repo / ".venv/Lib/site-packages"),
            "selection": selection, "required_nodes": selection, "files": {k: files[k] for k in FILES}, "timeout": timeout}
    save(ev / "spec.json", spec)
    return str(ev / "spec.json")



U5 = "tests/unit/test_schema_catalog.py::"
DROP = {"test_private_legacy_desktop_literal_audit", "test_private_legacy_library_literal_audit",
        "test_private_legacy_jobs_literal_audit", "test_private_profile_shape_literal_audit"}
IMPACT55 = [n for n in IMPACT if n.split("::")[-1] not in DROP]
assert len(IMPACT55) == 55


def mutant_spec():
    """P9G-04 self-check: an extra key in the LS016 literal must fail the new binding assert only."""
    rel = "tests/unit/test_schema_catalog.py"
    text = cand[rel].decode()
    old = "_D28_AM1_LS016 = {\n"
    assert text.count(old) == 1
    mutated = text.replace(old, old + '    "r5_mutant_extra": None,\n', 1)
    saved = cand[rel]
    cand[rel] = mutated.encode()
    try:
        return make("MP9G04-new25-r5", NEW25, False, timeout=600)
    finally:
        cand[rel] = saved


if __name__ == "__main__":
    specs = [make("new25-lf-r5", NEW25, False), make("new25-crlf-r5", NEW25, True),
             make("impact55-lf-r5", IMPACT55, False), mutant_spec()]
    save(R5 / "pipeline-r5.json", specs)
    print(len(specs))
