"""GS-P01c: the result area (``operation_status``) and the shared warning slot.

Case space: docs/testing/gs-p01c-warning-slot-cases.md section 5, 70 rows (O1 35, LT 8,
G05 12, S1 15). Expected values are the hand literals of its section 4 and of
research/rows.md section 2; no product helper, ``_REFUSALS``, ``_DELETION_REASONS`` or
``Task.SAFE_CODES`` builds one. Every row opens its own Library and window, asserts the
deletion-history receipt before acting (LT-07/LT-08: before the power event) and observes
right after the completion and after the next ``_tick()`` (C-O9). Ticks are driven by the
test except in GSP01C-O1-K4-A2-F2, which keeps the real 250 ms timer (U22).

Alert states: A1 is the one-off ``device_alert`` of the G05 tests, A2 is a real
``DesktopRecorder`` health event from the source callback that every tick re-asserts (U6/U7),
A3 is A1 overwritten by the out-of-scope immediate notice (U8). Faults are a wrapper on the
window's ``library.delete_session`` that raises after the real call recorded the intent, a
test removal lock (Blocker), a ``pending_deletions`` fault switch (U13), a source whose stop is
never acknowledged and an inventory inspection refusal. No device, model or network.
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
import shiboken6
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

from recoryn.app.desktop import DesktopRecorder
from recoryn.app.recording import RecordingError, RecordingService
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.storage import Library
from recoryn.storage import library as library_module
from recoryn.ui.main import MainWindow
from tests.unit.test_pending_deletions import (
    SID,
    build_template,
    clone,
    deleted_row,
    journal_generation,
    media,
)
from tests.unit.test_pending_deletions import sealed as bundle

pytestmark = pytest.mark.ui

# --- hand literals (research/rows.md section 2; BASE main.py wording) -----------------------

MIC = AudioFormat(48000, 1)
LOUD = b"\x00\x40"
READY = {"status": "READY", "code": ""}
# GSC-R1-02: the receipt a power event leaves until the history is audited again.
HISTORY_HELD = {"status": "UNAVAILABLE", "code": "DELETION_HISTORY_UNAVAILABLE"}
HISTORY_SUSPENDED = "삭제 이력 확인 보류 · 절전 알림"
CANARY = "GSP01C-CANARY-7f3a"  # U11
SECRET = "Authorization: Bearer sk-secret-canary " + CANARY  # the F1 message (rows + U11)
CANARY_MARKS = (CANARY, "sk-secret-canary", "Authorization: Bearer")
GENERAL = "OPERATION_FAILED_MEDIA_PRESERVED"
ACK = "CAPTURE_ACK_PENDING"
ALERT_EVENT = {"event": "warning", "code": "GSP01_X"}
ALERT = "장치 상태: GSP01_X"
A3_NOTICE = "장치를 새로고침한 뒤 녹음할 마이크 또는 시스템 출력을 선택하세요."
DEVICES = "장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요."
STARTED = "AI 실패는 원본 저장을 중단시키지 않습니다."
REF_LIVE = "녹음 중인 세션은 정지 후 복구하거나 확정할 수 있습니다."
REF_INSP = (
    "검사할 수 없음: 해당 세션 폴더의 접근 권한과 저장 장치 연결을 확인한 뒤 새로고침하세요. "
    "복구·확정을 보류했습니다."
)
RECOVERED = "복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다."
RECOVER_NEXT = "다음 행동: 복구 검토 / 세션 확정 / 세션 삭제"
FINALIZED = (
    "세션을 확정했습니다. 내보내기와 전사를 요청할 수 있습니다. 중단·누락 구간은 복원되지 않습니다."
)
EXPORTED = "오디오 내보내기 완료: "  # + str(child), child = the base folder's only entry
DONE = "로컬 삭제를 완료했습니다."
DONE_NOTE = "로컬 원본·기록 삭제 완료 · 내보낸 사본은 남습니다."
PEND_ROW = (
    "삭제 대기 1건 · 원본 제거 보류 · 원본 파일 제거 실패. "
    "원본 제거나 기록 정리가 끝나지 않아 아직 삭제되지 않았습니다. "
    "종료 확인 후 ‘삭제 대기 재시도’를 선택하세요."
)
PEND_NOROW = "삭제 대기 · 원본 파일 제거 실패 · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."
UNCONF0 = (
    "삭제 이력 확인 불가 · 삭제 대기 목록을 확인하지 못해 재시도를 막았습니다. "
    "‘새로고침’으로 다시 확인하세요."
)
NOTFOUND = "세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다."
RT_DONE = "로컬 원본·기록 삭제 완료 1건 · 내보낸 사본·외부 백업은 남습니다."
REMOVAL_FAILED = "원본 파일 제거 실패"
SUSPEND = "절전 알림 · 캡처와 저장 종료 확인 중입니다."
RESUME = (
    "절전 복귀 · 자동 녹음 재개 없음. 종료 확인 후 재개를 직접 선택하세요. "
    "중단 구간은 복원되지 않습니다."
)
ACK_STATUS = "종료 확인 대기 · 다시 시도해 확인 필요"  # the K3 indicator (U9, UI-STATUS-WORDING)
RESULT_NAME = "작업 결과"  # U1
SENTINEL = "GSP01C sentinel"
LIVE, REC, FIN, INSP = "live", "rec", "fin", "insp"  # S1 session ids
MIC_ITEMS = ["사용 안 함", "GSP01C mic (기본)"]
SYSTEM_ITEMS = ["사용 안 함", "GSP01C speaker"]

# The fault class F (O1 r1 section 3.5) and the hand code tables (rows.md section 2).
ERRORS: dict[str, Callable[[], Exception]] = {
    "F1": lambda: RuntimeError(SECRET),
    "F2": lambda: RecordingError(ACK),
    "F3": lambda: ValidationError("DELETION_HISTORY_UNAVAILABLE"),
    "F4": lambda: StateConflict("DELETE_HISTORY_CONFLICT"),
}
K4_CODES = {"F1": GENERAL, "F2": ACK, "F3": GENERAL, "F4": GENERAL}  # the common Task path
K1_CODES = {  # the deletion path (GD-09a alpha-M)
    "F1": GENERAL,
    "F2": ACK,
    "F3": "DELETION_HISTORY_UNAVAILABLE",
    "F4": "DELETE_HISTORY_CONFLICT",
}


def fail_text(code: str) -> str:
    """UI-STATUS-WORDING §1.3 (hand literals): the two retry codes have their own text."""
    if code == "WRITER_ACK_PENDING":
        return "종료 확인이 늦어지고 있습니다 · 잠시 뒤 다시 시도하세요. (WRITER_ACK_PENDING)"
    if code == "CAPTURE_ACK_PENDING":
        return "장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. (CAPTURE_ACK_PENDING)"
    return "작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요."


# --- the 70 rows -------------------------------------------------------------------------------

ALERTS = ("A0", "A1", "A2", "A3")
K4_ROWS = [(a, f) for a in ALERTS for f in ("F1", "F2", "F3", "F4")]
K4_IDS = [f"GSP01C-O1-K4-{a}-{f}" for a, f in K4_ROWS]
REAL_TIMER = ("A2", "F2")  # U22: the one real-timer row
K1_ROWS = [(a, f) for a in ALERTS for f in ("F1", "F3", "F4")]
K1_IDS = [f"GSP01C-O1-K1-{a}-{f}" for a, f in K1_ROWS]
K1F2_ROWS = ["A0", "A1"]
K1F2_IDS = [f"GSP01C-O1-K1-{a}-F2" for a in K1F2_ROWS]
K3_ROWS = ["A0", "A1", "A2"]
K3_IDS = [f"GSP01C-O1-K3-{a}-F2" for a in K3_ROWS]
K2_ROWS = ["A0", "A1"]
K2_IDS = [f"GSP01C-O1-K2-{a}-F2" for a in K2_ROWS]
LT_IDS = {
    1: "GSP01C-LT-01-fail-then-next-op-running",
    2: "GSP01C-LT-02-fail-then-silent-success",
    3: "GSP01C-LT-03-fail-then-result-success",
    4: "GSP01C-LT-04-fail-then-fail",
    5: "GSP01C-LT-05-result-survives-ticks",
    6: "GSP01C-LT-06-sync-refusal-replaces",
    7: "GSP01C-LT-07-power-chain",
    8: "GSP01C-LT-08-out-of-scope-untouched",
}
G05_ROWS = [
    (a, kind) for a in ("A0", "A1") for kind in ("DONE", "PENDING-ROW", "PENDING-NOROW", "NOTFOUND")
]
G05_IDS = [f"GSP01C-G05-{a}-{kind}" for a, kind in G05_ROWS]
RETRY_ROWS = [(a, kind) for a in ("A0", "A1") for kind in ("RT-DONE", "RT-FAIL")]
RETRY_IDS = [f"GSP01C-G05-{a}-{kind}" for a, kind in RETRY_ROWS]
DEVICES_IDS = ["GSP01C-S1-DEVICES-A0", "GSP01C-S1-DEVICES-A1"]
STARTED_ROWS = ["A0", "A1", "A2"]
STARTED_IDS = [f"GSP01C-S1-STARTED-{a}" for a in STARTED_ROWS]
REFUSAL_IDS = ["GSP01C-S1-REFUSAL-A0", "GSP01C-S1-REFUSAL-A1"]
SYNC_IDS = ["GSP01C-S1-REFUSAL-SYNC-A0", "GSP01C-S1-REFUSAL-SYNC-A1"]
RECOVERED_IDS = ["GSP01C-S1-RECOVERED-A0", "GSP01C-S1-RECOVERED-A1"]
FINALIZED_IDS = ["GSP01C-S1-FINALIZED-A0", "GSP01C-S1-FINALIZED-A1"]
EXPORTED_IDS = ["GSP01C-S1-EXPORTED-A0", "GSP01C-S1-EXPORTED-A1"]
TWO = ["A0", "A1"]

CASE_IDS = [
    *K4_IDS,
    *K1_IDS,
    *K1F2_IDS,
    *K3_IDS,
    *K2_IDS,
    *LT_IDS.values(),
    *G05_IDS,
    *RETRY_IDS,
    "GSP01C-S1-DEVICES-A0",
    "GSP01C-S1-DEVICES-A1",
    "GSP01C-S1-STARTED-A0",
    "GSP01C-S1-STARTED-A1",
    *REFUSAL_IDS,
    *SYNC_IDS,
    *RECOVERED_IDS,
    *FINALIZED_IDS,
    *EXPORTED_IDS,
    "GSP01C-S1-STARTED-A2",
]
assert len(CASE_IDS) == 70 and len(set(CASE_IDS)) == 70  # the declared denominator
PARAM_IDS = [
    *K4_IDS,
    *K1_IDS,
    *K1F2_IDS,
    *K3_IDS,
    *K2_IDS,
    *LT_IDS.values(),
    *G05_IDS,
    *RETRY_IDS,
    *DEVICES_IDS,
    *STARTED_IDS,
    *REFUSAL_IDS,
    *SYNC_IDS,
    *RECOVERED_IDS,
    *FINALIZED_IDS,
    *EXPORTED_IDS,
]
assert sorted(PARAM_IDS) == sorted(CASE_IDS)  # every row is collected exactly once


# --- fixtures and helpers ---------------------------------------------------------------------


@pytest.fixture(scope="module")
def application() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build_template(tmp_path_factory.mktemp("gsp01c-template") / "library")


@pytest.fixture(autouse=True)
def fake_devices(monkeypatch: pytest.MonkeyPatch) -> None:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: MIC  # type: ignore[attr-defined]
    devices.list_devices = lambda: [  # type: ignore[attr-defined]
        types.SimpleNamespace(flow="capture", name="GSP01C mic", default=True, device_id="gm"),
        types.SimpleNamespace(flow="render", name="GSP01C speaker", default=False, device_id="gs"),
    ]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)


@pytest.fixture
def reported(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Exceptions that left a Qt slot (PySide6 hands them to sys.excepthook)."""
    seen: list[str] = []
    monkeypatch.setattr(sys, "excepthook", lambda kind, value, tb: seen.append(repr(value)))
    return seen


