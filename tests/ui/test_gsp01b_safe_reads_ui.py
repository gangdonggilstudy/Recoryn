"""GS-P01b: selection details are read off the GUI thread; read failures stay in their slot.

Case space: docs/testing/gs-p01b-safe-reads-cases.md section 5, 94 rows (T1 48, T2 22, L 13, C16P 8, C16W 3).
The 27 C-R4 tick rows (T1-R6, T1-R6-XO, T1-R7) moved to the X1 tick-isolation rows (RV-01),
and L11/L13 use a busy tick instead of a chunks failure (GD-26: a failed read shows
"확인 불가"). Q10 (r3, GPB-R1-01) supersedes a same-selection read that fails; Q1S
(r3, GPB-R1-04) corrupts a FINALIZED session's chunk descriptor row. Expected values are the hand literals of its section 4 and of each row; no product helper
builds one (C16P calls ``capture_status`` only as the function under test). Faults are
one-shot injections limited to their own call site: the immediate caller frame and the thread
are checked, so the base (GUI ``_session_selected``) and the candidate (worker
``_read_selection``) fail at the same read, and the GUI ``_recording_live`` read is never hit.
Other faults are a real ``deletion-journal/.tmp-`` residue (Q1-Q3, Q7), a real chunk
descriptor damage (Q1S) and a test barrier
inside the selection worker method for the ordering rows (never on ``Library.get_session``).
Every window row opens its own Library and window and asserts the deletion-history receipt
before acting. No device, model or network: capture sources submit PCM only when told.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
import sys
import threading
import time
import types
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import closing
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
import shiboken6
from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QApplication, QMessageBox

import recoryn.app.desktop as desktop_module
from recoryn.app.desktop import DesktopRecorder
from recoryn.app.recording import RecordingService
from recoryn.app.status import CaptureProgress, capture_status
from recoryn.content import Claim, ContentStore, Segment
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import library as library_module
from recoryn.ui.main import MainWindow
from tests.unit.test_track_health import snapshot as health_snapshot

pytestmark = pytest.mark.ui

MIC = AudioFormat(48000, 1)
SYSTEM = AudioFormat(44100, 1)
# GS-P11b seal §21.2 page status texts, typed from the seal (not product constants).
PAGE_HISTORY_TEXT = "삭제 이력 확인 불가 — 검사/수선 필요"
PAGE_FAILED_TEXT = "세션 목록을 확인하지 못했습니다"
PAGE_KEPT_TAIL = " · 표시된 목록은 마지막 확인 결과(미확인)"
PAGE_RETRY_TAIL = " · ‘새로고침’으로 다시 확인하세요"
LOUD = b"\x00\x40"  # one int16 sample 0x4000: the meter shows 50 (hand: 16384 / 32768)
MARK = "A-ONLY"  # every piece of session A's AI content carries it
RESIDUE = ".tmp-gsp01b"
READY = {"status": "READY", "code": ""}
SENTINEL = "GSP01B sentinel"
NOTICE = {"event": "packet", "flags": ("DATA_DISCONTINUITY",)}  # a device packet warning

# Hand literals (case space section 4 and the rows; BASE main.py / app/status.py wording).
SAFE = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."
WAIT = "세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다"
LIST_FAILED = "미확정 세션을 확인하지 못했습니다. ‘새로고침’으로 다시 확인하세요."
CAPTURED = "수락된 오디오 (저장 확정과 별개): "
CAPTURED_NONE = "수락된 오디오: 없음"
CAPTURED_NAME = "트랙별 수락된 오디오 시간; 경과 시간과 다릅니다"
STORAGE_TICK = "저장 오류 · 녹음 지속을 확인할 수 없습니다"
STORAGE_ALERT = "확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요."
STORAGE_STATUS = "저장 오류 · 확정된 원본 보존 · 종료 확인 필요"
ACK_PENDING = "종료 확인 대기 · 다시 시도해 확인 필요"  # UI-STATUS-WORDING
DEVICE_FAILURE = "장치 오류 · 일부 원본 보존 · 상태 확인 필요"
PAUSED = "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"
DEVICE_ALERT = "장치 상태: CAPTURE_PACKET_FLAGS"
HEALTH_TAILS = (
    "현재 snapshot 상세 마지막 페이지",
    "다음 페이지 있음 · 미조회는 유실 0을 뜻하지 않습니다",
)
RECOVER_NEXT = "다음 행동: 복구 검토 / 세션 확정 / 세션 삭제"
RECOVER_WARNING = "복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다."
FINALIZED = "세션을 확정했습니다"
FINALIZE_NEXT = "다음 행동: 내보내기 / 전사 요청 / 세션 삭제"
FINALIZE_WARNING = (
    "세션을 확정했습니다. 내보내기와 전사를 요청할 수 있습니다. 중단·누락 구간은 복원되지 않습니다."
)
DELETED_CPP = "Internal C++ object already deleted"

LIVE_OR_UNKNOWN = {
    "record": False,
    "pause": True,
    "stop": True,
    "microphone": False,
    "system": False,
    "devices": False,
}
IDLE = {key: not value for key, value in LIVE_OR_UNKNOWN.items()}
CONTROLS = {"N": IDLE, "A": LIVE_OR_UNKNOWN, "P": LIVE_OR_UNKNOWN, "E": IDLE}

# Exception axis X (X1-X7). X3 is the catalog's own KeyError(session).
ERRORS: dict[str, Callable[[str], BaseException]] = {
    "X1": lambda session: ValidationError("DELETION_HISTORY_UNAVAILABLE"),
    "X2": lambda session: StateConflict("Session has a deletion intent"),
    "X3": lambda session: KeyError(session),
    "X4": lambda session: ValidationError("Invalid JSON"),
    "X5": lambda session: ValidationError("CONTENT_REVISION_INTEGRITY"),
    "X6": lambda session: PermissionError("GSP01B fixture: storage read refused"),
    "X7": lambda session: sqlite3.OperationalError("GSP01B fixture: database is locked"),
}

# --- the 94 rows ----------------------------------------------------------------------------

SELECTION_READS = {"R2": "get_session", "R3": "chunks", "R5": "capture_health"}
SELECTION_CALLERS = frozenset({"_session_selected", "_read_selection"})
SELECTION_ROWS = [
    *(("R2", x, d) for x in ("X1", "X2", "X3", "X6", "X7") for d in "NAE"),
    *(("R3", x, "N") for x in ("X1", "X2", "X3", "X4", "X6", "X7")),
    *(("R5", x, "N") for x in ("X1", "X2", "X3", "X4", "X6", "X7")),
]
SELECTION_IDS = [f"GSP01B-T1-{read}-{x}-{d}" for read, x, d in SELECTION_ROWS]
PANEL_ROWS = ["X1", "X2", "X5", "X7"]
PANEL_IDS = [f"GSP01B-T1-R4-{x}-N" for x in PANEL_ROWS]
LIST_ROWS = ["X1", "X6", "X7"]
LIST_IDS = [f"GSP01B-T1-R8-{x}-N" for x in LIST_ROWS]
PAUSE_ROWS = [(x, d) for x in ("X1", "X2", "X6", "X7") for d in "AP"]
PAUSE_IDS = [f"GSP01B-T1-R9-{x}-{d}" for x, d in PAUSE_ROWS]
REVIEW_ROWS = [(x, kind) for x in ("X1", "X2", "X3") for kind in ("recover", "finalize")]
REVIEW_IDS = [f"GSP01B-T1-R10-{x}-{kind}" for x, kind in REVIEW_ROWS]
RESIDUE_ROWS = [*(("Q1", d) for d in "NAE"), *(("Q2", d) for d in "NAE"), ("Q3", "N"), ("Q3", "E")]
RESIDUE_IDS = [f"GSP01B-{q}-{d}" for q, d in RESIDUE_ROWS]
ORDER_ROWS = [
    "Q4-resB-resC-late-ok",
    "Q4-resB-resC-late-fail",
    "Q4S-directory-only-late-ok",
    "Q4S-directory-only-late-fail",
    "Q8-track-health-detail",
    "Q8-review-details-recover",
    "Q8-review-details-finalize",
    "QG-closing-requested",
    "QG-destroyed",
    "Q9-stop-while-selection-read-pending",
    "Q10-superseded-same-selection-failure",
]
ORDER_IDS = [f"GSP01B-{row}" for row in ORDER_ROWS]
COALESCE_ROWS = ["inventory", "pending"]
COALESCE_IDS = [f"GSP01B-Q7-{kind}" for kind in COALESCE_ROWS]
SAME_IDS = ["GSP01B-Q1S-same-selection-failure"]
L_ROWS = [f"L{n:02}" for n in range(1, 14)]
L_IDS = [f"GSP01B-{row}" for row in L_ROWS]
# Hand priority table: storage_failed > ack_pending > failure > PAUSED (C-16c).
C16P_EXPECTED = {
    (0, 0, 0): PAUSED,
    (0, 0, 1): DEVICE_FAILURE,
    (0, 1, 0): ACK_PENDING,
    (0, 1, 1): ACK_PENDING,
    (1, 0, 0): STORAGE_STATUS,
    (1, 0, 1): STORAGE_STATUS,
    (1, 1, 0): STORAGE_STATUS,
    (1, 1, 1): STORAGE_STATUS,
}
C16P_ROWS = sorted(C16P_EXPECTED)
C16P_IDS = [f"GSP01B-C16P-sf{sf}-ack{ack}-fail{fail}" for sf, ack, fail in C16P_ROWS]
C16W_ROWS = ["after-pause", "next-tick", "after-resume"]
C16W_IDS = [f"GSP01B-C16W-{row}" for row in C16W_ROWS]
CASE_IDS = frozenset(
    [
        *SELECTION_IDS,
        *PANEL_IDS,
        *LIST_IDS,
        *PAUSE_IDS,
        *REVIEW_IDS,
        *RESIDUE_IDS,
        *ORDER_IDS,
        *COALESCE_IDS,
        *SAME_IDS,
        *L_IDS,
        *C16P_IDS,
        *C16W_IDS,
    ]
)
assert len(CASE_IDS) == 94  # the declared denominator, unique by construction


# --- fixtures and helpers ---------------------------------------------------------------------


@pytest.fixture(scope="module")
def application() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def fake_devices(monkeypatch: pytest.MonkeyPatch) -> None:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: SYSTEM if loopback else MIC  # type: ignore[attr-defined]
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


def attempt(action: Callable[[], Any]) -> str:
    """Run one GUI action; the repr of an exception it raised directly, or ''."""
    try:
        action()
    except Exception as error:  # noqa: BLE001 - the base raises out of direct calls
        return repr(error)
    return ""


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
    """A device-free capture source: blocks are submitted only when the test emits them."""

    def __init__(self, fmt: AudioFormat) -> None:
        self.format = fmt
        self.running = False
        self.identity: tuple[str, str, str] | None = None
        self.submit: Callable[[Any], bool] | None = None
        self.on_health: Callable[[dict[str, Any]], None] | None = None
        self.sequence = 0

    def start(self, session: str, track: str, epoch: str, submit: Any, on_health: Any) -> Any:
        self.running = True
        self.identity = (session, track, epoch)
        self.submit, self.on_health = submit, on_health
        return self.format

    def emit(self, frames: int) -> bool:
        assert self.identity is not None and self.submit is not None
        now = time.monotonic_ns()
        payload = LOUD * frames * self.format.channels
        block = PCMBlock(*self.identity, self.sequence, self.format, frames, payload, now, now)
        self.sequence += 1
        return bool(self.submit(block))

    def health(self, event: dict[str, Any]) -> None:
        assert self.on_health is not None
        self.on_health(event)

    def stop(self, timeout: float = 5.0) -> None:
        self.running = False


class Devices:
    """The recorder's source factory; a resume opens a new source, the latest is kept."""

    def __init__(self) -> None:
        self.latest: dict[bool, Source] = {}

    def __call__(self, device_id: str, loopback: bool) -> Source:
        source = Source(SYSTEM if loopback else MIC)
        self.latest[loopback] = source
        return source

    @property
    def mic(self) -> Source:
        return self.latest[False]

    @property
    def system(self) -> Source:
        return self.latest[True]


