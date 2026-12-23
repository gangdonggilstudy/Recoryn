"""Compare the BASE r06 execution order/outcomes with a gate r06-type run. No test process."""
import hashlib
import json
import sys
from pathlib import Path

UNIT = Path("D:/project/Recoryn/build/test-codec-order-s3")
G = UNIT / "gate-root"
label = sys.argv[1]
base = json.loads((UNIT / "runs/r06-integ-then-36.json").read_text("utf8"))
cur = json.loads((G / "runs" / f"{label}.json").read_text("utf8"))
nodes36 = (UNIT / "u2obs17-nodes.txt").read_text("utf8").split()
b_order = [c["node"] for c in base["calls"]]
c_order = [c["node"] for c in cur["calls"]]
(G / "runs" / "r06-base-order.txt").write_text("\n".join(b_order) + "\n", "utf8")
(G / "runs" / f"{label}-order.txt").write_text("\n".join(c_order) + "\n", "utf8")


def outcomes(rec):
    out = {}
    for r in rec["reports"]:
        if r["when"] == "call" or r["outcome"] != "passed":
            out.setdefault(r["node"], []).append((r["when"], r["outcome"]))
    return out


bo, co = outcomes(base), outcomes(cur)
base_failed = sorted({n for n, v in bo.items() if any(o == "failed" for _, o in v)})
cur_nonpass = sorted({n for n, v in co.items() if any(o != "passed" for _, o in v)})
first_diff = next((i for i, (a, b) in enumerate(zip(b_order, c_order)) if a != b), None)
res = {
    "label": label,
    "base_collected": base["collected"], "cur_collected": cur["collected"],
    "base_outcomes": base["outcomes"], "cur_outcomes": cur["outcomes"],
    "order_identical": b_order == c_order, "order_len": [len(b_order), len(c_order)], "first_diff_index": first_diff,
    "base_order_sha256": hashlib.sha256("\n".join(b_order).encode()).hexdigest(),
    "cur_order_sha256": hashlib.sha256("\n".join(c_order).encode()).hexdigest(),
    "last36_are_u2obs17_in_order": c_order[-36:] == nodes36,
    "base_failed_equals_u2obs17": base_failed == sorted(nodes36),
    "cur_nonpass": cur_nonpass,
    "u2obs17_all_passed_now": all(co.get(n) == [("call", "passed")] for n in nodes36),
    "base_gs11_ui_initial_before_36": None,
    "cur_codec": {k: cur.get(k) for k in ("startup_has_codec", "after_prewarm_has_codec", "after_collection_has_codec",
                                          "end_has_codec", "origins_in_tree", "returncode", "python", "u2env",
                                          "builtins_import", "stop_count")},
    "base_codec": {k: base.get(k) for k in ("startup_has_codec", "after_prewarm_has_codec", "after_collection_has_codec",
                                            "end_has_codec", "origins_in_tree", "returncode", "python", "u2env")},
    "cur_recoryn_origins_count": len(cur["recoryn_origins"]),
    "cur_detections": [{"after": d["after"], "os_stat_calls": d["os_stat_calls"],
                        "pyside_loaded": d["changed"].get("pyside_loaded"),
                        "builtins_import": d["changed"].get("builtins_import")} for d in cur["detections"]],
    "cur_codec_loaded_first_after": next((c["node"] for c in cur["calls"] if c.get("codec_after_call")), None),
    "base_codec_loaded_first_after": next((c["node"] for c in base["calls"] if c.get("codec_after_call")), None),
    "sys_path_head": cur["sys_path"][:4],
}
gs = "tests/integration/test_deletion_history_authority.py::test_unverified_history_opens_an_honest_window_and_keeps_local_recording_available[GS11-X-UI-initial]"
res["base_gs11_ui_initial_before_36"] = gs in b_order and b_order.index(gs) < b_order.index(nodes36[0])
res["cur_gs11_ui_initial_before_36"] = gs in c_order and c_order.index(gs) < c_order.index(nodes36[0])
(G / "runs" / f"{label}-compare.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", "utf8")
print(json.dumps(res, indent=1, ensure_ascii=False))
