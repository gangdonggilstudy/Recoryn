"""Receipt-age bounds from existing full-run junit timings (read-only, streaming parse).

For a module-scoped fixture F holding Library + stopped-timer window, the receipt is issued
when F is first set up and (absent an audit) never refreshed. Age at the end of test k is
bounded by the sum of junit times from F's first user through k (all tests in between count:
wall time passes). bound(F) = max over F-users k; margin = 30 s - bound. Inter-test overhead is
not in junit time, so the true age is somewhat larger (pA OBS-01 used the same junit-sum rule).
Function-scoped Library: bound = max single-test time. Fixture users come from the module AST
(direct parameters, closed over module fixtures that request F).
"""
import ast
import hashlib
import json
import sys
from pathlib import Path
from xml.etree.ElementTree import iterparse

H = Path(__file__).resolve().parent
repo = H.parents[1]
LIFE = 30.0
MODULE_FIXTURES = {
    "test_resource_policy_ui": ["env"],
    "test_manual_model_ui": ["env", "world"],
    "test_device_policy_ui": ["senv", "uenv", "closed"],
    "test_basis_a11y_ui": ["env"],
}
MODULES = ["test_resource_policy_ui", "test_device_policy_ui", "test_basis_a11y_ui", "test_blocked_reason_ui",
           "test_capture_start_ui", "test_gpu_runtime_ui", "test_live_ui", "test_manual_model_ui",
           "test_pending_deletion_ui", "test_recovery_ui", "test_secret_lifetime_ui", "test_track_health_ui"]
JUNITS = {
    "BASE+auditfix (test-g16s-audit-01 qa-exact1-r1, tree 2239303c)": "build/test-g16s-audit-01/qa-exact1-r1/junit.xml",
    "U2 R14 (fix-r14 qa-exact23-r1, tree 958beea0)": "build/g04-f3-hold-u2-implementation/fix-r14/qa-exact23-r1/junit.xml",
    "U2 R15 (fix-r15 qa-exact23-r1, tree 00665b74)": "build/g04-f3-hold-u2-implementation/fix-r15/qa-exact23-r1/junit.xml",
}


def users(module_path: Path, fixtures: list[str]) -> dict[str, set[str]]:
    source = module_path.read_text("utf8")
    tree = ast.parse(source)
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    params = {name: {a.arg for a in f.args.args} for name, f in funcs.items()}
    for name, f in funcs.items():  # dynamic request.getfixturevalue("<fixture>") counts as a request
        body = ast.get_source_segment(source, f) or ""
        for fx in fixtures:
            if f'getfixturevalue("{fx}")' in body or f"getfixturevalue('{fx}')" in body:
                params[name] = params[name] | {fx}
    out = {}
    for fx in fixtures:
        closure = {fx}
        changed = True
        while changed:
            changed = False
            for name, ps in params.items():
                if not name.startswith("test_") and name not in closure and ps & closure:
                    closure.add(name)
                    changed = True
        out[fx] = {name for name, ps in params.items() if name.startswith("test_") and ps & closure}
    return out


def cases(junit: Path):
    rows = {m: [] for m in MODULES}
    for _, el in iterparse(junit, events=("end",)):
        if el.tag == "testcase":
            cls = el.attrib.get("classname", "")
            mod = cls.split(".")[-1] if cls.startswith("tests.ui.") else None
            if mod in rows:
                failed = el.find("failure") is not None or el.find("error") is not None
                rows[mod].append((el.attrib["name"], float(el.attrib.get("time", 0)), failed))
            el.clear()
    return rows


def main():
    result = {"rule": __doc__, "junits": {}}
    fixture_users = {}
    for mod, fxs in MODULE_FIXTURES.items():
        # The audited test file differs only for device_policy; use the BASE file for AST (same functions + fixtures).
        fixture_users[mod] = users(repo / "tests/ui" / f"{mod}.py", fxs)
    for label, rel in JUNITS.items():
        path = repo / rel
        data = cases(path)
        per = {}
        for mod in MODULES:
            rows = data[mod]
            entry = {"tests": len(rows), "failed": sum(f for _, _, f in rows), "total_s": round(sum(t for _, t, _ in rows), 2),
                     "max_test_s": round(max((t for _, t, _ in rows), default=0.0), 2),
                     "max_test": max(rows, key=lambda r: r[1])[0] if rows else None}
            entry["function_scope_margin_s"] = round(LIFE - entry["max_test_s"], 2)
            fxs = {}
            for fx, names in fixture_users.get(mod, {}).items():
                idx = [i for i, (n, _, _) in enumerate(rows) if n.split("[")[0] in names]
                if not idx:
                    fxs[fx] = {"users": 0}
                    continue
                first = idx[0]
                bound = max(sum(t for _, t, _ in rows[first:k + 1]) for k in idx)
                fxs[fx] = {"users": len(idx), "first": rows[first][0], "last": rows[idx[-1]][0],
                           "age_bound_s": round(bound, 2), "margin_s": round(LIFE - bound, 2),
                           "failed_users": [rows[i][0] for i in idx if rows[i][2]]}
            entry["module_fixtures"] = fxs
            per[mod] = entry
        result["junits"][label] = {"path": rel, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "modules": per}
    result["fixture_users"] = {m: {fx: sorted(v) for fx, v in d.items()} for m, d in fixture_users.items()}
    (H / "junit-margins.json").write_text(json.dumps(result, indent=1), "utf8")
    for label, j in result["junits"].items():
        print("==", label)
        for mod, e in j["modules"].items():
            fx = {k: (v.get("age_bound_s"), v.get("margin_s"), len(v.get("failed_users", []))) for k, v in e["module_fixtures"].items()}
            print(f"  {mod:28s} n={e['tests']:4d} fail={e['failed']:3d} total={e['total_s']:7.2f} maxtest={e['max_test_s']:6.2f} fx={fx}")


if __name__ == "__main__":
    sys.exit(main())