def wait(application: QApplication, predicate: Callable[[], bool], timeout: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.002)
    application.processEvents()
    return predicate()


def idle(window: MainWindow) -> bool:
    return bool(window._closing) or not (
        window.busy
        or window._inventory_loading
        or window._pending_loading
        or window._history_tasks
        or window._inventory_tasks
        or window._pending_tasks
        or getattr(window, "_selection_tasks", None)
        or getattr(window, "_selection_requested", None) is not None
    )


def seen(window: MainWindow) -> dict[str, Any]:
    """What a failing wait reports."""
    return {
        "busy": window.busy,
        "inventory_loading": window._inventory_loading,
        "pending_loading": window._pending_loading,
        "closing": window._closing,
        "warning": window.warning.text(),
        "mode": window.recorder.capture_progress().control_mode,
    }


def settle(application: QApplication, window: MainWindow) -> None:
    assert wait(application, lambda: idle(window)), seen(window)


class Expect:
    """Soft checks: a row reports every expectation it misses, not only the first one."""

    def __init__(self) -> None:
        self.missed: list[str] = []

    def equal(self, label: str, actual: Any, expected: Any) -> None:
        if actual != expected:
            self.missed.append(f"{label}: {actual!r} != {expected!r}")

    def true(self, label: str, condition: Any, detail: Any = "") -> None:
        if not condition:
            self.missed.append(f"{label}: {detail!r}")

    def done(self) -> None:
        assert not self.missed, "\n".join(self.missed)


