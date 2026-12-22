"""OBS-1 재현 probe (build 전용, repo 시험 아님).

주장: ``MainWindow.operation()``이 ``busy=True``(:459) 직후 ``_update_controls()``(:460)를
부르고, 그 안의 ``library.get_session``(:489)이 예외를 내면 Task가 만들어지지 않아 busy가
영구 True가 된다. closeEvent(:1498) 안이면 정지와 닫기가 모두 막힌다.

각 행은 수정 후 기대(Q6: busy 고착 0, 다음 조작 정상)를 마지막에 단언한다. 따라서 FAIL은
결함 재현이다. 관측값은 단언 전에 OBS1_OUT JSON에 기록하고, 정리는 시험 전용 구조로
busy를 풀어 녹음 thread와 Library를 정상 종료한다.

행
- Q6-STOP  : 녹음 중, 정지 클릭의 operation 시작에서 get_session 1회 일시 실패(주입)
- Q6-CLOSE : 녹음 중, 창 닫기(closeEvent)의 operation 시작에서 get_session 1회 일시 실패(주입)
- REAL-IDLE: 녹음을 마친 창(recorder.session_id 유지) + 실제 deletion-journal ``.tmp-`` 잔여,
             주입 없음. 닫기 → 잔여 제거 → 다시 닫기
- REAL-REC : 녹음 중 + 실제 ``.tmp-`` 잔여, 주입 없음. 정지 클릭 → 캡처 경로 관측
"""

from __future__ import annotations

import itertools
import json
import os
import sys
import threading
import time
import traceback
import types
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

import recoryn
import recoryn.ui.main as main_module
from recoryn.app.desktop import DesktopRecorder
from recoryn.app.device_policy import DevicePolicyStore
from recoryn.domain import AudioFormat, PCMBlock, SessionState, ValidationError
from recoryn.storage import Library
from recoryn.ui.main import MainWindow

OUT = Path(os.environ.get("OBS1_OUT", "obs1-probe.json"))
FMT = AudioFormat(48000, 1)
STUCK_WARNING = "현재 작업의 확인을 기다린 뒤 닫아주세요."


def record(name: str, data: Any) -> None:
    existing = json.loads(OUT.read_text("utf-8")) if OUT.exists() else {}
    existing[name] = data
    OUT.write_text(json.dumps(existing, ensure_ascii=False, indent=2, default=str), "utf-8")


def frames_of(error: BaseException | None, tb: Any = None) -> str:
    if error is None:
        return ""
    entries = traceback.extract_tb(tb if tb is not None else error.__traceback__)
    path = [
        f"{e.filename.replace(chr(92), '/').split('/src/recoryn/')[-1]}:{e.lineno}:{e.name}"
        for e in entries
        if "/src/recoryn/" in e.filename.replace("\\", "/")
    ]
    return repr(error) + " @ " + " > ".join(path)


# --- fixtures -----------------------------------------------------------------------------


@pytest.fixture(scope="module")
def application() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module", autouse=True)
def isolated_device_policy(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """tests/ui/conftest.py와 같은 격리: 정책 저장소와 LOCALAPPDATA를 TEMP 아래에 둔다."""
    base = tmp_path_factory.mktemp("obs1-policy")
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


@pytest.fixture(autouse=True)
def fake_devices(monkeypatch: pytest.MonkeyPatch) -> None:
    """test_desktop_ui.py:93-95와 같은 방식: 실제 장치 probe 대신 고정 형식."""
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)


