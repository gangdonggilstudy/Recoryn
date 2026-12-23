"""Summarize reviewer runs: failed node ids and the first counter tuple per failed node.

usage: python -I summarize.py  -> review-pa-r1/summary.json and a printed table
"""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path("D:/project/Recoryn/build/test-codec-order-s3/review-pa-r1")


def main() -> None:
    table = {}
    for run in sorted((HERE / "runs").iterdir()):
        junit = run / "junit.xml"
        if not junit.exists():
            continue
        root = ET.parse(junit).getroot()
        suite = root if root.tag == "testsuite" else root.find("testsuite")
        failed = {}
        for case in suite.iter("testcase"):
            node = case.find("failure") if case.find("failure") is not None else case.find("error")
            if node is None:
                continue
            text = (node.get("message") or "") + "\n" + (node.text or "")
            counters = re.search(r"'CODEC_NO_IO'[^)]*?\((\d+), (\d+), (\d+), (\d+)\)", text)
            outcome = re.search(r"\('(?:caw|can[+-]|hand6|length):[^']*', \[[^\]]*\]\)", text)
            failed[case.get("name")] = {
                "counters": [int(x) for x in counters.groups()] if counters else None,
                "outcome": outcome.group(0) if outcome else None,
            }
        table[run.name] = {
            "tests": int(suite.get("tests")),
            "failures": int(suite.get("failures")) + int(suite.get("errors")),
            "failed": failed,
        }
    (HERE / "summary.json").write_text(json.dumps(table, indent=1, ensure_ascii=False) + "\n", "utf8")
    for name, row in table.items():
        print(name, row["tests"], row["failures"])
        for node, fact in row["failed"].items():
            print("   ", node.split("[")[-1].rstrip("]"), fact["counters"], fact["outcome"])


if __name__ == "__main__":
    main()
