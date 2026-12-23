"""Probe A2: does a register-bound expiry inside recover_session become INVALID media?

Usage: python -I probe_a2_recovery.py <tree_dir> <work_dir>

Step 1 reproduces probe A/V4 (clock-jump + 0.1 s root section at the first sealer COMMIT)
to obtain an INTERRUPTED session whose later chunks stayed in staging for recovery.
Step 2 opens a fresh Library on the same root and calls recover_session(). While the
first register_chunk issued by recovery executes its first catalog SELECT, the
library-module _registration_clock jumps +6 s and another thread holds root for 0.2 s
(same fault model as V4, but on the recovery adoption path, before any COMMIT).
Step 3 calls recover_session() again without injection (is the "INVALID" transient?).
"""

from __future__ import annotations

import importlib.util
import json
import sqlite3
import sys
import tempfile
import threading
import time
import traceback
from pathlib import Path

TREE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
HERE = Path(__file__).resolve().parent

sys.argv = [str(HERE / "probe_a_permit.py"), str(TREE), "V4", str(WORK)]
spec = importlib.util.spec_from_file_location("probe_a_permit", HERE / "probe_a_permit.py")
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

from _pytest.monkeypatch import MonkeyPatch  # noqa: E402

from recoryn.storage import Library  # noqa: E402

lib_module = sys.modules[Library.__module__]
real_clock = time.monotonic
recovery_armed = {"value": False}


def recovery_trace(statement: str) -> None:
    if not recovery_armed["value"]:
        return
    if threading.current_thread() is not threading.main_thread():
        return
    if not statement.strip().startswith("SELECT descriptor FROM chunks WHERE chunk_id"):
        return
    recovery_armed["value"] = False
    library = pa.libraries[-1]
    lib_module._registration_clock = lambda: real_clock() + 12.0
    pa.note("recovery_register_select_begin")
    threading.Thread(
        target=pa.contender, args=(library._mutex, 0.0, 0.2), name="contender2", daemon=True
    ).start()
    time.sleep(0.05)
    pa.note("recovery_register_select_returning")


def db_facts(root: Path) -> dict:
    with sqlite3.connect((root / "library.sqlite").as_uri() + "?mode=ro", uri=True) as c:
        facts = {
            "chunk_rows": c.execute("SELECT COUNT(*) FROM chunks").fetchone()[0],
            "sessions": c.execute("SELECT session_id,state FROM sessions").fetchall(),
        }
    c.close()
    return facts


def summary(result: dict) -> dict:
    keep = ("adopted", "recovered", "quarantined", "warnings", "state", "previous_state")
    out = {k: result.get(k) for k in keep}
    out["details"] = result.get("details", [])
    return out


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="probeA2-", dir=WORK))
    outcome: dict = {"tree": str(TREE), "python": sys.version.split()[0]}
    mp = MonkeyPatch()
    try:
        mp.setattr(pa.module, "Library", pa.ProbeLibrary)
        mp.setattr(pa.recording_module.RecordingService, "_fail", pa.recording_fail)
        try:
            pa.module.test_source_desktop_storage_keeps_whole_packets_and_epoch_boundaries(
                tmp, mp, 2, "at", 2, True
            )
            outcome["step1"] = "PASS"
        except BaseException as error:  # noqa: BLE001
            outcome["step1"] = "FAIL"
            outcome["step1_chain"] = pa.chain(error)
    finally:
        mp.undo()
    lib_module._registration_clock = real_clock
    outcome["after_step1"] = db_facts(tmp)
    outcome["staging_entries"] = sorted(
        str(p.relative_to(tmp)) for p in tmp.glob("sessions/*/staging/*")
    )
    session_id = outcome["after_step1"]["sessions"][0][0]
    for step, armed in (("step2_injected", True), ("step3_clean", False)):
        with Library(tmp) as library:
            pa.libraries.append(library)
            library._db.set_trace_callback(recovery_trace)
            recovery_armed["value"] = armed
            try:
                result = library.recover_session(session_id)
                outcome[step] = summary(result)
            except BaseException as error:  # noqa: BLE001
                outcome[step] = {"raised": pa.chain(error), "tb": traceback.format_exc().splitlines()[-6:]}
            finally:
                lib_module._registration_clock = real_clock
        outcome[step + "_db"] = db_facts(tmp)
    outcome["events"] = pa.events
    print(json.dumps(outcome, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
