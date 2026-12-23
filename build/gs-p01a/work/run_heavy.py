"""GS-P01a HEAVY (root-approved, one job): mutants 9 on the new module, then test_basis_a11y_ui LF/CRLF with -s.

Sequential, one pytest process at a time, through run_tests.py (fresh blob-checked tree per run).
"""
import json
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01a"
PY = str(REPO / ".venv/Scripts/python.exe")
NEW = "tests/ui/test_gsp01a_consent_status_ui.py"
A11Y = "tests/ui/test_basis_a11y_ui.py"


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def run(label: str, kind: str, eol: str, args: list[str], mutant: str | None = None) -> dict:
    cmd = [PY, "-I", "-X", "utf8", "-B", str(UNIT / "work/run_tests.py"), label, kind, eol]
    if mutant:
        cmd += ["--mutant", mutant]
    cmd += ["--", *args]
    t0 = now()
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=7200)
    out = UNIT / "runs" / label
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    junit = ET.parse(out / "junit.xml").getroot()
    cases = list(junit.iter("testcase"))
    failed = [c.get("name") for c in cases if c.find("failure") is not None or c.find("error") is not None]
    text = (out / "stdout.log").read_bytes().decode("utf8", "replace") + (out / "stderr.log").read_bytes().decode("utf8", "replace")
    return {"label": label, "start": t0, "end": now(), "tests": len(cases), "failed": len(failed),
            "failed_nodes": failed, "skipped": sum(1 for c in cases if c.find("skipped") is not None),
            "internal_cpp": text.count("Internal C++ object"), "memory": summary["memory"],
            "returncode": summary["returncode"], "wall_s": summary["wall_s"], "runner_rc": proc.returncode}


def main() -> None:
    manifest = json.loads((UNIT / "work/mutants/mutants.json").read_text(encoding="utf-8"))
    results = {"start": now(), "runs": []}
    results["runs"].append(run("h-control", "cand", "lf", [NEW, "-q"]))
    for m in manifest:
        # MSB (signal blocking) is detected by the existing G12-F rows, not by the new module.
        target = [A11Y, "-q", "-k", "test_f_modals"] if m["id"] == "MSB" else [NEW, "-q"]
        r = run(f"h-{m['id']}", "cand", "lf", target, str(UNIT / "work/mutants" / f"{m['id']}.py"))
        r.update(id=m["id"], required=m["required"], definition=m["definition"], mutant_sha256=m["sha256"])
        results["runs"].append(r)
        print(m["id"], r["failed"], r["tests"], flush=True)
    for eol in ("lf", "crlf"):
        r = run(f"h-a11y-{eol}", "cand", eol, [A11Y, "-q", "-s"])
        results["runs"].append(r)
        print("a11y", eol, r["tests"], r["failed"], r["internal_cpp"], flush=True)
    results["end"] = now()
    (UNIT / "runs/heavy-summary.json").write_bytes((json.dumps(results, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print("done", results["start"], results["end"], flush=True)


if __name__ == "__main__":
    sys.exit(main())