class Source:
    """A device-free capture source: blocks only when emitted, stop ack on demand."""

    def __init__(self, fmt: AudioFormat) -> None:
        self.format = fmt
        self.running = False
        self.stop_pending = False
        self.stop_calls = 0
        self.identity: tuple[str, str, str] | None = None
        self.submit: Callable[[Any], bool] | None = None
        self.on_health: Callable[[dict[str, Any]], None] | None = None
        self.sequence = 0

    def start(self, session: str, track: str, epoch: str, submit: Any, on_health: Any) -> Any:
        self.running = True
        self.identity = (session, track, epoch)
        self.submit, self.on_health = submit, on_health
        return self.format

    def emit(self, frames: int = 48) -> bool:
        assert self.identity is not None and self.submit is not None
        now = time.monotonic_ns()
        payload = LOUD * frames * self.format.channels
        block = PCMBlock(*self.identity, self.sequence, self.format, frames, payload, now, now)
        self.sequence += 1
        return bool(self.submit(block))

    def health(self, event: dict[str, Any]) -> None:
        assert self.on_health is not None
        self.on_health(event)  # the recorder's real health callback

    def stop(self, timeout: float = 5.0) -> None:
        self.stop_calls += 1
        if self.stop_pending:
            raise RecordingError("STOP_TIMEOUT")
        self.running = False


class Devices:
    """The recorder's source factory; every source it opened is kept."""

    def __init__(self) -> None:
        self.sources: list[Source] = []

    def __call__(self, device_id: str, loopback: bool) -> Source:
        source = Source(MIC)
        self.sources.append(source)
        return source

    @property
    def mic(self) -> Source:
        return self.sources[-1]


class Blocker:
    """Test-owned removal lock per session folder, with a call count (G05 UI)."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.locked: set[str] = set()
        self.calls = 0
        self.original = library_module.remove_tree
        monkeypatch.setattr(library_module, "remove_tree", self)

    def __call__(self, path: Path) -> None:
        self.calls += 1
        if path.name in self.locked:
            raise PermissionError("GSP01C fixture: media locked")
        self.original(path)


class Rig:
    def __init__(self, root: Path, library: Library, window: MainWindow, devices: Devices) -> None:
        self.root, self.library, self.window, self.devices = root, library, window, devices

    @property
    def mic(self) -> Source:
        return self.devices.mic


class Rigs:
    """Owns every window, library, gate and fault switch a row opens; always releases them."""

    def __init__(self, application: QApplication, monkeypatch: pytest.MonkeyPatch) -> None:
        self.application = application
        self.monkeypatch = monkeypatch
        self.opened: list[Rig] = []
        self.gates: list[threading.Event] = []
        self.switches: list[Callable[[], None]] = []

    def open(
        self,
        root: Path,
        *,
        prepare: Callable[[Library], None] | None = None,
        recorder: Callable[[Library, DesktopRecorder], None] | None = None,
        timer: bool = False,
    ) -> Rig:
        library = Library(root)
        devices = Devices()
        try:
            if prepare is not None:
                prepare(library)
            controller = DesktopRecorder(library, devices)
            if recorder is not None:
                recorder(library, controller)
            window = MainWindow(library, recorder=controller)
        except BaseException:
            library.close()
            raise
        if not timer:
            window.timer.stop()  # every tick is driven by the test
        rig = Rig(root, library, window, devices)
        self.opened.append(rig)
        settle(self.application, window)
        return rig

    def gate(self) -> threading.Event:
        gate = threading.Event()
        self.gates.append(gate)
        return gate

    def release(self) -> None:
        for gate in self.gates:
            gate.set()
        for switch in self.switches:
            switch()
        for rig in self.opened:
            for source in rig.devices.sources:
                source.stop_pending = False
            window = rig.window
            if shiboken6.isValid(window):
                wait(self.application, lambda current=window: not current.busy, timeout=10)
                for _ in range(2):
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
            rig.library.close()


@pytest.fixture
def rigs(application: QApplication, monkeypatch: pytest.MonkeyPatch) -> Iterator[Rigs]:
    owner = Rigs(application, monkeypatch)
    try:
        yield owner
    finally:
        owner.release()


def receipt(rig: Rig) -> None:
    """RV-02: the row acts on a READY deletion-history receipt."""
    assert rig.library.deletion_history_status() == READY


def answer_yes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.StandardButton.Yes)


def select(window: MainWindow, session_id: str) -> None:
    for row in range(window.sessions.count()):
        item = window.sessions.item(row)
        if item.data(Qt.ItemDataRole.UserRole) == session_id:
            window.sessions.setCurrentItem(item)
            return
    raise AssertionError(f"{session_id} is not listed")


def listed(window: MainWindow) -> list[str]:
    return sorted(
        str(window.sessions.item(row).data(Qt.ItemDataRole.UserRole))
        for row in range(window.sessions.count())
    )


def stored(window: MainWindow) -> list[str]:
    return sorted(session.session_id for session in window.library.list_sessions())


def ui_pending(window: MainWindow) -> list[str]:
    return sorted(
        str(window.pending_list.item(row).data(Qt.ItemDataRole.UserRole))
        for row in range(window.pending_list.count())
    )


def stored_pending(window: MainWindow) -> list[str]:
    return sorted(str(row["session_id"]) for row in window.library.pending_deletions())


def area(window: MainWindow) -> str | None:
    label = getattr(window, "operation_status", None)
    return None if label is None else label.text()


def named(expect: Expect, window: MainWindow) -> None:
    """C-O1/U1: the dedicated result area exists under its accessible name."""
    label = getattr(window, "operation_status", None)
    if label is None:
        expect.missed.append("결과 영역 없음: MainWindow.operation_status 위젯이 없다")
    else:
        expect.equal("result area accessible name", label.accessibleName(), RESULT_NAME)


def look(expect: Expect, window: MainWindow, when: str, result: str, warning: str) -> None:
    """One observation: the result area and the warning slot."""
    if getattr(window, "operation_status", None) is None:
        expect.missed.append(f"{when} result area: 결과 영역 없음 (expected {result!r})")
    else:
        expect.equal(f"{when} result area", area(window), result)
    expect.equal(f"{when} warning", window.warning.text(), warning)


def exposed(window: MainWindow) -> list[str]:
    """U11: where a canary part shows."""
    texts = {
        "warning": window.warning.text(),
        "operation_status": area(window) or "",
        "deletion_status": window.deletion_status.text(),
        "pending_detail": window.pending_detail.text(),
        "details": window.details.toPlainText(),
        "indicator": window.indicator.text(),
        "recovery_status": window.recovery_status.text(),
        "history_status": window.history_status.text(),
        **{
            f"pending_list[{row}]": window.pending_list.item(row).text()
            for row in range(window.pending_list.count())
        },
    }
    return [
        f"{name}: {mark}" for name, text in texts.items() for mark in CANARY_MARKS if mark in text
    ]


def start(application: QApplication, rig: Rig) -> None:
    """A real window start on the device-free source (STARTED writes the slot itself)."""
    window = rig.window
    window.microphone.addItem("GSP01C fake mic", "gsp01c-fake-mic")
    window.microphone.setCurrentIndex(window.microphone.count() - 1)
    window.start_recording()
    settle(application, window)
    assert window.recorder.capture_progress().control_mode == "ACTIVE", seen(window)


def stop(application: QApplication, rig: Rig) -> None:
    window = rig.window
    session = window.recorder.session_id
    window.stop_recording()
    settle(application, window)
    assert window.library.get_session(session).state == SessionState.FINALIZED, seen(window)


def alert_once(window: MainWindow, monkeypatch: pytest.MonkeyPatch) -> None:
    """A1: a one-off device alert (G05 ``device_alert``); later ticks do not re-assert it."""
    events = [({}, [{"code": "GSP01_X"}])]
    original = window.recorder.observations

    def observations() -> Any:
        return events.pop() if events else original()

    monkeypatch.setattr(window.recorder, "observations", observations)
    window._tick()
    assert window.warning.text() == ALERT


def alert_reasserted(application: QApplication, rig: Rig, *, keep: bool = False) -> None:
    """A2: the source's health callback stores a warning event; every tick re-asserts it."""
    window = rig.window
    start(application, rig)
    rig.mic.health(dict(ALERT_EVENT))
    if not keep:
        stop(application, rig)  # the event stays until the next start clears it
    window._tick()
    assert window.warning.text() == ALERT
    assert window.recorder.observations()[1][-1]["code"] == "GSP01_X"


