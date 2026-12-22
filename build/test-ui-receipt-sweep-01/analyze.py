"""Summarize sweep runs (r2/r3 labels) into summary.json and print a table. Read-only over runs/."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET

H = Path(__file__).resolve().parent
LIFE = 30_000_000_000
rows = {}
for ev in sorted((H / "runs").iterdir()):
    if not ev.name.endswith(("-r2", "-r3")) or not (ev / "spec.json").exists():
        continue
    spec = json.loads((ev / "spec.json").read_bytes())
    tree, mode = ev.name.split("-")[0], ev.name.split("-")[1]
    module = ev.name.split("-", 2)[2].rsplit("-", 1)[0]
    row = {"label": ev.name, "tree": tree, "mode": mode, "module": module, "status": "NOT_RUN"}
    if (ev / "INVALID.json").exists():
        row["status"] = json.loads((ev / "INVALID.json").read_bytes())["classification"]
    elif (ev / "process.json").exists():
        proc = json.loads((ev / "process.json").read_bytes())
        row["exit"] = proc["exit"]
        row["wall_s"] = round(proc["wall"], 2)
        row["status"] = "DONE"
        if (ev / "results.xml").exists():
            root = ET.parse(ev / "results.xml").getroot()
            ts = root if root.tag == "testsuite" else root.find("testsuite")
            row["xml"] = {k: int(ts.attrib.get(k, 0)) for k in ("tests", "failures", "errors", "skipped")}
            row["failed_nodes"] = [f"{c.attrib.get('classname')}::{c.attrib.get('name')}" for c in ts.iter("testcase")
                                   if c.find("failure") is not None or c.find("error") is not None]
        trace = ev / "receipt-trace.json"
        if trace.exists():
            t = json.loads(trace.read_bytes())
            ages = [v["max_age_true_ns"] for v in t["valid"].values() if v["max_age_true_ns"] is not None]
            anyage = [v["max_age_any_ns"] for v in t["valid"].values() if v["max_age_any_ns"] is not None]
            false_rx = [v["min_age_false_with_receipt_ns"] for v in t["valid"].values()
                        if v["min_age_false_with_receipt_ns"] is not None]
            row["valid_calls"] = sum(v["calls"] for v in t["valid"].values())
            row["valid_false"] = sum(v["false"] for v in t["valid"].values())
            row["max_age_true_s"] = round(max(ages) / 1e9, 2) if ages else None
            row["max_age_any_s"] = round(max(anyage) / 1e9, 2) if anyage else None
            row["min_age_false_with_receipt_s"] = round(min(false_rx) / 1e9, 2) if false_rx else None
            row["margin_s"] = round((LIFE - max(ages)) / 1e9, 2) if ages else None
            row["argmax_node"] = max(((v["max_age_true_ns"] or -1, k) for k, v in t["valid"].items()), default=(None, None))[1]
            auth = {}
            for node, states in t["job_authority"].items():
                for s, n in states.items():
                    auth[s] = auth.get(s, 0) + n
            row["job_authority"] = auth
            kinds = {}
            for key, n in t["event_counts"].items():
                kind = key.rsplit("|", 1)[1]
                kinds[kind] = kinds.get(kind, 0) + n
            row["events"] = kinds
            row["refusal_nodes"] = sorted({e["node"] for e in t["events"] if e["kind"] != "valid_false_with_receipt"})
            row["verify_calls"] = sum(v["count"] for v in t["verify"])
            row["verify_sites"] = sorted({(v["site"] or "").split(" <- ")[0] for v in t["verify"]})[:6]
            row["session_s"] = round(t["session_ns"] / 1e9, 2)
    rows[ev.name] = row
(H / "summary.json").write_text(json.dumps(rows, indent=1), "utf8")
for r in rows.values():
    print(r["label"], r["status"], r.get("exit"), r.get("xml"), "margin", r.get("margin_s"), "maxage", r.get("max_age_true_s"),
          "auth", r.get("job_authority"), "ev", r.get("events"), "verify", r.get("verify_calls"), "wall", r.get("wall_s"))
