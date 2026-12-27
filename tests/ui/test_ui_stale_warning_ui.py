"""UI-STALE-WARNING real-window rows (docs/testing/ui-stale-warning-cases.md §2.2 SW8-01..20 and
§2.3 PR-01..04). A real MainWindow, Library, DesktopRecorder and RecordingService; only the
capture devices are scripted by creation number (start or stop failures), so the start failures
(MEDIA_PRESERVED, ACK_PENDING) and CAPTURE_ACK_PENDING come from the product's own wrapping in
DesktopRecorder._open_sources/_close_sources. Fact injection is limited to the _ack_settled read
(SW8-07, SW8-08, SW8-20). Every text is a hand literal."""

from __future__ import annotations

import dataclasses
import sys
import threading
import types
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from recoryn.app.desktop import DesktopRecorder
from recoryn.app.recording import RecordingError
from recoryn.domain import AudioFormat, PCMBlock
from tests.ui.test_blocked_reason_ui import _spin

pytestmark = pytest.mark.ui

MP_FAILED = (
    "녹음을 시작하지 못했습니다 · 그 전 원본은 보존됐으니 다시 시도하세요. "
    "(CAPTURE_START_FAILED_MEDIA_PRESERVED)"
)
AP_FAILED = (
    "녹음을 시작하지 못했고 장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. "
    "(CAPTURE_START_FAILED_ACK_PENDING)"
)
OPF_FAILED = "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED · 보존된 원본과 복구 정보를 확인하세요."
CAP_FAILED = "장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. (CAPTURE_ACK_PENDING)"
RETRY = "앞의 녹음 시작 실패는 다시 시작해 해결됐습니다 · 그 전 원본은 보존돼 있습니다."
RETRY_ACK = "앞의 녹음 시작 실패는 다시 시작해 해결됐고 장치 종료 확인도 끝났습니다."
STOPPED = "앞의 녹음 시작 실패 뒤 정지를 마쳤습니다 · 원본은 보존돼 있습니다."
PAUSED = "앞의 녹음 시작 실패 뒤 장치 종료 확인과 일시정지를 마쳤습니다."
PAUSE_RESOLVED = "앞의 일시정지는 다시 시도해 완료됐습니다."
STARTED = "AI 실패는 원본 저장을 중단시키지 않습니다."
SUSPEND_NOTICE = "절전 알림 · 캡처와 저장 종료 확인 중입니다."
SUSPENDED = "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다"
ENDED = "■ 원본 저장 완료 · AI 처리는 별도"
REC = "● REC · 녹음 중 · 로컬 저장"
ALERT = "장치 상태: DEVICE_UNAVAILABLE"


class Devices:
    """Capture devices by creation number. `start_fails` and `stop_fails` (failing stop calls
    left) script the failures; any other call behaves like a working device."""

    def __init__(self) -> None:
        self.created: list[Device] = []
        self.start_fails: set[int] = set()
        self.stop_fails: dict[int, int] = {}

    def factory(self, device_id: Any, loopback: Any) -> Device:
        device = Device(self, len(self.created))
        self.created.append(device)
        return device


class Device:
    def __init__(self, devices: Devices, number: int) -> None:
        self.devices, self.number, self.running = devices, number, False

    def start(self, session, track, epoch, submit, on_health):  # noqa: ANN001
        self.identity, self.submit, self.running = (session, track, epoch), submit, True
        if self.number in self.devices.start_fails:
            raise RecordingError("DEVICE_UNAVAILABLE")
        return AudioFormat(48000, 1)

    def stop(self, timeout: float = 5) -> None:
        left = self.devices.stop_fails.get(self.number, 0)
        if left:
            self.devices.stop_fails[self.number] = left - 1
            raise RecordingError("STOP_TIMEOUT")
        self.running = False

    def emit(self) -> bool:
        block = PCMBlock(*self.identity, 0, AudioFormat(48000, 1), 48, bytes(96), 0, 0)
        return self.running and bool(self.submit(block))


@dataclass
class Rig:
    app: Any
    window: Any
    controller: DesktopRecorder
    devices: Devices
    tracks: int


