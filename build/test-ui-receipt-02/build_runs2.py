"""Second run plan after the self-check (cases.md 'r2 개정'): K1b/K2b (BASE + slow_rows), K3b (U2, maxfail),
V1b/V2b (U2 full 192 rows with one call removed). K4/N3/N4 specs from build_runs.py are reused unchanged
except that their plugin pin must include slow_rows.py (not loaded unless the spec asks)."""
import hashlib
import json
from pathlib import Path

H = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
TEST = "tests/ui/test_resource_policy_ui.py"
SHORT = 6_000_000_000
CALL = "    env.audit()  # the product timer's audit cadence; never a policy or Job action\n"
ENVROWS = ["-k", "test_ua_policy_display_and_gate or test_ub_owned_resource_display"]


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2) + "\n").encode())


# U2 mutant trees: copy u2-fix and remove one call site (exact single occurrence).
for label, marker in (("u2-mut-noUB", "    case = UB_IDS[UB.index(row)]\n"),
                      ("u2-mut-noUA", "    case = UA_IDS[UA.index(row)]\n")):
    src = H / "trees" / "u2-fix"
    dst = H / "trees" / label
    dst.mkdir(parents=True)
    for p in src.rglob("*"):
        if p.is_file():
            q = dst / p.relative_to(src)
            q.parent.mkdir(parents=True, exist_ok=True)
            q.write_bytes(p.read_bytes())
    text = (dst / TEST).read_text("utf8")
    assert text.count(marker + CALL) == 1
    (dst / TEST).write_bytes(text.replace(marker + CALL, marker).encode())
    assert (dst / TEST).read_text("utf8").count(CALL) == 1

plug = {p.name: sha(p.read_bytes()) for p in sorted((H / "plugins").glob("*.py"))}
RUNS = [
    ("K1b", "base-orig", 40, ENVROWS + ["--maxfail=5"]),
    ("K2b", "base-fix", 40, ENVROWS),
    ("K3b", "u2-orig", None, ENVROWS + ["--maxfail=5"]),
    ("V1b", "u2-mut-noUB", None, ENVROWS + ["--maxfail=5"]),
    ("V2b", "u2-mut-noUA", None, ENVROWS + ["--maxfail=5"]),
]
queue = []
for rid, tree, slow, extra in RUNS:
    label = f"{rid}-{tree}"
    ev = H / "runs" / label
    ev.mkdir(parents=True)
    spec = {"label": label, "tree": str(H / "trees" / tree), "evidence": str(ev), "module": TEST,
            "lifetime_ns": SHORT, "timeout": 1500, "plugins_sha256": plug, "extra": extra}
    if slow:
        spec["slow_rows_ms"] = slow
    save(ev / "spec.json", spec)
    queue.append(str(ev / "spec.json"))
# K4/N3/N4 were planned but never launched; re-pin their plugin hashes (slow_rows added, not loaded).
for name in ("K4-u2-fix", "N3-u2-fix", "N4-u2-fix-crlf"):
    p = H / "runs" / name / "spec.json"
    assert not (H / "runs" / name / "launch.json").exists()
    spec = json.loads(p.read_bytes())
    spec["plugins_sha256"] = plug
    p.write_bytes((json.dumps(spec, indent=2) + "\n").encode())
    queue.append(str(p))
save(H / "queue-r2.json", queue)
print(len(queue), [Path(q).parent.name for q in queue])