def alert_stale(window: MainWindow, monkeypatch: pytest.MonkeyPatch) -> None:
    """A3: the alert text stays recorded, but the immediate notice replaced it on screen."""
    alert_once(window, monkeypatch)
    window.start_recording()  # no device selected: the out-of-scope notice (C-O8)
    assert window._alert_text == ALERT and window.warning.text() == A3_NOTICE


def arrange(application: QApplication, rig: Rig, monkeypatch: pytest.MonkeyPatch, a: str) -> None:
    window = rig.window
    if a == "A0":
        assert window._alert_text is None
    elif a == "A1":
        alert_once(window, monkeypatch)
    elif a == "A2":
        alert_reasserted(application, rig)
    else:
        alert_stale(window, monkeypatch)


def shown(a: str, text: str) -> str:
    """The warning a completed result leaves: an alert on screen (A1, A2) keeps the slot."""
    return ALERT if a in ("A1", "A2") else text


class DeleteFault:
    """The window's ``library.delete_session``: the real call records the intent, then raises."""

    def __init__(
        self, library: Library, monkeypatch: pytest.MonkeyPatch, error: Callable[[], Exception]
    ) -> None:
        self.original = library.delete_session
        self.error = error
        self.results: list[dict[str, Any]] = []
        monkeypatch.setattr(library, "delete_session", self)

    def __call__(self, session_id: str) -> dict[str, Any]:
        self.results.append(self.original(session_id))
        raise self.error()


class PendingFault:
    """U13 fixture 1-b: the pending observation fails until the switch is turned off."""

    def __init__(self, library: Library, monkeypatch: pytest.MonkeyPatch) -> None:
        self.original = library.pending_deletions
        self.lock = threading.Lock()
        self.on = True
        self.calls = 0
        monkeypatch.setattr(library, "pending_deletions", self)

    def __call__(self) -> list[dict[str, Any]]:
        with self.lock:
            self.calls += 1
            on = self.on
        if on:
            raise ValidationError("DELETION_HISTORY_UNAVAILABLE")
        return self.original()

    def off(self) -> None:
        with self.lock:
            self.on = False


def pend_offline(root: Path, blocker: Blocker) -> None:
    """A stored DELETE_PENDING row before the window opens (G05 ``pend_offline``)."""
    with Library(root) as library:
        blocker.locked.add(SID)
        assert library.delete_session(SID)["reason"] == "MEDIA_REMOVAL_FAILED"


def interrupted(library: Library, session: str) -> None:
    library.create_session(session)
    library.transition(session, SessionState.RECORDING, 0)
    library.register_chunk(bundle(library.root, session, session + "-c1", (0, 1)))
    library.transition(session, SessionState.INTERRUPTED, 1)


def finalized(library: Library, session: str) -> None:
    library.create_session(session)
    library.transition(session, SessionState.RECORDING, 0)
    library.register_chunk(bundle(library.root, session, session + "-c1", (0, 1)))
    library.transition(session, SessionState.FINALIZING, 1)
    library.finalize_session(session)


def uninspectable(monkeypatch: pytest.MonkeyPatch) -> Callable[[Library], None]:
    """An unfinished session whose folder inspection is refused (INSPECTION_UNAVAILABLE)."""

    def prepare(library: Library) -> None:
        interrupted(library, INSP)
        original = Library._inspect_media_path

        def inspect(path: Path) -> None:
            if INSP in path.parts:
                raise PermissionError("GSP01C fixture: folder inspection refused")
            original(path)

        monkeypatch.setattr(library, "_inspect_media_path", inspect)

    return prepare


def live_writer(library: Library, recorder: DesktopRecorder) -> None:
    """A live in-process writer (G04-U7): its session refuses recovery."""
    service = RecordingService(library, {"mic": MIC}, session_id=LIVE, chunk_frames=96_000)
    recorder.recording = service
    service.start()


def export_to(monkeypatch: pytest.MonkeyPatch, base: Path) -> None:
    base.mkdir()
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *args: str(base))


def k1_facts(window: MainWindow) -> dict[str, Any]:
    """C-O3/U20: the screen after the re-query, beside the storage truth read directly."""
    return {
        "ui pending": ui_pending(window),
        "ui pending cache": sorted(window._pending_deletions),
        "storage pending": stored_pending(window),
        "ui sessions": listed(window),
        "storage sessions": stored(window),
        "retry all": window.retry_all_button.isEnabled(),
        "retry selected": window.retry_delete_button.isEnabled(),
        "pending row selected": window.pending_list.currentItem() is not None,
        "deletion_status": window.deletion_status.text(),
    }


