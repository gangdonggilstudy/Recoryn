"""review-pa-r1 (w5:pA, non-author): S segment timing from a pytest junit.xml.

usage: python -I junit_s_segment.py OUT.json JUNIT.xml [JUNIT.xml ...]

For each junit: S rows of tests/ui/test_device_policy_ui.py in file order, the
cumulative junit time (setup+call+teardown as pytest records it) before and including
the first failing S row, the failing IDs, their stages (by the hand-written S grid
below, not the module's own table), and the first failure message line.
Read-only on the inputs; writes only OUT.json.
"""

import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from itertools import product
from pathlib import Path

# The S grid written out by hand from docs/testing/g16-device-policy-cases.md:
# old 3 x new 3 x stage 5 x backend 4, numbered 1..180 in this nesting order.
POL = ("CPU_ONLY", "GPU_ONLY", "GPU_WITH_CPU_FALLBACK_ALLOWED")
STAGES = ("prepare", "queued", "running", "blocked", "remote_unknown")
BACK = ("CT2", "SHERPA", "OLLAMA", "REMOTE")
GRID = {
    f"G16-S-{i:03d}": row for i, row in enumerate(product(POL, POL, STAGES, BACK), 1)
}
assert len(GRID) == 180

NAME = "test_a_saved_choice_reaches_only_new_snapshots["


def analyse(path: Path) -> dict:
    data = path.read_bytes()
    root = ET.fromstring(data)
    rows = []
    for case in root.iter("testcase"):
        name = case.get("name", "")
        if not name.startswith(NAME) or "test_device_policy_ui" not in case.get("classname", ""):
            continue
        cid = name[len(NAME) : -1]
        failure = case.find("failure")
        error = case.find("error")
        bad = failure if failure is not None else error
        rows.append(
            {
                "id": cid,
                "time": float(case.get("time", "0")),
                "outcome": "pass" if bad is None else ("fail" if failure is not None else "error"),
                "message": (bad.get("message", "") if bad is not None else "")[:300],
            }
        )
    cumulative = 0.0
    first = None
    for row in rows:
        before = cumulative
        cumulative += row["time"]
        row["cum_before"] = round(before, 3)
        row["cum_after"] = round(cumulative, 3)
        if first is None and row["outcome"] != "pass":
            first = row
    failing = [r for r in rows if r["outcome"] != "pass"]
    stages: dict[str, int] = {}
    for r in failing:
        stage = GRID[r["id"]][2]
        stages[stage] = stages.get(stage, 0) + 1
    passing_after_first = (
        [r["id"] for r in rows if r["outcome"] == "pass" and first and r["cum_before"] >= first["cum_before"]]
    )
    passing_after_stages: dict[str, int] = {}
    for cid in passing_after_first:
        stage = GRID[cid][2]
        passing_after_stages[stage] = passing_after_stages.get(stage, 0) + 1
    hist = sum("HISTORY_UNAVAILABLE" in r["message"] for r in failing)
    return {
        "junit": str(path),
        "junit_sha256": hashlib.sha256(data).hexdigest(),
        "s_rows": len(rows),
        "s_total_time": round(cumulative, 3),
        "fail_count": len(failing),
        "fail_with_HISTORY_UNAVAILABLE_in_message": hist,
        "fail_ids": [r["id"] for r in failing],
        "fail_stages": stages,
        "first_fail": first and {k: first[k] for k in ("id", "time", "cum_before", "cum_after", "message")},
        "first_fail_grid": first and dict(zip(("old", "new", "stage", "backend"), GRID[first["id"]])),
        "pass_after_first_fail_by_stage": passing_after_stages,
    }


def main() -> None:
    out = Path(sys.argv[1])
    result = [analyse(Path(p)) for p in sys.argv[2:]]
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", "utf8")
    for r in result:
        print(
            json.dumps(
                {
                    k: r[k]
                    for k in (
                        "junit",
                        "s_rows",
                        "s_total_time",
                        "fail_count",
                        "fail_with_HISTORY_UNAVAILABLE_in_message",
                        "fail_stages",
                        "first_fail",
                        "pass_after_first_fail_by_stage",
                    )
                },
                ensure_ascii=False,
            )
        )


if __name__ == "__main__":
    main()
