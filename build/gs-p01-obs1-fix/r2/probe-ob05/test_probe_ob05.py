"""Author-side probe (p8 sub-agent, GS-P01-OBS1-FIX r2): force OB-05's writer branch.

OB-05 (a real ``deletion-journal/.tmp-`` residue while recording -> Stop -> heal -> Close)
takes one of two branches, depending on whether the writer's admission check for the first
block (the one ``Source.start`` emits) ran before or after the residue existed. This probe
forces each branch and records what happens; the product is not changed.

Seams (test-only):
  APPEND  ``recoryn.app.recording.ChunkWriter`` (the name ``_consume`` looks up) is replaced,
          through ``monkeypatch``, by a subclass whose ``append`` records its outcome and sets
          an Event once an append has returned normally.
  ACTIVE  no patch: poll ``recoryn.storage.chunks.has_active_writer(root, session)``, which
          turns True inside the first append, right after its full admission check.

Branches:
  W0   APPEND: first append returned -> residue -> Stop -> heal -> Close (expected once)
  W0H  as W0, but the first-append wait uses the ACTIVE seam (nothing patched)
  W0D  as W0, but Stop only after the writer's periodic checkpoint met the residue
       (health DEFERRED): a slow W0 run, made deterministic
  W1   APPEND: first append returned -> residue -> emit one more block -> wait for
       storage_failed and writer/sealer exit -> Stop -> heal -> Close -> Close again
"""

from __future__ import annotations

import itertools
import json
import os
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import r1_busy_ui as r1  # noqa: E402 - copy of the r1 candidate test module (e7283087...)
from r1_busy_ui import application, fake_devices, reported, windows  # noqa: E402,F401

import recoryn.app.recording as recording_module  # noqa: E402
from recoryn.app.device_policy import DevicePolicyStore  # noqa: E402
from recoryn.storage.chunks import has_active_writer  # noqa: E402

OUT = Path(os.environ.get("PROBE_OUT", str(HERE)))
JSONL = OUT / os.environ.get("PROBE_JSONL", "ob05-forced.jsonl")
SENTINEL = "probe: before close"
RUNS = int(os.environ.get("PROBE_RUNS", "10"))
BRANCHES = os.environ.get("PROBE_BRANCHES", "W0,W1,W0H,W0D").split(",")


