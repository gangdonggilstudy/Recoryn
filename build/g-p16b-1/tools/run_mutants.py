"""G-P16b-1 (pA author): HEAVY A (root r71) — CONTROL then the PM mutants, one at a time,
single process, sequential (tools/run.py, LF). Verdict per mutant from its pytest log.

usage: python -I run_mutants.py BATCH ID [ID ...]   (ID "CONTROL" runs without a mutant)
  -> build/g-p16b-1/mutants/results-BATCH.json
KILLED = exit 1, failed > 0, error 0, and every expected detecting row failed.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g-p16b-1")
PY = "D:/project/Recoryn/.venv/Scripts/python.exe"
NODES = [
    "--node", "tests/unit/test_device_policy.py",
    "--node", "tests/integration/test_device_policy.py",
    "--pytest-arg=--deselect=tests/integration/test_device_policy.py::"
    "test_a_setting_held_by_another_process_is_read_after_it_is_released",
]


def ids(family: str, *numbers: int) -> list[str]:
    return [f"G16B-{family}-{n:02d}" for n in numbers]


N_RESET = [f"G16-N-{n:02d}" for n in (*range(9, 13), *range(21, 25), *range(33, 37))]
EXPECT = {
    "PM-01": ids("RB", 4, 5, 7, 8),
    "PM-02a": ids("RB", 16) + ids("PF", 16),
    "PM-02b": ids("RB", 15),
    "PM-03": ids("RB", 10, 11) + ids("RR", 40),
    "PM-04": ids("RR", *range(1, 25), 37, 38),
    "PM-05": ids("RR", *range(25, 35)),
    "PM-06": ids("RR", 4, 16) + ids("KC", 1, 2),
    "PM-07": ids("RR", *range(1, 25)),
    "PM-08": ids("UO", 3, 5, 8, 13),
    "PM-09": ids("UO", 1),
    "PM-10": ids("UO", 3),
    "PM-11": ids("PF", *range(1, 16)),
    "PM-12": ids("RT", 1, 2, 3, 4),
    "PM-13": ids("RT", 8),
    "PM-20": ids("RR", 35),
    "PM-22": ids("KC", 1, 3, 5, 7) + ids("RR", 4, 16),
    "PM-23": ids("UO", 15),
    "PM-24": ids("PF", 1, 2, 3, 13, 14, 15),
    "PM-25": ids("RB", 8),
    "PM-27": ids("TX", 4, 5) + ids("UO", 13, 14) + ids("RR", 36, 41, 44, 45),
    "PM-28": ids("RR", 39),
    "PM-29": ids("KC", 6, 8),
    "PM-37": ids("KC", 11, 12, 13),
    "PM-38": ids("KC", 5),
    "PM-40": ids("KC", 15, 16),
    "PM-41": ids("RR", 43),
    "PM-42": ids("RR", 36),
    "PM-48": ids("UO", 14) + ids("RR", 45),
    "PM-49": ids("RR", 41, 44),
    "PM-50": ids("KC", 18),
    "PM-51": ids("KC", 19) + N_RESET,
    "PM-52": ids("TX", 9, 10) + ids("RR", 6, 8, 18, 20),
    "PM-53": ids("RR", 45),
    "PM-44": ids("KC", 6),
    "PM-45": ids("KC", 17),
    "PM-46": ids("KC", 14),
    "PM-47": ids("TX", 8) + ids("KC", 16),
}


def verdict(name: str) -> dict[str, object]:
    out = STAGE / "runs" / f"mut-{name}"
    summary = json.loads((out / "summary.json").read_text("utf8"))
    log = (out / "pytest.log").read_text("utf8", "replace")
    failed = sorted(set(re.findall(r"^FAILED \S+?\[([^\]]+)\]", log, re.M)))
    failed_plain = sorted(set(re.findall(r"^FAILED (\S+?)(?: - |$)", log, re.M)))
    errors = len(re.findall(r"^ERROR ", log, re.M))
    tail = summary["results"]["pytest"]["tail"][-1]
    exit_code = summary["results"]["pytest"]["exit"]
    record: dict[str, object] = {"exit": exit_code, "tail": tail, "failed_ids": failed,
                                 "failed_nodes": len(failed_plain), "errors": errors,
                                 "seconds": summary["results"]["pytest"]["seconds"]}
    if name == "CONTROL":
        record["verdict"] = "CONTROL_PASS" if exit_code == 0 and not failed_plain else "CONTROL_FAIL"
        return record
    missing = sorted(set(EXPECT[name]) - set(failed))
    record["expected_missing"] = missing
    if exit_code == 1 and failed_plain and errors == 0 and not missing:
        record["verdict"] = "KILLED"
    elif exit_code == 0:
        record["verdict"] = "SURVIVED"
    else:
        record["verdict"] = "CHECK"  # killed elsewhere or an error: read the log
    return record


def main() -> None:
    batch, names = sys.argv[1], sys.argv[2:]
    results: dict[str, object] = {}
    for name in names:
        args = [PY, "-I", str(STAGE / "tools/run.py"), f"mut-{name}", "lf", *NODES]
        if name != "CONTROL":
            args += ["--mutant", str(STAGE / "mutants" / f"{name}.json")]
        proc = subprocess.run(args, capture_output=True, timeout=1200)
        if proc.returncode != 0:
            results[name] = {"verdict": "INVALID", "runner": proc.stderr.decode("utf8", "replace")[-600:]}
        else:
            results[name] = verdict(name)
        print(name, results[name]["verdict"], flush=True)  # type: ignore[index]
    path = STAGE / "mutants" / f"results-{batch}.json"
    path.write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", "utf8")


if __name__ == "__main__":
    main()
