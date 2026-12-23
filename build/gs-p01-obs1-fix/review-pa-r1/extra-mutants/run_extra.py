"""Reviewer-only extra mutants (pA): narrow the read model's except tuple one type at a time.

usage: python -I run_extra.py
Tree: `git -c core.autocrlf=false archive 4d7b297` + candidate 3 files (LF). Each mutant is
one exact single-occurrence replacement in src/recoryn/ui/main.py of a fresh tree; the module
tests/ui/test_operation_busy_ui.py runs once per mutant (one pytest process at a time).
Writes only review-pa-r1/extra-mutants/; trees and pytest temp are removed after each run.
"""

import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path("D:/project/Recoryn")
HERE = REPO / "build/gs-p01-obs1-fix/review-pa-r1/extra-mutants"
CAND = REPO / "build/gs-p01-obs1-fix/candidate"
PY = str(REPO / ".venv/Scripts/python.exe")
TMP = Path("C:/Users/gangd/AppData/Local/Temp/rcy-pa-obs1-extra")
OVERLAY = [
    "src/recoryn/ui/main.py",
    "tests/ui/test_operation_busy_ui.py",
    "docs/testing/gs-p01-obs1-cases.md",
]
TARGET = "src/recoryn/ui/main.py"
ORIGINAL = "        except (KeyError, ValueError, OSError, sqlite3.Error):\n            return None\n"
MUTANTS = {
    "CONTROL": None,
    "XR-1-no-sqlite3": "        except (KeyError, ValueError, OSError):\n            return None\n",
    "XR-2-no-oserror": "        except (KeyError, ValueError, sqlite3.Error):\n            return None\n",
    "XR-3-no-keyerror": "        except (ValueError, OSError, sqlite3.Error):\n            return None\n",
}
CAND_SHA = "a738307cad3d2929302980fb8b9ac43e14f2d18e229f14412db8b3f792a9e368"


def tree(label: str) -> Path:
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", "4d7b297"],
        check=True, capture_output=True,
    ).stdout
    root = TMP / label / "tree"
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(root, filter="data")
    for rel in OVERLAY:
        (root / rel).write_bytes((CAND / rel).read_bytes())
    assert hashlib.sha256((root / TARGET).read_bytes()).hexdigest() == CAND_SHA
    return root


def junit(path: Path) -> dict:
    cases = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        outcome = "passed"
        for tag in ("failure", "error", "skipped"):
            node = case.find(tag)
            if node is not None:
                outcome = tag
                text = (node.get("message") or "")[:300]
                cases[case.get("name")] = {"outcome": outcome, "message": text}
                break
        else:
            cases[case.get("name")] = {"outcome": outcome}
    return cases


def main() -> None:
    summary = {}
    for label, replacement in MUTANTS.items():
        root = tree(label)
        target = root / TARGET
        text = target.read_bytes().decode("utf8")
        assert text.count(ORIGINAL) == 1, label
        if replacement is not None:
            text = text.replace(ORIGINAL, replacement)
            target.write_bytes(text.encode("utf8"))
        out = HERE / label
        out.mkdir()
        (out / "main.py.sha256").write_text(hashlib.sha256(target.read_bytes()).hexdigest() + "\n")
        tmp = TMP / label / "tmp"
        tmp.mkdir(parents=True)
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
        env.update(PYTHONPATH=str(root / "src"), TEMP=str(tmp), TMP=str(tmp),
                   QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1")
        started = time.time()
        proc = subprocess.run(
            [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
             "--basetemp", str(tmp / "bt"), "--junitxml=" + str(out / "junit.xml"),
             "tests/ui/test_operation_busy_ui.py"],
            cwd=root, env=env, capture_output=True, timeout=900,
        )
        (out / "pytest.log").write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
        cases = junit(out / "junit.xml") if (out / "junit.xml").exists() else {}
        failed = sorted(k for k, v in cases.items() if v["outcome"] != "passed")
        summary[label] = {
            "exit": proc.returncode,
            "seconds": round(time.time() - started, 1),
            "tests": len(cases),
            "failed": failed,
            "verdict": "CONTROL-PASS" if replacement is None and not failed and len(cases) == 10
            else "CONTROL-FAIL" if replacement is None
            else "KILLED" if failed
            else "SURVIVED" if len(cases) == 10
            else "INVALID",
            "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-1:],
        }
        shutil.rmtree(TMP / label, ignore_errors=True)
        print(label, json.dumps(summary[label], ensure_ascii=False), flush=True)
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", "utf8")


if __name__ == "__main__":
    main()
