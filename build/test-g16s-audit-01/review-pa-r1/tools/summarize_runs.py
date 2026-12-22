"""review-pa-r1 (w5:pA): one table of all private runs (summary + junit + trace).

usage: python -I summarize_runs.py
Reads review-pa-r1/runs/*/ and writes review-pa-r1/runs/summary-table.json only.
"""

import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERE = Path("D:/project/Recoryn/build/test-g16s-audit-01/review-pa-r1")
NAME = "test_a_saved_choice_reaches_only_new_snapshots["
FRAME = re.compile(r"test_device_policy_ui\.py:(\d+)")


def junit_facts(run: Path, tree: str) -> dict:
    path = run / "junit.xml"
    if not path.exists():
        return {}
    src = (HERE / "trees" / tree / "tests/ui/test_device_policy_ui.py").read_bytes()
    lines = src.decode("utf8").replace("\r\n", "\n").splitlines()
    total = Counter()
    s_time = 0.0
    fail_lines: Counter = Counter()
    first = None
    cum = 0.0
    for case in ET.parse(path).getroot().iter("testcase"):
        bad = case.find("failure")
        if bad is None:
            bad = case.find("error")
        skipped = case.find("skipped") is not None
        total["fail" if bad is not None else "skip" if skipped else "pass"] += 1
        name = case.get("name", "")
        if name.startswith(NAME):
            t = float(case.get("time", "0"))
            cum += t
            s_time += t
            if bad is not None:
                frames = [int(n) for n in FRAME.findall(bad.text or "")]
                n = frames[0] if frames else None
                fail_lines[(n, lines[n - 1].strip()[:70] if n else "?")] += 1
                if first is None:
                    first = {"id": name[len(NAME) : -1], "cum_after": round(cum, 3)}
    return {
        "junit_counts": dict(total),
        "s_time_sum": round(s_time, 3),
        "first_fail": first,
        "fail_lines": [{"line": k[0], "code": k[1], "count": v} for k, v in sorted(fail_lines.items(), key=lambda x: x[0][0] or 0)],
    }


def trace_facts(run: Path) -> dict:
    path = run / "trace.json"
    if not path.exists():
        return {}
    t = json.loads(path.read_text("utf8"))
    rows = t.get("s_rows", [])
    passing = [r for r in rows if r.get("outcome") == "passed"]
    failing = [r for r in rows if r.get("outcome") == "failed"]
    max_age_pass = max((max(r["receipt_age_ms_at_call_end"] or [0]) for r in passing), default=None)
    min_age_fail = min((max(r["receipt_age_ms_at_call_start"] or [0]) for r in failing), default=None)
    unav = t.get("unavailable_events", [])
    unav_nodes = {e["node"] for e in unav}
    fail_ids = {r["id"] for r in failing}
    fail_with_unav_event = sum(1 for r in failing if any(r["id"] in (n or "") for n in unav_nodes))
    return {
        "recoryn_origin": t.get("recoryn_origin"),
        "within_defaults_after": t.get("within_defaults_after"),
        "audits": t.get("audits"),
        "job_authority": t.get("job_authority"),
        "s_rows_traced": len(rows),
        "coordinator_audit_rows": sum(1 for r in rows if r.get("coordinator_audits_in_call")),
        "max_receipt_age_ms_end_of_passing_row": max_age_pass,
        "min_receipt_age_ms_start_of_failing_row": min_age_fail,
        "first_unavailable": unav[0] if unav else None,
        "failing_rows": len(fail_ids),
        "failing_rows_with_unavailable_event": fail_with_unav_event,
        "failing_rows_in_audit_helper": sum(1 for r in failing if r.get("failed_in_audit_helper")),
    }


def main() -> None:
    table = {}
    for run in sorted(p for p in (HERE / "runs").iterdir() if p.is_dir()):
        s = json.loads((run / "summary.json").read_text("utf8"))
        row = {
            "tree": s["tree"],
            "env": {k: v for k, v in s["env"].items() if k.startswith("PA_") and k != "PA_TRACE"},
            "returncode": s["returncode"],
            "wall_s": s["wall_s"],
            "tail": s["tail"][-1] if s["tail"] else "",
        }
        row.update(junit_facts(run, s["tree"]))
        row.update(trace_facts(run))
        table[run.name] = row
    out = HERE / "runs" / "summary-table.json"
    out.write_text(json.dumps(table, indent=1, ensure_ascii=False) + "\n", "utf8")
    for name, r in table.items():
        print(
            name,
            "|",
            r.get("tail"),
            "| S",
            r.get("s_time_sum"),
            "| first",
            r.get("first_fail"),
            "| lines",
            [(x["line"], x["count"]) for x in r.get("fail_lines", [])],
        )
        if "audits" in r:
            print(
                "   audits",
                [(a["caller"], a["fresh"], a["status"], a["count"]) for a in r["audits"]],
                "| auth",
                r["job_authority"],
                "| maxAgePass",
                r["max_receipt_age_ms_end_of_passing_row"],
                "| minAgeFail",
                r["min_receipt_age_ms_start_of_failing_row"],
                "| failUnav",
                r["failing_rows_with_unavailable_event"],
                "/",
                r["failing_rows"],
                "| inAudit",
                r["failing_rows_in_audit_helper"],
                "| origin",
                r["recoryn_origin"],
                r["within_defaults_after"],
            )


if __name__ == "__main__":
    main()
