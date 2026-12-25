"""UI-STATUS-WORDING rows (docs/testing/ui-status-wording-cases.md §3.1, sealed).

A real MainWindow and Library. Operations are opened through ``window.operation(work, done,
action=...)`` (the W rules live there); facts come from the real recorder (idle: no stop
acknowledgement pending) except where a row says otherwise. SW-F-01 and SW-R3A01 use the
PAUSE-ACK recording rig. Every text is a hand literal; each screen is read after the
operations settle and again after one ``_tick()`` (GS-P01c C-O9).
"""

from __future__ import annotations

import sys
import threading
from collections.abc import Callable, Iterator
from typing import Any

import pytest

from recoryn.app.recording import RecordingError
from recoryn.app.status import CaptureProgress, capture_status
from recoryn.domain import StateConflict
from tests.ui.test_blocked_reason_ui import _spin
from tests.ui.test_pause_retry_ui import pause_and_hold, release_and_settle
from tests.ui.test_pause_retry_ui import rig as recording_rig

pytestmark = pytest.mark.ui

WRITER, CAPTURE = "WRITER_ACK_PENDING", "CAPTURE_ACK_PENDING"
WRITER_TEXT = "종료 확인이 늦어지고 있습니다 · 잠시 뒤 다시 시도하세요. (WRITER_ACK_PENDING)"
CAPTURE_TEXT = "장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. (CAPTURE_ACK_PENDING)"
PAUSE_RESOLVED = "앞의 일시정지는 다시 시도해 완료됐습니다."
STOP_RESOLVED = "앞의 정지는 다시 시도해 종료 확인을 마쳤습니다."
PAUSE_STOP_RESOLVED = "앞의 종료 확인은 정지로 마쳤습니다."
CLOSE_RESOLVED = "작업 확인이 끝났습니다 · 이제 닫을 수 있습니다."
CLOSE_REFUSED = "현재 작업의 확인을 기다린 뒤 닫아주세요."
SUSPEND_NOTICE = "절전 알림 · 캡처와 저장 종료 확인 중입니다."
RESUME_NOTICE = (
    "절전 복귀 · 자동 녹음 재개 없음. 종료 확인 후 재개를 직접 선택하세요. "
    "중단 구간은 복원되지 않습니다."
)
PAUSE_UNKNOWN = (
    "녹음 상태를 확인하지 못해 일시정지·재개를 하지 않았습니다 · 새로고침한 뒤 다시 시도하세요."
)
ACK_STATUS = "종료 확인 대기 · 다시 시도해 확인 필요"
ALERT = "장치 상태: UISW_X"
LOSS_ALERT = "녹음 유실 경고 · UISW_LOSS"


def general(code: str) -> str:
    return f"작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요."


class Win:
    def __init__(self, app: Any, window: Any, library: Any, monkeypatch: Any) -> None:
        self.app, self.window, self.library, self.monkeypatch = app, window, library, monkeypatch

    def settle(self) -> None:
        window = self.window
        _spin(self.app, lambda: not window.busy and not window._pending_suspend, timeout=30)

    def run(self, work: Callable[[], Any], *, action: str = "library") -> None:
        self.window.operation(work, None, action=action)
        self.settle()

    def fail(self, code: str, *, action: str = "library") -> None:
        def work() -> None:
            raise RecordingError(code)

        self.run(work, action=action)

    def hold(
        self, *, action: str = "library", result: Any = None, error: BaseException | None = None
    ) -> threading.Event:
        entered, release = threading.Event(), threading.Event()

        def work() -> Any:
            entered.set()
            assert release.wait(30)
            if error is not None:
                raise error
            return result

        self.window.operation(work, None, action=action)
        _spin(self.app, entered.is_set)
        assert self.window.busy
        return release

    def suspends(self, *values: bool, held: bool = False) -> list[threading.Event]:
        """Fake power.suspend: the n-th call returns values[n] (after its gate when held)."""
        gates = [threading.Event() for _ in values]
        entered = [threading.Event() for _ in values]
        calls = {"n": 0}

        def suspend() -> bool:
            index = calls["n"]
            calls["n"] += 1
            entered[index].set()
            if held:
                assert gates[index].wait(30)
            return values[index]

        self.monkeypatch.setattr(self.window.power, "suspend", suspend)
        self.entered = entered
        return gates

    def screen(self) -> tuple[str, str]:
        return self.window.operation_status.text(), self.window.warning.text()

    def look(self, result: str, warning: str) -> None:
        assert self.screen() == (result, warning), "settled"
        self.window._tick()
        assert self.screen() == (result, warning), "after one tick"


