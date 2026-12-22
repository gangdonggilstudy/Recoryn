"""review-pa-r1 (w5:pA): which test-function line each failing S row stopped at.

usage: python -I failure_lines.py OUT.json LABEL=JUNIT::TESTFILE [...]
For every failing S row, the first `test_device_policy_ui.py:N` frame of the junit
failure text (the test function's own frame) is mapped to the stripped source line N
of the test file that was actually run, and counted per source line. Read-only inputs.
"""

import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

FRAME = re.compile(r"test_device_policy_ui\.py:(\d+)")
NAME = "test_a_saved_choice_reaches_only_new_snapshots["


def main() -> None:
    out = Path(sys.argv[1])
    result = {}
    for arg in sys.argv[2:]:
        label, rest = arg.split("=", 1)
        junit, testfile = rest.split("::", 1)
        src = Path(testfile).read_bytes().decode("utf8").replace("\r\n", "\n").splitlines()
        counts: Counter = Counter()
        rows = []
        for case in ET.parse(junit).getroot().iter("testcase"):
            name = case.get("name", "")
            bad = case.find("failure")
            if bad is None:
                bad = case.find("error")
            if not name.startswith(NAME) or bad is None:
                continue
            text = bad.text or ""
            frames = [int(n) for n in FRAME.findall(text)]
            line = frames[0] if frames else None
            code = src[line - 1].strip() if line else "?"
            counts[(line, code)] += 1
            rows.append({"id": name[len(NAME) : -1], "line": line, "code": code, "frames": frames[:4]})
        result[label] = {
            "junit": junit,
            "testfile": testfile,
            "failures": len(rows),
            "by_line": [{"line": k[0], "code": k[1], "count": v} for k, v in sorted(counts.items(), key=lambda x: (x[0][0] or 0))],
            "rows": rows,
        }
        print(label, len(rows), [(k[0], k[1][:60], v) for k, v in sorted(counts.items(), key=lambda x: (x[0][0] or 0))])
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf8")


if __name__ == "__main__":
    main()