def chunk_block(session: str, epoch: str, index: int) -> PCMBlock:
    return PCMBlock(
        session,
        "mic",
        epoch,
        index,
        MIC,
        4,
        bytes([10 + index]) * 8,
        1000 + index * 83333,
        1000 + index * 83333,
        device_frame_position=index * 4,
    )


def sealed(root: Path, session: str, epoch: str, indexes: range) -> Any:
    writer = ChunkWriter(root, chunk_block(session, epoch, indexes[0]))
    for index in indexes:
        writer.append(chunk_block(session, epoch, index))
    return writer.seal()


def interrupted(library: Library, session: str) -> None:
    library.create_session(session)
    library.transition(session, SessionState.RECORDING, 0)
    library.register_chunk(sealed(library.root, session, "e1", range(2)))
    library.transition(session, SessionState.INTERRUPTED, 1)


def pend(library: Library, monkeypatch: pytest.MonkeyPatch, session: str = "P") -> None:
    """A real pending deletion: the session's media folder refuses removal once."""
    interrupted(library, session)
    original = library_module.remove_tree

    def locked(path: Path) -> None:
        if path.name == session:
            raise PermissionError("GSP01B fixture: media locked")
        original(path)

    with monkeypatch.context() as patch:
        patch.setattr(library_module, "remove_tree", locked)
        assert library.delete_session(session)["reason"] == "MEDIA_REMOVAL_FAILED"


def with_content(library: Library) -> tuple[str, ...]:
    """Session A's AI content: two transcript versions and a summary, all marked A-ONLY."""
    with ContentStore(library) as store:
        first = store.create_transcript("A", [Segment("a1", 0, 1000, MARK + " first line")])
        second = store.create_transcript(
            "A", [Segment("a1", 0, 1000, MARK + " second line")], expected_active=first
        )
        summary = store.create_summary(
            "A", second, [Claim(MARK + " claim", ("a1",))], expected_transcript=second
        )
    return first, second, summary


class Rig:
    def __init__(
        self,
        root: Path,
        library: Library,
        window: MainWindow,
        devices: Devices,
        revisions: tuple[str, ...],
    ) -> None:
        self.root, self.library, self.window = root, library, window
        self.devices, self.revisions = devices, revisions
        self.destroyed = False

    @property
    def panel(self) -> Any:
        return self.window.ai_bridge.panel

    def live(self, d: str) -> str | None:
        """A running or paused recording keeps writing its own rows and folder."""
        return self.window.recorder.session_id if d in ("A", "P") else None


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
    progress = window.recorder.capture_progress()
    return {
        "busy": window.busy,
        "inventory_loading": window._inventory_loading,
        "pending_loading": window._pending_loading,
        "selection": getattr(window, "_selection_tasks", None),
        "closing": window._closing,
        "warning": window.warning.text(),
        "mode": progress.control_mode,
        "storage_failed": progress.storage_failed,
    }


def settle(application: QApplication, window: MainWindow) -> None:
    assert wait(application, lambda: idle(window)), seen(window)


