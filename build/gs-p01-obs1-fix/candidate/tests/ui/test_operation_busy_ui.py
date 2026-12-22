"""GS-P01-OBS1-FIX: operation() never strands busy; controls use a safe read model.

Case space: docs/testing/gs-p01-obs1-cases.md (OB-01..07, RM-01..03). Hand oracles come
from the requirements R1-R3 and the base observations; no product helper computes them.
Faults are a one-shot deletion-history read failure inside operation() on the GUI thread,
a real ``deletion-journal/.tmp-`` residue, a failing Task constructor, and a capture
source whose stop is not acknowledged.
"""

from __future__ import annotations

import os
import sys
import threading
import time
import types
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

import recoryn.ui.main as main_module
from recoryn.app.desktop import DesktopRecorder
from recoryn.domain import AudioFormat, PCMBlock, SessionState, ValidationError
from recoryn.storage import Library
from recoryn.ui.main import MainWindow

FMT = AudioFormat(48000, 1)
HISTORY_UNAVAILABLE = "DELETION_HISTORY_UNAVAILABLE"
RESIDUE = ".tmp-obs1-fix"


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


class ReadFailure:
    """Wraps library.get_session; counts and optionally fails GUI-thread reads.

    ``once_in_operation`` fails the first GUI-thread read made while ``operation()`` is on
    the stack (the base read at its start); ``always`` fails every GUI-thread read. Reads
    on worker threads (the stop/close tasks themselves) always pass through.
    """

    def __init__(self, library: Library, monkeypatch: pytest.MonkeyPatch) -> None:
        self.original = library.get_session
        self.mode: str | None = None
        self.gui_calls = 0
        monkeypatch.setattr(library, "get_session", self)

    def __call__(self, session_id: str) -> Any:
        if threading.current_thread() is threading.main_thread():
            self.gui_calls += 1
            if self.mode == "always":
                raise ValidationError(HISTORY_UNAVAILABLE)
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
            if not window._closing:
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


def ob_stop_residue_heal(application, windows, tmp_path, monkeypatch, reported) -> None:
    source = Source()
    root = tmp_path / "library"
    window, library = windows.recording(root, source)
    residue = root / "deletion-journal" / RESIDUE
    residue.write_bytes(b"{")
    assert attempt(window.stop_button.click) == ""
    assert wait(application, lambda: not window.busy), seen(window)
    assert not source.running  # the capture devices were released first
    assert window.recorder.capture_progress().control_mode == "STOPPING"
    assert controls(window) == LIVE_OR_UNKNOWN  # unknown: Stop stays usable, Start closed
    assert not window._tasks and reported == []
    residue.unlink()
    assert attempt(window.close) == ""
    assert wait(application, lambda: window._closing), seen(window)
    assert not window.busy and reported == []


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


OB_ROWS = {
    "OB-01": ob_stop_transient,
    "OB-02": ob_close_transient,
    "OB-03": ob_suspend_transient,
    "OB-04": ob_close_residue_heal,
    "OB-05": ob_stop_residue_heal,
    "OB-06": ob_direct_prestart,
    "OB-07": ob_direct_refresh_raises,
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


@pytest.mark.parametrize("case", ["RM-01", "RM-02", "RM-03"])
def test_controls_use_a_safe_read_model(
    case: str,
    application: QApplication,
    windows: Windows,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    source = Source()
    window, library = windows.recording(tmp_path / "library", source)
    if case == "RM-02":
        window.stop_recording()
        assert wait(application, lambda: not window.busy), seen(window)
        assert window.recorder.capture_progress().control_mode == "ENDED"
    if case == "RM-03":
        source.refuse_stop = True  # the real _close_sources failure path leaves STOPPING
        window.stop_recording()
        assert wait(application, lambda: not window.busy), seen(window)
        assert window.recorder.capture_progress().control_mode == "STOPPING"
    read = fail_reads(windows, library, monkeypatch)
    read.mode = "always"
    read.gui_calls = 0
    assert attempt(window._update_controls) == ""
    expected_reads, expected_controls = {
        "RM-01": (0, LIVE_OR_UNKNOWN),  # memory says ACTIVE: storage is not read
        "RM-02": (0, IDLE),  # memory says ENDED: storage is not read
        "RM-03": (1, LIVE_OR_UNKNOWN),  # memory cannot settle STOPPING; the read fails
    }[case]
    assert read.gui_calls == expected_reads
    assert controls(window) == expected_controls
    assert reported == []
    source.refuse_stop = False
