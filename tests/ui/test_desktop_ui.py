from __future__ import annotations

import os
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from recoryn.app.desktop import DesktopRecorder
from recoryn.domain import AudioFormat, PCMBlock, SessionState
from recoryn.storage import Library
from recoryn.ui.main import MainWindow
from recoryn.ui.meter import peak_percent

pytestmark = pytest.mark.ui


@pytest.fixture(scope="module")
def application():
    return QApplication.instance() or QApplication([])


def settle(window: MainWindow, application: QApplication) -> None:
    deadline = time.monotonic() + 5
    while window.busy and time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.001)
    application.processEvents()
    assert not window.busy


def test_ui_has_no_implicit_device_start_and_keyboard_actions(application, tmp_path: Path) -> None:
    def forbidden(device, loopback):
        pytest.fail("device opened without explicit Record")

    with Library(tmp_path / "library") as library:
        window = MainWindow(library, recorder=DesktopRecorder(library, forbidden))
        window.show()
        application.processEvents()
        assert library.list_sessions() == []
        assert "로컬" in window.indicator.text()
        assert not window.live_stt.isHidden() and not window.live_stt.isChecked()
        assert window.microphone.accessibleName()
        assert window.meters["mic"].accessibleName()
        shortcuts = {action.shortcut().toString() for action in window.actions()}
        assert {"Ctrl+R", "Ctrl+."} <= shortcuts
        window.start_recording()
        assert "선택" in window.warning.text()
        assert library.list_sessions() == []
        window.close()
        settle(window, application)
        window.close()


def test_worker_exception_is_redacted_and_controls_recover(application, tmp_path: Path) -> None:
    with Library(tmp_path / "library") as library:
        window = MainWindow(library)

        def fail():
            raise RuntimeError("Authorization: Bearer sk-secret-canary")

        window.operation(fail)
        settle(window, application)
        assert "secret" not in window.warning.text()
        assert "OPERATION_FAILED_MEDIA_PRESERVED" in window.warning.text()
        assert window.record_button.isEnabled()
        window.close()
        settle(window, application)


def test_end_to_end_record_pause_resume_stop_ui(application, monkeypatch, tmp_path: Path) -> None:
    class Source:
        running = False

        def start(self, session, track, epoch, submit, on_health):
            self.running = True
            submit(
                PCMBlock(
                    session, track, epoch, 0, AudioFormat(48000, 1), 48, b"\x00\x40" * 48, 0, 0
                )
            )
            return AudioFormat(48000, 1)

        def stop(self, timeout=5.0):
            self.running = False

    import sys
    import types

    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: AudioFormat(48000, 1)
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)
    with Library(tmp_path / "library") as library:
        recorder = DesktopRecorder(library, lambda device, loopback: Source())
        window = MainWindow(library, recorder=recorder)
        window.microphone.addItem("fake mic", "fake-id")
        window.microphone.setCurrentIndex(1)
        window.start_recording()
        settle(window, application)
        assert "REC" in window.indicator.text()
        assert not window.record_button.isEnabled()
        assert recorder.session_id is not None
        window._tick()
        assert window.meters["mic"].value() == 50
        window.pause_resume()
        settle(window, application)
        assert library.get_session(recorder.session_id).state == SessionState.PAUSED
        window.pause_resume()
        settle(window, application)
        window.stop_recording()
        settle(window, application)
        assert library.get_session(recorder.session_id).state == SessionState.FINALIZED
        assert sum(c.frame_count for c in library.chunks(recorder.session_id)) == 96
        window.close()
        settle(window, application)


@pytest.mark.parametrize(
    "sample_type,payload,expected",
    [
        ("s16le", b"\x00\x80", 100),
        ("s24le", b"\x00\x00\x40", 50),
        ("s32le", b"\x00\x00\x00\x20", 25),
        ("f32le", b"\x00\x00\x00\x3f", 50),
        ("f32le", b"\x00\x00\xc0\x7f", 0),
    ],
)
def test_meter_real_pcm_values(sample_type: str, payload: bytes, expected: int) -> None:
    block = PCMBlock("s", "mic", "e", 0, AudioFormat(48000, 1, sample_type), 1, payload, 0, 0)
    assert peak_percent(block) == expected