class Hold:
    """Test barrier inside the selection worker method (never Library.get_session itself).

    The n-th read of a gated session waits for its own Event; ``entered`` and ``finished``
    keep the worker order. The base has no selection worker, so an ordering row cannot be
    built there (FAIL-S).
    """

    def __init__(self, window: MainWindow, gated: dict[str, int]) -> None:
        if not callable(getattr(window, "_read_selection", None)):
            pytest.fail("FAIL-S: no selection worker method to hold (MainWindow._read_selection)")
        self.window = window
        self.original = window._read_selection
        self.lock = threading.Lock()
        self.counts: Counter[str] = Counter()
        self.entered: list[str] = []
        self.finished: list[str] = []
        self.gates = {
            (session, n): threading.Event()
            for session, count in gated.items()
            for n in range(1, count + 1)
        }
        window._read_selection = self  # type: ignore[method-assign]

    def __call__(self, session_id: str) -> Any:
        with self.lock:
            self.counts[session_id] += 1
            gate = self.gates.get((session_id, self.counts[session_id]))
            self.entered.append(session_id)
        try:
            if gate is not None and not gate.wait(15):
                raise TimeoutError("GSP01B hold was never released")
            return self.original(session_id)
        finally:
            with self.lock:
                self.finished.append(session_id)

    def release(self, session_id: str, n: int = 1) -> None:
        self.gates[(session_id, n)].set()

    def release_all(self) -> None:
        for gate in self.gates.values():
            gate.set()

    def remove(self) -> None:
        self.release_all()
        try:
            del self.window._read_selection
        except Exception:  # noqa: BLE001 - cleanup only (a destroyed window)
            pass


class Rigs:
    """Owns every window, library, barrier and residue a row opens; always releases them."""

    def __init__(self, application: QApplication, monkeypatch: pytest.MonkeyPatch) -> None:
        self.application = application
        self.monkeypatch = monkeypatch
        self.opened: list[Rig] = []
        self.holds: list[Hold] = []
        self.gates: list[threading.Event] = []

    def open(
        self,
        root: Path,
        *,
        sessions: tuple[str, ...] = ("A", "B"),
        content: bool = True,
        pending: bool = False,
        unfinished: tuple[str, ...] = (),
        directory_only: tuple[str, ...] = (),
        health: tuple[str, ...] = (),
    ) -> Rig:
        library = Library(root)
        devices = Devices()
        revisions: tuple[str, ...] = ()
        try:
            for session in sessions:
                library.create_session(session)
            for session in unfinished:
                interrupted(library, session)
            for session in health:
                library.begin_capture_health(
                    session, health_snapshot(session_id=session), expected_state_version=0
                )
            for session in directory_only:
                sealed(root, session, "e1", range(1))  # a folder without a catalog row
            if pending:
                pend(library, self.monkeypatch)
            if content:
                revisions = with_content(library)
            window = MainWindow(library, recorder=DesktopRecorder(library, devices))
        except BaseException:
            library.close()
            raise
        window.timer.stop()  # every tick is driven by the test
        rig = Rig(root, library, window, devices, revisions)
        self.opened.append(rig)
        settle(self.application, window)
        return rig

    def hold(self, window: MainWindow, gated: dict[str, int]) -> Hold:
        hold = Hold(window, gated)
        self.holds.append(hold)
        return hold

    def gate(self) -> threading.Event:
        gate = threading.Event()
        self.gates.append(gate)
        return gate

    def shutdown_resources(self, rig: Rig) -> None:
        """What closeEvent's shutdown releases, so destroying the window leaks nothing."""
        window = rig.window
        rig.destroyed = True
        window.history.close()
        window.policy.close()
        window.recorder.close()
        window._policy_pool.waitForDone()
        window.model_panel.shutdown()
        window.ai_bridge.close()
        window.consents.close()
        window.ledger.close()
        self.application.removeNativeEventFilter(window._power_filter)

    def release(self) -> None:
        for gate in self.gates:
            gate.set()
        for hold in self.holds:
            hold.remove()
        for rig in self.opened:
            window = rig.window
            residue = rig.root / "deletion-journal" / RESIDUE
            if residue.exists():
                residue.unlink()
            if not rig.destroyed and shiboken6.isValid(window):
                for _ in range(2):  # a writer-failed recording needs a second close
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


class Reads:
    """Library read spy: (method, session, GUI thread?, immediate caller) for every call.

    A fault fires only at its own call site: method, immediate caller frame names, session
    and thread all match; ``times`` limits it (one-shot by default).
    """

    METHODS = ("get_session", "chunks", "capture_health", "list_sessions", "sessions_page")

    def __init__(self, library: Library, monkeypatch: pytest.MonkeyPatch) -> None:
        self.lock = threading.Lock()
        self.calls: list[tuple[str, str | None, bool, str]] = []
        self.faults: list[dict[str, Any]] = []
        for name in self.METHODS:
            monkeypatch.setattr(library, name, self._spy(name, getattr(library, name)))

    def _spy(self, name: str, original: Callable[..., Any]) -> Callable[..., Any]:
        def spy(*args: Any, **kwargs: Any) -> Any:
            caller = sys._getframe(1).f_code.co_name
            session = args[0] if args else kwargs.get("session_id")
            gui = threading.current_thread() is threading.main_thread()
            error = None
            with self.lock:
                self.calls.append((name, session, gui, caller))
                for fault in self.faults:
                    if fault["left"] and self._matches(fault, name, session, gui, caller):
                        fault["left"] -= 1
                        error = fault["error"](str(session))
                        break
            if error is not None:
                raise error
            return original(*args, **kwargs)

        return spy

    @staticmethod
    def _matches(site: dict[str, Any], name: str, session: Any, gui: bool, caller: str) -> bool:
        return (
            site["method"] == name
            and caller in site["callers"]
            and site["session"] in (None, session)
            and site["gui"] in (None, gui)
        )

    def fail(
        self,
        method: str,
        error: Callable[[str], BaseException],
        *,
        callers: frozenset[str] | set[str],
        session: str | None = None,
        gui: bool | None = None,
        times: int = 1,
    ) -> None:
        with self.lock:
            self.faults.append(
                {
                    "method": method,
                    "callers": frozenset(callers),
                    "session": session,
                    "gui": gui,
                    "error": error,
                    "left": times,
                }
            )

    def count(
        self,
        method: str,
        *,
        callers: frozenset[str] | set[str],
        session: str | None = None,
        gui: bool | None = None,
    ) -> int:
        site = {"method": method, "callers": callers, "session": session, "gui": gui}
        with self.lock:
            return sum(self._matches(site, *call) for call in self.calls)

    def gui_selection_reads(self) -> list[tuple[str, str | None, bool, str]]:
        """C-R1: Library reads the selection slot itself makes on the GUI thread."""
        with self.lock:
            return [
                call
                for call in self.calls
                if call[2]
                and call[3] == "_session_selected"
                and call[0] in ("get_session", "chunks", "capture_health")
            ]


class Once:
    """Wraps ``owner.name``: the first GUI-thread call from one of ``callers`` raises."""

    def __init__(
        self,
        monkeypatch: pytest.MonkeyPatch,
        owner: Any,
        name: str,
        error: Callable[[str], BaseException],
        *,
        callers: set[str],
        session: str | None = None,
    ) -> None:
        self.original = getattr(owner, name)
        self.error, self.callers, self.session = error, callers, session
        self.left = 1
        self.hits = 0
        monkeypatch.setattr(owner, name, self)

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        caller = sys._getframe(1).f_code.co_name
        session = args[0] if args else None
        if (
            caller in self.callers
            and threading.current_thread() is threading.main_thread()
            and self.session in (None, session)
        ):
            self.hits += 1
            if self.left:
                self.left -= 1
                raise self.error(str(session))
        return self.original(*args, **kwargs)


class DetailsLog:
    """Every text the details pane showed, in order."""

    def __init__(self, window: MainWindow) -> None:
        self.details = window.details
        self.texts: list[str] = []
        window.details.textChanged.connect(self._changed)

    def _changed(self) -> None:
        self.texts.append(self.details.toPlainText())


