"""FIX-R19 (pA): per progress line of a GitHub Actions pytest log, the seconds since the
previous line and the character range it covers (each line closes 72 tests, so a long line
holds a long node). Prints the N longest lines with their [start, end) positions.

usage: python -I ci_lines.py LOG N
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

STAMP = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+)Z (.*)$")
PROGRESS = re.compile(r"^([.FEsxX]+)\s*(\[\s*\d+%\])?\s*$")


def when(stamp: str) -> datetime:
    head, frac = stamp.split(".")
    return datetime.fromisoformat(head + "." + frac[:6])


def main() -> None:
    name, count = sys.argv[1], int(sys.argv[2])
    started = None
    rows = []
    position = 0
    previous = None
    for line in Path(name).read_text("utf8", "replace").splitlines():
        match = STAMP.match(line)
        if not match:
            continue
        stamp, text = when(match.group(1)), match.group(2).strip()
        if "python -m pytest" in text and started is None:
            started = previous = stamp
            continue
        progress = PROGRESS.match(text) if started else None
        if not progress:
            continue
        chars = progress.group(1)
        rows.append({
            "seconds": round((stamp - previous).total_seconds(), 1),
            "start": position,
            "end": position + len(chars),
            "fails": [position + i for i, c in enumerate(chars) if c in "FE"],
        })
        position += len(chars)
        previous = stamp
    rows.sort(key=lambda row: -row["seconds"])
    print(json.dumps({"log": Path(name).name, "total": position, "longest": rows[:count]}))


if __name__ == "__main__":
    main()
