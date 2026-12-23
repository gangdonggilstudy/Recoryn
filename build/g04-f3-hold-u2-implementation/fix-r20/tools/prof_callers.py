"""FIX-R19 (pA): cProfile the G05 depth-4 worker path on one tree and print who calls the
path checks (two levels), so BASE and U2 can be compared caller by caller.

Runs tests.property.test_pending_deletion_case_space.run_trace in this one process for the
depth-4 indexes [offset::stride] (no child processes, no product change).

usage: python -I -W error::ResourceWarning prof_callers.py TREE WORK OUT [--stride 40]
"""

from __future__ import annotations

import argparse
import cProfile
import io
import json
import os
import pstats
import sys
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("tree")
parser.add_argument("work")
parser.add_argument("out")
parser.add_argument("--stride", type=int, default=40)
parser.add_argument("--offset", type=int, default=0)
args = parser.parse_args()
tree = Path(args.tree).resolve()
out = Path(args.out).resolve()
work = Path(args.work).resolve()
sys.path[:0] = [str(tree / "src"), str(tree)]
os.chdir(tree)
work.mkdir(parents=True, exist_ok=False)

import pytest  # noqa: E402,F401  (the test module imports pytest)

import tests.property.test_pending_deletion_case_space as g05  # noqa: E402
from recoryn.storage import library as library_module  # noqa: E402
from tests.unit.test_pending_deletions import build_template  # noqa: E402

template = build_template(work / "template" / "library", finalized=False)
library_module.remove_tree = g05.blocker(library_module.remove_tree)  # as worker_main does
baseline = g05.originals(template)
indexes = [i for i, seq in enumerate(g05.TRACES) if len(seq) == 4][args.offset :: args.stride]
profile = cProfile.Profile()
walls = []
failures = []
for index in indexes:
    started = time.perf_counter()
    profile.enable()
    failure = g05.run_trace(index, template, work / "traces", baseline)
    profile.disable()
    walls.append(time.perf_counter() - started)
    if failure:
        failures.append(failure)
profile.dump_stats(str(out.with_suffix(".prof")))
stream = io.StringIO()
stats = pstats.Stats(profile, stream=stream)
stats.sort_stats("cumulative")
stream.write(f"# tree {tree}\n# traces {len(indexes)} failures {len(failures)}\n")
stream.write(f"# per-trace mean {sum(walls) / len(walls):.4f} s (profiled)\n")
for name in ("check_path", "safe_path", "_list_journal", "_db", "stat", "lstat"):
    stream.write(f"\n## callers of {name}\n")
    stats.print_callers(rf"\b{name}\b")
stats.print_stats(60)
out.write_text(stream.getvalue(), "utf8")
summary = {"tree": str(tree), "traces": len(indexes), "failures": failures[:3],
           "mean_profiled_s": sum(walls) / len(walls)}
out.with_suffix(".json").write_text(json.dumps(summary, indent=1), "utf8")
print(json.dumps(summary))
