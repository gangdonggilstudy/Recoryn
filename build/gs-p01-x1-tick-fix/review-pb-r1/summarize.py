"""Summarize run3: per run PASS/FAIL by node (from phases.jsonl), first failing assertion line."""
import json
import re
import sys
from pathlib import Path

R = Path(__file__).resolve().parent
RUNS = ["pb-base-lf", "pb-cand-lf", "pb-cand-crlf", "both-cand-lf",
        "mut-MR1", "mut-MR2", "mut-MR3", "mut-MR4", "mut-MR5"]


def outcomes(label):
    result = {}
    for line in (R / label / "phases.jsonl").read_text("utf8").splitlines():
        r = json.loads(line)
        node = r["node"]
        if r["outcome"] == "failed":
            where = re.findall(r"^(\S+\.py):(\d+): \w+", r["longrepr"] or "", re.M)
            result[node] = ("FAIL", r["phase"], where[-1] if where else None)
        elif r["phase"] == "call" and r["outcome"] == "passed" and node not in result:
            result[node] = ("PASS",)
    return result


summary = {}
for label in RUNS:
    if not (R / label / "phases.jsonl").exists():
        continue
    out = outcomes(label)
    audit = json.loads((R / label / "audit.json").read_text("utf8")) if (R / label / "audit.json").exists() else {}
    fails = {n: v for n, v in out.items() if v[0] == "FAIL"}
    summary[label] = {
        "nodes": len(out),
        "passed": sum(1 for v in out.values() if v[0] == "PASS"),
        "failed": len(fails),
        "author_failed": sorted(n.split("::")[1] for n in fails if n.startswith("tests/ui/")),
        "pb_failed": sorted(n.split("::")[1] for n in fails if n.startswith("test_x1_review_pb")),
        "fail_lines": sorted({f"{v[2][0]}:{v[2][1]}" for v in fails.values() if v[2]}),
        "files_unchanged": audit.get("files_unchanged"),
        "collection_errors": audit.get("errors"),
    }
(R / "run3-summary.json").open("w", encoding="utf8").write(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
for label, s in summary.items():
    print(label, s["passed"], "/", s["nodes"], "fail", s["failed"], "| author", len(s["author_failed"]),
          "pb", len(s["pb_failed"]), "| unchanged", s["files_unchanged"], "| colerr", s["collection_errors"])
    if label.startswith("mut-") or label == "pb-base-lf":
        print("   author:", s["author_failed"])
        print("   pb:", s["pb_failed"])
        print("   lines:", s["fail_lines"])
sys.exit(0)
