"""FIX-R19 (pA): diff two cProfile dumps by (file name, function), line numbers ignored
(the U2 library.py is longer). Prints per-trace self time and calls, B - A first.

usage: python -I prof_diff.py A.prof B.prof TRACES [TOP]
"""

import pstats
import sys
from collections import defaultdict
from pathlib import PurePath


def load(path: str) -> dict[tuple[str, str], list[float]]:
    stats = pstats.Stats(path).stats  # type: ignore[attr-defined]
    out: dict[tuple[str, str], list[float]] = defaultdict(lambda: [0, 0.0, 0.0])
    for (file, _line, name), (_cc, ncalls, tottime, cumtime, _callers) in stats.items():
        key = (PurePath(file).name if file != "~" else "~", name)
        row = out[key]
        row[0] += ncalls
        row[1] += tottime
        row[2] = max(row[2], cumtime)
    return out


def main() -> None:
    a, b, traces = load(sys.argv[1]), load(sys.argv[2]), int(sys.argv[3])
    top = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    keys = set(a) | set(b)
    zero = [0, 0.0, 0.0]
    total_a = sum(row[1] for row in a.values()) / traces * 1000
    total_b = sum(row[1] for row in b.values()) / traces * 1000
    print(f"self total per trace: A {total_a:.1f} ms  B {total_b:.1f} ms  diff {total_b - total_a:+.1f}")
    rows = sorted(keys, key=lambda k: -(b.get(k, zero)[1] - a.get(k, zero)[1]))
    print(f"{'file:function':58s} {'A n':>8s} {'A ms':>7s} {'B n':>8s} {'B ms':>7s} {'dms':>7s}")
    for key in rows[:top]:
        x, y = a.get(key, zero), b.get(key, zero)
        print(
            f"{(key[0] + ':' + key[1])[:58]:58s} {x[0] / traces:8.1f} {x[1] / traces * 1000:7.2f}"
            f" {y[0] / traces:8.1f} {y[1] / traces * 1000:7.2f} {(y[1] - x[1]) / traces * 1000:+7.2f}"
        )


if __name__ == "__main__":
    main()
