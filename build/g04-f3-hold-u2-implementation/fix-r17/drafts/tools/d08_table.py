"""Summarize D08 forced-order evidence of drafts/r14/runs/* (no product import)."""

import json
from pathlib import Path

RUNS = Path(__file__).resolve().parents[1] / "r14" / "runs"


def main() -> None:
    rows = []
    for run in sorted(RUNS.iterdir()):
        summary = json.loads((run / "summary.json").read_text("utf8"))
        for index, iteration in enumerate(summary["iterations"]):
            suffix = "" if summary["repeat"] == 1 else f"-{index + 1:02d}"
            evidence = run / f"evidence{suffix}"
            for order in ("mark-first", "fence-first"):
                found = sorted(evidence.rglob(f"D08-order-{order}.json"))
                public = sorted(evidence.rglob(f"D08-public-fence-subtraces-{order}.json"))
                if not found:
                    continue
                log = json.loads(found[0].read_text("utf8"))
                row = {
                    "run": run.name,
                    "eol": summary["eol"],
                    "iteration": iteration["iteration"],
                    "exit": iteration["exit"],
                    "order": order,
                    "capture_fences": [
                        (f["stamp"], f["thread"], f["purpose"], f["marks_before"])
                        for f in log["fences"]
                        if f["sid"] == "capture"
                    ],
                    "marks": [(m["thread"], m["fence_at_entry"], m["outcome"]) for m in log["marks"]],
                }
                if public:
                    data = json.loads(public[0].read_text("utf8"))
                    row["public"] = [
                        (x["entry"], x["fence"]["stamp_before"], x["fence"]["stamp_after"],
                         x["result"], x["error"]["args"] if x["error"] else None)
                        for x in data
                    ]
                rows.append(row)
    (RUNS.parent / "d08-table.json").write_bytes((json.dumps(rows, indent=1) + "\n").encode())
    shapes = {}
    for row in rows:
        key = json.dumps(
            {
                "order": row["order"],
                "fences": [(s, t, p, m) for s, t, p, m in row["capture_fences"]],
                "sealer_marks": [m for m in row["marks"] if m[0] == "sealer"],
                "get_session": row.get("public", [None, (None,) * 5])[1][3],
                "stamps": [(p[1], p[2]) for p in row.get("public", [])],
            }
        )
        shapes.setdefault(key, []).append(f'{row["run"]}#{row["iteration"]}')
    print("rows", len(rows), "exits", sorted({r["exit"] for r in rows}))
    for key, where in shapes.items():
        print(len(where), key)


if __name__ == "__main__":
    main()
