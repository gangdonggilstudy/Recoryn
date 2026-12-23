"""FIX-R19 (pA): count Python line events per recoryn function over depth-4 traces (what a
line tracer such as coverage's CTracer pays for), on one tree, in this one process.

usage: python -I -W error::ResourceWarning line_events.py TREE WORK OUT [--stride 40]
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("tree")
parser.add_argument("work")
parser.add_argument("out")
parser.add_argument("--stride", type=int, default=40)
args = parser.parse_args()
tree = Path(args.tree).resolve()
work = Path(args.work).resolve()
out = Path(args.out).resolve()
sys.path[:0] = [str(tree / "src"), str(tree)]
os.chdir(tree)
work.mkdir(parents=True, exist_ok=False)

import tests.property.test_pending_deletion_case_space as g05  # noqa: E402
from recoryn.storage import library as library_module  # noqa: E402
from tests.unit.test_pending_deletions import build_template  # noqa: E402

template = build_template(work / "template" / "library", finalized=False)
library_module.remove_tree = g05.blocker(library_module.remove_tree)
baseline = g05.originals(template)
indexes = [i for i, seq in enumerate(g05.TRACES) if len(seq) == 4][:: args.stride]
source = str(tree / "src" / "recoryn")
counts: collections.Counter[str] = collections.Counter()


def tracer(frame, event, arg):  # noqa: ANN001
    filename = frame.f_code.co_filename
    if not filename.startswith(source):
        return None

    def local(frame, event, arg):  # noqa: ANN001
        if event == "line":
            counts[f"{Path(filename).name}:{frame.f_code.co_name}"] += 1
        return local

    return local


failures = 0
for index in indexes:
    sys.settrace(tracer)
    try:
        failure = g05.run_trace(index, template, work / "traces", baseline)
    finally:
        sys.settrace(None)
    failures += failure is not None
total = sum(counts.values())
out.write_text(
    json.dumps({"traces": len(indexes), "failures": failures, "lines_per_trace": total / len(indexes),
                "top": [(k, v / len(indexes)) for k, v in counts.most_common(80)]}, indent=1),
    "utf8",
)
print(json.dumps({"traces": len(indexes), "failures": failures, "lines_per_trace": total / len(indexes)}))
