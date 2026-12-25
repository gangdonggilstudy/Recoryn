"""DEF-DESKTOP-PAUSE-ACK UI rows (docs/testing/desktop-pause-ack-cases.md §3.4): the control
lane while the user's pause waits for the writer ACK. A real MainWindow, Library and
RecordingService; only the recording's pause is scripted. Every expectation is the final screen
value, read once nothing is busy and no suspend is pending (proposal r4 §3.3)."""

from __future__ import annotations

import sys
import threading
import types
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

import pytest

from recoryn.app.desktop import DesktopRecorder
from recoryn.app.recording import RecordingError
from recoryn.domain import AudioFormat, SessionState
from tests.ui.test_blocked_reason_ui import _spin
from tests.ui.test_capture_start_ui import Source

pytestmark = pytest.mark.ui

ACK = "WRITER_ACK_PENDING"
PAUSED_TEXT = "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"
SUSPENDED_TEXT = "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다"
# UI-STATUS-WORDING (docs/testing/ui-status-wording-cases.md §3.2): the new status line,
# the retry-code text and the W3/W4b resolutions; hand literals.
PENDING_TEXT = "종료 확인 대기 · 다시 시도해 확인 필요"
WAITING_TEXT = "일시정지 요청 · 정지 중 · 종료 확인 대기"
FAILED = "종료 확인이 늦어지고 있습니다 · 잠시 뒤 다시 시도하세요. (WRITER_ACK_PENDING)"
SUSPEND_NOTICE = "절전 알림 · 캡처와 저장 종료 확인 중입니다."
RESUME_NOTICE = (
    "절전 복귀 · 자동 녹음 재개 없음. 종료 확인 후 재개를 직접 선택하세요. "
    "중단 구간은 복원되지 않습니다."
)
CLOSE_REFUSED = "현재 작업의 확인을 기다린 뒤 닫아주세요."
RESOLVED = "앞의 일시정지는 다시 시도해 완료됐습니다."
CLOSE_RESOLVED = "작업 확인이 끝났습니다 · 이제 닫을 수 있습니다."


class Script:
    """The recording's pause: the user's first attempt waits for `release` and reports
    WRITER_ACK_PENDING; later user attempts and (unless `suspend_fails`) SUSPEND run the real
    pause. `passthrough` sends every call to the real pause (cleanup)."""

    def __init__(self, real: Any, *, suspend_fails: bool) -> None:
        self.real = real
        self.suspend_fails = suspend_fails
        self.entered = threading.Event()
        self.release = threading.Event()
        self.user = 0
        self.suspend = 0
        self.passthrough = False

    def __call__(self, timeout: float | None = 5.0, *, reason: str = "PAUSE") -> None:
        if self.passthrough:
            return self.real(timeout, reason=reason)
        if reason == "SUSPEND":
            self.suspend += 1
            if self.suspend_fails:
                raise RecordingError(ACK)
            return self.real(timeout, reason=reason)
        self.user += 1
        if self.user == 1:
            self.entered.set()
            assert self.release.wait(30)
            raise RecordingError(ACK)
        return self.real(timeout, reason=reason)


@dataclass
class Rig:
    app: Any
    window: Any
    controller: DesktopRecorder
    library: Any
    script: Script


@contextmanager
def rig(tmp_path, monkeypatch, *, give_up: bool, suspend_fails: bool = False) -> Iterator[Rig]:
    from PySide6.QtWidgets import QApplication

    from recoryn.storage import Library
    from recoryn.ui.main import MainWindow

    app = QApplication.instance() or QApplication([])
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda *args, **kwargs: AudioFormat(48000, 1)  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)
    if give_up:
        # The first WRITER_ACK_PENDING is given up at once (no retry window).
        monkeypatch.setattr("recoryn.app.desktop.PAUSE_RETRY_WINDOW", 0.0, raising=False)
    with Library(tmp_path / "library") as library:
        controller = DesktopRecorder(library, lambda *_: Source())
        window = MainWindow(library, recorder=controller)
        window.timer.stop()
        script: Script | None = None
        try:
            window.microphone.addItem("synthetic", "fake")
            window.microphone.setCurrentIndex(1)
            window.start_recording()
            _spin(app, lambda: not window.busy)
            assert controller.recording is not None
            script = Script(controller.recording.pause, suspend_fails=suspend_fails)
            monkeypatch.setattr(controller.recording, "pause", script)
            yield Rig(app, window, controller, library, script)
        finally:
            if script is not None:
                script.passthrough = True
                script.release.set()
            _spin(app, lambda: not window.busy and not window._pending_suspend, timeout=30)
            if not window._closing:
                window.close()
                _spin(app, lambda: window._closing)
            window.deleteLater()
            app.processEvents()


def pause_and_hold(r: Rig) -> None:
    r.window.pause_resume()
    _spin(r.app, r.script.entered.is_set)
    assert r.window.busy


def release_and_settle(r: Rig) -> None:
    r.script.release.set()
    _spin(r.app, lambda: not r.window.busy and not r.window._pending_suspend, timeout=30)
    for _ in range(3):
        r.window._tick()


