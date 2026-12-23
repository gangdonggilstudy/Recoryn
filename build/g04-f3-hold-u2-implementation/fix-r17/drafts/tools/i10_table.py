"""Summarize I10 evidence of drafts/r13/runs/* into one JSON table (no product import)."""

import json
import sys
from pathlib import Path

RUNS = Path(__file__).resolve().parents[1] / "r13" / "runs"


def main() -> None:
    table = []
    for run in sorted(RUNS.iterdir()):
        summary = json.loads((run / "summary.json").read_text("utf8"))
        for index, iteration in enumerate(summary["iterations"]):
            suffix = "" if summary["repeat"] == 1 else f"-{index + 1:02d}"
            found = sorted((run / f"evidence{suffix}").rglob("profile-10-before-gate.json"))
            row = {
                "run": run.name,
                "iteration": iteration["iteration"],
                "eol": summary["eol"],
                "env": summary["env_extra"],
                "patches": [Path(p).name for p in summary["patches_sha256"]],
                "replacements": [r["spec"] for r in summary["replacements"]],
                "exit": iteration["exit"],
            }
            if found:
                measured = json.loads(found[0].read_text("utf8"))
                injection = measured["injection"]
                row.update(
                    hold=round(injection.get("hold_seconds", float("nan")), 3),
                    extension=round(injection["test_extension_seconds"], 3)
                    if "test_extension_seconds" in injection
                    else None,
                    delta=[round(s["delta"], 3) for s in measured["samples"]],
                    delta_raw=[round(s["delta_raw"], 3) for s in measured["samples"]]
                    if measured["samples"] and "delta_raw" in measured["samples"][0]
                    else None,
                    s_own=[round(s["s_own"], 3) for s in measured["samples"]],
                    r=[round(s["r"], 3) for s in measured["samples"]],
                    F_required=measured.get("F_required"),
                    delta_ok=measured.get("independent_delta_ok"),
                )
            log = (run / f"pytest{suffix}.log").read_text("utf8", "replace")
            row["assert"] = [
                line.strip() for line in log.splitlines() if line.startswith("E ")
            ][:2]
            table.append(row)
    out = RUNS.parent / "i10-table.json"
    out.write_bytes((json.dumps(table, indent=1) + "\n").encode())
    for row in table:
        print(json.dumps({k: row.get(k) for k in (
            "run", "iteration", "exit", "hold", "extension", "delta", "delta_raw", "F_required",
            "delta_ok")}))
        if row["assert"]:
            print("   ", row["assert"][0][:120])
    sys.exit(0)


if __name__ == "__main__":
    main()