def storage(root: Path, live: str | None = None) -> dict[str, Any]:
    """Durable truth (C-R7): every catalog/content row and every journal/media file hash.

    A running or paused recording keeps checkpointing its own health, so its rows and folder
    are left out when ``live`` names it.
    """
    uri = (root / "library.sqlite").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        names = [
            row[0]
            for row in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        ]
        rows = {
            name: sorted(
                repr(row)
                for row in db.execute(f'SELECT * FROM "{name}"')
                if live is None or live not in repr(row)
            )
            for name in names
        }
    files: dict[str, str] = {}
    for top in ("deletion-journal", "sessions"):
        for path in sorted((root / top).rglob("*")):
            relative = path.relative_to(root).as_posix()
            if path.is_file() and (live is None or live not in relative):
                files[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"rows": rows, "files": files}


def controls(window: MainWindow) -> dict[str, bool]:
    return {
        "record": window.record_button.isEnabled(),
        "pause": window.pause_button.isEnabled(),
        "stop": window.stop_button.isEnabled(),
        "microphone": window.microphone.isEnabled(),
        "system": window.system.isEnabled(),
        "devices": window.devices_button.isEnabled(),
    }


def meters(window: MainWindow) -> dict[str, int]:
    return {track: meter.value() for track, meter in window.meters.items()}


def sentinels(window: MainWindow) -> None:
    """Mark every tick output, so a value the tick did not write shows as the sentinel."""
    for label in (window.warning, window.indicator, window.captured, window.deletion_status):
        label.setText(SENTINEL)
    for meter in window.meters.values():
        meter.setValue(77)


def stale(text: str, *previous: str) -> list[str]:
    """Forbidden parts of a pending or failed selection's details."""
    parts = [f"세션: {session}" for session in previous]
    return [part for part in (*parts, "녹음 상태:", "확정 청크:", "건강 정보:") if part in text]


def exposed(window: MainWindow, error: BaseException) -> list[str]:
    texts = (window.details.toPlainText(), window.warning.text(), window.recovery_status.text())
    marks = [repr(error), *([str(error)] if len(str(error)) > 8 else [])]
    return [mark for mark in marks if any(mark in text for text in texts)]


def a_content(rig: Rig) -> list[str]:
    """Where the AI panel still shows session A: transcript table, versions, summary views
    and summary candidates."""
    panel = rig.panel
    found = [
        f"table {row},{column}"
        for row in range(panel.table.rowCount())
        for column in range(panel.table.columnCount())
        if panel.table.item(row, column) is not None
        and MARK in panel.table.item(row, column).text()
    ]
    found += [
        f"version {panel.versions.itemData(index)}"
        for index in range(panel.versions.count())
        if panel.versions.itemData(index) in rig.revisions
    ]
    found += [
        f"summary view {index}"
        for index, view in enumerate((panel.claims, panel.review_claims))
        if MARK in view.toPlainText()
    ]
    found += [
        f"summary candidate {panel.summary_candidates.itemData(index)}"
        for index in range(panel.summary_candidates.count())
        if panel.summary_candidates.itemData(index) in rig.revisions
    ]
    return found


def receipt(rig: Rig) -> None:
    assert rig.library.deletion_history_status() == READY


def ordered(application: QApplication, rig: Rig) -> None:
    """Ordering rows: audit and settle finish before anything is held."""
    settle(application, rig.window)
    receipt(rig)
    assert rig.window._history_needs_refresh is False


def select(window: MainWindow, session_id: str) -> None:
    for row in range(window.sessions.count()):
        item = window.sessions.item(row)
        if item.data(Qt.ItemDataRole.UserRole) == session_id:
            window.sessions.setCurrentItem(item)
            return
    raise AssertionError(f"{session_id} is not listed")


def show(application: QApplication, rig: Rig, session_id: str) -> None:
    """Select a healthy session and wait until its details and AI panel show it."""
    window = rig.window
    select(window, session_id)
    settle(application, window)
    assert window.details.toPlainText().startswith(f"세션: {session_id}\n녹음 상태: ")
    assert rig.panel.isEnabled() and rig.panel.session_id == session_id
    if session_id == "A" and rig.revisions:
        assert a_content(rig), "session A's AI content is not shown"


def start(application: QApplication, rig: Rig, *, system: bool = False) -> None:
    window = rig.window
    window.microphone.addItem("fake mic", "fake-mic")
    window.microphone.setCurrentIndex(window.microphone.count() - 1)
    if system:
        window.system.addItem("fake system", "fake-system")
        window.system.setCurrentIndex(window.system.count() - 1)
    window.start_recording()
    assert wait(application, lambda: not window.busy), seen(window)
    assert window.recorder.capture_progress().control_mode == "ACTIVE", seen(window)


def toggle(application: QApplication, window: MainWindow, mode: str) -> None:
    window.pause_resume()
    assert wait(application, lambda: not window.busy), seen(window)
    assert window.recorder.capture_progress().control_mode == mode, seen(window)


def stop(application: QApplication, window: MainWindow) -> None:
    session = window.recorder.session_id
    window.stop_recording()
    assert wait(application, lambda: not window.busy), seen(window)
    assert window.recorder.capture_progress().control_mode == "ENDED", seen(window)
    assert window.library.get_session(session).state == SessionState.FINALIZED


def record(
    application: QApplication, rig: Rig, d: str, *, notice: bool = False, frames: int = 0
) -> None:
    """Recording state D: N none, A active, P paused, E ended (session kept, FINALIZED)."""
    if d == "N":
        return
    start(application, rig)
    if notice:
        rig.devices.mic.health(NOTICE)
    if frames:
        assert rig.devices.mic.emit(frames)
    if d == "P":
        toggle(application, rig.window, "PAUSED")
    elif d == "E":
        stop(application, rig.window)


def sealed_frames(rig: Rig) -> int:
    return sum(chunk.frame_count for chunk in rig.library.chunks(rig.window.recorder.session_id))


# --- T1: one read failure at each read point --------------------------------------------------


