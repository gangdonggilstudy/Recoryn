"""Summarize K/N/V runs into result-audit.json (read-only over runs/)."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET

H = Path(__file__).resolve().parent
out = {}
for ev in sorted((H / "runs").iterdir()):
    spec = json.loads((ev / "spec.json").read_bytes())
    row = {"tree": Path(spec["tree"]).name, "lifetime_ns": spec["lifetime_ns"], "extra": spec["extra"]}
    if not (ev / "process.json").exists():
        row["status"] = "NOT_FINISHED"
        out[ev.name] = row
        continue
    proc = json.loads((ev / "process.json").read_bytes())
    audit = json.loads((ev / "audit.json").read_bytes()) if (ev / "audit.json").exists() else {}
    row.update(exit=proc["exit"], wall_s=round(proc["wall"], 2), files_unchanged=audit.get("files_unchanged"),
               origins_in_tree=audit.get("origins_in_tree"),
               mem_gb=json.loads((ev / "memory-gate.json").read_bytes())["start_avail_phys_gb"])
    if (ev / "results.xml").exists():
        root = ET.parse(ev / "results.xml").getroot()
        ts = root if root.tag == "testsuite" else root.find("testsuite")
        row["xml"] = {k: int(ts.attrib.get(k, 0)) for k in ("tests", "failures", "errors", "skipped")}
        fails = []
        for c in ts.iter("testcase"):
            f = c.find("failure") if c.find("failure") is not None else c.find("error")
            if f is not None:
                fails.append([c.attrib["name"], (f.attrib.get("message") or "")[:100]])
        row["failed"] = fails
    t = json.loads((ev / "receipt-trace.json").read_bytes()) if (ev / "receipt-trace.json").exists() else None
    if t:
        v = t["valid"]
        ages = [x["max_age_true_ns"] for x in v.values() if x["max_age_true_ns"] is not None]
        falses = [x["min_age_false_with_receipt_ns"] for x in v.values() if x["min_age_false_with_receipt_ns"] is not None]
        auth = {}
        for d in t["job_authority"].values():
            for s, n in d.items():
                auth[s] = auth.get(s, 0) + n
        row.update(valid_calls=sum(x["calls"] for x in v.values()),
                   max_age_true_s=round(max(ages) / 1e9, 2) if ages else None,
                   min_age_false_with_receipt_s=round(min(falses) / 1e9, 2) if falses else None,
                   job_authority=auth, verify_calls=sum(x["count"] for x in t["verify"]),
                   verify_nonfresh=sum(x["count"] for x in t["verify"] if x["fresh"] == "false"))
    out[ev.name] = row
(H / "result-audit.json").write_text(json.dumps(out, indent=1), "utf8")
for k, r in out.items():
    print(k, r.get("status", ""), r.get("exit"), r.get("xml"), "maxT", r.get("max_age_true_s"), "minF",
          r.get("min_age_false_with_receipt_s"), "auth", r.get("job_authority"), "verify", r.get("verify_calls"),
          "wall", r.get("wall_s"), "unch", r.get("files_unchanged"), "fails", len(r.get("failed", [])))
