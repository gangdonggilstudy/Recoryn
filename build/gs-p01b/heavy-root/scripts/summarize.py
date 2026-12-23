"""Summarize junit + runs.jsonl into summary.json (heavy-root only)."""
import collections
import json
import pathlib
import xml.etree.ElementTree as ET

HR = pathlib.Path("D:/project/Recoryn/build/gs-p01b/heavy-root")
runs = [json.loads(l) for l in (HR / "runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
trees = json.loads((HR / "trees.json").read_text(encoding="utf-8"))
out = {"runs": [], "trees": trees}
for r in runs:
    x = HR / "junit" / f"{r['label']}.xml"
    root = ET.parse(x).getroot()
    suites = [root] if root.tag == "testsuite" else list(root)
    tot = collections.Counter()
    per_file = collections.Counter()
    names = collections.Counter()
    for s in suites:
        for k in ("tests", "failures", "errors", "skipped"):
            tot[k] += int(s.get(k, 0))
        for tc in s.iter("testcase"):
            cls = tc.get("classname", "")
            mod = cls.split(".")
            key = next((m for m in mod if m.startswith("test_")), cls)
            per_file[key] += 1
            names[(cls, tc.get("name"))] += 1
    dup = sum(v - 1 for v in names.values() if v > 1)
    log = (HR / "logs" / f"{r['label']}.log").read_text(encoding="utf-8", errors="replace")
    r2 = dict(r)
    r2["junit"] = dict(tot)
    r2["junit_per_module"] = dict(per_file)
    r2["junit_duplicate_ids"] = dup
    r2["log_bytes"] = len(log.encode("utf-8"))
    r2["log_has_warning_summary"] = "warnings summary" in log
    r2["log_traceback_count"] = log.count("Traceback (most recent call last)")
    r2["origin"] = (HR / "logs" / f"{r['label']}.origin").read_text(encoding="utf-8").strip()
    out["runs"].append(r2)
(HR / "summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
for r in out["runs"]:
    print(r["label"], r["junit"], r["junit_per_module"], "dup", r["junit_duplicate_ids"],
          "warn", r["log_has_warning_summary"], "tb", r["log_traceback_count"])