@pytest.fixture
def win(tmp_path: Any, monkeypatch: pytest.MonkeyPatch) -> Iterator[Win]:
    from PySide6.QtWidgets import QApplication

    from recoryn.storage import Library
    from recoryn.ui.main import MainWindow

    app = QApplication.instance() or QApplication([])
    reported: list[Any] = []
    monkeypatch.setattr(sys, "excepthook", lambda *args: reported.append(args))
    with Library(tmp_path / "library") as library:
        window = MainWindow(library)
        window.timer.stop()
        value = Win(app, window, library, monkeypatch)
        try:
            yield value
        finally:
            _spin(app, lambda: not window.busy, timeout=30)
            if not window._closing:
                window.close()
                _spin(app, lambda: window._closing, timeout=30)
            window.deleteLater()
            app.processEvents()
    assert reported == []


# --- W3: a retry-code failure and the same action's success -----------------------------------


@pytest.mark.parametrize(
    ("code", "first", "then", "warning"),
    [
        pytest.param(WRITER, "pause", "pause", PAUSE_RESOLVED, id="SW-W3-01"),
        pytest.param(WRITER, "pause", "suspend", PAUSE_RESOLVED, id="SW-W3-02"),
        pytest.param(WRITER, "stop", "stop", STOP_RESOLVED, id="SW-W3-03"),
        pytest.param(WRITER, "pause", "stop", PAUSE_STOP_RESOLVED, id="SW-W3-04"),
        pytest.param(WRITER, "stop", "resume", WRITER_TEXT, id="SW-W3-05"),
        pytest.param(
            "DEVICE_STOP_FAILED", "stop", "stop", general("DEVICE_STOP_FAILED"), id="SW-W3-06"
        ),
        pytest.param(WRITER, "library", "library", WRITER_TEXT, id="SW-W3-07"),
        pytest.param(CAPTURE, "pause", "pause", PAUSE_RESOLVED, id="SW-W3-08"),
    ],
)
def test_w3_a_failure_and_the_next_success(
    win: Win, code: str, first: str, then: str, warning: str
) -> None:
    win.fail(code, action=first)
    win.run(lambda: True, action=then)
    win.look("", warning)


def test_sw_f_03_an_unreadable_fact_keeps_the_failure(win: Win) -> None:
    win.fail(WRITER, action="pause")
    real = win.window.recorder.capture_progress

    def progress() -> CaptureProgress:
        if sys._getframe(1).f_code.co_name == "_ack_settled":
            raise ValueError("UISW_FACT")
        return real()

    win.monkeypatch.setattr(win.window.recorder, "capture_progress", progress)
    win.run(lambda: None, action="pause")
    win.look("", WRITER_TEXT)