@pytest.fixture
def hook_errors(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Qt slot·virtual override 밖으로 나온 예외(PySide6는 sys.excepthook으로 보낸다)."""
    seen: list[str] = []

    def hook(kind: Any, value: BaseException, tb: Any) -> None:
        seen.append(frames_of(value, tb))

    monkeypatch.setattr(sys, "excepthook", hook)
    return seen


def test_00_source_under_test() -> None:
    record("source", {"recoryn": recoryn.__file__, "main": main_module.__file__})


# --- helpers ------------------------------------------------------------------------------


class Source:
    """장치 없는 캡처 소스. emit()으로 시험이 원하는 때 블록을 넣는다."""

    def __init__(self) -> None:
        self.running = False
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
        self.running = False


def pump(application: QApplication, seconds: float) -> None:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.002)
    application.processEvents()


def wait(application: QApplication, predicate: Callable[[], bool], timeout: float = 10) -> bool:
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.002)
    application.processEvents()
    return predicate()


class OneShotReadFailure:
    """library.get_session을 operation() 시작의 _update_controls 안에서만 1회 실패시킨다.

    호출 스택이 정확히 get_session <- _update_controls <- operation 이고 GUI thread이며
    window.busy가 True일 때만 발화한다. 실제 손상 경로가 내는 예외와 같은 값
    ValidationError('DELETION_HISTORY_UNAVAILABLE')(library.py:1137)를 던진다.
    """

    def __init__(self, library: Library, monkeypatch: pytest.MonkeyPatch) -> None:
        self.original = library.get_session
        self.window: MainWindow | None = None
        self.armed = False
        self.fired: list[str] = []
        monkeypatch.setattr(library, "get_session", self)

    def __call__(self, session_id: str) -> Any:
        if self.armed and threading.current_thread() is threading.main_thread():
            caller = sys._getframe(1)
            outer = caller.f_back
            if (
                caller.f_code.co_name == "_update_controls"
                and outer is not None
                and outer.f_code.co_name == "operation"
                and self.window is not None
                and self.window.busy
            ):
                self.armed = False
                self.fired.append(f"{caller.f_code.co_name}<-{outer.f_code.co_name}:{outer.f_lineno}")
                raise ValidationError("DELETION_HISTORY_UNAVAILABLE")
        return self.original(session_id)


def stop_action(window: MainWindow) -> Any:
    for action in window.actions():
        if action.shortcut().toString() == "Ctrl+.":
            return action
    raise AssertionError("Ctrl+. action")


def state_of(library: Library, getter: Callable[[str], Any], session_id: str | None) -> str:
    if not session_id:
        return "<none>"
    try:
        return str(getter(session_id).state.value)
    except Exception as error:  # noqa: BLE001 - observation only
        return "ERR " + repr(error)


def snapshot(window: MainWindow, getter: Callable[[str], Any], session_id: str | None) -> dict:
    progress = window.recorder.capture_progress()
    central = window.centralWidget()
    return {
        "busy": window.busy,
        "tasks": len(window._tasks),
        "pool_active": window.pool.activeThreadCount(),
        "stop_enabled": window.stop_button.isEnabled(),
        "record_enabled": window.record_button.isEnabled(),
        "central_enabled": central.isEnabled() if central is not None else None,
        "closing_requested": window._closing_requested,
        "closing": window._closing,
        "visible": window.isVisible(),
        "warning": window.warning.text(),
        "indicator": window.indicator.text(),
        "session_state": state_of(window.library, getter, session_id),
        "control_mode": progress.control_mode,
        "accepting": progress.accepting,
        "storage_failed": progress.storage_failed,
        "accepted_frames": progress.current_accepted_frames,
    }


def act(application: QApplication, action: Callable[[], Any]) -> dict:
    """GUI 조작 1회. 직접 전파된 예외와 반환값을 기록한다."""
    result: Any = None
    raised = ""
    try:
        result = action()
    except Exception as error:  # noqa: BLE001 - observation only
        raised = frames_of(error)
    application.processEvents()
    return {"returned": repr(result), "raised": raised}


def open_recording(
    application: QApplication, root: Path, source: Source
) -> tuple[MainWindow, Library]:
    library = Library(root)
    recorder = DesktopRecorder(library, lambda device, loopback: source)
    window = MainWindow(library, recorder=recorder)
    window.timer.stop()  # 250 ms tick은 시험이 직접 부른다(결정적)
    window.show()
    window.microphone.addItem("fake mic", "fake-id")
    window.microphone.setCurrentIndex(window.microphone.count() - 1)
    assert wait(application, lambda: not (window.busy or window._inventory_loading))
    window.start_recording()
    assert wait(application, lambda: not window.busy)
    assert recorder.session_id is not None
    assert library.get_session(recorder.session_id).state == SessionState.RECORDING
    assert window.stop_button.isEnabled()
    return window, library


def rescue_and_close(application: QApplication, window: MainWindow, library: Library) -> dict:
    """시험 전용 구조: busy를 강제로 풀고 제품의 정상 종료 경로로 닫는다."""
    log: dict[str, Any] = {}
    window.busy = False
    window._pending_suspend = False
    window.history.set_suspended(False)
    if not window._closing_requested:
        try:
            window._update_controls()
        except Exception as error:  # noqa: BLE001
            log["update_controls"] = frames_of(error)
    if not window._closing_requested and window.recorder.session_id:
        try:
            active = library.get_session(window.recorder.session_id).state in {
                SessionState.RECORDING,
                SessionState.PAUSED,
            }
        except Exception as error:  # noqa: BLE001
            active = False
            log["active_read"] = frames_of(error)
        if active:
            window._update_controls()
            window.stop_recording()
            log["stop_settled"] = wait(application, lambda: not window.busy)
    window.close()
    log["close_settled"] = wait(application, lambda: window._closing, timeout=15)
    if not window._closing:
        # 마지막 수단: 창 객체만 닫힘으로 표시해 Qt 종료가 막히지 않게 한다.
        window.busy = False
        window._closing = True
        window.close()
        log["forced"] = True
    recording = window.recorder.recording
    if recording is not None:
        try:
            recording.join_writer()
        except Exception as error:  # noqa: BLE001
            log["join_writer"] = frames_of(error)
    try:
        sid = window.recorder.session_id
        if sid:
            log["final_state"] = library.get_session(sid).state.value
            log["persisted_frames"] = sum(c.frame_count for c in library.chunks(sid))
    except Exception as error:  # noqa: BLE001
        log["final_read"] = frames_of(error)
    library.close()
    return log


# --- Q6-STOP ------------------------------------------------------------------------------


def test_q6_stop_transient_read_failure(
    application: QApplication,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    hook_errors: list[str],
    capfd: pytest.CaptureFixture[str],
) -> None:
    source = Source()
    window, library = open_recording(application, tmp_path / "library", source)
    sid = window.recorder.session_id
    inject = OneShotReadFailure(library, monkeypatch)
    inject.window = window
    read = inject.original
    data: dict[str, Any] = {"session": sid, "before": snapshot(window, read, sid)}
    capfd.readouterr()

    inject.armed = True
    data["stop_click"] = act(application, window.stop_button.click)
    data["fired"] = list(inject.fired)
    data["armed_after"] = inject.armed
    data["hook_after_stop"] = list(hook_errors)
    data["stderr_traceback"] = "Traceback" in capfd.readouterr().err
    pump(application, 1.5)
    data["after_fail_1_5s"] = snapshot(window, read, sid)

    data["stop_click_again"] = act(application, window.stop_button.click)
    pump(application, 1.0)
    data["after_stop_again"] = snapshot(window, read, sid)

    data["ctrl_dot"] = act(application, stop_action(window).trigger)
    pump(application, 1.0)
    data["after_ctrl_dot"] = snapshot(window, read, sid)

    data["emit_accepted"] = [source.emit() for _ in range(3)]
    pump(application, 0.5)
    data["after_emit"] = snapshot(window, read, sid)

    data["close"] = act(application, window.close)
    pump(application, 1.0)
    data["after_close"] = snapshot(window, read, sid)

    data["tick"] = act(application, window._tick)
    data["after_tick"] = snapshot(window, read, sid)

    data["suspend"] = act(application, lambda: window._power_event("suspend"))
    pump(application, 1.0)
    data["after_suspend"] = snapshot(window, read, sid)
    data["hook_total"] = list(hook_errors)

    data["rescue"] = rescue_and_close(application, window, library)
    record("Q6-STOP", data)

    after = data["after_fail_1_5s"]
    assert data["fired"], "injection did not fire at operation start"
    assert not after["busy"], data
    assert data["after_stop_again"]["session_state"] != "RECORDING" or data["after_ctrl_dot"][
        "session_state"
    ] != "RECORDING", data
    assert data["after_close"]["closing"] or not data["after_close"]["visible"], data


# --- Q6-CLOSE -----------------------------------------------------------------------------


def test_q6_close_transient_read_failure(
    application: QApplication,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    hook_errors: list[str],
    capfd: pytest.CaptureFixture[str],
) -> None:
    source = Source()
    window, library = open_recording(application, tmp_path / "library", source)
    sid = window.recorder.session_id
    inject = OneShotReadFailure(library, monkeypatch)
    inject.window = window
    read = inject.original
    data: dict[str, Any] = {"session": sid, "before": snapshot(window, read, sid)}
    capfd.readouterr()

    inject.armed = True
    data["close"] = act(application, window.close)
    data["fired"] = list(inject.fired)
    data["hook_after_close"] = list(hook_errors)
    data["stderr_tail"] = capfd.readouterr().err[-400:]
    pump(application, 1.5)
    data["after_fail_1_5s"] = snapshot(window, read, sid)

    data["stop_click"] = act(application, window.stop_button.click)
    data["ctrl_dot"] = act(application, stop_action(window).trigger)
    pump(application, 1.0)
    data["after_stop_attempts"] = snapshot(window, read, sid)

    data["close_again"] = act(application, window.close)
    pump(application, 1.0)
    data["after_close_again"] = snapshot(window, read, sid)

    data["emit_accepted"] = [source.emit() for _ in range(3)]
    data["tick"] = act(application, window._tick)
    data["suspend"] = act(application, lambda: window._power_event("suspend"))
    pump(application, 1.0)
    data["after_emit_tick_suspend"] = snapshot(window, read, sid)
    data["hook_total"] = list(hook_errors)

    data["rescue"] = rescue_and_close(application, window, library)
    record("Q6-CLOSE", data)

    assert data["fired"], "injection did not fire at operation start"
    assert not data["after_fail_1_5s"]["busy"], data
    assert data["after_close_again"]["closing"] or not data["after_close_again"]["visible"], data


# --- REAL-IDLE: no injection, real deletion-journal residue -----------------------------------


def test_real_tmp_residue_after_a_recording_blocks_close(
    application: QApplication,
    tmp_path: Path,
    hook_errors: list[str],
    capfd: pytest.CaptureFixture[str],
) -> None:
    source = Source()
    root = tmp_path / "library"
    window, library = open_recording(application, root, source)
    sid = window.recorder.session_id
    window.stop_recording()
    assert wait(application, lambda: not window.busy)
    read = library.get_session
    data: dict[str, Any] = {
        "session": sid,
        "journal_exists": (root / "deletion-journal").is_dir(),
        "before": snapshot(window, read, sid),
    }
    residue = root / "deletion-journal" / ".tmp-obs1"
    residue.write_bytes(b"{")
    capfd.readouterr()

    data["close"] = act(application, window.close)
    data["hook_after_close"] = list(hook_errors)
    data["stderr_tail"] = capfd.readouterr().err[-400:]
    pump(application, 1.5)
    data["after_close"] = snapshot(window, read, sid)

    residue.unlink()  # 손상 해소: 이제 읽기는 성공해야 한다
    data["read_after_heal"] = state_of(library, read, sid)
    pump(application, 1.0)
    data["close_after_heal"] = act(application, window.close)
    pump(application, 1.0)
    data["after_close_after_heal"] = snapshot(window, read, sid)
    data["hook_total"] = list(hook_errors)

    data["rescue"] = rescue_and_close(application, window, library)
    record("REAL-IDLE", data)

    assert not data["after_close"]["busy"], data
    assert data["after_close_after_heal"]["closing"] or not data["after_close_after_heal"][
        "visible"
    ], data


# --- REAL-REC: recording + real residue ---------------------------------------------------


def test_real_tmp_residue_while_recording_blocks_stop(
    application: QApplication,
    tmp_path: Path,
    hook_errors: list[str],
    capfd: pytest.CaptureFixture[str],
) -> None:
    source = Source()
    root = tmp_path / "library"
    window, library = open_recording(application, root, source)
    sid = window.recorder.session_id
    read = library.get_session
    data: dict[str, Any] = {"session": sid, "before": snapshot(window, read, sid)}
    residue = root / "deletion-journal" / ".tmp-obs1"
    residue.write_bytes(b"{")
    capfd.readouterr()

    data["stop_click"] = act(application, window.stop_button.click)
    data["hook_after_stop"] = list(hook_errors)
    data["stderr_tail"] = capfd.readouterr().err[-400:]
    pump(application, 1.5)
    data["after_stop"] = snapshot(window, read, sid)

    data["emit_accepted"] = [source.emit() for _ in range(3)]
    pump(application, 1.5)
    data["after_emit_with_residue"] = snapshot(window, read, sid)

    residue.unlink()
    pump(application, 0.5)
    data["after_heal"] = snapshot(window, read, sid)
    data["stop_after_heal"] = act(application, window.stop_button.click)
    data["close_after_heal"] = act(application, window.close)
    pump(application, 1.0)
    data["after_heal_attempts"] = snapshot(window, read, sid)
    data["hook_total"] = list(hook_errors)

    data["rescue"] = rescue_and_close(application, window, library)
    record("REAL-REC", data)

    assert not data["after_stop"]["busy"], data
    assert data["after_heal_attempts"]["session_state"] != "RECORDING" or data[
        "after_heal_attempts"
    ]["closing"], data
