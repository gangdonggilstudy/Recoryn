"""FIX-R19 (pA): from GitHub Actions logs (timestamped lines), report the pytest step span and
the largest gaps between consecutive progress lines (a single long node shows as one gap).

usage: python -I ci_gaps.py LOG [LOG ...]   (read-only; prints JSON lines)
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

STAMP = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+)Z (.*)$")
PROGRESS = re.compile(r"^[.FEsxX]+\s*(\[\s*\d+%\])?\s*$")


def parse(stamp: str) -> datetime:
    head, frac = stamp.split(".")
    return datetime.fromisoformat(head + "." + frac[:6])


def main() -> None:
    for name in sys.argv[1:]:
        lines = Path(name).read_text("utf8", "replace").splitlines()
        progress: list[tuple[datetime, str]] = []
        started = None
        python = None
        for line in lines:
            match = STAMP.match(line)
            if not match:
                continue
            when, text = parse(match.group(1)), match.group(2)
            if "pythonLocation:" in text and python is None:
                python = text.split("Python\\")[-1].split("\\")[0] if "Python\\" in text else text
            if "python -m pytest" in text and started is None:
                started = when
            if started and PROGRESS.match(text.strip()):
                progress.append((when, text.strip()))
        gaps = []
        for (t0, a), (t1, b) in zip(progress, progress[1:]):
            gaps.append(((t1 - t0).total_seconds(), t0.isoformat(timespec="seconds"), b[-8:]))
        gaps.sort(reverse=True)
        chars = "".join(text.split("[")[0].strip() for _, text in progress)
        fails = [i for i, c in enumerate(chars) if c in "FE"]
        span = (progress[-1][0] - started).total_seconds() if progress and started else None
        print(json.dumps({
            "log": Path(name).name,
            "python": python,
            "pytest_span_s": span,
            "progress_chars": len(chars),
            "fail_positions": fails[:20],
            "top_gaps": gaps[:4],
        }))


if __name__ == "__main__":
    main()
