"""Run the GS-P03a mutants one by one (HEAVY, root-approved only): each mutant tree =
8a11ecf + candidate + one mutant, the two new modules, one process at a time. A mutant is
KILLED when every hand-listed detecting row fails. Writes runs/mutants-summary.json.
usage: run_mutants.py [ID ...]   (default: REQUIRED then OPTIONAL)
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
UNIT = H.parent
sys.path.insert(0, str(H))
from mutants import DETECT, OPTIONAL, REQUIRED  # noqa: E402

PY = sys.executable


def run(mutant: str) -> dict:
    label = f"m-{mutant}"
    spec = subprocess.run([PY, "-I", "-B", str(H / "prepare.py"), label, "--mutant", mutant],
                          capture_output=True, text=True, check=True).stdout.strip()
    subprocess.run([PY, "-I", "-B", str(H / "runner.py"), spec], check=False)
    ev = UNIT / "runs" / label
    failed, passed = set(), set()
    for line in (ev / "phases.jsonl").read_text("utf8").splitlines():
        record = json.loads(line)
        found = re.search(r"GSP03A-(T[A-Z]-\d\d)", record["node"])
        if not found:
            continue
        if record["outcome"] == "failed":
            failed.add(found.group(1))
        elif record["phase"] == "call" and record["outcome"] == "passed":
            passed.add(found.group(1))
    wanted = DETECT[mutant]
    shutil.rmtree(ev / "tree", ignore_errors=True)
    return {"mutant": mutant, "required": mutant in REQUIRED, "detect": wanted,
            "failed": sorted(failed), "missed": [r for r in wanted if r not in failed],
            "verdict": "KILLED" if all(r in failed for r in wanted) else "SURVIVED"}


def main(argv: list[str]) -> None:
    order = argv or REQUIRED + OPTIONAL
    results = [run(mutant) for mutant in order]
    out = UNIT / "runs" / "mutants-summary.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", "utf8")
    for r in results:
        print(r["mutant"], r["verdict"], "missed", r["missed"], "failed", r["failed"])


if __name__ == "__main__":
    main(sys.argv[1:])
