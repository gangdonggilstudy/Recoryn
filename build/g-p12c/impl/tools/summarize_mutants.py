"""G-P12c (pA author): classify the mutant runs (runs/mut-*) into KILLED / SURVIVED / INVALID,
compare each killed set with the hand expectation of the case section, and write
mutants/results.json.

usage: python -I summarize_mutants.py
"""

import hashlib
import json
import re
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g-p12c/impl")
NAMES = ["MG-A", "MG-B", "MG-C", "MG-D", "MG-E", "MG-F", "MG-R", "MG-V", "MG-SC", "MG-VE",
         "MG-KE", "MG-AN", "MG-KM", "MG-Q4"]

FAULT_ROWS = [
    "A-INTENT", "A-HISTORY", "B-INTENT", "B-HISTORY", "C1-INTENT", "C1-HISTORY", "C2-INTENT",
    "C2-HISTORY", "D-INTENT", "D-HISTORY", "E-INTENT", "E-HISTORY", "A-GONE", "B-GONE",
    "C2-GONE", "E-GONE", "A-INTENT-REAL", "A-HISTORY-REAL", "A-INTENT-U-MOVED",
    "A-HISTORY-U-MOVED", "D2-INTENT", "C3-MISSING-T", "C1-INTENT-T", "C1-HISTORY-T",
    "C2-INTENT-AP1-T",
]
TEXT = ["T:" + k for k in ("intent", "deleted", "dhu-sc", "dhu-ve", "key", "missing", "integrity",
                           "closed")]
# The hand expectation: rows that must fail under each mutant (a superset is not allowed:
# an unexpected failure is reported).
EXPECT = {
    "MG-A": ["A-INTENT", "A-HISTORY", "A-GONE", "A-INTENT-REAL", "A-HISTORY-REAL",
             "A-INTENT-U-MOVED", "A-HISTORY-U-MOVED"],
    "MG-B": ["B-INTENT", "B-HISTORY", "B-GONE"],
    "MG-C": ["C1-INTENT", "C1-HISTORY", "C2-INTENT", "C2-HISTORY", "C2-GONE", "D2-INTENT",
             "C3-MISSING-T", "C1-INTENT-T", "C1-HISTORY-T", "C2-INTENT-AP1-T"] + TEXT,
    "MG-D": ["D-INTENT", "D-HISTORY"],
    "MG-E": ["E-INTENT", "E-HISTORY", "E-GONE"],
    "MG-F": ["A-OUTSIDE"],
    "MG-R": ["C2-OUTSIDE"],
    "MG-V": ["B-INTENT", "B-HISTORY", "B-GONE"],
    "MG-SC": ["A-INTENT", "B-INTENT", "C1-INTENT", "C2-INTENT", "D-INTENT", "E-INTENT",
              "A-GONE", "C2-GONE", "E-GONE", "A-INTENT-REAL", "A-INTENT-U-MOVED", "D2-INTENT",
              "C1-INTENT-T", "C2-INTENT-AP1-T", "T:intent", "T:deleted", "T:dhu-sc",
              "T:missing", "T:closed"],
    "MG-VE": ["A-HISTORY", "B-HISTORY", "C1-HISTORY", "C2-HISTORY", "D-HISTORY", "E-HISTORY",
              "A-HISTORY-REAL", "A-HISTORY-U-MOVED", "C1-HISTORY-T", "T:dhu-ve", "T:integrity"],
    "MG-KE": ["B-GONE", "C3-MISSING-T", "T:key"],
    "MG-AN": FAULT_ROWS + TEXT,
    "MG-KM": ["B-GONE", "C3-MISSING-T", "T:key"],
    "MG-Q4": ["C2-INTENT", "C2-HISTORY", "C2-GONE", "C3-MISSING-T", "C2-INTENT-AP1-T"] + TEXT,
}
TEXT_IDS = {
    "StateConflict('Session has a deletion intent')": "T:intent",
    "StateConflict('CONTENT_SESSION_DELETED')": "T:deleted",
    "StateConflict('DELETION_HISTORY_UNAVAILABLE')": "T:dhu-sc",
    "ValidationError('DELETION_HISTORY_UNAVAILABLE')": "T:dhu-ve",
    "KeyError('vanished')": "T:key",
    "StateConflict('CONTENT_SESSION_MISSING')": "T:missing",
    "ValidationError('CONTENT_REVISION_INTEGRITY')": "T:integrity",
    "StateConflict('CONTENT_STORE_CLOSED')": "T:closed",
}


def short(node: str) -> str:
    inner = node.split("[", 1)[1].rsplit("]", 1)[0] if "[" in node else node.split("::")[-1]
    if "text_follows_code" in node:
        return TEXT_IDS[inner]
    return inner.removeprefix("G12C-")


def outcomes(label: str) -> tuple[dict[str, str], str]:
    log = (STAGE / "runs" / label / "pytest.log").read_text("utf8", "replace")
    rows: dict[str, str] = {}
    for line in log.splitlines():
        match = re.match(r"^(PASSED|FAILED|ERROR) (tests/.+?)(?: - .*)?$", line)
        if match:
            rows[short(match.group(2))] = match.group(1)
    tail = next((line for line in reversed(log.splitlines()) if "passed" in line or "error" in line), "")
    return rows, tail


def main() -> None:
    control, control_tail = outcomes("mut-CONTROL")
    assert len(control) == 42 and set(control.values()) == {"PASSED"}, control_tail
    results: dict[str, object] = {"CONTROL": {"verdict": "CONTROL_PASS", "tail": control_tail}}
    for name in NAMES:
        rows, tail = outcomes(f"mut-{name}")
        summary = json.loads((STAGE / "runs" / f"mut-{name}" / "summary.json").read_text("utf8"))
        failed = sorted(row for row, state in rows.items() if state != "PASSED")
        errors = sorted(row for row, state in rows.items() if state == "ERROR")
        invalid = len(rows) != 42 or bool(errors) or "error" in tail
        expected = sorted(EXPECT[name])
        verdict = "INVALID" if invalid else ("KILLED" if failed else "SURVIVED")
        results[name] = {
            "verdict": verdict,
            "failed": failed,
            "matches_expectation": failed == expected,
            "missing_expected": sorted(set(expected) - set(failed)),
            "unexpected": sorted(set(failed) - set(expected)),
            "mutant_sha256": hashlib.sha256(
                json.dumps(summary["mutant"], sort_keys=True).encode("utf8")
            ).hexdigest()[:16],
            "tail": tail,
        }
    data = (json.dumps(results, indent=1, ensure_ascii=False) + "\n").encode("utf8")
    (STAGE / "mutants" / "results.json").write_bytes(data)
    print(hashlib.sha256(data).hexdigest()[:16])
    for name in NAMES:
        r = results[name]
        print(name, r["verdict"], len(r["failed"]), "match" if r["matches_expectation"] else
              f"MISMATCH missing={r['missing_expected']} unexpected={r['unexpected']}")


if __name__ == "__main__":
    main()
