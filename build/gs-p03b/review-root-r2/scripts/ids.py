"""Compare junit testcases with contract r4 case-ids.json unit b; print per-run status (stdlib)."""
import json
import re
import sys
import xml.etree.ElementTree as ET

contract = json.load(open(sys.argv[1], encoding="utf-8"))["ids"]["b"]
result = {}
for path in sys.argv[2:]:
    rows = []
    for case in ET.parse(path).getroot().iter("testcase"):
        found = re.findall(r"\[(GSP03B-[A-Z0-9-]+)\]", case.get("name"))
        failed = case.find("failure") is not None or case.find("error") is not None
        status = "FAIL" if failed else "SKIP" if case.find("skipped") is not None else "PASS"
        rows.append((found[0] if found else None, case.get("classname"), status))
    ids = [row[0] for row in rows]
    layers = {}
    for row in rows:
        layers.setdefault("ui" if "tests.ui." in (row[1] or "") else "e2e", []).append(row[0])
    counts = {}
    for row in rows:
        counts[row[2]] = counts.get(row[2], 0) + 1
    result[path] = {
        "collected": len(ids),
        "unique": len(set(ids)),
        "equals_contract_b": sorted(ids) == sorted(contract),
        "missing": sorted(set(contract) - set(ids)),
        "extra": sorted(set(ids) - set(contract)),
        "layers": {key: len(value) for key, value in layers.items()},
        "ui_ids": sorted(layers.get("ui", [])),
        "status": counts,
        "not_pass": [row[0] for row in rows if row[2] != "PASS"],
    }
print(json.dumps(result, indent=1))