class Hold:
    """Replace `owner.name` with a call that waits for `release` before the real one."""

    def __init__(self, owner: Any, name: str, monkeypatch: pytest.MonkeyPatch) -> None:
        self.real = getattr(owner, name)
        self.entered, self.release = threading.Event(), threading.Event()
        monkeypatch.setattr(owner, name, self)

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        self.entered.set()
        assert self.release.wait(30)
        return self.real(*args, **kwargs)


@contextmanager
def rig(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, tracks: int = 1, probe_fails: int = 0
) -> Iterator[Rig]:
    from PySide6.QtWidgets import QApplication

    from recoryn.storage import Library
    from recoryn.ui.main import MainWindow

    app = QApplication.instance() or QApplication([])
    probes = {"fail": probe_fails}

    def probe_device(*args: Any, **kwargs: Any) -> AudioFormat:
        if probes["fail"]:
            probes["fail"] -= 1
            raise RuntimeError("UISW8_PROBE")  # not a safe code: the start fails as OPF
        return AudioFormat(48000, 1)

    module = types.ModuleType("recoryn.capture.devices")
    module.probe_device = probe_device  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", module)
    devices = Devices()
    with Library(root) as library:
        controller = DesktopRecorder(library, devices.factory)
        window = MainWindow(library, recorder=controller)
        window.timer.stop()
        try:
            window.microphone.addItem("synthetic", "fake-mic")
            window.microphone.setCurrentIndex(window.microphone.count() - 1)
            if tracks == 2:
                window.system.addItem("synthetic output", "fake-out")
                window.system.setCurrentIndex(window.system.count() - 1)
            yield Rig(app, window, controller, devices, tracks)
        finally:
            devices.start_fails.clear()
            devices.stop_fails.clear()
            _spin(app, lambda: not window.busy and not window._pending_suspend, timeout=30)
            if not window._closing:
                window.close()
                _spin(app, lambda: window._closing, timeout=30)
            window.deleteLater()
            app.processEvents()


def settle(r: Rig) -> None:
    _spin(r.app, lambda: not r.window.busy and not r.window._pending_suspend, timeout=30)


def start(r: Rig) -> None:
    r.window.start_recording()
    settle(r)


def toggle(r: Rig) -> None:
    r.window.pause_resume()
    settle(r)


def stop(r: Rig) -> None:
    r.window.stop_recording()
    settle(r)


def warning(r: Rig) -> str:
    return str(r.window.warning.text())


def arm_mp(r: Rig) -> None:
    """The next open fails at its first device, whose stop works: the product raises
    CAPTURE_START_FAILED_MEDIA_PRESERVED after pausing (DesktopRecorder._open_sources)."""
    r.devices.start_fails.add(len(r.devices.created))


def arm_ap(r: Rig) -> None:
    """Two tracks: the first device starts, the second fails, and the first one's stop fails
    once, so the cleanup cannot confirm it: CAPTURE_START_FAILED_ACK_PENDING."""
    assert r.tracks == 2
    first = len(r.devices.created)
    r.devices.start_fails.add(first + 1)
    r.devices.stop_fails[first] = 1


def recording_now(r: Rig) -> str:
    """One accepted frame from the current run, then the status line."""
    assert r.devices.created[-r.tracks].emit()
    r.window._show_capture_status()
    return str(r.window.indicator.text())


def gate_fact(r: Rig, monkeypatch: pytest.MonkeyPatch, kind: str) -> Any:
    """Change only what _ack_settled reads (the SW-F-03 caller rule); other reads stay real.
    Returns the real reader so a row can put it back."""
    real = r.controller.capture_progress

    def progress() -> Any:
        if sys._getframe(1).f_code.co_name == "_ack_settled":
            if kind == "raise":
                raise ValueError("UISW8_FACT")
            return dataclasses.replace(real(), ack_pending=True)
        return real()

    monkeypatch.setattr(r.controller, "capture_progress", progress)
    return real


def resume_mp(r: Rig) -> None:
    start(r)
    toggle(r)  # pause
    arm_mp(r)
    toggle(r)  # resume fails: media preserved, the session is PAUSED