def test_sw_f_01_a_suspend_that_paused_nothing_keeps_the_failure(
    tmp_path: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R4A-02 synthetic path: the real pause failure leaves ack_pending True; the drained
    suspend operation returns False (fake power.suspend)."""
    with recording_rig(tmp_path, monkeypatch, give_up=True) as r:
        monkeypatch.setattr(r.window.power, "suspend", lambda: False)
        pause_and_hold(r)
        r.window._power_event("suspend")
        release_and_settle(r)
        assert r.controller.capture_progress().ack_pending is True
        screen = (
            r.window.indicator.text(),
            r.window.operation_status.text(),
            r.window.warning.text(),
        )
        assert screen == (ACK_STATUS, "", WRITER_TEXT)


# --- W1/TAG: the deletion failure written by done ---------------------------------------------


def delete_refused(win: Win, code: str) -> None:
    from PySide6.QtWidgets import QMessageBox

    win.library.create_session("uisw-delete")
    win.monkeypatch.setattr(win.window, "selected_session", lambda: "uisw-delete")
    win.monkeypatch.setattr(
        QMessageBox, "question", lambda *args, **kwargs: QMessageBox.StandardButton.Yes
    )

    def refuse(session_id: str) -> Any:
        raise StateConflict(code)

    win.monkeypatch.setattr(win.library, "delete_session", refuse)
    win.window.delete_selected()
    win.settle()


def test_sw_w1_01_a_refused_delete_shows_its_failure(win: Win) -> None:
    delete_refused(win, "DELETE_HISTORY_CONFLICT")
    win.look(general("DELETE_HISTORY_CONFLICT"), general("DELETE_HISTORY_CONFLICT"))


def test_sw_tag_01_the_refused_delete_is_tagged_a_library_failure(win: Win) -> None:
    delete_refused(win, "DELETE_HISTORY_CONFLICT")
    assert win.window._warning_tag[:3] == ("failure", "library", "DELETE_HISTORY_CONFLICT")


# --- W2: a write after the start leaves the warning alone ------------------------------------


def test_sw_w2_01_an_alert_during_the_retry_stays(win: Win) -> None:
    win.fail(WRITER, action="pause")
    release = win.hold(action="pause")
    win.window._alert(ALERT)
    release.set()
    win.settle()
    win.look("", ALERT)


# --- W4: notices and the close refusal --------------------------------------------------------


@pytest.mark.parametrize("value", [True, False], ids=["SW-W4-01", "SW-W4-02"])
def test_w4_the_suspend_operation_ends_its_notice(win: Win, value: bool) -> None:
    win.suspends(value)
    win.window._power_event("suspend")
    win.settle()
    win.look("", "")


def test_sw_w4_03_a_pause_ends_the_pause_unknown_refusal(win: Win) -> None:
    recorder = type(win.window.recorder)
    with win.monkeypatch.context() as patch:  # the real :743 path: no state, mode unknown
        patch.setattr(recorder, "session_id", property(lambda self: "uisw-unknown"))
        win.window.pause_resume()
    assert win.screen() == (PAUSE_UNKNOWN, PAUSE_UNKNOWN)
    win.run(lambda: None, action="pause")
    win.look("", "")


def test_sw_w4_04_a_close_refused_during_the_operation_is_answered(win: Win) -> None:
    release = win.hold()
    win.window.close()
    assert win.window.warning.text() == CLOSE_REFUSED
    release.set()
    win.settle()
    win.look("", CLOSE_RESOLVED)


def test_sw_w4_05_an_alert_after_the_close_refusal_stays(win: Win) -> None:
    release = win.hold()
    win.window.close()
    win.window._alert(ALERT)
    release.set()
    win.settle()
    win.look("", ALERT)


def test_sw_w4_06_a_second_suspend_notice_during_the_first_operation_stays(win: Win) -> None:
    gates = win.suspends(True, True, held=True)
    win.window._power_event("suspend")
    _spin(win.app, win.entered[0].is_set)
    win.window._power_event("suspend")  # the same text again, a new write
    gates[0].set()
    _spin(win.app, win.entered[1].is_set)
    assert win.window.warning.text() == SUSPEND_NOTICE  # the second notice, not cleared
    gates[1].set()
    win.settle()
    win.look("", "")


def test_sw_w4_07_a_failure_replaces_the_close_refusal(win: Win) -> None:
    release = win.hold(error=RecordingError(WRITER))
    win.window.close()
    release.set()
    win.settle()
    win.look(WRITER_TEXT, WRITER_TEXT)


def test_sw_w4_08_the_close_refusal_waits_for_the_drained_suspend(win: Win) -> None:
    gates = win.suspends(True, held=True)
    release = win.hold()
    win.window._power_event("suspend")
    win.window.close()
    release.set()
    _spin(win.app, win.entered[0].is_set)
    assert win.window.busy and win.window.warning.text() == CLOSE_REFUSED
    gates[0].set()
    win.settle()
    win.look("", CLOSE_RESOLVED)


# --- W5: the resume guidance ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("action", "warning"),
    [("pause", RESUME_NOTICE), ("resume", ""), ("stop", "")],
    ids=["SW-W5-01", "SW-W5-02", "SW-W5-03"],
)
def test_w5_the_user_action_ends_the_resume_guidance(win: Win, action: str, warning: str) -> None:
    win.window._power_event("resume")
    win.settle()
    assert win.window.warning.text() == RESUME_NOTICE
    win.run(lambda: None, action=action)
    win.look("", warning)


def test_sw_w5_04_a_stop_carries_the_guidance_end_across_the_drained_suspend(win: Win) -> None:
    """R4A-01: the stop's (5) is skipped by the drained suspend; that operation's (5) ends the
    guidance."""
    win.suspends(False)
    release = win.hold(action="stop")
    win.window._power_event("suspend")
    win.window._power_event("resume")
    assert win.window.warning.text() == RESUME_NOTICE
    release.set()
    win.settle()
    win.look("", "")


@pytest.mark.parametrize(
    ("value", "warning"), [(False, ""), (True, RESUME_NOTICE)], ids=["SW-W5-05", "SW-W5-06"]
)
def test_w5_a_resume_carried_across_the_drained_suspend(
    win: Win, value: bool, warning: str
) -> None:
    """R5-01: the resume's (5) is skipped by the drained suspend. False (nothing paused) ends
    the guidance; True (paused again by the suspend) keeps it."""
    win.suspends(value)
    release = win.hold(action="resume")
    win.window._power_event("suspend")
    win.window._power_event("resume")
    assert win.window.warning.text() == RESUME_NOTICE
    release.set()
    win.settle()
    win.look("", warning)


def test_sw_w5_07_a_failed_drained_suspend_drops_the_carried_stop(win: Win) -> None:
    """R5-01: stop success -> skipped (5) carries "stop" -> the drained suspend fails; the
    failure drops the carry, so a later suspend success keeps the new resume guidance."""
    entered = [threading.Event(), threading.Event()]
    release_second = threading.Event()
    calls = {"n": 0}

    def suspend() -> bool:
        index = calls["n"]
        calls["n"] += 1
        entered[index].set()
        if index == 0:
            raise RecordingError(WRITER)
        assert release_second.wait(30)
        return True

    win.monkeypatch.setattr(win.window.power, "suspend", suspend)
    release = win.hold(action="stop")
    win.window._power_event("suspend")
    win.window._power_event("resume")
    release.set()
    win.settle()
    assert win.screen() == (WRITER_TEXT, WRITER_TEXT)  # the drained suspend failed
    win.window._power_event("suspend")
    _spin(win.app, entered[1].is_set)
    win.window._power_event("resume")
    release_second.set()
    win.settle()
    win.look("", RESUME_NOTICE)


# --- S1-1, texts, R3A-01, R2A-05, S2-1 --------------------------------------------------------


def test_sw_l_01_a_failure_under_a_loss_alert_claims_nothing(win: Win) -> None:
    win.window._alert(LOSS_ALERT)
    win.fail(WRITER, action="pause")
    win.look(WRITER_TEXT, LOSS_ALERT)
    assert all("버리지 않았" not in text for text in win.screen())


def test_sw_l_02_a_failure_then_a_loss_alert_claims_nothing(win: Win) -> None:
    win.fail(WRITER, action="pause")
    assert win.screen() == (WRITER_TEXT, WRITER_TEXT)
    win.window._alert(LOSS_ALERT)
    win.look(WRITER_TEXT, LOSS_ALERT)
    assert all("버리지 않았" not in text for text in win.screen())


@pytest.mark.parametrize(
    ("code", "text"),
    [
        (WRITER, WRITER_TEXT),
        (CAPTURE, CAPTURE_TEXT),
        ("DEVICE_STOP_FAILED", general("DEVICE_STOP_FAILED")),
    ],
    ids=["SW-T-01", "SW-T-02", "SW-T-03"],
)
def test_t_failure_texts(win: Win, code: str, text: str) -> None:
    win.fail(code)
    win.look(text, text)


def test_sw_r3a01_a_recording_delete_refused_by_the_stop_ack(
    tmp_path: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    from PySide6.QtWidgets import QMessageBox

    with recording_rig(tmp_path, monkeypatch, give_up=False) as r:
        session = r.controller.session_id
        assert session is not None
        monkeypatch.setattr(r.window, "selected_session", lambda: session)
        monkeypatch.setattr(
            QMessageBox, "question", lambda *args, **kwargs: QMessageBox.StandardButton.Yes
        )
        real_close = r.controller.close
        calls = {"n": 0}

        def close() -> None:
            calls["n"] += 1
            if calls["n"] == 1:
                raise RecordingError(WRITER)
            real_close()

        monkeypatch.setattr(r.controller, "close", close)
        r.window.delete_selected()
        _spin(r.app, lambda: not r.window.busy, timeout=30)
        assert calls["n"] == 1
        assert (r.window.operation_status.text(), r.window.warning.text()) == (
            WRITER_TEXT,
            WRITER_TEXT,
        )
        assert r.window._warning_tag[:3] == ("failure", "library", WRITER)


def test_sw_k_01_a_stop_retry_resolution_claims_no_finalization(win: Win) -> None:
    win.fail(WRITER, action="stop")
    win.run(lambda: {"finalized": False, "manifest_sync_pending": False}, action="stop")
    win.look("", STOP_RESOLVED)
    assert "완료" not in STOP_RESOLVED and "확정" not in STOP_RESOLVED


def test_sw_s_01_the_ack_pending_status_line() -> None:
    assert capture_status(CaptureProgress(ack_pending=True)) == ACK_STATUS
