"""G-P13b-a mutant batch (HEAVY, run only after approval): one pytest process at a time.

usage: run_mutants.py [ID ...]   (default: all 21 in work/mutants/mutants.json)
Each mutant: run_tests.py m-<ID> cand lf --mutant <file>=<mutant> over the two modules that hold
the 21 new rows (tests/unit/test_manual_models.py, tests/ui/test_manual_model_ui.py). A required
mutant is KILLED when at least one of its contract detecting rows fails; other failures are
listed too. Writes runs/mutants-summary.json.
"""

from __future__ import annotations

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g-p13b-a"
PY = str(REPO / ".venv/Scripts/python.exe")
MODULES = ["tests/unit/test_manual_models.py", "tests/ui/test_manual_model_ui.py"]


def failed(label: str) -> list[str]:
    root = ET.parse(UNIT / "runs" / label / "junit.xml").getroot()
    names = []
    for case in root.iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            name = case.get("name", "")
            names.append(name.split("[", 1)[1][:-1] if "[" in name else name)
    return sorted(names)


def main() -> int:
    manifest = json.loads((UNIT / "work/mutants/mutants.json").read_text(encoding="utf-8"))
    wanted = set(sys.argv[1:])
    results = []
    for mutant in manifest:
        if wanted and mutant["id"] not in wanted:
            continue
        label = f"m-{mutant['id']}"
        source = UNIT / "work/mutants" / f"{mutant['id']}.py"
        cmd = [PY, "-I", "-X", "utf8", "-B", str(UNIT / "work/run_tests.py"), label, "cand", "lf",
               "--mutant", f"{mutant['file']}={source}", "--", *MODULES, "-q"]
        proc = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=1800)
        summary = json.loads((UNIT / "runs" / label / "summary.json").read_text(encoding="utf-8"))
        rows = failed(label)
        hit = sorted(set(rows) & set(mutant["rows"]))
        results.append({
            "id": mutant["id"], "required": mutant["required"], "returncode": summary["returncode"],
            "wall_s": summary["wall_s"], "memory": summary["memory"], "expected_rows": mutant["rows"],
            "expected_rows_failed": hit, "failed_count": len(rows), "failed_sample": rows[:12],
            "verdict": "KILLED" if rows and (hit or not mutant["rows"]) else ("KILLED_ELSEWHERE" if rows else "SURVIVED"),
            "runner_tail": proc.stdout.strip().splitlines()[-1:],
        })
        print(results[-1]["id"], results[-1]["verdict"], hit, len(rows), summary["wall_s"], flush=True)
    (UNIT / "runs/mutants-summary.json").write_bytes(
        (json.dumps(results, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