def screen(r: Rig) -> tuple[str, str, str]:
    return (
        r.window.indicator.text(),
        r.window.operation_status.text(),
        r.window.warning.text(),
    )


def state(r: Rig) -> SessionState:
    assert r.controller.recording is not None
    return r.library.get_session(r.controller.recording.session_id).state


def test_u1_stop_is_closed_while_the_pause_waits(tmp_path, monkeypatch):
    """DPA-U1 (L1)"""
    with rig(tmp_path, monkeypatch, give_up=False) as r:
        stops: list[int] = []
        real_stop = r.controller.stop
        monkeypatch.setattr(r.controller, "stop", lambda: stops.append(1) or real_stop())
        pause_and_hold(r)
        r.window._tick()
        assert r.window.indicator.text() == WAITING_TEXT
        assert not r.window.stop_button.isEnabled()
        assert not r.window.pause_button.isEnabled()
        assert not r.window.record_button.isEnabled()
        r.window.stop_recording()
        release_and_settle(r)
        assert stops == []
        assert r.window.indicator.text() == PAUSED_TEXT
        assert r.window.operation_status.text() == ""
        assert state(r) is SessionState.PAUSED
        assert r.window.pause_button.isEnabled() and r.window.stop_button.isEnabled()


def test_u2_a_suspend_notice_then_a_paused_retry(tmp_path, monkeypatch):
    """DPA-U2 (L2)"""
    with rig(tmp_path, monkeypatch, give_up=False) as r:
        pause_and_hold(r)
        r.window._power_event("suspend")
        release_and_settle(r)
        # W4a: the drained suspend operation (False: already paused) ends the notice.
        assert screen(r) == (PAUSED_TEXT, "", "")
        progress = r.controller.capture_progress()
        assert state(r) is SessionState.PAUSED and not progress.ack_pending
        assert r.window.power.resume_required is False
        assert r.script.suspend == 0


@pytest.mark.parametrize(
    ("suspend_fails", "expected"),
    [
        (False, (SUSPENDED_TEXT, "", RESOLVED)),  # W3: the SUSPEND pause resolves it
        (True, (PENDING_TEXT, FAILED, FAILED)),
    ],
    ids=["DPA-U3S", "DPA-U3F"],
)
def test_u3_a_suspend_notice_then_a_given_up_retry(tmp_path, monkeypatch, suspend_fails, expected):
    """DPA-U3S / DPA-U3F (L3)"""
    with rig(tmp_path, monkeypatch, give_up=True, suspend_fails=suspend_fails) as r:
        pause_and_hold(r)
        r.window._power_event("suspend")
        release_and_settle(r)
        assert screen(r) == expected
        progress = r.controller.capture_progress()
        if suspend_fails:
            assert state(r) is SessionState.RECORDING and progress.ack_pending
        else:
            assert state(r) is SessionState.PAUSED and not progress.ack_pending
        assert r.window.power.resume_required is True
        assert r.script.suspend == 1


def test_u6p_a_resume_notice_during_a_retry_that_ends_paused(tmp_path, monkeypatch):
    """DPA-U6P (L6-P)"""
    with rig(tmp_path, monkeypatch, give_up=False) as r:
        pause_and_hold(r)
        r.window._power_event("suspend")
        r.window._power_event("resume")
        release_and_settle(r)
        assert screen(r) == (PAUSED_TEXT, "", RESUME_NOTICE)
        assert state(r) is SessionState.PAUSED
        assert r.window.power.resume_required is False
        assert r.script.suspend == 0


def test_u6g_a_resume_notice_during_a_given_up_retry(tmp_path, monkeypatch):
    """DPA-U6G (L6-G success): the resume notice keeps the deferred suspend."""
    with rig(tmp_path, monkeypatch, give_up=True) as r:
        pause_and_hold(r)
        r.window._power_event("suspend")
        r.window._power_event("resume")
        release_and_settle(r)
        assert screen(r) == (SUSPENDED_TEXT, "", RESOLVED)  # W3
        progress = r.controller.capture_progress()
        assert state(r) is SessionState.PAUSED and not progress.ack_pending
        assert r.window.power.resume_required is True
        assert r.script.suspend == 1


def test_u7s_a_refused_close_then_a_paused_retry(tmp_path, monkeypatch):
    """DPA-U7S (L7-S)"""
    with rig(tmp_path, monkeypatch, give_up=False) as r:
        pause_and_hold(r)
        r.window.close()
        assert not r.window._closing
        release_and_settle(r)
        assert screen(r) == (PAUSED_TEXT, "", CLOSE_RESOLVED)  # W4b
        assert state(r) is SessionState.PAUSED
        assert not r.window._closing
        r.window.close()
        _spin(r.app, lambda: r.window._closing)


def test_u7f_a_refused_close_then_a_given_up_retry(tmp_path, monkeypatch):
    """DPA-U7F (L7-F)"""
    with rig(tmp_path, monkeypatch, give_up=True) as r:
        pause_and_hold(r)
        r.window.close()
        release_and_settle(r)
        assert screen(r) == (PENDING_TEXT, FAILED, FAILED)
        progress = r.controller.capture_progress()
        assert state(r) is SessionState.RECORDING and progress.ack_pending
        assert not r.window._closing
