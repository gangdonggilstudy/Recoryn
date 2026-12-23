"""Compare collected junit node IDs with contract r4 case-ids.json unit b (stdlib only)."""
import json
import re
import sys
import xml.etree.ElementTree as ET

contract = json.load(open(sys.argv[1], encoding="utf-8"))["ids"]["b"]
for path in sys.argv[2:]:
    cases = list(ET.parse(path).getroot().iter("testcase"))
    rows = []
    for c in cases:
        found = re.findall(r"\[(GSP03B-[A-Z0-9-]+)\]", c.get("name"))
        rows.append((found[0] if found else None, c.get("classname"), c.get("name"),
                     "FAIL" if (c.find("failure") is not None or c.find("error") is not None)
                     else "SKIP" if c.find("skipped") is not None else "PASS"))
    ids = [r[0] for r in rows]
    layers = {}
    for r in rows:
        layer = "ui" if "tests.ui." in (r[1] or "") or "tests/ui" in (r[1] or "") else "e2e"
        layers.setdefault(layer, []).append(r[0])
    print(path)
    print(" collected", len(ids), "unique", len(set(ids)), "none", ids.count(None))
    print(" == contract", sorted(ids) == sorted(contract), "missing", sorted(set(contract) - set(ids)),
          "extra", sorted(set(ids) - set(contract)))
    print(" layers", {k: len(v) for k, v in layers.items()}, "ui ids", sorted(layers.get("ui", [])))
    status = {}
    for r in rows:
        status[r[3]] = status.get(r[3], 0) + 1
    print(" status", status)
    for r in rows:
        if r[3] != "PASS":
            print("   ", r[3], r[0])
    print(" classnames", sorted({r[1] for r in rows}))