def resume_ap(r: Rig) -> None:
    start(r)
    toggle(r)  # pause
    arm_ap(r)
    toggle(r)  # resume fails: ack pending, the session stays RECORDING


# --- SW8: resolutions ------------------------------------------------------------------------


def test_sw8_01_resume_media_preserved_then_resume(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        resume_mp(r)
        toggle(r)
        assert warning(r) == RETRY
        assert recording_now(r) == REC


def test_sw8_02_start_media_preserved_then_resume(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        arm_mp(r)
        start(r)
        assert warning(r) == MP_FAILED
        toggle(r)
        assert warning(r) == RETRY
        assert recording_now(r) == REC


def test_sw8_03_resume_media_preserved_then_stop(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        resume_mp(r)
        stop(r)
        assert warning(r) == STOPPED
        assert r.window.indicator.text() == ENDED


def test_sw8_04_ack_pending_then_pause_then_resume_keeps_the_text(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch, tracks=2) as r:
        resume_ap(r)
        assert warning(r) == AP_FAILED
        toggle(r)  # pause
        assert warning(r) == PAUSED
        toggle(r)  # resume: a result tag, W8 does not pick it again (D-6)
        assert warning(r) == PAUSED
        assert recording_now(r) == REC


def test_sw8_05_resume_ack_pending_then_stop(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch, tracks=2) as r:
        resume_ap(r)
        stop(r)
        assert warning(r) == STOPPED


def test_sw8_06_start_ack_pending_then_pause(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch, tracks=2) as r:
        arm_ap(r)
        start(r)
        assert warning(r) == AP_FAILED
        toggle(r)
        assert warning(r) == PAUSED


@pytest.mark.parametrize("kind", ["value", "raise"], ids=["SW8-07", "SW8-08"])
def test_sw8_07_08_an_unsettled_gate_keeps_the_ack_pending_text(tmp_path, monkeypatch, kind):
    with rig(tmp_path / "lib", monkeypatch, tracks=2) as r:
        resume_ap(r)
        gate_fact(r, monkeypatch, kind)
        toggle(r)  # pause succeeds; the gate says not settled
        assert warning(r) == AP_FAILED
        assert r.controller.capture_progress().control_mode == "PAUSED"


def test_sw8_09_a_notice_during_the_resume_withholds_w8(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        resume_mp(r)
        held = Hold(r.window.power, "resume", monkeypatch)
        r.window.pause_resume()
        _spin(r.app, held.entered.is_set)
        r.window._power_event("suspend")
        assert warning(r) == SUSPEND_NOTICE
        drained = Hold(r.window.power, "suspend", monkeypatch)
        held.release.set()
        _spin(r.app, drained.entered.is_set)
        assert warning(r) == SUSPEND_NOTICE  # (1) right after the resume success
        drained.release.set()
        settle(r)
        assert (warning(r), r.window.indicator.text()) == ("", SUSPENDED)  # (2)


def test_sw8_10_a_library_success_keeps_the_text(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        resume_mp(r)
        r.window.operation(lambda: None, action="library")
        settle(r)
        assert warning(r) == MP_FAILED


def _resume_opf(r: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
    start(r)
    toggle(r)  # pause
    assert r.controller.recording is not None
    real = r.controller.recording.resume
    calls: list[int] = []

    def resume() -> Any:
        if not calls:
            calls.append(1)
            raise RecordingError("RESUME_REQUIRES_PAUSED")  # the product refusal, not safe
        return real()

    monkeypatch.setattr(r.controller.recording, "resume", resume)
    toggle(r)


def test_sw8_11_an_unknown_cause_is_never_resolved(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        _resume_opf(r, monkeypatch)
        toggle(r)  # resume succeeds now
        assert warning(r) == OPF_FAILED


def test_sw8_12_the_media_preserved_failure_text(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        resume_mp(r)
        assert warning(r) == MP_FAILED


def test_sw8_13_the_ack_pending_failure_text(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch, tracks=2) as r:
        resume_ap(r)
        assert warning(r) == AP_FAILED


def test_sw8_14_the_unknown_cause_failure_text(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        _resume_opf(r, monkeypatch)
        assert warning(r) == OPF_FAILED


def test_sw8_15_w3_on_the_product_path(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        start(r)
        r.devices.stop_fails[0] = 1
        toggle(r)  # pause: the device stop fails -> CAPTURE_ACK_PENDING
        assert warning(r) == CAP_FAILED
        toggle(r)  # pause again
        assert warning(r) == PAUSE_RESOLVED


def test_sw8_16_a_stop_failure_is_not_resolved_by_pause_and_resume(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        start(r)
        r.devices.stop_fails[0] = 1
        stop(r)
        assert warning(r) == CAP_FAILED
        toggle(r)  # pause
        toggle(r)  # resume
        assert warning(r) == CAP_FAILED


def test_sw8_17_an_alert_stays(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch) as r:
        start(r)
        toggle(r)  # pause
        r.window._alert(ALERT)
        arm_mp(r)
        toggle(r)  # resume fails; the alert keeps the slot
        assert warning(r) == ALERT
        toggle(r)
        assert warning(r) == ALERT


def test_sw8_18_a_start_after_an_unknown_start_failure(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch, probe_fails=1) as r:
        start(r)
        assert warning(r) == OPF_FAILED
        start(r)
        assert warning(r) == STARTED


def test_sw8_19_a_drained_suspend_settles_the_ack_pending_failure(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch, tracks=2) as r:
        start(r)
        toggle(r)  # pause
        arm_ap(r)
        held = Hold(r.window.power, "resume", monkeypatch)
        r.window.pause_resume()
        _spin(r.app, held.entered.is_set)
        r.window._power_event("suspend")  # the drain waits: an operation runs
        held.release.set()  # resume fails (AP over the notice), its drain starts the suspend
        settle(r)
        assert warning(r) == PAUSED


def test_sw8_20_a_later_resume_settles_it(tmp_path, monkeypatch):
    with rig(tmp_path / "lib", monkeypatch, tracks=2) as r:
        resume_ap(r)
        real = gate_fact(r, monkeypatch, "raise")
        toggle(r)  # pause succeeds; the gate read fails (SW8-08)
        assert warning(r) == AP_FAILED
        monkeypatch.setattr(r.controller, "capture_progress", real)
        toggle(r)  # resume, the gate read as it is
        assert warning(r) == RETRY_ACK


# --- PR: exclusion probes (case space §2.3) ----------------------------------------------------


def _after_media_preserved(r: Rig, mode: str) -> None:
    if mode == "start":
        arm_mp(r)
        start(r)
    else:
        resume_mp(r)
    assert warning(r) == MP_FAILED


@pytest.mark.parametrize("mode", ["resume", "start"], ids=["PR-01", "PR-02"])
def test_pr_01_02_no_pause_success_after_media_preserved(tmp_path, monkeypatch, mode):
    with rig(tmp_path / "lib", monkeypatch) as r:
        _after_media_preserved(r, mode)
        actions: list[str] = []
        real = r.window.operation

        def spy(work: Any, done: Any = None, *, action: str = "library") -> None:
            actions.append(action)
            real(work, done, action=action)

        monkeypatch.setattr(r.window, "operation", spy)
        toggle(r)
        assert actions == ["resume"]
    with rig(tmp_path / "other", monkeypatch) as r:  # a separate rig for the direct call
        _after_media_preserved(r, mode)
        with pytest.raises(RecordingError, match="^PAUSE_REQUIRES_RECORDING$"):
            r.controller.pause()


@pytest.mark.parametrize("mode", ["resume", "start"], ids=["PR-03", "PR-04"])
def test_pr_03_04_no_start_success_after_media_preserved(tmp_path, monkeypatch, mode):
    with rig(tmp_path / "lib", monkeypatch) as r:
        _after_media_preserved(r, mode)
        assert not r.window.record_button.isEnabled()
        r.window.start_recording()
        assert not r.window.busy
        settle(r)
        assert warning(r) == MP_FAILED
