"""Probe A: GS06-W-020 (count=2, cut=at, tracks=2, resume=True) with a fault model.

Usage: python -I probe_a_permit.py <tree_dir> <variant> <work_dir>

variants
  V0  no injection (baseline)
  V1  first sealer COMMIT is slowed by SLOW s (fsync stall model), no root contention
  V2  V1 + another thread holds the root mutex for HOLD s starting just before that
      COMMIT returns (a short RAM section coinciding with the end of a slow COMMIT)
  V3  no slow COMMIT; another thread holds root for 1.0 s starting while COMMIT runs
      (contention within the budget)
  V4  library-module _registration_clock jumps +6 s when that COMMIT begins (models an
      already consumed 5 s budget without a 5 s pause-join confound); COMMIT takes 0.2 s
      real time and another thread holds root for HOLD s from 0.18 s

The fault is installed with the product's own Library._db.set_trace_callback hook (U2
delegates it to L/M/W lanes; main forwards it to the single sqlite3 connection). The
callback runs on the thread executing the statement; only the first "COMMIT" executed
by a recoryn-sealer-* thread is affected. No product source is modified.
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
VARIANT = sys.argv[2]
WORK = Path(sys.argv[3]).resolve()
SLOW = 5.2
HOLD = 0.10

sys.path.insert(0, str(TREE))
sys.path.insert(0, str(TREE / "src"))

import recoryn  # noqa: E402

assert Path(recoryn.__file__).resolve().is_relative_to(TREE), recoryn.__file__

from _pytest.monkeypatch import MonkeyPatch  # noqa: E402

from recoryn.app import recording as recording_module  # noqa: E402
from recoryn.storage import Library  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "probe_packet_split", TREE / "tests" / "integration" / "test_packet_split.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

events: list[dict] = []
t0 = time.monotonic()


def note(kind: str, **fields) -> None:
    fields.update(kind=kind, t=round(time.monotonic() - t0, 4), thread=threading.current_thread().name)
    events.append(fields)


def chain(error: BaseException | None) -> list[str]:
    out = []
    seen = set()
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        out.append(f"{type(error).__module__}.{type(error).__qualname__}{error.args!r}")
        error = error.__cause__ or error.__context__
    return out


armed = {"value": VARIANT in {"V1", "V2", "V3", "V4"}}
libraries: list[Library] = []


def contender(mutex, delay: float, hold: float) -> None:
    time.sleep(delay)
    got = mutex.acquire(timeout=30)
    note("contender_acquired", ok=got)
    try:
        time.sleep(hold)
    finally:
        if got:
            mutex.release()
            note("contender_released")


def trace(statement: str) -> None:
    if not armed["value"]:
        return
    if not threading.current_thread().name.startswith("recoryn-sealer"):
        return
    if statement.strip().upper() != "COMMIT":
        return
    armed["value"] = False
    library = libraries[-1]
    owned = getattr(library._mutex, "_is_owned", lambda: None)()
    note("sealer_commit_begin", root_owned_by_sealer=owned)
    if VARIANT == "V2":
        threading.Thread(
            target=contender, args=(library._mutex, SLOW - 0.02, HOLD), name="contender", daemon=True
        ).start()
    elif VARIANT == "V3":
        threading.Thread(
            target=contender, args=(library._mutex, 0.0, 1.0), name="contender", daemon=True
        ).start()
    elif VARIANT == "V4":
        # Budget already consumed (clock model), 0.2 s real COMMIT, 0.1 s root RAM section.
        lib_module = sys.modules[type(library).__mro__[1].__module__]
        real = time.monotonic
        lib_module._registration_clock = lambda: real() + 6.0
        note("clock_jump_installed", target=lib_module.__name__)
        threading.Thread(
            target=contender, args=(library._mutex, 0.18, HOLD), name="contender", daemon=True
        ).start()
        time.sleep(0.2)
    if VARIANT in {"V1", "V2"}:
        time.sleep(SLOW)
    elif VARIANT == "V3":
        time.sleep(0.05)
    note("sealer_commit_native_returning")


class ProbeLibrary(Library):
    def __enter__(self):
        value = super().__enter__()
        libraries.append(self)
        self._db.set_trace_callback(trace)
        return value


original_fail = recording_module.RecordingService._fail


def recording_fail(self, error):
    note("recording_fail", chain=chain(error))
    return original_fail(self, error)


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f"probeA-{VARIANT}-", dir=WORK))
    mp = MonkeyPatch()
    outcome: dict = {"tree": str(TREE), "variant": VARIANT, "python": sys.version.split()[0]}
    try:
        mp.setattr(module, "Library", ProbeLibrary)
        mp.setattr(recording_module.RecordingService, "_fail", recording_fail)
        try:
            module.test_source_desktop_storage_keeps_whole_packets_and_epoch_boundaries(
                tmp, mp, 2, "at", 2, True
            )
            outcome["test"] = "PASS"
        except BaseException as error:  # noqa: BLE001 - probe records everything
            outcome["test"] = "FAIL"
            outcome["error_chain"] = chain(error)
            outcome["traceback_tail"] = traceback.format_exc().splitlines()[-12:]
    finally:
        mp.undo()
    db = tmp / "library.sqlite"
    candidates = [db] if db.exists() else sorted(tmp.glob("*.sqlite*"))
    candidates = [p for p in candidates if p.suffix in {".sqlite3", ".sqlite", ".db"}]
    if candidates:
        with sqlite3.connect(candidates[0].as_uri() + "?mode=ro", uri=True) as connection:
            outcome["db"] = str(candidates[0].name)
            outcome["chunk_rows"] = connection.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
            outcome["sessions"] = connection.execute(
                "SELECT session_id,state FROM sessions"
            ).fetchall()
        connection.close()
    published = sorted(str(p.relative_to(tmp)) for p in tmp.rglob("descriptor.json"))
    outcome["published_bundles"] = len(published)
    outcome["events"] = events
    print(json.dumps(outcome, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