@pytest.mark.parametrize(("read", "x", "d"), SELECTION_ROWS, ids=SELECTION_IDS)
def test_t1_selection_read_failure_shows_the_safe_state(
    read: str,
    x: str,
    d: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """R2/R3/R5: B's details read fails once (base: the slot, candidate: the worker)."""
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    record(application, rig, d)
    show(application, rig, "A")
    receipt(rig)
    reads = Reads(rig.library, monkeypatch)
    before = storage(rig.root, rig.live(d))
    method = SELECTION_READS[read]
    reads.fail(method, ERRORS[x], callers=SELECTION_CALLERS, session="B")
    escaped = attempt(lambda: select(window, "B"))
    immediate = window.details.toPlainText()  # before the event loop runs
    settle(application, window)
    final = window.details.toPlainText()
    expect = Expect()
    expect.equal("details right after the selection (C-R1b)", immediate, WAIT)
    expect.equal("stale details while waiting", stale(immediate, "A"), [])
    expect.equal("details after the answer (C-R2)", final, SAFE)
    expect.true("no recording state in the failed details", "녹음 상태:" not in final, final)
    expect.true("AI panel disabled", not rig.panel.isEnabled())
    expect.true(
        "panel session in {None, B}", rig.panel.session_id in (None, "B"), rig.panel.session_id
    )
    expect.equal("session A content in the panel", a_content(rig), [])
    expect.equal("summary candidates (P-b)", rig.panel.summary_candidates.count(), 0)
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    expect.equal("exception text shown", exposed(window, ERRORS[x]("B")), [])
    expect.equal("storage (C-R7)", storage(rig.root, rig.live(d)), before)
    expect.equal("controls", controls(window), CONTROLS[d])
    reached = reads.count(method, callers=SELECTION_CALLERS, session="B")
    expect.true("injection site reached", reached >= 1, reached)
    expect.equal("GUI selection reads (C-R1)", reads.gui_selection_reads(), [])
    expect.done()


@pytest.mark.parametrize("x", PANEL_ROWS, ids=PANEL_IDS)
def test_t1_panel_load_failure_resets_the_panel(
    x: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """R4: the slot's own ai_bridge.selection(B) call fails once (AP-1, P-b, U1).

    r3b: the fault is raised at main.py's call site, before the bridge runs, so it does not
    depend on how content.load handles its own reads (G-P12c); the panel still shows A.
    """
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    show(application, rig, "A")
    receipt(rig)
    reads = Reads(rig.library, monkeypatch)
    before = storage(rig.root)
    selection = Once(
        monkeypatch,
        window.ai_bridge,
        "selection",
        ERRORS[x],
        callers={"_session_selected"},
        session="B",
    )
    escaped = attempt(lambda: select(window, "B"))
    settle(application, window)
    expect = Expect()
    expect.true("AI panel disabled", not rig.panel.isEnabled())
    expect.equal("panel session (P-b)", rig.panel.session_id, None)
    expect.equal("session A content in the panel", a_content(rig), [])
    expect.equal("summary candidates (P-b)", rig.panel.summary_candidates.count(), 0)
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    expect.equal("exception text shown", exposed(window, ERRORS[x]("B")), [])
    expect.equal("details (U1)", window.details.toPlainText(), SAFE)
    expect.equal("storage (C-R7)", storage(rig.root), before)
    expect.equal("controls", controls(window), IDLE)
    worker = [call for call in reads.calls if call[1] == "B" and not call[2]]
    expect.equal("selection reads submitted for B (U1)", worker, [])
    expect.true("injection site reached", selection.hits >= 1, selection.hits)
    expect.equal("GUI selection reads (C-R1)", reads.gui_selection_reads(), [])
    expect.done()


@pytest.mark.parametrize("x", LIST_ROWS, ids=LIST_IDS)
def test_t1_list_failure_is_reported(
    x: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """R8 (GS-P11b, gs11 §21.2): the page read fails once on the reader worker; the shown
    rows stay, marked unconfirmed, and the GUI thread reads no list (C-R9 adds sqlite3.Error)."""
    rig = rigs.open(tmp_path / "library", content=False)
    window = rig.window
    receipt(rig)
    shown = window.sessions.count()
    reads = Reads(rig.library, monkeypatch)
    reads.fail("sessions_page", ERRORS[x], callers={"_walk"}, gui=False)
    escaped = attempt(window.refresh_sessions)
    settled = wait(application, lambda: idle(window), timeout=5)  # an escape strands loading
    status, listed = window.session_page_status.text(), window.sessions.count()
    expect = Expect()
    expected = (
        PAGE_HISTORY_TEXT + PAGE_KEPT_TAIL
        if x == "X1"
        else PAGE_FAILED_TEXT + PAGE_KEPT_TAIL + PAGE_RETRY_TAIL
    )
    expect.equal("page status", status, expected)
    expect.equal("listed sessions", listed, shown)  # kept, unconfirmed (never an empty list)
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    expect.true("the refresh settles", settled, seen(window))
    expect.equal("controls", controls(window), IDLE)
    reached = reads.count("sessions_page", callers={"_walk"}, gui=False)
    expect.true("injection site reached", reached >= 1, reached)
    gui = sum(
        reads.count(m, callers={"_render_sessions", "_walk", "list_sessions"}, gui=True)
        for m in ("list_sessions", "sessions_page")
    )
    expect.equal("GUI-thread list reads", gui, 0)
    expect.done()


@pytest.mark.parametrize(("x", "d"), PAUSE_ROWS, ids=PAUSE_IDS)
def test_t1_pause_resume_read_failure_uses_memory(
    x: str,
    d: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """R9: pause_resume's GUI read fails once; recorder memory decides (U3)."""
    rig = rigs.open(tmp_path / "library", sessions=(), content=False)
    window = rig.window
    record(application, rig, d)
    settle(application, window)
    receipt(rig)
    reads = Reads(rig.library, monkeypatch)
    session = window.recorder.session_id
    warning = window.warning.text()
    reads.fail("get_session", ERRORS[x], callers={"pause_resume"}, session=session, gui=True)
    escaped = attempt(window.pause_button.click)
    settle(application, window)
    expect = Expect()
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    reached = reads.count("get_session", callers={"pause_resume"}, session=session, gui=True)
    expect.equal("injection site reached", reached, 1)
    mode = window.recorder.capture_progress().control_mode
    expect.equal("control mode", mode, {"A": "PAUSED", "P": "ACTIVE"}[d])
    expect.equal("no new notice (U3)", window.warning.text(), warning)
    expect.equal("busy", window.busy, False)
    expect.equal("controls", controls(window), LIVE_OR_UNKNOWN)
    expect.done()


@pytest.mark.parametrize(("x", "kind"), REVIEW_ROWS, ids=REVIEW_IDS)
def test_t1_review_pin_failure_still_shows_the_result(
    x: str,
    kind: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """R10: the done callback's state_version read fails once; the result still shows (U3)."""
    rig = rigs.open(tmp_path / "library", sessions=("A",), content=False, unfinished=("B",))
    window = rig.window
    select(window, "B")
    settle(application, window)
    receipt(rig)
    reads = Reads(rig.library, monkeypatch)
    callers = {"done", "_pin_review"}
    reads.fail("get_session", ERRORS[x], callers=callers, session="B", gui=True)
    warnings: list[tuple[str, str]] = []
    set_warning = window.warning.setText

    def observe(text: str) -> None:
        warnings.append((text, window.details.toPlainText()))
        set_warning(text)

    monkeypatch.setattr(window.warning, "setText", observe)
    drains: list[bool] = []
    drain = window._drain_power

    def counted_drain() -> None:
        drains.append(True)
        drain()

    monkeypatch.setattr(window, "_drain_power", counted_drain)
    if kind == "finalize":
        monkeypatch.setattr(window, "_confirm_finalize", lambda: True)
        escaped = attempt(window.finalize_selected)
        result_warning, phrases = FINALIZE_WARNING, (FINALIZED, FINALIZE_NEXT)
    else:
        escaped = attempt(window.recover_selected)
        result_warning, phrases = RECOVER_WARNING, (RECOVER_NEXT,)
    settle(application, window)
    shown = [details for text, details in warnings if text == result_warning]
    expect = Expect()
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    expect.true("result warning written", shown, warnings)
    for phrase in phrases:
        expect.true(f"result details: {phrase}", shown and phrase in shown[-1], shown)
    expect.equal("warning", window.warning.text(), result_warning)
    expect.equal("review pin (U3)", window._review_details, None)
    expect.equal("busy", window.busy, False)
    expect.true("operation success finished (_drain_power)", drains, drains)
    reached = reads.count("get_session", callers=callers, session="B", gui=True)
    expect.true("injection site reached", reached >= 1, reached)
    expect.done()


# --- T2: real residue, ordering, coalescing ---------------------------------------------------


@pytest.mark.parametrize(("q", "d"), RESIDUE_ROWS, ids=RESIDUE_IDS)
def test_t2_residue_selection(
    q: str,
    d: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """Q1 a real journal residue fails every read of B; Q2 three ticks; Q3 it heals."""
    rig = rigs.open(tmp_path / "library", pending=q == "Q2")
    window = rig.window
    record(application, rig, d, notice=True, frames=480)
    show(application, rig, "A")
    receipt(rig)  # before the damage
    reads = Reads(rig.library, monkeypatch)
    residue = rig.root / "deletion-journal" / RESIDUE
    residue.write_bytes(b"{")
    before = storage(rig.root, rig.live(d))
    escaped = attempt(lambda: select(window, "B"))
    immediate = window.details.toPlainText()
    settle(application, window)
    expect = Expect()
    if q == "Q3":
        assert window.details.toPlainText() == SAFE  # the Q1 state
        residue.unlink()
        window.refresh_sessions(fresh_history=True)  # the explicit refresh button
        assert wait(application, lambda: idle(window) and not window._history_needs_refresh)
        receipt(rig)
        details = window.details.toPlainText()
        expect.true("B's details (O-h)", details.startswith("세션: B\n녹음 상태: "), details)
        expect.true("AI panel enabled", rig.panel.isEnabled())
        expect.equal("panel session", rig.panel.session_id, "B")
        expect.equal("controls", controls(window), IDLE)
        expect.equal("escaped exceptions", (escaped, reported), ("", []))
        expect.equal("GUI selection reads (C-R1)", reads.gui_selection_reads(), [])
        expect.done()
        return
    final = window.details.toPlainText()
    expect.equal("stale details right after the selection", stale(immediate, "A"), [])
    expect.equal("details after the answer", final, SAFE)
    expect.true("AI panel disabled", not rig.panel.isEnabled())
    expect.equal("panel session (P-b)", rig.panel.session_id, None)
    expect.equal("session A content in the panel", a_content(rig), [])
    expect.equal("summary candidates (P-b)", rig.panel.summary_candidates.count(), 0)
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    expect.equal("storage (C-R7)", storage(rig.root, rig.live(d)), before)
    expected_controls = {"N": IDLE, "A": LIVE_OR_UNKNOWN, "E": LIVE_OR_UNKNOWN}[d]
    expect.equal("controls", controls(window), expected_controls)
    expect.equal("GUI selection reads (C-R1)", reads.gui_selection_reads(), [])
    if q == "Q2":
        for n in range(3):
            sentinels(window)
            escaped = attempt(window._tick)
            expect.equal(f"tick {n} escaped exceptions", (escaped, reported), ("", []))
            expected_meters = {"mic": 50 if d == "A" else 0, "system": 0}
            expect.equal(f"tick {n} meters", meters(window), expected_meters)
            status = window.deletion_status.text()
            expect.true(f"tick {n} pending deletions", status not in ("", SENTINEL), status)
            if d != "N":
                expect.equal(f"tick {n} device alert", window.warning.text(), DEVICE_ALERT)
                expect.true(f"tick {n} indicator", window.indicator.text() != SENTINEL)
                expect.true(f"tick {n} captured", window.captured.text() != SENTINEL)
            expect.equal(f"tick {n} details", window.details.toPlainText(), SAFE)
    expect.done()


def q4(application, rigs, tmp_path, monkeypatch, reported, capfd, *, late_fail: bool) -> None:
    rig = rigs.open(tmp_path / "library", sessions=("A", "B", "C"))
    window = rig.window
    show(application, rig, "A")
    ordered(application, rig)
    reads = Reads(rig.library, monkeypatch)
    hold = rigs.hold(window, {"B": 1, "C": 1})
    if late_fail:  # U8: B's worker read fails late
        reads.fail("get_session", ERRORS["X1"], callers={"_read_selection"}, session="B", gui=False)
    select(window, "B")
    assert wait(application, lambda: hold.entered == ["B"])
    select(window, "C")
    after_c = window.details.toPlainText()
    hold.release("B")
    assert wait(application, lambda: hold.entered == ["B", "C"])  # B's answer was handled
    between = window.details.toPlainText()
    hold.release("C")
    settle(application, window)
    final = window.details.toPlainText()
    expect = Expect()
    expect.equal("details right after C", after_c, WAIT)
    expect.equal("stale details right after C (M24)", stale(after_c, "A", "B"), [])
    expect.equal("details after B's late answer", between, WAIT)
    expect.true("no B failure text", SAFE not in between, between)
    expect.true("C's details", final.startswith("세션: C\n녹음 상태: "), final)
    expect.equal("selection read order == submission order", hold.entered, ["B", "C"])
    if late_fail:
        reached = reads.count("get_session", callers={"_read_selection"}, session="B")
        expect.true("injection site reached", reached >= 1, reached)
    expect.equal("GUI selection reads (C-R1)", reads.gui_selection_reads(), [])
    expect.equal("excepthook", reported, [])
    expect.done()


def q4s(application, rigs, tmp_path, monkeypatch, reported, capfd, *, late_fail: bool) -> None:
    rig = rigs.open(tmp_path / "library", directory_only=("C",))
    window = rig.window
    show(application, rig, "A")
    ordered(application, rig)
    reads = Reads(rig.library, monkeypatch)
    hold = rigs.hold(window, {"B": 1})
    if late_fail:
        reads.fail("get_session", ERRORS["X1"], callers={"_read_selection"}, session="B", gui=False)
    select(window, "B")
    assert wait(application, lambda: hold.entered == ["B"])
    select(window, "C")  # DIRECTORY_ONLY: shown synchronously
    shown_c = window.details.toPlainText()  # U5: the observation is the oracle
    assert "폴더만 있음" in shown_c, shown_c
    log = DetailsLog(window)
    hold.release("B")
    assert wait(application, lambda: hold.finished == ["B"])
    settle(application, window)
    expect = Expect()
    expect.equal("details after B's late answer", window.details.toPlainText(), shown_c)
    expect.equal("details writes after B's answer", log.texts, [])
    expect.true("AI panel stays disabled", not rig.panel.isEnabled())
    if late_fail:
        reached = reads.count("get_session", callers={"_read_selection"}, session="B")
        expect.true("injection site reached", reached >= 1, reached)
    expect.equal("GUI selection reads (C-R1)", reads.gui_selection_reads(), [])
    expect.equal("excepthook", reported, [])
    expect.done()


def q8_health(application, rigs, tmp_path, monkeypatch, reported, capfd) -> None:
    rig = rigs.open(tmp_path / "library", health=("B",))
    window = rig.window
    show(application, rig, "A")
    ordered(application, rig)
    hold = rigs.hold(window, {"B": 1})
    select(window, "B")
    assert wait(application, lambda: hold.entered == ["B"])
    window.show_track_health_details()
    assert wait(application, lambda: not window.busy), seen(window)
    hold.release("B")
    settle(application, window)
    final = window.details.toPlainText()
    expect = Expect()
    expect.true("health result", any(tail in final for tail in HEALTH_TAILS), final)
    expect.true("no selection details", "녹음 상태:" not in final, final)
    expect.true("no chunk count", "확정 청크:" not in final, final)
    expect.equal("panel session", rig.panel.session_id, "B")
    expect.true("AI panel enabled", rig.panel.isEnabled())
    expect.equal("excepthook", reported, [])
    expect.done()


def q8_review(application, rigs, tmp_path, monkeypatch, reported, capfd, *, kind: str) -> None:
    rig = rigs.open(tmp_path / "library", sessions=("A",), unfinished=("B",))
    window = rig.window
    show(application, rig, "A")
    ordered(application, rig)
    hold = rigs.hold(window, {"B": 1})
    select(window, "B")  # read v0 is held
    assert wait(application, lambda: hold.entered == ["B"])
    if kind == "finalize":
        monkeypatch.setattr(window, "_confirm_finalize", lambda: True)
        window.finalize_selected()
        phrases = (FINALIZED, FINALIZE_NEXT)
    else:
        window.recover_selected()
        phrases = (RECOVER_NEXT,)
    assert wait(application, lambda: not window.busy), seen(window)
    log = DetailsLog(window)
    hold.release("B")
    settle(application, window)
    final = window.details.toPlainText()
    expect = Expect()
    for phrase in phrases:
        expect.true(f"review result: {phrase}", phrase in final, final)
    expect.true("no selection details", "녹음 상태:" not in final, final)
    generic = [text for text in log.texts if "녹음 상태:" in text]
    expect.equal("generic details written after v0", generic, [])
    expect.equal("excepthook", reported, [])
    expect.done()


def qg(application, rigs, tmp_path, monkeypatch, reported, capfd, *, destroy: bool) -> None:
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    show(application, rig, "A")
    ordered(application, rig)
    hold = rigs.hold(window, {"B": 1})
    select(window, "B")
    assert wait(application, lambda: hold.entered == ["B"])
    shown = window.details.toPlainText()
    expect = Expect()
    if destroy:
        rigs.shutdown_resources(rig)
        # The window's reader pool waits for the held read in its destructor: another
        # thread's timer releases it.
        timer = threading.Timer(0.3, hold.release_all)
        timer.start()
        window.deleteLater()
        QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        timer.join()
        expect.true("window destroyed", not shiboken6.isValid(window))
        delivered = wait(application, lambda: not window._selection_tasks)
        expect.true("late result delivered", delivered)
    else:
        window.close()  # closing requested; the shutdown waits for the held reader
        expect.true("closing requested", window._closing_requested)
        hold.release("B")
        expect.true("closed", wait(application, lambda: window._closing), seen(window))
        expect.equal("details after the late answer", window.details.toPlainText(), shown)
    expect.equal("held read finished", hold.finished, ["B"])
    expect.equal("excepthook", reported, [])
    err = capfd.readouterr().err
    expect.true("no deleted C++ object use", DELETED_CPP not in err, err[-400:])
    expect.done()


def q9(application, rigs, tmp_path, monkeypatch, reported, capfd) -> None:
    rig = rigs.open(tmp_path / "library", content=False)
    window = rig.window
    start(application, rig)
    ordered(application, rig)
    session = window.recorder.session_id
    hold = rigs.hold(window, {"B": 1})
    select(window, "B")
    assert wait(application, lambda: hold.entered == ["B"])
    escaped = attempt(window.stop_button.click)
    stopped = wait(
        application,
        lambda: not window.busy and window.recorder.capture_progress().control_mode == "ENDED",
    )
    still_held = hold.finished == []
    hold.release("B")
    settle(application, window)
    expect = Expect()
    expect.true("stop finished while the selection read was held (M23)", stopped, seen(window))
    expect.true("the selection read was still held", still_held, hold.finished)
    expect.equal("session state", rig.library.get_session(session).state, SessionState.FINALIZED)
    expect.equal("busy", window.busy, False)
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    expect.done()


def q10(application, rigs, tmp_path, monkeypatch, reported, capfd) -> None:
    """Two reads of the same selection (running + newest): the running one fails once, the
    newest succeeds. Every call supersedes (C-R1), so the failure is never applied (M22)."""
    rig = rigs.open(tmp_path / "library")
    window = rig.window
    show(application, rig, "A")
    ordered(application, rig)
    reads = Reads(rig.library, monkeypatch)
    hold = rigs.hold(window, {"A": 1})
    reads.fail("chunks", ERRORS["X4"], callers={"_read_selection"}, session="A", gui=False)
    log = DetailsLog(window)
    window._session_selected()  # the same-ID notification _render_sessions makes: read 1, held
    assert wait(application, lambda: hold.entered == ["A"])
    window._session_selected()  # again: read 2, the newest, queued behind read 1
    hold.release("A")
    settle(application, window)
    final = window.details.toPlainText()
    expect = Expect()
    expect.true("A's details", final.startswith("세션: A\n녹음 상태: CREATED\n"), final)
    expect.true("AI panel enabled", rig.panel.isEnabled())
    expect.equal("panel session", rig.panel.session_id, "A")
    expect.true("panel content kept", a_content(rig), a_content(rig))
    expect.true("superseded failure never shown", SAFE not in log.texts, log.texts)
    expect.true("no waiting text for the same selection", WAIT not in log.texts, log.texts)
    expect.equal("reads of A (running + newest)", hold.entered, ["A", "A"])
    reached = reads.count("chunks", callers={"_read_selection"}, session="A", gui=False)
    expect.true("injection site reached", reached >= 1, reached)
    expect.equal("GUI selection reads (C-R1)", reads.gui_selection_reads(), [])
    expect.equal("excepthook", reported, [])
    expect.done()


ORDER: dict[str, Callable[..., None]] = {
    "Q4-resB-resC-late-ok": lambda *a: q4(*a, late_fail=False),
    "Q4-resB-resC-late-fail": lambda *a: q4(*a, late_fail=True),
    "Q4S-directory-only-late-ok": lambda *a: q4s(*a, late_fail=False),
    "Q4S-directory-only-late-fail": lambda *a: q4s(*a, late_fail=True),
    "Q8-track-health-detail": q8_health,
    "Q8-review-details-recover": lambda *a: q8_review(*a, kind="recover"),
    "Q8-review-details-finalize": lambda *a: q8_review(*a, kind="finalize"),
    "QG-closing-requested": lambda *a: qg(*a, destroy=False),
    "QG-destroyed": lambda *a: qg(*a, destroy=True),
    "Q9-stop-while-selection-read-pending": q9,
    "Q10-superseded-same-selection-failure": q10,
}


@pytest.mark.parametrize("row", ORDER_ROWS, ids=ORDER_IDS)
def test_t2_selection_read_ordering(
    row: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
    capfd: pytest.CaptureFixture[str],
) -> None:
    ORDER[row](application, rigs, tmp_path, monkeypatch, reported, capfd)


@pytest.mark.parametrize("kind", COALESCE_ROWS, ids=COALESCE_IDS)
def test_t2_coalescing_continues_under_residue(
    kind: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """Q7: a real residue while a request runs and more are added; the newest one runs."""
    rig = rigs.open(tmp_path / "library", sessions=("A",), content=False)
    window = rig.window
    receipt(rig)
    (rig.root / "deletion-journal" / RESIDUE).write_bytes(b"{")
    gate, entered = rigs.gate(), threading.Event()
    calls: list[str] = []
    name = "unfinished_inventory" if kind == "inventory" else "pending_deletions"
    original = getattr(rig.library, name)

    def held() -> Any:
        calls.append(threading.current_thread().name)
        if len(calls) == 1:
            entered.set()
            assert gate.wait(15)
        return original()

    monkeypatch.setattr(rig.library, name, held)
    request = window.refresh_sessions if kind == "inventory" else window._refresh_pending
    request()
    assert entered.wait(15)
    for _ in range(3):  # coalesced behind the running one
        request()
    gate.set()
    settle(application, window)
    expect = Expect()
    expect.equal("reads (running + newest)", len(calls), 2)
    if kind == "inventory":
        stuck = (window._inventory_loading, window._inventory_requested, window._inventory_tasks)
    else:
        stuck = (window._pending_loading, window._pending_requested, window._pending_tasks)
    expect.equal("loading, request, tasks", stuck, (False, None, set()))
    expect.equal("excepthook", reported, [])
    expect.done()


@pytest.mark.parametrize("case", SAME_IDS, ids=SAME_IDS)
def test_t2_same_selection_failure_keeps_the_panel(
    case: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    """Q1S, a real damage form (GPB-R1-04): a FINALIZED session's chunk descriptor row is
    corrupted, so re-reading the same selection fails (X4 'Invalid JSON') while the inventory
    and the receipt stay clean: SAFE, no waiting text, the panel disabled but kept."""
    rig = rigs.open(tmp_path / "library", sessions=("B",), content=False)
    window = rig.window
    start(application, rig)
    assert rig.devices.mic.emit(480)
    stop(application, window)  # a real stop: FINALIZED with one sealed 480-frame chunk
    session = window.recorder.session_id
    assert sealed_frames(rig) == 480
    with ContentStore(rig.library) as store:
        line = [Segment("r1", 0, 1000, MARK + " recorded line")]
        rig.revisions = (store.create_transcript(session, line),)
    show(application, rig, session)
    assert a_content(rig), "the recorded session's AI content is not shown"
    receipt(rig)
    with closing(sqlite3.connect(rig.root / "library.sqlite")) as db:
        db.execute("UPDATE chunks SET descriptor='{' WHERE session_id=?", (session,))
        db.commit()
    expect = Expect()
    damaged = attempt(lambda: rig.library.chunks(session))
    expect.equal("the damaged row's read", damaged, "ValidationError('Invalid JSON')")
    items, _ = rig.library.unfinished_inventory()
    flagged = [item for item in items if item["session_id"] == session]
    expect.equal("inventory entries for the finalized session", flagged, [])
    expect.equal("receipt after the damage", rig.library.deletion_history_status(), READY)
    log = DetailsLog(window)
    escaped = attempt(window.refresh_sessions)  # selection unchanged
    settle(application, window)
    details = window.details.toPlainText()
    expect.equal("details", details, SAFE)
    expect.true("no recording state", "녹음 상태:" not in details, details)
    expect.true("no waiting text for the same selection", WAIT not in log.texts, log.texts)
    expect.true("AI panel disabled", not rig.panel.isEnabled())
    expect.equal("panel session kept (GD-25)", rig.panel.session_id, session)
    expect.true("panel content kept (GD-25)", a_content(rig), a_content(rig))
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    expect.done()


# --- L: accepted-time label (48 kHz, frames x 100 / rate) --------------------------------------


def l_rig(rigs: Rigs, tmp_path: Path) -> Rig:
    return rigs.open(tmp_path / "library", sessions=(), content=False)


def l05(application: QApplication, rig: Rig) -> None:
    """L03 (480 x 3 accepted) -> pause (E1: 1440 sealed) -> resume -> 480 x 2 -> tick."""
    window = rig.window
    for _ in range(3):
        assert rig.devices.mic.emit(480)
    window._tick()
    assert window.captured.text() == CAPTURED + "mic 0.03초"
    toggle(application, window, "PAUSED")
    assert sealed_frames(rig) == 1440
    toggle(application, window, "ACTIVE")
    for _ in range(2):
        assert rig.devices.mic.emit(480)
    window._tick()


def storage_failure(application: QApplication, rig: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
    """480 accepted, then its seal fails (the G05-FIX2-0002 seal failure, while live)."""

    class Small(RecordingService):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, chunk_frames=480, **kwargs)

    def fail_seal(writer: ChunkWriter) -> None:
        raise OSError("GSP01B injected seal failure")

    with monkeypatch.context() as patch:
        patch.setattr(desktop_module, "RecordingService", Small)
        patch.setattr(ChunkWriter, "seal", fail_seal)
        start(application, rig)
        assert rig.devices.mic.emit(480)
        assert wait(application, lambda: rig.window.recorder.capture_progress().storage_failed)


@pytest.mark.parametrize("row", L_ROWS, ids=L_IDS)
def test_l_accepted_time_label(
    row: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = l_rig(rigs, tmp_path)
    window = rig.window
    expect = Expect()
    escaped = ""
    if row == "L01":
        receipt(rig)
        expect.equal("captured at open", window.captured.text(), CAPTURED_NONE)
        expect.equal("accessible name", window.captured.accessibleName(), CAPTURED_NAME)
        escaped = attempt(window._tick)
        expect.equal("captured", window.captured.text(), CAPTURED_NONE)
    elif row in ("L08", "L09"):
        storage_failure(application, rig, monkeypatch)
        receipt(rig)
        if row == "L08":
            escaped = attempt(window._tick)
            indicator = window.indicator.text()
            expect.equal("captured", window.captured.text(), CAPTURED + "mic 0.01초")
            expect.equal("indicator", indicator, STORAGE_TICK)
            expect.equal("warning", window.warning.text(), STORAGE_ALERT)
            expect.true("no REC", "REC" not in indicator, indicator)
            expect.equal("sealed frames", sealed_frames(rig), 0)
        else:
            escaped = attempt(window._show_capture_status)
            expect.equal("indicator", window.indicator.text(), STORAGE_STATUS)
    else:
        start(application, rig, system=row == "L04")
        mic = rig.devices.mic
        accepted = {
            "L02": "mic 0.00초",
            "L03": "mic 0.03초",
            "L04": "mic 0.03초 · system 0.02초",
            "L05": "mic 0.05초",
            "L06": "mic 0.05초",
            "L07": "mic 0.05초",
            "L10": "mic 0.00초",
            "L11": "mic 0.06초",  # cached 1440 + current (960 + 480): 3 + 3 (M19: 0.03)
            "L13": "mic 0.01초",  # a new key: 0 + 480 (M17, the old cache reused: 0.04)
        }
        if row == "L03":
            for _ in range(3):
                assert mic.emit(480)
        elif row == "L04":
            assert mic.emit(1440)
            for _ in range(2):
                assert rig.devices.system.emit(441)
        elif row == "L10":
            assert mic.emit(1)
        elif row not in ("L02",):
            l05(application, rig)
        if row == "L06":
            window.busy = True
        elif row == "L07":
            stop(application, window)
        elif row == "L11":
            window.busy = True  # sealed 0.03 is cached; 480 more are accepted while busy
            assert rig.devices.mic.emit(480)
        elif row == "L12":
            session = window.recorder.session_id
            select(window, session)
            monkeypatch.setattr(
                QMessageBox, "question", lambda *args: QMessageBox.StandardButton.Yes
            )
            window.delete_selected()
            settle(application, window)
            assert window.recorder.recording is None
        elif row == "L13":
            stop(application, window)
            start(application, rig)  # a new recording (a new key) on the same microphone
            assert rig.devices.mic.emit(480)
            window.busy = True  # its first tick is busy; the old recording's cache remains
        receipt(rig)
        escaped = attempt(window._tick)
        window.busy = False
        captured = window.captured.text()
        if row == "L12":
            expect.equal("captured", captured, CAPTURED_NONE)
        else:
            expect.equal("captured", captured, CAPTURED + accepted[row])
        if row == "L03":
            expect.equal("sealed frames", sealed_frames(rig), 0)
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    expect.done()


# --- C-16c: the PAUSED notice (regression rows) ---------------------------------------------


@pytest.mark.parametrize(("sf", "ack", "fail"), C16P_ROWS, ids=C16P_IDS)
def test_c16p_paused_notice_priority(sf: int, ack: int, fail: int) -> None:
    facts = CaptureProgress(
        control_mode="PAUSED", storage_failed=bool(sf), ack_pending=bool(ack), failure=bool(fail)
    )
    assert capture_status(facts) == C16P_EXPECTED[(sf, ack, fail)]


@pytest.mark.parametrize("row", C16W_ROWS, ids=C16W_IDS)
def test_c16w_paused_notice_in_the_window(
    row: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    reported: list[str],
) -> None:
    rig = rigs.open(tmp_path / "library", sessions=(), content=False)
    window = rig.window
    start(application, rig)
    settle(application, window)
    receipt(rig)
    escaped = [attempt(window.pause_button.click)]  # the user's pause, not a suspend
    settle(application, window)
    assert window.recorder.capture_progress().control_mode == "PAUSED"
    assert window.power.resume_required is False
    if row == "next-tick":
        escaped.append(attempt(window._tick))
    elif row == "after-resume":
        escaped.append(attempt(window.pause_button.click))
        settle(application, window)
        assert window.recorder.capture_progress().control_mode == "ACTIVE"
    expect = Expect()
    indicator = window.indicator.text()
    if row == "after-resume":
        expect.true("no PAUSED notice", PAUSED not in indicator, indicator)
    else:
        expect.equal("indicator", indicator, PAUSED)
    expect.equal("escaped exceptions", (escaped, reported), ([""] * len(escaped), []))
    expect.done()
