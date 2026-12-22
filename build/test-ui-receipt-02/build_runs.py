"""Build TEST-UI-RECEIPT-02 trees and run specs (K1-K4, N1-N4, V1-V2) per cases.md."""
import hashlib
import json
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
repo = H.parents[1]
sha = lambda b: hashlib.sha256(b).hexdigest()
TEST = "tests/ui/test_resource_policy_ui.py"
DOC = "docs/testing/g11-resource-policy-cases.md"
SHORT = 6_000_000_000
CALL = "    env.audit()  # the product timer's audit cadence; never a policy or Job action\n"


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2) + "\n").encode())


with tarfile.open(H / "base-fb6c500-blobs.tar") as t:
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
assert len(base) == 470
spec23 = json.loads((repo / "build/g04-f3-hold-u2-implementation/fix-r15/spec-exact23-r15.json").read_bytes())
u2 = {}
for name, meta in spec23["files"].items():
    raw = (repo / meta["source"]).read_bytes()
    assert b"\r" not in raw and sha(raw) == meta["lf_sha256"], name
    u2[name] = raw
assert len(u2) == 23 and TEST not in u2 and DOC not in u2
pin = json.loads((H / "candidate-pin.json").read_bytes())
cand = {rel: (H / "candidate" / rel).read_bytes() for rel in (TEST, DOC)}
assert all(sha(b) == pin[r]["lf_sha256"] for r, b in cand.items())


def mutant(drop: str) -> bytes:
    text = cand[TEST].decode()
    marker = {"UB": "    case = UB_IDS[UB.index(row)]\n", "UA": "    case = UA_IDS[UA.index(row)]\n"}[drop]
    assert text.count(marker + CALL) == 1
    out = text.replace(marker + CALL, marker)
    assert out.count(CALL) == 1
    return out.encode()


TREES = {
    "base-orig": ({**base}, False),
    "base-fix": ({**base, **cand}, False),
    "base-fix-crlf": ({**base, **cand}, True),
    "u2-orig": ({**base, **u2}, False),
    "u2-fix": ({**base, **u2, **cand}, False),
    "u2-fix-crlf": ({**base, **u2, **cand}, True),
    "base-mut-noUB": ({**base, **cand, TEST: mutant("UB")}, False),
    "base-mut-noUA": ({**base, **cand, TEST: mutant("UA")}, False),
}
manifest = {}
for label, (data, crlf) in TREES.items():
    root = H / "trees" / label
    root.mkdir(parents=True)
    files = {}
    for n, b in data.items():
        raw = b.replace(b"\n", b"\r\n") if crlf and n.endswith(".py") else b
        if crlf and n.endswith(".py"):
            assert b"\r" not in b, n
        p = root / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        files[n] = sha(raw)
    manifest[label] = {"count": len(files), "crlf_py": crlf, "test_sha256": files[TEST],
                       "test_lf_sha256": sha(data[TEST]), "library_sha256": files["src/recoryn/storage/library.py"]}
save(H / "trees-manifest.json", manifest)

plug = {p.name: sha(p.read_bytes()) for p in sorted((H / "plugins").glob("*.py"))}
ENVROWS = ["-k", "test_ua_policy_display_and_gate or test_ub_owned_resource_display"]
RUNS = [
    ("K1", "base-orig", SHORT, ENVROWS), ("K2", "base-fix", SHORT, ENVROWS),
    ("K3", "u2-orig", SHORT, ENVROWS), ("K4", "u2-fix", SHORT, ENVROWS),
    ("N1", "base-fix", None, []), ("N2", "base-fix-crlf", None, []),
    ("N3", "u2-fix", None, []), ("N4", "u2-fix-crlf", None, []),
    ("V1", "base-mut-noUB", SHORT, ["-k", "test_ub_owned_resource_display"]),
    ("V2", "base-mut-noUA", SHORT, ["-k", "test_ua_policy_display_and_gate"]),
]
queues = {"a": [], "b": []}
for rid, tree, life, extra in RUNS:
    label = f"{rid}-{tree}"
    ev = H / "runs" / label
    ev.mkdir(parents=True)
    spec = {"label": label, "tree": str(H / "trees" / tree), "evidence": str(ev), "module": TEST,
            "lifetime_ns": life, "timeout": 1500, "plugins_sha256": plug, "extra": extra}
    save(ev / "spec.json", spec)
    queues["b" if tree.startswith("u2") else "a"].append(str(ev / "spec.json"))
for q, specs in queues.items():
    save(H / f"queue-{q}.json", specs)
print(json.dumps({k: (v["count"], v["test_lf_sha256"][:12]) for k, v in manifest.items()}, indent=1),
      {q: len(s) for q, s in queues.items()})
