"""Root R2 reviewer runner (independent of the author's run.sh).

usage: python run_review.py <label> <tree-name> [pytest args...]
- refuses to start when free RAM < 6 GB or commit free < 2 GB (L34)
- cwd = tree, PYTHONPATH = tree/src (+ tools for the rep plugin), offscreen Qt
- stdout and stderr are kept apart; summary JSON per run under evidence/runs/
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

OUT = pathlib.Path("D:/project/Recoryn/build/gs-p01-obs1-fix/review-root-r2")
RUNS = OUT / "evidence/runs"
TOOLS = OUT / "tools"
SCRATCH = pathlib.Path(
    "C:/Users/gangd/AppData/Local/Temp/claude/e47d15555ed7cfa9/"
    "f22df8c0-e8c7-4912-85b0-0b1a919f47c1/scratchpad/rr2"
)
PY = "D:/project/Recoryn/.venv/Scripts/python.exe"
MAIN = "src/recoryn/ui/main.py"


def memory() -> tuple[float, float]:
    out = subprocess.run(
        [
            "powershell", "-NoProfile", "-Command",
            "$o=Get-CimInstance Win32_OperatingSystem; "
            "'{0:N3} {1:N3}' -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)",
        ],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    return float(out[0].replace(",", "")), float(out[1].replace(",", ""))


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def summarize(xml_path: pathlib.Path) -> dict:
    cases = {}
    totals = {"tests": 0, "passed": 0, "failed": 0, "error": 0, "skipped": 0}
    if not xml_path.exists():
        return {"totals": totals, "cases": cases, "missing_junit": True}
    root = ET.parse(xml_path).getroot()
    for case in root.iter("testcase"):
        name = case.get("name", "")
        outcome, where = "passed", ""
        for tag in ("failure", "error", "skipped"):
            node = case.find(tag)
            if node is not None:
                outcome = {"failure": "failed", "error": "error", "skipped": "skipped"}[tag]
                text = (node.get("message") or "") + "\n" + (node.text or "")
                lines = re.findall(r"test_operation_busy_ui\.py:(\d+)", text)
                where = (
                    f"test:{lines[-1]}" if lines else (node.get("message") or "")[:160]
                )
                break
        totals["tests"] += 1
        totals[outcome] += 1
        cases[name] = {"outcome": outcome, "where": where}
    return {"totals": totals, "cases": cases}


def main() -> int:
    label, tree_name, *args = sys.argv[1:]
    tree = OUT / "trees" / tree_name
    RUNS.mkdir(parents=True, exist_ok=True)
    ram, commit = memory()
    record: dict = {
        "label": label, "tree": tree_name, "args": args, "start": now(),
        "ram_gb_before": ram, "commit_free_gb_before": commit,
        "main_sha256": hashlib.sha256((tree / MAIN).read_bytes()).hexdigest(),
    }
    if ram < 6 or commit < 2:
        record["result"] = "RESOURCE_REFUSED"
        (RUNS / f"{label}.json").write_text(json.dumps(record, indent=1))
        print("RESOURCE", ram, commit)
        return 99
    tmp = SCRATCH / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    basetemp = SCRATCH / f"bt-{label}"
    env = dict(os.environ)
    env.update(
        PYTHONPATH=f"{tree / 'src'}{os.pathsep}{TOOLS}",
        QT_QPA_PLATFORM="offscreen",
        TEMP=str(tmp), TMP=str(tmp),
        PYTHONDONTWRITEBYTECODE="1",
    )
    xml = RUNS / f"{label}.xml"
    cmd = [
        PY, "-B", "-X", "utf8", "-m", "pytest", "-p", "no:cacheprovider",
        "-W", "error::ResourceWarning", "--basetemp", str(basetemp),
        "-q", "-rfE", f"--junitxml={xml}", *args,
    ]
    record["cmd"] = cmd
    began = time.monotonic()
    with open(RUNS / f"{label}.out.log", "wb") as out, open(RUNS / f"{label}.err.log", "wb") as err:
        rc = subprocess.run(cmd, cwd=tree, env=env, stdout=out, stderr=err).returncode
    record["wall_s"] = round(time.monotonic() - began, 1)
    record["exit"] = rc
    record["end"] = now()
    ram, commit = memory()
    record["ram_gb_after"], record["commit_free_gb_after"] = ram, commit
    record.update(summarize(xml))
    errtext = (RUNS / f"{label}.err.log").read_bytes().decode("utf-8", "replace")
    outtext = (RUNS / f"{label}.out.log").read_bytes().decode("utf-8", "replace")
    record["internal_cpp_object_stderr"] = errtext.count("Internal C++ object")
    record["internal_cpp_object_stdout"] = outtext.count("Internal C++ object")
    record["stderr_bytes"] = len(errtext)
    shutil.rmtree(basetemp, ignore_errors=True)
    (RUNS / f"{label}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False))
    print(label, "exit", rc, json.dumps(record["totals"]), "wall", record["wall_s"],
          "cpp", record["internal_cpp_object_stderr"], record["internal_cpp_object_stdout"])
    return rc


if __name__ == "__main__":
    sys.exit(main())