# --- PRIV-QTIMER-S3: the close shutdown's queued completion vs. a destroyed window ----
# Hand-written oracle (not derived from main.py): case id -> (shutdown outcome, window at
# delivery, timer at close request, expected _closing, expected filter removals).
QT_S3_CASES = {
    "QT-S3-01": ("finished", "alive", "active", True, 1),
    "QT-S3-02": ("finished", "alive", "stopped", True, 1),
    "QT-S3-03": ("finished", "destroyed", "active", True, 1),
    "QT-S3-04": ("finished", "destroyed", "stopped", True, 1),
    "QT-S3-05": ("failed", "alive", "active", False, 0),
    "QT-S3-06": ("failed", "alive", "stopped", False, 0),
    "QT-S3-07": ("failed", "destroyed", "active", False, 0),
    "QT-S3-08": ("failed", "destroyed", "stopped", False, 0),
}


@pytest.mark.parametrize("case", sorted(QT_S3_CASES), ids=sorted(QT_S3_CASES))
def test_close_completion_never_touches_a_destroyed_window(
    application, monkeypatch, request, tmp_path: Path, case: str
) -> None:
    import sys

    import shiboken6
    from PySide6.QtCore import QEvent

    outcome, at_delivery, timer_state, closing, removals_expected = QT_S3_CASES[case]
    reported: list[BaseException] = []
    # PySide hands an exception raised in a queued Python slot to sys.excepthook.
    monkeypatch.setattr(sys, "excepthook", lambda kind, error, trace: reported.append(error))
    removed: list[object] = []
    real_remove = QApplication.removeNativeEventFilter

    def remove(app: QApplication, native_filter: object) -> None:
        removed.append(native_filter)
        real_remove(app, native_filter)

    monkeypatch.setattr(QApplication, "removeNativeEventFilter", remove)
    with Library(tmp_path / "library") as library:
        window = MainWindow(library)
        timer, power_filter = window.timer, window._power_filter
        # TEST-QT-LIFETIME-01: a window destroyed before its failed shutdown completes
        # (QT-S3-07/08) never removes its application-level filter; remove it after the
        # row, past the counting `remove` (a no-op when the filter is already gone).
        request.addfinalizer(lambda: real_remove(QApplication.instance(), power_filter))
        if timer_state == "stopped":
            timer.stop()
        if outcome == "failed":
            real_close, failed_once = window.ledger.close, []

            def close_then_fail() -> None:
                real_close()  # every resource is closed; only the completion differs
                if not failed_once:
                    failed_once.append(True)
                    raise RuntimeError("fixture shutdown failure")

            monkeypatch.setattr(window.ledger, "close", close_then_fail)
        window.close()
        assert window._closing_requested and window.busy  # queued, not yet delivered
        if at_delivery == "destroyed":
            window.deleteLater()
            # What a nested loop (a modal's exec) does first: the window's destructor runs
            # before the queued completion; its control pool waits for the shutdown.
            QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            assert not shiboken6.isValid(window) and not shiboken6.isValid(timer)
        settle(window, application)
        assert reported == [], [repr(error) for error in reported]
        assert not window._tasks and window._closing is closing
        assert removed.count(power_filter) == removals_expected
        if at_delivery == "alive":
            assert shiboken6.isValid(window)
            assert timer.isActive() is (outcome == "failed" and timer_state == "active")
            if outcome == "failed":
                assert "OPERATION_FAILED_MEDIA_PRESERVED" in window.warning.text()
                window.close()  # the second request completes; the fixture fails once
                settle(window, application)
                assert window._closing and removed.count(power_filter) == 1
            window.deleteLater()
            QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            application.processEvents()
            assert reported == [], [repr(error) for error in reported]
