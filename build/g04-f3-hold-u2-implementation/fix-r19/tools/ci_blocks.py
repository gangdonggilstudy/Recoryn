"""FIX-R19 (pA): compare two GitHub Actions pytest logs block by block (same collection
positions): seconds per block of BLOCK progress characters and the ratio B/A.

usage: python -I ci_blocks.py LOG_A LOG_B BLOCK [LIMIT]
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


def ends(name: str) -> list[tuple[int, float]]:
    """(end position, seconds since pytest start) per progress line."""
    started = None
    out = []
    position = 0
    for line in Path(name).read_text("utf8", "replace").splitlines():
        match = STAMP.match(line)
        if not match:
            continue
        stamp, text = when(match.group(1)), match.group(2).strip()
        if "python -m pytest" in text and started is None:
            started = stamp
            continue
        progress = PROGRESS.match(text) if started else None
        if progress:
            position += len(progress.group(1))
            out.append((position, (stamp - started).total_seconds()))
    return out


def at(points: list[tuple[int, float]], position: int) -> float | None:
    for end, seconds in points:
        if end >= position:
            return seconds
    return None


def main() -> None:
    a, b, block = sys.argv[1], sys.argv[2], int(sys.argv[3])
    limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
    pa, pb = ends(a), ends(b)
    last = min(pa[-1][0], pb[-1][0])
    if limit:
        last = min(last, limit)
    rows = []
    for start in range(0, last - block + 1, block):
        sa0, sa1 = at(pa, start) or 0.0, at(pa, start + block)
        sb0, sb1 = at(pb, start) or 0.0, at(pb, start + block)
        if sa1 is None or sb1 is None:
            break
        da, db = sa1 - sa0, sb1 - sb0
        rows.append({"start": start, "a_s": round(da, 1), "b_s": round(db, 1),
                     "ratio": round(db / da, 2) if da > 0 else None})
    print(json.dumps({"a": Path(a).name, "b": Path(b).name, "block": block, "rows": rows}))


if __name__ == "__main__":
    main()