@pytest.fixture(scope="module", autouse=True)
def isolated_device_policy(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """Copy of tests/ui/conftest.py (G-P16): this file lives outside tests/ui."""
    import recoryn.ui.main as main_module

    base = tmp_path_factory.mktemp("g16-policy")
    counter = itertools.count()

    def store() -> DevicePolicyStore:
        root = base / f"window-{next(counter)}" / "Recoryn" / "preferences"
        return DevicePolicyStore(root / "device-policy.json")

    patch = pytest.MonkeyPatch()
    patch.setattr(main_module, "default_policy_store", store)
    patch.setenv("LOCALAPPDATA", str(base / "LocalAppData"))
    try:
        yield
    finally:
        patch.undo()


class AppendSeam:
    """The writer's ChunkWriter, observed: every append outcome, and one Event."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.appended = threading.Event()  # set once an append returned normally
        self._outcomes: list[str] = []
        self._lock = threading.Lock()
        seam = self

        class ObservedChunkWriter(recording_module.ChunkWriter):  # type: ignore[misc,name-defined]
            def append(self, block: Any) -> None:
                try:
                    super().append(block)
                except BaseException as error:
                    seam._note(repr(error))
                    raise
                seam._note("ok")
                seam.appended.set()

        monkeypatch.setattr(recording_module, "ChunkWriter", ObservedChunkWriter)

    def _note(self, outcome: str) -> None:
        with self._lock:
            self._outcomes.append(outcome)

    def outcomes(self) -> list[str]:
        with self._lock:
            return list(self._outcomes)


def _where(error: BaseException) -> list[str]:
    """recoryn frames of the traceback, outermost first (file:line function)."""
    frames = []
    tb = error.__traceback__
    while tb is not None:
        code = tb.tb_frame.f_code
        parts = Path(code.co_filename).parts
        if "recoryn" in parts:
            frames.append(f"{Path(code.co_filename).name}:{tb.tb_lineno} {code.co_name}")
        tb = tb.tb_next
    return frames


class Calls:
    """Observe DesktopRecorder.stop/close on this instance: raw exception and its site."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, recorder: Any) -> None:
        self._log: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        for name in ("stop", "close"):
            self._wrap(monkeypatch, recorder, name)

    def _wrap(self, monkeypatch: pytest.MonkeyPatch, recorder: Any, name: str) -> None:
        original = getattr(recorder, name)

        def observed(*args: Any, **kwargs: Any) -> Any:
            try:
                result = original(*args, **kwargs)
            except BaseException as error:
                entry = {
                    "call": name,
                    "error": repr(error),
                    "cause": repr(error.__cause__) if error.__cause__ is not None else None,
                    "where": _where(error),
                }
                with self._lock:
                    self._log.append(entry)
                raise
            with self._lock:
                self._log.append({"call": name, "error": None})
            return result

        monkeypatch.setattr(recorder, name, observed)

    def log(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._log)


def _state(library: Any, session: str) -> str:
    try:
        return str(library.get_session(session).state.value)
    except Exception as error:  # noqa: BLE001 - observation only
        return repr(error)


def _flow(record: dict[str, Any], branch: str, application, windows, tmp_path, monkeypatch) -> None:
    seam = AppendSeam(monkeypatch) if branch in {"W0", "W0D", "W1"} else None
    source = r1.Source()
    root = tmp_path / "library"
    window, library = windows.recording(root, source)
    session = window.recorder.session_id
    recording = window.recorder.recording
    assert recording is not None
    calls = Calls(monkeypatch, window.recorder)
    record["modules"] = [recording_module.__file__, r1.main_module.__file__]

    started = time.monotonic()
    if seam is not None:
        done = seam.appended.wait(10)
    else:
        done = r1.wait(application, lambda: has_active_writer(library.root, session), timeout=10)
    record["first_append_done"] = done
    record["first_append_wait_ms"] = round((time.monotonic() - started) * 1000, 2)
    record["before_residue"] = {
        "storage_failed": window.recorder.capture_progress().storage_failed,
        "appends": seam.outcomes() if seam else None,
        "active_writer": has_active_writer(library.root, session),
    }
    assert done, record

    residue = root / "deletion-journal" / r1.RESIDUE
    residue.write_bytes(b"{")

    if branch == "W0D":
        # The idle writer's periodic checkpoint (>= 1 s after the gate opened) meets the
        # residue: expected to defer health only, never to fail the writer.
        started = time.monotonic()
        record["deferred_wait"] = r1.wait(
            application,
            lambda: recording.health_snapshot()["health_status"] == "DEFERRED",
            timeout=5,
        )
        record["deferred_wait_ms"] = round((time.monotonic() - started) * 1000, 2)
        record["after_defer"] = {
            "storage_failed": window.recorder.capture_progress().storage_failed,
            "worker_alive": recording.worker_alive,
            "appends": seam.outcomes() if seam else None,
        }

    if branch == "W1":
        try:
            record["emit"] = source.emit()
        except Exception as error:  # noqa: BLE001 - observation only
            record["emit"] = repr(error)
        record["writer_failed_wait"] = r1.wait(
            application,
            lambda: window.recorder.capture_progress().storage_failed
            and not recording.worker_alive,
            timeout=10,
        )
        record["after_emit"] = {
            "storage_failed": window.recorder.capture_progress().storage_failed,
            "worker_alive": recording.worker_alive,
            "appends": seam.outcomes() if seam else None,
            "writer_error": repr(recording._writer_error),
        }

    record["stop_click"] = r1.attempt(window.stop_button.click)
    record["stop_busy_cleared"] = r1.wait(application, lambda: not window.busy)
    record["after_stop"] = {
        **r1.seen(window),
        "controls_live_or_unknown": r1.controls(window) == r1.LIVE_OR_UNKNOWN,
        "source_running": source.running,
        "tasks": len(window._tasks),
        "health_status": recording.health_snapshot()["health_status"],
        "worker_alive": recording.worker_alive,
        "writer_error": repr(recording._writer_error),
        "appends": seam.outcomes() if seam else None,
        "calls": calls.log(),
    }

    residue.unlink()
    record["db_after_heal"] = _state(library, session)

    closes = []
    for _ in range(2):  # attempt bound 2
        window.warning.setText(SENTINEL)  # so the close's own warning (if any) is visible
        entry: dict[str, Any] = {"attempt": r1.attempt(window.close)}
        entry["busy_cleared"] = r1.wait(application, lambda: not window.busy, timeout=15)
        entry["closing"] = window._closing
        entry["warning"] = window.warning.text()
        entry["storage_failed"] = window.recorder.capture_progress().storage_failed
        entry["db"] = _state(library, session)
        entry["calls"] = calls.log()  # cumulative
        closes.append(entry)
        if window._closing:
            break
    record["closes"] = closes
    record["closes_needed"] = len(closes) if closes[-1]["closing"] else None


def _mismatches(record: dict[str, Any]) -> list[str]:
    """Hand expectations from the hypothesis (W0: close once; W1: close twice)."""
    branch = record["branch"]
    stop = record.get("after_stop", {})
    closes = record.get("closes", [])
    expected: dict[str, Any] = {
        "first_append_done": True,
        "stop_click": "",
        "stop_busy_cleared": True,
        "after_stop.mode": "STOPPING",
        "after_stop.controls_live_or_unknown": True,
        "after_stop.source_running": False,
        "db_after_heal": "RECORDING",
        "reported_count": 0,
    }
    if branch == "W1":
        expected.update(
            {
                "emit": True,
                "writer_failed_wait": True,
                "after_stop.storage_failed": True,
                "close_1.busy_cleared": True,
                "close_1.closing": False,
                "close_1.db": "INTERRUPTED",
                "close_2.closing": True,
                "closes_needed": 2,
            }
        )
    else:
        if branch == "W0D":
            expected["deferred_wait"] = True
        expected.update(
            {
                "after_stop.storage_failed": False,
                "close_1.busy_cleared": True,
                "close_1.closing": True,
                "closes_needed": 1,
            }
        )
    actual = {
        **{k: record.get(k) for k in expected if "." not in k},
        **{f"after_stop.{k}": stop.get(k) for k in ("mode", "controls_live_or_unknown",
                                                     "source_running", "storage_failed")},
    }
    for index, entry in enumerate(closes, start=1):
        for key in ("busy_cleared", "closing", "db"):
            actual[f"close_{index}.{key}"] = entry.get(key)
    # Where the failures surfaced (hypothesis: the first stop at recording.stop's first
    # get_session; the W1 first close at _drain's re-raise of the writer error).
    stop_calls = stop.get("calls") or [{}]
    expected["stop.error"] = "ValidationError('DELETION_HISTORY_UNAVAILABLE')"
    expected["stop.at_867"] = True
    actual["stop.error"] = stop_calls[0].get("error")
    actual["stop.at_867"] = any(
        site.startswith("recording.py:867 ") for site in stop_calls[0].get("where", [])
    )
    if closes:
        last = (closes[0].get("calls") or [{}])[-1]
        actual["close_1.call"] = (last.get("call"), last.get("error"))
        actual["close_1.at_848"] = any(
            site.startswith("recording.py:848 ") for site in last.get("where", []) or []
        )
        if branch == "W1":
            expected["close_1.call"] = (
                "close",
                "RecordingError('STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED')",
            )
            expected["close_1.at_848"] = True
        else:
            expected["close_1.call"] = ("close", None)
    return [
        f"{key}: expected {value!r}, got {actual.get(key)!r}"
        for key, value in expected.items()
        if actual.get(key) != value
    ]


CASES = [(branch, run) for run in range(RUNS) for branch in BRANCHES]  # interleaved


@pytest.mark.parametrize(("branch", "run"), CASES)
def test_ob05_forced_branch(
    branch: str,
    run: int,
    application,
    windows,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    record: dict[str, Any] = {"branch": branch, "run": run}
    started = time.monotonic()
    try:
        _flow(record, branch, application, windows, tmp_path, monkeypatch)
    except BaseException as error:
        record["probe_error"] = repr(error)
        raise
    finally:
        record["reported"] = list(reported)
        record["reported_count"] = len(reported)
        record["seconds"] = round(time.monotonic() - started, 3)
        record["mismatches"] = _mismatches(record)
        with JSONL.open("a", encoding="utf8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    assert record["mismatches"] == [], record
