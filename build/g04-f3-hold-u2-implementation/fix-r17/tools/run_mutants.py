"""FIX-R17 (pA): root-approved HEAVY mutation batch, one mutant per fresh copy, sequential.

usage: python -I run_mutants.py [ID ...]   (no ID: every pending one; resumable by label)
Mutants: mutants/r12-mutants.json (22) + drafts/r11/mutants/M-R11{a,b}.json (2) + CONTROL.
Nodes per run: test_library_db_reader_reuse (RP 28) + test_library_db_lane[G04-HU2-L21].
Each run is tools/run_nodes.py LABEL=mut-<ID>-lf (LF); results -> mutants/batch/<ID>.json.
"""

import json
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g04-f3-hold-u2-implementation/fix-r17")
PY = "D:/project/Recoryn/.venv/Scripts/python.exe"
NODES = STAGE / "nodes" / "mut-r17.json"
BATCH = STAGE / "mutants" / "batch"


def catalog() -> dict[str, dict | None]:
    items: dict[str, dict | None] = {"CONTROL": None}
    for entry in json.loads((STAGE / "mutants" / "r12-mutants.json").read_text("utf8")):
        items[entry["id"]] = entry
    for name in ("M-R11a", "M-R11b"):
        entry = json.loads((STAGE / "drafts/r11/mutants" / (name + ".json")).read_text("utf8"))
        entry.setdefault("expect", ["L21 R17-R11 rows"])
        items[name] = entry
    return items


def failed_cases(junit: Path) -> list[str]:
    if not junit.exists():
        return []
    root = ET.parse(junit).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    return sorted(
        case.get("name")
        for case in suite.iter("testcase")
        if case.find("failure") is not None or case.find("error") is not None
    )


def main() -> None:
    NODES.write_text(json.dumps([
        "tests/unit/test_library_db_lanes.py::test_library_db_reader_reuse",
        "tests/unit/test_library_db_lanes.py::test_library_db_lane[G04-HU2-L21]",
    ]), "utf8")
    BATCH.mkdir(parents=True, exist_ok=True)
    items = catalog()
    wanted = sys.argv[1:] or list(items)
    for mid in wanted:
        out = BATCH / (mid + ".json")
        if out.exists():
            continue
        label = f"mut-{mid}-lf"
        args = [PY, "-I", str(STAGE / "tools/run_nodes.py"), label, "lf", str(NODES),
                "--pytest-arg=-W", "--pytest-arg=error::ResourceWarning", "--timeout", "500"]
        spec = items[mid]
        if spec is not None:
            patch = BATCH / (mid + ".patch.json")
            patch.write_text(json.dumps({k: spec[k] for k in ("file", "old", "new")},
                                        ensure_ascii=False), "utf8")
            args += ["--mutant", str(patch)]
        started = time.time()
        proc = subprocess.run(args, capture_output=True, text=True, encoding="utf8")
        run = STAGE / "runs" / label
        summary = json.loads((run / "summary.json").read_text("utf8")) if (run / "summary.json").exists() else {}
        pytest = summary.get("results", {}).get("pytest", {})
        failed = failed_cases(run / "junit.xml")
        tail = " ".join(pytest.get("tail", []))
        invalid = (not summary) or ("error" in tail and "failed" not in tail) or "no tests ran" in tail
        if mid == "CONTROL":
            verdict = "CONTROL-PASS" if pytest.get("exit") == 0 else "CONTROL-FAIL"
        elif invalid:
            verdict = "INVALID"
        else:
            verdict = "KILLED" if failed else "SURVIVED"
        record = {
            "id": mid,
            "desc": None if spec is None else spec.get("desc", spec.get("intent")),
            "expect": None if spec is None else spec.get("expect"),
            "verdict": verdict,
            "failed": failed,
            "exit": pytest.get("exit"),
            "tail": pytest.get("tail"),
            "seconds": round(time.time() - started, 1),
            "runner_stderr_tail": proc.stderr[-800:],
        }
        out.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", "utf8")
        print(mid, verdict, len(failed), record["seconds"], flush=True)


if __name__ == "__main__":
    main()
