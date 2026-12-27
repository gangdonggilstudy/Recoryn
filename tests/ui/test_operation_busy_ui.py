"""GS-P01-OBS1-FIX: operation() never strands busy; controls use a safe read model.

Case space: docs/testing/gs-p01-obs1-cases.md (OB-01..09, RM-01..05; 23 rows). Hand oracles
come from the requirements R1-R3, the base observations and the non-author review probes;
no product helper computes them. Faults are a one-shot deletion-history read failure inside
operation() on the GUI thread, a real ``deletion-journal/.tmp-`` residue, a failing Task
constructor, a capture source whose stop is not acknowledged, a deferred health recovery,
and storage reads failing with each exception family. A test-only chunk-writer subclass
counts completed appends so each writer branch of a residue stop is forced, not raced.
"""

from __future__ import annotations

import os
import sqlite3
import sys
import threading
import time
import types
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

import recoryn.app.recording as recording_module
import recoryn.ui.main as main_module
from recoryn.app.desktop import DesktopRecorder
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.storage import Library
from recoryn.ui.main import MainWindow

FMT = AudioFormat(48000, 1)
HISTORY_UNAVAILABLE = "DELETION_HISTORY_UNAVAILABLE"
RESIDUE = ".tmp-obs1-fix"

# X axis of the GS-P01 R1 rows: the read failures the control read model must absorb.
READ_FAILURES: dict[str, Callable[[str], BaseException]] = {
    "a": lambda session: ValidationError(HISTORY_UNAVAILABLE),  # X1
    "b": lambda session: StateConflict("Session has a deletion intent"),  # X2
    "c": lambda session: KeyError(session),  # X3
    "d": lambda session: OSError("fixture: storage read failed"),  # X6
    "e": lambda session: sqlite3.OperationalError("fixture: database is locked"),  # X7
}


@pytest.fixture(scope="module")
def application() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def fake_devices(monkeypatch: pytest.MonkeyPatch) -> None:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)