# --- O1: one operation failure, its code and where it shows ----------------------------------


@pytest.mark.parametrize(("a", "f"), K4_ROWS, ids=K4_IDS)
def test_o1_direct_operation_failure_is_kept_in_the_result_area(
    a: str,
    f: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """K4: ``window.operation(fail)``; the A x F display rule (C-O1, C-O2, C-O9)."""
    real = (a, f) == REAL_TIMER
    rig = rigs.open(tmp_path / "library", timer=real)
    window = rig.window
    expect = Expect()
    calls: list[int] = []
    text = fail_text(K4_CODES[f])
    if real:
        start(application, rig)
        rig.mic.health(dict(ALERT_EVENT))
        stop(application, rig)
        assert wait(application, lambda: window.warning.text() == ALERT), seen(window)
        receipt(rig)
        go = rigs.gate()
        first: list[tuple[str | None, str]] = []

        def held_fail() -> None:
            calls.append(threading.get_ident())
            if not go.wait(15):
                raise TimeoutError("GSP01C gate was never released")
            raise ERRORS[f]()

        window.operation(held_fail)
        [task] = list(window._tasks)
        # Connected after the window's own failure slot: it runs right after it, before
        # any later timer event (observation 1 is "right after the completion").
        task.signals.failed.connect(
            lambda code: first.append((area(window), window.warning.text()))
        )
        go.set()
        assert wait(application, lambda: bool(first) and not window.busy), seen(window)
        named(expect, window)
        if getattr(window, "operation_status", None) is None:
            expect.missed.append(f"1 result area: 결과 영역 없음 (expected {text!r})")
        else:
            expect.equal("1 result area", first[0][0], text)
        expect.equal("1 warning", first[0][1], ALERT)
        window.captured.setText(SENTINEL)  # rewritten only by a real tick
        assert wait(application, lambda: window.captured.text() != SENTINEL), seen(window)
        look(expect, window, "2 (real 250 ms tick)", text, ALERT)
    else:
        arrange(application, rig, monkeypatch, a)
        receipt(rig)

        def fail() -> None:
            calls.append(threading.get_ident())
            raise ERRORS[f]()

        window.operation(fail)
        settle(application, window)
        named(expect, window)
        look(expect, window, "1", text, shown(a, text))
        window._tick()
        look(expect, window, "2 after tick", text, shown(a, text))
    expect.true("injection point reached", len(calls) >= 1, calls)
    if f == "F1":
        expect.equal("canary exposure", exposed(window), [])
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize(("a", "f"), K1_ROWS, ids=K1_IDS)
def test_o1_refused_delete_after_its_intent_is_shown_and_requeried(
    a: str,
    f: str,
    application: QApplication,
    rigs: Rigs,
    template: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """K1 F1/F3/F4: the delete raises after recording its intent (C-O3, C-O4, C-O4b)."""
    blocker = Blocker(monkeypatch)
    blocker.locked.add(SID)
    rig = rigs.open(clone(template, tmp_path / "library"))
    window = rig.window
    arrange(application, rig, monkeypatch, a)
    select(window, SID)
    settle(application, window)
    answer_yes(monkeypatch)
    receipt(rig)
    fault = DeleteFault(window.library, monkeypatch, ERRORS[f])
    window.delete_selected()
    settle(application, window)
    assert [(r["state"], r["reason"]) for r in fault.results] == [
        ("DELETE_PENDING", "MEDIA_REMOVAL_FAILED")
    ]  # the injection point was reached once, after the intent
    expect = Expect()
    text = fail_text(K1_CODES[f])
    named(expect, window)
    look(expect, window, "1", text, shown(a, text))
    before = k1_facts(window)
    window._tick()
    look(expect, window, "2 after tick", text, shown(a, text))
    after = k1_facts(window)
    for when, facts in (("1", before), ("2", after)):
        expect.equal(f"{when} ui pending == storage", facts["ui pending"], facts["storage pending"])
        expect.equal(f"{when} storage pending", facts["storage pending"], [SID])
        # U20 (GSC-R1-01): the pending area names the stored count and asks for a retry; the
        # rest of its wording (G05 RETRY_REQUIRED) is not pinned here.
        status = facts["deletion_status"]
        count = f"삭제 대기 {len(facts['storage pending'])}건"
        expect.true(f"{when} deletion_status names the stored count", count in status, status)
        expect.true(f"{when} deletion_status asks for a retry", "재시도 필요" in status, status)
        expect.equal(f"{when} ui pending cache", facts["ui pending cache"], [SID])
        expect.equal(
            f"{when} ui sessions == storage", facts["ui sessions"], facts["storage sessions"]
        )
        expect.true(f"{when} intent hidden from the list", SID not in facts["ui sessions"], facts)
        expect.equal(f"{when} retry all enabled", facts["retry all"], True)
        expect.equal(
            f"{when} retry selected follows the row",
            facts["retry selected"],
            facts["pending row selected"],
        )
        expect.equal(f"{when} retry selected enabled", facts["retry selected"], True)
    expect.equal("facts unchanged by the tick", after, before)
    if f == "F1":
        expect.equal("canary exposure", exposed(window), [])
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", K1F2_ROWS, ids=K1F2_IDS)
def test_o1_unacknowledged_capture_refuses_the_delete_before_any_intent(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """K1 F2: the recording's source never acknowledges stop; nothing is recorded."""
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    start(application, rig)
    source = rig.mic
    assert source.emit()
    window.refresh_sessions()
    settle(application, window)
    session = window.recorder.session_id
    assert session is not None
    select(window, session)
    settle(application, window)
    arrange(application, rig, monkeypatch, a)
    answer_yes(monkeypatch)
    receipt(rig)
    old = window.recorder.recording
    source.stop_pending = True
    stops = source.stop_calls
    window.delete_selected()
    settle(application, window)
    assert source.stop_calls > stops  # the injection point was reached
    expect = Expect()
    text = fail_text(ACK)
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, text, shown(a, text))
        expect.equal(
            f"{when} stored state",
            window.library.get_session(session).state,
            SessionState.RECORDING,
        )
        expect.true(f"{when} recording kept", window.recorder.recording is old)
        expect.true(f"{when} source still running", source.running)
        expect.equal(f"{when} storage pending", stored_pending(window), [])
        expect.equal(f"{when} ui pending", ui_pending(window), [])
        expect.equal(f"{when} ui pending cache", window._pending_deletions, {})
        expect.equal(f"{when} ui sessions == storage", listed(window), stored(window))
        expect.true(f"{when} session listed", session in listed(window), listed(window))
        expect.true(f"{when} window not closing", not window._closing)
        expect.equal(f"{when} deletion_status", window.deletion_status.text(), "")
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", K3_ROWS, ids=K3_IDS)
def test_o1_unacknowledged_stop_releases_the_request_and_shows_the_failure(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """K3 (U9): ``stop_recording`` fails with CAPTURE_ACK_PENDING."""
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    if a == "A2":
        alert_reasserted(application, rig, keep=True)
    else:
        start(application, rig)
        arrange(application, rig, monkeypatch, a)
    receipt(rig)
    source = rig.mic
    source.stop_pending = True
    stops = source.stop_calls
    window.stop_recording()
    settle(application, window)
    assert source.stop_calls > stops  # the injection point was reached
    expect = Expect()
    text = fail_text(ACK)
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, text, shown(a, text))
        expect.true(f"{when} capture request released", window._capture_request is None)
        expect.equal(f"{when} indicator", window.indicator.text(), ACK_STATUS)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", K2_ROWS, ids=K2_IDS)
def test_o1_unacknowledged_close_keeps_the_failure_and_stops_polling(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """K2 (U10): the shutdown's ``recorder.close()`` raises CAPTURE_ACK_PENDING."""
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    start(application, rig)
    arrange(application, rig, monkeypatch, a)
    receipt(rig)
    source = rig.mic
    source.stop_pending = True
    stops = source.stop_calls
    window.close()
    settle(application, window)
    assert source.stop_calls > stops  # the injection point was reached
    expect = Expect()
    text = fail_text(ACK)
    named(expect, window)
    look(expect, window, "1", text, shown(a, text))
    expect.true("1 not closed", not window._closing)
    expect.true("1 close still requested", window._closing_requested is True)
    if a == "A0":
        expect.true("1 regression: ACK_PENDING shown", "ACK_PENDING" in window.warning.text())
    polled: list[int] = []
    current = window.recorder.observations

    def observations() -> Any:
        polled.append(1)
        return current()

    monkeypatch.setattr(window.recorder, "observations", observations)
    generations = (window._inventory_generation, window._pending_generation)
    window._tick()
    look(expect, window, "2 after tick", text, shown(a, text))
    expect.true("2 not closed", not window._closing)
    expect.true("2 close still requested", window._closing_requested is True)
    expect.equal(
        "2 no re-query", (window._inventory_generation, window._pending_generation), generations
    )
    expect.equal("2 no alert poll", polled, [])
    expect.equal("excepthook", reported, [])
    expect.done()


# --- LT: the result area keeps the last completed operation's result (LT-B) -----------------


def fail_once(application: QApplication, window: MainWindow, f: str) -> None:
    def fail() -> None:
        raise ERRORS[f]()

    window.operation(fail)
    settle(application, window)


@pytest.mark.parametrize("row", [1], ids=[LT_IDS[1]])
def test_lt01_a_running_operation_keeps_the_previous_failure(
    row: int, application: QApplication, rigs: Rigs, tmp_path: Path, reported: list[str]
) -> None:
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    receipt(rig)
    fail_once(application, window, "F2")
    text = fail_text(ACK)
    entered, release = rigs.gate(), rigs.gate()

    def held() -> None:
        entered.set()
        if not release.wait(15):
            raise TimeoutError("GSP01C gate was never released")

    window.operation(held)
    assert wait(application, entered.is_set), seen(window)
    expect = Expect()
    named(expect, window)
    look(expect, window, "1 held running", text, text)
    expect.true("1 busy", window.busy is True)
    window._tick()
    look(expect, window, "2 held running, after tick", text, text)
    expect.true("2 busy", window.busy is True)
    release.set()
    settle(application, window)
    look(expect, window, "3 held completed (LT-B)", "", text)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("row", [2], ids=[LT_IDS[2]])
def test_lt02_a_silent_success_clears_the_result_area(
    row: int, application: QApplication, rigs: Rigs, tmp_path: Path, reported: list[str]
) -> None:
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    receipt(rig)
    fail_once(application, window, "F2")
    window.operation(lambda: None)
    settle(application, window)
    expect = Expect()
    named(expect, window)
    look(expect, window, "1", "", fail_text(ACK))
    window._tick()
    look(expect, window, "2 after tick", "", fail_text(ACK))
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("row", [3], ids=[LT_IDS[3]])
def test_lt03_a_result_success_replaces_the_failure(
    row: int,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    start(application, rig)
    source = rig.mic
    assert source.emit()
    session = window.recorder.session_id
    assert session is not None
    select(window, session)
    settle(application, window)
    answer_yes(monkeypatch)
    receipt(rig)
    expect = Expect()
    named(expect, window)
    source.stop_pending = True
    window.delete_selected()
    settle(application, window)
    look(expect, window, "0 first delete refused", fail_text(ACK), fail_text(ACK))
    window._tick()
    source.stop_pending = False
    select(window, session)
    settle(application, window)
    window.delete_selected()
    settle(application, window)
    look(expect, window, "1 delete done", DONE, DONE)
    window._tick()
    look(expect, window, "2 after tick", DONE, DONE)
    expect.true("recording released", window.recorder.recording is None)
    expect.true("source stopped", not source.running)
    expect.equal("storage sessions", window.library.list_sessions(), [])
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("row", [4], ids=[LT_IDS[4]])
def test_lt04_a_second_failure_replaces_the_first(
    row: int, application: QApplication, rigs: Rigs, tmp_path: Path, reported: list[str]
) -> None:
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    receipt(rig)
    fail_once(application, window, "F2")
    fail_once(application, window, "F1")
    expect = Expect()
    named(expect, window)
    look(expect, window, "1", fail_text(GENERAL), fail_text(GENERAL))
    window._tick()
    look(expect, window, "2 after tick", fail_text(GENERAL), fail_text(GENERAL))
    expect.equal("canary exposure", exposed(window), [])
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("row", [5], ids=[LT_IDS[5]])
def test_lt05_a_result_survives_ticks_and_a_refresh_under_an_alert(
    row: int,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library", prepare=lambda library: finalized(library, FIN))
    window = rig.window
    alert_reasserted(application, rig)
    select(window, FIN)
    settle(application, window)
    base = tmp_path / "exports"
    export_to(monkeypatch, base)
    receipt(rig)
    window.export_selected()
    settle(application, window)
    children = list(base.iterdir())
    assert len(children) == 1, children
    text = EXPORTED + str(children[0])
    expect = Expect()
    named(expect, window)
    look(expect, window, "0 export done", text, ALERT)
    for index in range(1, 4):
        window._tick()
        look(expect, window, f"1 tick {index}", text, ALERT)
    window.refresh_sessions()
    settle(application, window)
    look(expect, window, "2 after refresh", text, ALERT)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("row", [6], ids=[LT_IDS[6]])
def test_lt06_a_synchronous_refusal_replaces_the_result(
    row: int,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library", prepare=uninspectable(monkeypatch))
    window = rig.window
    assert window._inventory[INSP]["inspection_error"] == "INSPECTION_UNAVAILABLE"
    receipt(rig)
    fail_once(application, window, "F2")
    select(window, INSP)
    settle(application, window)
    expect = Expect()
    named(expect, window)
    look(expect, window, "0 previous result", fail_text(ACK), fail_text(ACK))
    window.recover_selected()
    look(expect, window, "1 right after the refusal", REF_INSP, REF_INSP)
    expect.true("1 no operation", window.busy is False and not window._tasks)
    settle(application, window)
    window._tick()
    look(expect, window, "2 after tick", REF_INSP, REF_INSP)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("row", [7], ids=[LT_IDS[7]])
def test_lt07_the_power_operation_after_a_failure_clears_the_result(
    row: int,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """The failure tail starts the queued suspend; its success clears the area (LT-B)."""
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    entered, release = rigs.gate(), rigs.gate()
    suspend_entered, suspend_release = rigs.gate(), rigs.gate()

    def held() -> None:
        entered.set()
        if not release.wait(15):
            raise TimeoutError("GSP01C gate was never released")
        raise ERRORS["F2"]()

    original = window.power.suspend
    suspends: list[int] = []

    def suspend() -> bool:
        suspends.append(1)
        suspend_entered.set()
        if not suspend_release.wait(15):
            raise TimeoutError("GSP01C gate was never released")
        return original()

    monkeypatch.setattr(window.power, "suspend", suspend)
    window.operation(held)
    assert wait(application, entered.is_set), seen(window)
    receipt(rig)  # before the power event (it invalidates the receipt)
    window._power_event("suspend")
    expect = Expect()
    named(expect, window)
    expect.equal("0 warning after the suspend notice", window.warning.text(), SUSPEND)
    expect.true("0 held still running", window.busy is True)
    expect.equal("0 receipt after the suspend", rig.library.deletion_history_status(), HISTORY_HELD)
    expect.equal("0 history status", window.history_status.text(), HISTORY_SUSPENDED)
    release.set()
    assert wait(application, suspend_entered.is_set), seen(window)
    text = fail_text(ACK)
    look(expect, window, "1 right after the failure", text, text)
    expect.true("1 the power operation runs", window.busy is True)
    suspend_release.set()
    settle(application, window)
    look(expect, window, "2 power operation done", "", text)
    expect.equal("2 one power operation", suspends, [1])
    expect.true("2 no queued suspend", window._pending_suspend is False)
    window._tick()
    look(expect, window, "3 after tick", "", text)
    expect.equal("3 receipt still held", rig.library.deletion_history_status(), HISTORY_HELD)
    expect.equal("3 history status", window.history_status.text(), HISTORY_SUSPENDED)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("row", [8], ids=[LT_IDS[8]])
def test_lt08_out_of_scope_notices_leave_the_result_area(
    row: int, application: QApplication, rigs: Rigs, tmp_path: Path, reported: list[str]
) -> None:
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    receipt(rig)
    fail_once(application, window, "F2")
    text = fail_text(ACK)
    receipt(rig)  # before the power event (it invalidates the receipt)
    expect = Expect()
    named(expect, window)
    window.start_recording()  # no device selected: the immediate notice
    look(expect, window, "1 immediate notice", text, A3_NOTICE)
    window._tick()
    look(expect, window, "2 immediate notice, after tick", text, A3_NOTICE)
    window._power_event("resume")
    look(expect, window, "1 resume notice", text, RESUME)
    settle(application, window)
    expect.equal("2 receipt after the resume audit", rig.library.deletion_history_status(), READY)
    window._tick()
    look(expect, window, "2 resume notice, after tick", text, RESUME)
    expect.equal("excepthook", reported, [])
    expect.done()


# --- G05: deletion and retry results (GD-10, GD-10a) ------------------------------------------


@pytest.mark.parametrize(("a", "kind"), G05_ROWS, ids=G05_IDS)
def test_g05_delete_result_is_written_to_the_result_area(
    a: str,
    kind: str,
    application: QApplication,
    rigs: Rigs,
    template: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    root = clone(template, tmp_path / "library")
    blocker = Blocker(monkeypatch)
    target = SID
    before: dict[str, str] = {}
    if kind == "NOTFOUND":
        target = "dironly"
        bundle(root, target, "dironly-c1", (0, 1))  # a folder without any catalog row
        before = media(root, target)
    if kind in ("PENDING-ROW", "PENDING-NOROW"):
        blocker.locked.add(SID)
    rig = rigs.open(root)
    window = rig.window
    arrange(application, rig, monkeypatch, a)
    select(window, target)
    settle(application, window)
    answer_yes(monkeypatch)
    receipt(rig)
    fault = None
    if kind == "PENDING-NOROW":
        fault = PendingFault(window.library, monkeypatch)
        rigs.switches.append(fault.off)
    window.delete_selected()
    settle(application, window)
    text = {"DONE": DONE, "PENDING-ROW": PEND_ROW, "PENDING-NOROW": PEND_NOROW}.get(kind, NOTFOUND)
    expect = Expect()
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, text, shown(a, text))
        status = window.deletion_status.text()
        if kind == "DONE":
            expect.equal(f"{when} deletion_status", status, DONE_NOTE)
        elif kind == "PENDING-ROW":
            expect.equal(f"{when} deletion_status", status, PEND_ROW)
            expect.equal(
                f"{when} ui pending == storage", ui_pending(window), stored_pending(window)
            )
        elif kind == "PENDING-NOROW":
            expect.equal(f"{when} deletion_status", status, UNCONF0)
        else:
            expect.true(f"{when} no pending wording", "삭제 대기" not in status, status)
            expect.equal(f"{when} ui pending", ui_pending(window), [])
    if kind == "DONE":
        expect.equal(
            "stored tombstone",
            deleted_row(window.library),
            (journal_generation(root), "DELETED_LOCAL"),
        )
        expect.true("media removed", not (root / "sessions" / SID).exists())
    elif kind == "PENDING-ROW":
        expect.equal("storage pending", stored_pending(window), [SID])
    elif kind == "PENDING-NOROW":
        assert fault is not None
        expect.true("injection point reached", fault.calls >= 1, fault.calls)
        fault.off()
        expect.equal("storage pending (intent recorded)", stored_pending(window), [SID])
    else:
        expect.equal("journal empty", list((root / "deletion-journal").iterdir()), [])
        expect.true("no tombstone", deleted_row(window.library, "dironly") is None)
        expect.equal("folder preserved", media(root, "dironly"), before)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize(("a", "kind"), RETRY_ROWS, ids=RETRY_IDS)
def test_g05_retry_result_is_written_to_the_result_area(
    a: str,
    kind: str,
    application: QApplication,
    rigs: Rigs,
    template: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    root = clone(template, tmp_path / "library")
    blocker = Blocker(monkeypatch)
    pend_offline(root, blocker)  # a new Library and window restore the row from storage
    rig = rigs.open(root)
    window = rig.window
    assert SID in window._pending_deletions
    arrange(application, rig, monkeypatch, a)
    receipt(rig)
    if kind == "RT-DONE":
        blocker.locked.discard(SID)
    removals = blocker.calls
    assert window.retry_delete_button.isEnabled()
    window.retry_delete_button.click()
    settle(application, window)
    assert blocker.calls > removals  # the retry reached the remover
    text = RT_DONE if kind == "RT-DONE" else PEND_ROW
    expect = Expect()
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, text, shown(a, text))
        expect.equal(f"{when} deletion_status", window.deletion_status.text(), text)
        expect.equal(f"{when} ui pending == storage", ui_pending(window), stored_pending(window))
        if kind == "RT-FAIL":
            labels = [
                window.pending_list.item(r).text() for r in range(window.pending_list.count())
            ]
            expect.true(
                f"{when} row reason", len(labels) == 1 and REMOVAL_FAILED in labels[0], labels
            )
    if kind == "RT-DONE":
        expect.equal("storage pending", stored_pending(window), [])
        row = deleted_row(window.library)
        expect.true("stored tombstone", row is not None and row[1] == "DELETED_LOCAL", row)
    else:
        expect.equal("storage pending", stored_pending(window), [SID])
    expect.equal("excepthook", reported, [])
    expect.done()


# --- S1: operation result paths (C-O5) --------------------------------------------------------


@pytest.mark.parametrize("a", TWO, ids=DEVICES_IDS)
def test_s1_device_refresh_result(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    arrange(application, rig, monkeypatch, a)
    receipt(rig)
    window.refresh_devices()
    settle(application, window)
    expect = Expect()
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, DEVICES, shown(a, DEVICES))
    microphone = [window.microphone.itemText(i) for i in range(window.microphone.count())]
    system = [window.system.itemText(i) for i in range(window.system.count())]
    expect.equal("microphone items", microphone, MIC_ITEMS)
    expect.equal("system items", system, SYSTEM_ITEMS)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", STARTED_ROWS, ids=STARTED_IDS)
def test_s1_started_writes_both_slots_directly(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """GD-11a (b): STARTED is the I2 exception; it never yields to an alert."""
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    arrange(application, rig, monkeypatch, a)  # A2: an earlier recording's event re-asserts
    receipt(rig)
    generation = window._inventory_generation
    start(application, rig)
    expect = Expect()
    named(expect, window)
    look(expect, window, "1", STARTED, STARTED)
    expect.true("capture request released", window._capture_request is None)
    expect.true("start re-queried", window._inventory_generation > generation)
    session = window.recorder.session_id
    expect.true("new session listed", session in listed(window), listed(window))
    expect.equal("ui sessions == storage", listed(window), stored(window))
    alerts: list[str] = []
    current = window._alert

    def alert(text: str) -> None:
        alerts.append(text)
        current(text)

    monkeypatch.setattr(window, "_alert", alert)
    window._tick()
    look(expect, window, "2 after tick", STARTED, STARTED)
    expect.equal("2 no alert re-asserted", alerts, [])
    if a == "A2":
        expect.equal("2 start cleared the earlier event", window.recorder.observations()[1], [])
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", TWO, ids=REFUSAL_IDS)
def test_s1_asynchronous_refusal_result(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library", recorder=live_writer)
    window = rig.window
    arrange(application, rig, monkeypatch, a)
    select(window, LIVE)
    settle(application, window)
    receipt(rig)
    generation = window._inventory_generation
    window.recover_selected()
    settle(application, window)
    expect = Expect()
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, REF_LIVE, shown(a, REF_LIVE))
    expect.equal("stored state", window.library.get_session(LIVE).state, SessionState.RECORDING)
    expect.true("refusal re-queried", window._inventory_generation > generation)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", TWO, ids=SYNC_IDS)
def test_s1_synchronous_refusal_result(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library", prepare=uninspectable(monkeypatch))
    window = rig.window
    assert window._inventory[INSP]["inspection_error"] == "INSPECTION_UNAVAILABLE"
    arrange(application, rig, monkeypatch, a)
    select(window, INSP)
    settle(application, window)
    receipt(rig)
    window.recover_selected()
    expect = Expect()
    named(expect, window)
    look(expect, window, "1 right after the refusal", REF_INSP, shown(a, REF_INSP))
    expect.true("1 no operation", window.busy is False and not window._tasks)
    settle(application, window)
    window._tick()
    look(expect, window, "2 after tick", REF_INSP, shown(a, REF_INSP))
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", TWO, ids=RECOVERED_IDS)
def test_s1_recovery_result(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library", prepare=lambda library: interrupted(library, REC))
    window = rig.window
    arrange(application, rig, monkeypatch, a)
    select(window, REC)
    settle(application, window)
    receipt(rig)
    window.recover_selected()
    settle(application, window)
    expect = Expect()
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, RECOVERED, shown(a, RECOVERED))
        details = window.details.toPlainText()
        expect.true(f"{when} pinned review", RECOVER_NEXT in details, details)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", TWO, ids=FINALIZED_IDS)
def test_s1_finalize_result(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library", prepare=lambda library: interrupted(library, REC))
    window = rig.window
    arrange(application, rig, monkeypatch, a)
    select(window, REC)
    settle(application, window)
    monkeypatch.setattr(window, "_confirm_finalize", lambda: True)
    assert window.finalize_button.isEnabled()
    receipt(rig)
    window.finalize_selected()
    settle(application, window)
    expect = Expect()
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, FINALIZED, shown(a, FINALIZED))
    expect.equal("stored state", window.library.get_session(REC).state, SessionState.FINALIZED)
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("a", TWO, ids=EXPORTED_IDS)
def test_s1_export_result(
    a: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library", prepare=lambda library: finalized(library, FIN))
    window = rig.window
    arrange(application, rig, monkeypatch, a)
    select(window, FIN)
    settle(application, window)
    base = tmp_path / "exports"
    export_to(monkeypatch, base)
    receipt(rig)
    window.export_selected()
    settle(application, window)
    children = list(base.iterdir())
    expect = Expect()
    expect.equal("one export folder", len(children), 1)
    text = EXPORTED + (str(children[0]) if children else "<none>")
    named(expect, window)
    for when in ("1", "2 after tick"):
        if when != "1":
            window._tick()
        look(expect, window, when, text, shown(a, text))
    expect.equal("excepthook", reported, [])
    expect.done()
