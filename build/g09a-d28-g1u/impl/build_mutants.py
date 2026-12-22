"""Author self-mutation sample (scope section 12: M1, M2, M7, M9, M10). One span per copy, exact once, reversible."""
import hashlib
import json
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
SUFFIX = sys.argv[1] if len(sys.argv) > 1 else ""
sys.argv = ["build_runs.py", "x"]
src_text = (H / "build_runs.py").read_text("utf8").split("specs = [make(")[0]
ns = {"__file__": str(H / "build_runs.py")}
exec(compile(src_text, "build_runs.py", "exec"), ns)
SRC = "src/recoryn/schema.py"
cand = (H / "candidate" / SRC).read_text("utf8")
SITES = [
    ("M01", "token security_grants removed", ') | {"security_grants"}\n', ")\n"),
    ("M02", "G1U_TYPED_ONLY physical (0, 1) -> (0,)",
     '        "LEGACY_SECURITY_G1U_TYPED_ONLY",\n        ("security.consent.legacy", "security.grants_legacy"),\n        (0, 1),\n',
     '        "LEGACY_SECURITY_G1U_TYPED_ONLY",\n        ("security.consent.legacy", "security.grants_legacy"),\n        (0,),\n'),
    ("M07", "legacy loop ignores legacy components",
     "                for component in _CP_COMPONENTS + _LEGACY_COMPONENTS\n",
     "                for component in _CP_COMPONENTS\n"),
    ("M09", "mixed profile skips the legacy FP comparison",
     "            if observed_fp != fixed_fp:\n",
     "            if observed_fp != fixed_fp and not (\n"
     "                name in _LEGACY_COMPONENT_DDL and any(c[0] in _CATALOG for c in components)\n"
     "            ):\n"),
    ("M10", "current candidate ignores security_grants",
     "    supplied = frozenset(logical_objects)\n",
     '    supplied = frozenset(logical_objects) - {("security_grants", "table")}\n'),
]
specs, manifest = [], []
for label, what, old, new in SITES:
    assert cand.count(old) == 1, label
    mutated = cand.replace(old, new, 1)
    assert mutated.replace(new, old, 1) == cand if mutated.count(new) == 1 else True
    compile(mutated, SRC, "exec")
    saved = dict(ns["cand"])
    ns["cand"][SRC] = mutated.encode()
    try:
        spec = ns["make"](f"{label}-new25{SUFFIX}", ns["NEW25"], False, timeout=600)
    finally:
        ns["cand"].clear()
        ns["cand"].update(saved)
    offset = cand.index(old)
    manifest.append({"label": label, "what": what, "offset": offset, "old": old, "new": new,
                     "before_sha256": sha(cand.encode()), "mutant_sha256": sha(mutated.encode())})
    specs.append(spec)
(H / f"mutant-manifest{SUFFIX}.json").open("x").write(json.dumps(manifest, indent=2) + "\n")
(H / f"pipeline-mutants{SUFFIX}.json").open("x").write(json.dumps(specs, indent=1))
print(len(specs))
