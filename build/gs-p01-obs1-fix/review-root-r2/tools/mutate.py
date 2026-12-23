"""Root R2 reviewer mutants (own set, not the author's X1..X12 script).

usage: python mutate.py setup            copy trees/r2-lf -> trees/mut
       python mutate.py run <ID>...       apply one mutant, run the 23-row module, restore
Each mutant is one exact replacement (must occur once) in the r2 main.py.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

OUT = pathlib.Path("D:/project/Recoryn/build/gs-p01-obs1-fix/review-root-r2")
TREES = OUT / "trees"
MAIN = "src/recoryn/ui/main.py"
R2_SHA = "91d9ee8f64dad57161f73133c688bf406ebba9051ce9dd5b5e9c361d376ff549"
PY = "D:/project/Recoryn/.venv/Scripts/python.exe"

FIRST_EXCEPT = (
    "            task = Task(action)\n"
    "        except BaseException:\n"
    "            self.busy = False  # nothing was started, so no completion would clear it\n"
    "            raise\n"
)
SECOND_EXCEPT = (
    "            self.pool.start(task)\n"
    "        except BaseException:\n"
    "            self._tasks.discard(task)\n"
    "            self.busy = False  # nothing was started, so no completion would clear it\n"
    "            raise\n"
)
READ_EXCEPT = (
    "        except (KeyError, ValueError, OSError, sqlite3.Error):\n"
    "            return None\n"
)
MEMORY = '        if mode in {"STARTING", "ACTIVE", "PAUSED"}:\n            return True\n'
TAIL_REFRESH = (
    "        # Refresh controls only once the task runs: a refresh can never strand busy.\n"
    "        self._update_controls()\n"
)

MUTANTS: dict[str, tuple[str, str, str]] = {
    # id: (old, new, intent)
    "M1": (
        FIRST_EXCEPT,
        FIRST_EXCEPT.replace(
            "            self.busy = False  # nothing was started, so no completion would clear it\n",
            "",
        ),
        "busy recovery removed when Task() raises",
    ),
    "M2": (
        SECOND_EXCEPT,
        SECOND_EXCEPT.replace(
            "            self.busy = False  # nothing was started, so no completion would clear it\n",
            "",
        ),
        "busy recovery removed when wiring/pool.start raises (discard kept)",
    ),
    "M3": (
        SECOND_EXCEPT,
        SECOND_EXCEPT.replace("            self._tasks.discard(task)\n", ""),
        "_tasks cleanup removed when wiring/pool.start raises (busy reset kept)",
    ),
    "M4": (
        READ_EXCEPT,
        READ_EXCEPT.replace("return None", "return False"),
        "stop fail-open violated: a failed read is reported as idle",
    ),
    "M5": (
        "        self.record_button.setEnabled(not self.busy and idle)\n",
        "        self.record_button.setEnabled(not self.busy and live is not True)\n",
        "start fail-closed violated: Start opens on unknown",
    ),
    "M6": (
        MEMORY,
        MEMORY.replace('"PAUSED"}', '"PAUSED", "ENDED"}'),
        "ENDED trusted as live from memory (no read)",
    ),
    "M7": (
        MEMORY,
        MEMORY + '        if mode not in {"STOPPING", "START_FAILED"}:\n            return False\n',
        "only STOPPING/START_FAILED read storage; ENDED idle without read",
    ),
    "M8": (
        "        self.busy = True\n        try:\n            task = Task(action)\n",
        "        self.busy = True\n        self._update_controls()\n        try:\n"
        "            task = Task(action)\n",
        "BASE order restored: refresh before the task exists",
    ),
    "M9": (
        TAIL_REFRESH,
        "",
        "exploratory: no control refresh once the task starts",
    ),
    "M10": (
        "        except (KeyError, ValueError, OSError, sqlite3.Error):\n",
        "        except (KeyError, StateConflict, OSError, sqlite3.Error):\n",
        "ValueError family narrowed to StateConflict (ValidationError escapes)",
    ),
    # RV1-03 closure: pA's three survivors, re-made independently
    "M11": (
        "        except (KeyError, ValueError, OSError, sqlite3.Error):\n",
        "        except (ValueError, OSError, sqlite3.Error):\n",
        "KeyError no longer absorbed",
    ),
    "M12": (
        "        except (KeyError, ValueError, OSError, sqlite3.Error):\n",
        "        except (KeyError, ValueError, sqlite3.Error):\n",
        "OSError no longer absorbed",
    ),
    "M13": (
        "        except (KeyError, ValueError, OSError, sqlite3.Error):\n",
        "        except (KeyError, ValueError, OSError):\n",
        "sqlite3.Error no longer absorbed",
    ),
}


def sha(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def setup() -> None:
    dest = TREES / "mut"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(TREES / "r2-lf", dest)
    assert sha(dest / MAIN) == R2_SHA


def run(ident: str) -> dict:
    target = TREES / "mut" / MAIN
    assert sha(target) == R2_SHA, "mut tree not clean"
    original = target.read_bytes()
    text = original.decode("utf-8")
    old, new, intent = MUTANTS[ident]
    assert text.count(old) == 1, (ident, text.count(old))
    target.write_bytes(text.replace(old, new).encode("utf-8"))
    mutated = sha(target)
    try:
        rc = subprocess.run(
            [PY, "-I", "-B", str(OUT / "tools/run_review.py"), f"mut-{ident}", "mut",
             "tests/ui/test_operation_busy_ui.py"],
        ).returncode
    finally:
        target.write_bytes(original)
    assert sha(target) == R2_SHA
    data = json.loads((OUT / f"evidence/runs/mut-{ident}.json").read_text(encoding="utf-8"))
    failed = {k: v["where"] for k, v in data["cases"].items() if v["outcome"] != "passed"}
    errors = [k for k, v in data["cases"].items() if v["outcome"] == "error"]
    verdict = "KILLED" if failed and not errors else ("ERROR" if errors else "SURVIVED")
    return {
        "id": ident, "intent": intent, "mutated_sha": mutated, "exit": rc,
        "verdict": verdict, "failed": failed, "totals": data["totals"],
        "restored_sha": R2_SHA,
    }


def main() -> None:
    if sys.argv[1] == "setup":
        setup()
        return
    log = OUT / "evidence/mutation-summary.json"
    results = json.loads(log.read_text(encoding="utf-8")) if log.exists() else {}
    for ident in sys.argv[2:]:
        result = run(ident)
        results[ident] = result
        log.write_text(json.dumps(results, indent=1, ensure_ascii=False))
        print(ident, result["verdict"], json.dumps(result["totals"]), sorted(result["failed"]))


if __name__ == "__main__":
    main()