@pytest.fixture
def reported(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Exceptions that left a Qt slot or virtual override (PySide6 reports them here)."""
    seen: list[str] = []
    monkeypatch.setattr(sys, "excepthook", lambda kind, value, tb: seen.append(repr(value)))
    return seen


class Source:
    """A device-free capture source; the test emits blocks and may refuse the stop ACK."""

    def __init__(self) -> None:
        self.running = False
        self.refuse_stop = False
        self.identity: tuple[str, str, str] | None = None
        self.submit: Callable[[Any], bool] | None = None
        self.sequence = 0

    def start(self, session: str, track: str, epoch: str, submit: Any, on_health: Any) -> Any:
        self.running = True
        self.identity = (session, track, epoch)
        self.submit = submit
        self.emit()
        return FMT

    def emit(self) -> bool:
        assert self.identity is not None and self.submit is not None
        now = time.monotonic_ns()
        block = PCMBlock(*self.identity, self.sequence, FMT, 48, b"\x00\x40" * 48, now, now)
        self.sequence += 1
        return bool(self.submit(block))

    def stop(self, timeout: float = 5.0) -> None:
        if self.refuse_stop:
            raise RuntimeError("fixture: capture stop not acknowledged")
        self.running = False


class Appends:
    """Test seam: counts chunk-writer appends finished or refused on the writer thread.

    The recording writer looks its chunk writer up by module name, so a subclass installed
    before recording starts sees every append; the product code is unchanged.
    """

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.lock = threading.Lock()
        self.finished = 0
        self.refused = 0
        owner = self
        base = recording_module.ChunkWriter

        class Counted(base):  # type: ignore[misc, valid-type]
            def append_batch(self, blocks: Any) -> None:
                # DEF-WRITER-THROUGHPUT: the consumer appends batches; count each block
                for block in blocks:
                    self._append_one(block)

            def _append_one(self, block: PCMBlock) -> None:
                try:
                    super().append_batch((block,))
                except BaseException:
                    with owner.lock:
                        owner.refused += 1
                    raise
                with owner.lock:
                    owner.finished += 1

        monkeypatch.setattr(recording_module, "ChunkWriter", Counted)

    def counts(self) -> tuple[int, int]:
        with self.lock:
            return self.finished, self.refused


class ReadFailure:
    """Wraps library.get_session; counts and optionally fails GUI-thread reads.

    ``once_in_operation`` fails the first GUI-thread read made while ``operation()`` is on
    the stack (the base read at its start) with the deletion-history error; ``always``
    fails every GUI-thread read with ``error``. Reads on worker threads (the stop/close
    tasks themselves) always pass through.
    """

    def __init__(self, library: Library, monkeypatch: pytest.MonkeyPatch) -> None:
        self.original = library.get_session
        self.mode: str | None = None
        self.error: Callable[[str], BaseException] = READ_FAILURES["a"]
        self.gui_calls = 0
        monkeypatch.setattr(library, "get_session", self)

    def __call__(self, session_id: str) -> Any:
        if threading.current_thread() is threading.main_thread():
            self.gui_calls += 1
            if self.mode == "always":
                raise self.error(session_id)
            if self.mode == "once_in_operation" and _inside_operation():
                self.mode = None
                raise ValidationError(HISTORY_UNAVAILABLE)
        return self.original(session_id)


def _inside_operation() -> bool:
    frame = sys._getframe(2)
    while frame is not None:
        if frame.f_code.co_name == "operation" and isinstance(
            frame.f_locals.get("self"), MainWindow
        ):
            return True
        frame = frame.f_back  # type: ignore[assignment]
    return False


def wait(application: QApplication, predicate: Callable[[], bool], timeout: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.002)
    application.processEvents()
    return predicate()


def attempt(action: Callable[[], Any]) -> str:
    """Run one GUI action; return the repr of an exception it raised directly, or ''."""
    try:
        action()
    except Exception as error:  # noqa: BLE001 - the base raises out of closeEvent here
        return repr(error)
    return ""


class Windows:
    """Owns every window/library a test opens and always releases them, base or fixed."""

    def __init__(self, application: QApplication) -> None:
        self.application = application
        self.opened: list[tuple[MainWindow, Library, Path]] = []
        self.reads: list[ReadFailure] = []

    def recording(self, root: Path, source: Source) -> tuple[MainWindow, Library]:
        library = Library(root)
        recorder = DesktopRecorder(library, lambda device, loopback: source)
        window = MainWindow(library, recorder=recorder)
        self.opened.append((window, library, root))
        window.timer.stop()  # the 250 ms tick is driven by the test only
        window.show()
        window.microphone.addItem("fake mic", "fake-id")
        window.microphone.setCurrentIndex(window.microphone.count() - 1)
        assert wait(self.application, lambda: not (window.busy or window._inventory_loading))
        window.start_recording()
        assert wait(self.application, lambda: not window.busy)
        assert recorder.capture_progress().control_mode == "ACTIVE"
        assert window.stop_button.isEnabled()
        return window, library

    def plain(self, root: Path) -> MainWindow:
        library = Library(root)
        window = MainWindow(library)
        self.opened.append((window, library, root))
        window.timer.stop()
        assert wait(self.application, lambda: not (window.busy or window._inventory_loading))
        return window

    def release(self) -> None:
        for read in self.reads:
            read.mode = None
        for window, library, root in self.opened:
            residue = root / "deletion-journal" / RESIDUE
            if residue.exists():
                residue.unlink()
            for _ in range(2):  # a writer-failed recording needs a second close (OB-05b)
                if window._closing:
                    break
                window.busy = False  # test-only rescue so a failing base run still ends
                window._pending_suspend = False
                window.close()
                wait(self.application, lambda current=window: current._closing, timeout=10)
            if not window._closing:
                window._closing = True
                window.close()
            recording = window.recorder.recording
            if recording is not None:
                try:
                    recording.join_writer()
                except Exception:  # noqa: BLE001 - cleanup only
                    pass
            library.close()


@pytest.fixture
def windows(application: QApplication) -> Iterator[Windows]:
    owner = Windows(application)
    try:
        yield owner
    finally:
        owner.release()


def fail_reads(owner: Windows, library: Library, monkeypatch: pytest.MonkeyPatch) -> ReadFailure:
    read = ReadFailure(library, monkeypatch)
    owner.reads.append(read)
    return read


def controls(window: MainWindow) -> dict[str, bool]:
    return {
        "record": window.record_button.isEnabled(),
        "pause": window.pause_button.isEnabled(),
        "stop": window.stop_button.isEnabled(),
        "microphone": window.microphone.isEnabled(),
        "system": window.system.isEnabled(),
        "devices": window.devices_button.isEnabled(),
    }


LIVE_OR_UNKNOWN = {
    "record": False,
    "pause": True,
    "stop": True,
    "microphone": False,
    "system": False,
    "devices": False,
}
IDLE = {key: not value for key, value in LIVE_OR_UNKNOWN.items()}


def seen(window: MainWindow) -> dict[str, Any]:
    """What a failing wait reports: enough to tell a slow shutdown from a refused one."""
    progress = window.recorder.capture_progress()
    return {
        "busy": window.busy,
        "closing": window._closing,
        "closing_requested": window._closing_requested,
        "warning": window.warning.text(),
        "mode": progress.control_mode,
        "storage_failed": progress.storage_failed,
    }


def state_of(read: ReadFailure, session_id: str) -> SessionState:
    return read.original(session_id).state


def pause(application: QApplication, window: MainWindow) -> None:
    window.pause_resume()
    assert wait(application, lambda: not window.busy), seen(window)
    progress = window.recorder.capture_progress()
    assert (progress.control_mode, progress.accepting) == ("PAUSED", False)


def select_current(application: QApplication, window: MainWindow, session: str) -> None:
    assert wait(application, lambda: not (window.busy or window._inventory_loading))
    rows = [
        row
        for row in range(window.sessions.count())
        if window.sessions.item(row).data(Qt.ItemDataRole.UserRole) == session
    ]
    assert len(rows) == 1
    window.sessions.setCurrentRow(rows[0])
    assert wait(application, lambda: window.selected_session() == session)


# --- OB rows: every operation entry ends with busy cleared ---------------------------------


def ob_stop_transient(application, windows, tmp_path, monkeypatch, reported) -> None:
    source = Source()
    window, library = windows.recording(tmp_path / "library", source)
    session = window.recorder.session_id
    read = fail_reads(windows, library, monkeypatch)
    read.mode = "once_in_operation"
    assert attempt(window.stop_button.click) == ""
    assert wait(application, lambda: not window.busy), seen(window)
    progress = window.recorder.capture_progress()
    assert (progress.control_mode, progress.accepting) == ("ENDED", False)
    assert state_of(read, session) == SessionState.FINALIZED
    assert controls(window) == IDLE
    assert not window._tasks and reported == []


def ob_close_transient(application, windows, tmp_path, monkeypatch, reported) -> None:
    source = Source()
    window, library = windows.recording(tmp_path / "library", source)
    session = window.recorder.session_id
    read = fail_reads(windows, library, monkeypatch)
    read.mode = "once_in_operation"
    assert attempt(window.close) == ""
    assert wait(application, lambda: window._closing), seen(window)
    assert not window.busy and not window._tasks and reported == []
    assert state_of(read, session) == SessionState.FINALIZED


def ob_suspend_transient(application, windows, tmp_path, monkeypatch, reported) -> None:
    source = Source()
    window, library = windows.recording(tmp_path / "library", source)
    read = fail_reads(windows, library, monkeypatch)
    read.mode = "once_in_operation"
    assert attempt(lambda: window._power_event("suspend")) == ""
    assert wait(application, lambda: not window.busy and not window._pending_suspend), seen(window)
    progress = window.recorder.capture_progress()
    assert (progress.control_mode, progress.accepting) == ("PAUSED", False)
    assert not source.running
    assert not window._tasks and reported == []


def ob_close_residue_heal(application, windows, tmp_path, monkeypatch, reported) -> None:
    source = Source()
    root = tmp_path / "library"
    window, library = windows.recording(root, source)
    window.stop_recording()
    assert wait(application, lambda: not window.busy), seen(window)
    assert window.recorder.capture_progress().control_mode == "ENDED"
    residue = root / "deletion-journal" / RESIDUE
    residue.write_bytes(b"{")
    assert attempt(window.close) == ""
    assert wait(application, lambda: not window.busy), seen(window)
    assert not window._closing and not window._tasks and reported == []
    residue.unlink()  # the cause is gone: the very next close must finish
    assert attempt(window.close) == ""
    assert wait(application, lambda: window._closing), seen(window)
    assert not window.busy and reported == []


def residue_stop(
    application, windows, tmp_path, monkeypatch, reported, *, writer_fails: bool
) -> tuple[MainWindow, Library, str]:
    """A recording, a real residue, then Stop; the writer branch is forced, not raced."""
    appends = Appends(monkeypatch)  # installed before recording starts
    source = Source()
    root = tmp_path / "library"
    window, library = windows.recording(root, source)
    session = window.recorder.session_id
    recording = window.recorder.recording
    # W0 precondition: the writer finished every block emitted so far, before the residue.
    assert wait(application, lambda: appends.counts() == (source.sequence, 0)), appends.counts()
    residue = root / "deletion-journal" / RESIDUE
    residue.write_bytes(b"{")
    if writer_fails:
        # W1: one more block reaches the writer after the residue; its append is refused.
        # Waiting for the writer to exit also settles its own (refused) interruption mark
        # before the residue can be removed.
        assert source.emit() is True
        assert wait(
            application,
            lambda: (
                window.recorder.capture_progress().storage_failed and not recording.worker_alive
            ),
        ), seen(window)
        assert appends.counts() == (source.sequence - 1, 1)
    assert attempt(window.stop_button.click) == ""
    assert wait(application, lambda: not window.busy), seen(window)
    assert not source.running  # the capture devices were released first
    progress = window.recorder.capture_progress()
    assert (progress.control_mode, progress.storage_failed) == ("STOPPING", writer_fails)
    assert controls(window) == LIVE_OR_UNKNOWN  # unknown: Stop stays usable, Start closed
    assert not window._tasks and reported == []
    if not writer_fails:
        assert appends.counts() == (source.sequence, 0)  # nothing else reached the writer
    residue.unlink()  # the cause is gone
    assert library.get_session(session).state == SessionState.RECORDING  # stop never ran
    return window, library, session


def ob_stop_residue_heal_w0(application, windows, tmp_path, monkeypatch, reported) -> None:
    window, library, session = residue_stop(
        application, windows, tmp_path, monkeypatch, reported, writer_fails=False
    )
    assert attempt(window.close) == ""  # a clean writer: the first close finishes
    assert wait(application, lambda: not window.busy), seen(window)
    assert window._closing, seen(window)
    assert library.get_session(session).state == SessionState.FINALIZED
    assert reported == []


def ob_stop_residue_heal_w1(application, windows, tmp_path, monkeypatch, reported) -> None:
    window, library, session = residue_stop(
        application, windows, tmp_path, monkeypatch, reported, writer_fails=True
    )
    # The failed writer makes the first close's stop refuse (out of scope, U2): its drain
    # marks the session INTERRUPTED and raises. Busy must still clear, and the second
    # close finishes. At most two attempts. (The warning text cannot tell this failure
    # from the earlier stop failure: both map to the same preserved-media code.)
    assert attempt(window.close) == ""
    assert wait(application, lambda: not window.busy), seen(window)
    assert not window._closing, seen(window)
    assert library.get_session(session).state == SessionState.INTERRUPTED
    assert not window._tasks and reported == []
    assert attempt(window.close) == ""
    assert wait(application, lambda: not window.busy), seen(window)
    assert window._closing, seen(window)
    assert reported == []


def ob_direct_prestart(application, windows, tmp_path, monkeypatch, reported) -> None:
    window = windows.plain(tmp_path / "library")

    def refused(action: Any) -> Any:
        raise RuntimeError("fixture: task could not be created")

    class Unwired:
        """Created, but its signals cannot be wired, so it is never started."""

        def __init__(self, action: Any) -> None:
            self.action = action

        @property
        def signals(self) -> Any:
            raise RuntimeError("fixture: task could not be wired")

    for task_type, message in (
        (refused, "fixture: task could not be created"),
        (Unwired, "fixture: task could not be wired"),
    ):
        with monkeypatch.context() as patch:  # restored before any assertion can fail
            patch.setattr(main_module, "Task", task_type)
            with pytest.raises(RuntimeError, match=message):
                window.operation(lambda: 7)
        assert window.busy is False and not window._tasks, message
    results: list[Any] = []
    window.operation(lambda: 7, results.append)
    assert wait(application, lambda: results == [7] and not window.busy)
    assert reported == []


def ob_direct_refresh_raises(application, windows, tmp_path, monkeypatch, reported) -> None:
    window = windows.plain(tmp_path / "library")
    results: list[Any] = []

    def broken_refresh() -> None:
        raise RuntimeError("fixture: controls could not refresh")

    with monkeypatch.context() as patch:  # only the refresh inside operation() fails
        patch.setattr(window, "_update_controls", broken_refresh)
        with pytest.raises(RuntimeError, match="fixture: controls could not refresh"):
            window.operation(lambda: 7, results.append)
    assert wait(application, lambda: results == [7] and not window.busy)
    assert not window._tasks and reported == []


def ob_deferred_stop(application, windows, tmp_path, monkeypatch, reported) -> None:
    source = Source()
    window, library = windows.recording(tmp_path / "library", source)
    session = window.recorder.session_id
    recoveries = {"calls": 0}
    real_pending, real_recover = library.capture_health_pending, library.recover_session

    def pending(session_id: str) -> bool:
        if threading.current_thread() is not threading.main_thread():
            return True  # the stop task sees health still pending
        return bool(real_pending(session_id))

    def recover(session_id: str, **kwargs: Any) -> Any:
        recoveries["calls"] += 1
        if recoveries["calls"] == 1:
            raise RuntimeError("fixture: health recovery deferred once")
        return real_recover(session_id, **kwargs)

    with monkeypatch.context() as patch:  # only the first stop is deferred
        patch.setattr(library, "capture_health_pending", pending)
        patch.setattr(library, "recover_session", recover)
        assert attempt(window.stop_button.click) == ""
        assert wait(application, lambda: not window.busy), seen(window)
    assert recoveries["calls"] == 1
    assert window.recorder.capture_progress().control_mode == "ENDED"
    assert library.get_session(session).state == SessionState.PAUSED  # stopped, not final
    assert controls(window) == LIVE_OR_UNKNOWN  # Stop finishes it; Start would be refused
    select_current(application, window, session)
    assert controls(window) == LIVE_OR_UNKNOWN
    assert not window.finalize_button.isEnabled()  # the current session ends through Stop
    assert attempt(window.stop_button.click) == ""
    assert wait(application, lambda: not window.busy), seen(window)
    assert library.get_session(session).state == SessionState.FINALIZED
    assert controls(window) == IDLE
    assert not window._tasks and reported == []


def ob_pause_residue_stop_heal(application, windows, tmp_path, monkeypatch, reported) -> None:
    source = Source()
    root = tmp_path / "library"
    window, library = windows.recording(root, source)
    session = window.recorder.session_id
    pause(application, window)
    residue = root / "deletion-journal" / RESIDUE
    residue.write_bytes(b"{")
    assert attempt(window.stop_button.click) == ""
    assert wait(application, lambda: not window.busy), seen(window)
    assert window.recorder.capture_progress().control_mode == "STOPPING"
    assert controls(window) == LIVE_OR_UNKNOWN
    assert not window._tasks and reported == []
    residue.unlink()
    assert attempt(window.close) == ""  # paused: no writer work was left, the close finishes
    assert wait(application, lambda: window._closing), seen(window)
    assert not window.busy and reported == []
    assert library.get_session(session).state == SessionState.FINALIZED


OB_ROWS = {
    "OB-01": ob_stop_transient,
    "OB-02": ob_close_transient,
    "OB-03": ob_suspend_transient,
    "OB-04": ob_close_residue_heal,
    "OB-05a": ob_stop_residue_heal_w0,
    "OB-05b": ob_stop_residue_heal_w1,
    "OB-06": ob_direct_prestart,
    "OB-07": ob_direct_refresh_raises,
    "OB-08": ob_deferred_stop,
    "OB-09": ob_pause_residue_stop_heal,
}


@pytest.mark.parametrize("case", sorted(OB_ROWS))
def test_operation_never_strands_busy(
    case: str,
    application: QApplication,
    windows: Windows,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    OB_ROWS[case](application, windows, tmp_path, monkeypatch, reported)


# --- RM rows: the control read model -------------------------------------------------------

# memory, read failure (None = the read succeeds and is only counted), reads, controls
RM_ROWS: dict[str, tuple[str, str | None, int, dict[str, bool]]] = {
    "RM-01": ("ACTIVE", "a", 0, LIVE_OR_UNKNOWN),  # memory settles a running capture
    **{f"RM-02{x}": ("ENDED", x, 1, LIVE_OR_UNKNOWN) for x in READ_FAILURES},
    **{f"RM-03{x}": ("STOPPING", x, 1, LIVE_OR_UNKNOWN) for x in READ_FAILURES},
    "RM-04": ("ENDED", None, 1, IDLE),  # ENDED is read; a finalized session is idle
    "RM-05": ("PAUSED", "a", 0, LIVE_OR_UNKNOWN),
}


@pytest.mark.parametrize("case", sorted(RM_ROWS))
def test_controls_use_a_safe_read_model(
    case: str,
    application: QApplication,
    windows: Windows,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    memory, failure, expected_reads, expected_controls = RM_ROWS[case]
    source = Source()
    window, library = windows.recording(tmp_path / "library", source)
    session = window.recorder.session_id
    if memory == "ENDED":
        window.stop_recording()
        assert wait(application, lambda: not window.busy), seen(window)
        assert library.get_session(session).state == SessionState.FINALIZED
    if memory == "STOPPING":
        source.refuse_stop = True  # the real _close_sources failure path leaves STOPPING
        window.stop_recording()
        assert wait(application, lambda: not window.busy), seen(window)
    if memory == "PAUSED":
        pause(application, window)
    assert window.recorder.capture_progress().control_mode == memory
    read = fail_reads(windows, library, monkeypatch)
    if failure is not None:
        read.mode, read.error = "always", READ_FAILURES[failure]
    read.gui_calls = 0
    assert attempt(window._update_controls) == ""
    assert read.gui_calls == expected_reads
    assert controls(window) == expected_controls
    assert reported == []
    source.refuse_stop = False
