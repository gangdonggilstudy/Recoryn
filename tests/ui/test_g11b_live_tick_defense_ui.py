"""G11b-LIVE-TICK-DEFENSE: the recording-time live path never leaves the AI tick.

X-1 secondary defense (build/x1-live-tick, severity S1). ``DesktopAI._live_tick`` holds this
tick's provisional transcription when a read is refused, tells the AI panel once per state,
and runs independently of the selected-session sections of ``DesktopAI.tick``. The RS rows
hold with or without X1 (the MainWindow._tick isolation unit): the live path alone must
raise nothing, whatever MainWindow does with its own reads (review G11B-R1-01).

Case space: docs/testing/g11-resource-policy-cases.md section G11b-LIVE-TICK-DEFENSE
(families LA, LN, LI, RS; 25 rows). Expected texts are hand literals; no product constant is
imported for an oracle. The rig is the X-1 reproduction rig under the tests/ui isolation.
"""

from __future__ import annotations

import sqlite3
import sys
import threading
import time
import traceback
import types
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QApplication

import recoryn.app.recording as recording_module
from recoryn.app.desktop import DesktopRecorder
from recoryn.domain import AudioFormat, PCMBlock, StateConflict, ValidationError
from recoryn.providers import STTResult, TranscriptSegment
from recoryn.storage import Library
from recoryn.ui import ai_bridge
from recoryn.ui.main import MainWindow

FMT = AudioFormat(48000, 1)
RESIDUE = ".tmp-g11b-live-tick"
CANARY = "G11B_CANARY C:\\G11B\\secret tok-7c2d"
HOLD_HISTORY = "삭제 이력 확인 불가 · 임시 전사 보류"
HOLD_OTHER = "세션 상태 확인 불가 · 임시 전사 보류"
HOLDS = (HOLD_HISTORY, HOLD_OTHER)
DHU = "DELETION_HISTORY_UNAVAILABLE"
READY = {"status": "READY", "code": ""}
REC = "● REC · 녹음 중 · 로컬 저장"
STORAGE_INDICATOR = "저장 오류 · 녹음 지속을 확인할 수 없습니다"
STORAGE_ALERT = "확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요."
DEVICE_CODE = "DEVICE_INVALIDATED_FIXTURE"
DEVICE_ALERT = "장치 상태: " + DEVICE_CODE
DEVICE_INDICATOR = "장치 오류 · 일부 원본 보존 · 상태 확인 필요"
LIVE_CALLERS = ("_live_tick", "_live_step")


@pytest.fixture(scope="module")
def application() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def fake_devices(monkeypatch: pytest.MonkeyPatch) -> None:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)


class Provider:
    """Fake local STT worker; counts calls and never touches a network."""

    def __init__(self) -> None:
        self.calls: list[int] = []

    def transcribe(self, request: Any, context: Any = None) -> STTResult:
        self.calls.append(request.offset_ms)
        return STTResult(
            "fake",
            "local-model",
            (TranscriptSegment("line", request.offset_ms, request.offset_ms + 500, "fixture"),),
            True,
            outcome_known=True,
        )

    def close(self) -> None:
        pass


class Source:
    """Device-free capture source; blocks are emitted only when a row asks."""

    def __init__(self) -> None:
        self.running = False
        self.identity: tuple[str, str, str] | None = None
        self.submit: Callable[[Any], bool] | None = None
        self.on_health: Callable[[dict[str, Any]], None] | None = None
        self.sequence = 0

    def start(self, session: str, track: str, epoch: str, submit: Any, on_health: Any) -> Any:
        self.running = True
        self.identity = (session, track, epoch)
        self.submit, self.on_health = submit, on_health
        self.emit()
        return FMT

    def emit(self) -> bool:
        assert self.identity is not None and self.submit is not None
        now = time.monotonic_ns()
        block = PCMBlock(*self.identity, self.sequence, FMT, 48, b"\x00\x40" * 48, now, now)
        self.sequence += 1
        return bool(self.submit(block))

    def health(self, event: dict[str, Any]) -> None:
        assert self.on_health is not None
        self.on_health(event)

    def stop(self, timeout: float = 5.0) -> None:
        self.running = False


class Writes:
    """ChunkWriter subclass seam: counts appends; ``armed`` injects an OSError (control)."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.lock = threading.Lock()
        self.finished = 0
        self.refused: list[str] = []
        self.armed = False
        owner = self
        base = recording_module.ChunkWriter

        class Seam(base):  # type: ignore[misc, valid-type]
            def append_batch(self, blocks: Any) -> None:
                # DEF-WRITER-THROUGHPUT: the consumer appends batches; count each block
                for block in blocks:
                    self._append_one(block)

            def _append_one(self, block: PCMBlock) -> None:
                if owner.armed:
                    error = OSError("fixture: injected storage failure")
                    with owner.lock:
                        owner.refused.append(repr(error))
                    raise error
                try:
                    super().append_batch((block,))
                except BaseException as error:
                    with owner.lock:
                        owner.refused.append(repr(error))
                    raise
                with owner.lock:
                    owner.finished += 1

        monkeypatch.setattr(recording_module, "ChunkWriter", Seam)

    def snapshot(self) -> tuple[int, list[str]]:
        with self.lock:
            return self.finished, list(self.refused)


class Refusal:
    """Raise ``error`` from ``owner.name`` only when the direct caller is one of ``callers``.

    Other callers (the recorder, the selected-session panel load, MainWindow._tick) get the
    original method, so a row refuses exactly the live-path read it names.
    """

    def __init__(
        self, monkeypatch: pytest.MonkeyPatch, owner: Any, name: str, callers: tuple[str, ...]
    ) -> None:
        self.error: BaseException | None = None
        self.raised = 0
        original = getattr(owner, name)

        def refused(*args: Any, **kwargs: Any) -> Any:
            caller = sys._getframe(1).f_code.co_name
            if self.error is not None and caller in callers:
                self.raised += 1
                raise self.error
            return original(*args, **kwargs)

        monkeypatch.setattr(owner, name, refused)


def wait(application: QApplication, predicate: Callable[[], bool], timeout: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.002)
    application.processEvents()
    return predicate()


def recoryn_frames(tb: Any) -> list[tuple[str, str]]:
    """(file name, function) of the product frames only, outermost first."""
    return [
        (Path(frame.filename).name, frame.name)
        for frame in traceback.extract_tb(tb)
        if "/src/recoryn/" in frame.filename.replace("\\", "/")
    ]


class Rig:
    def __init__(self, application: QApplication, tmp_path: Path, monkeypatch: Any) -> None:
        self.app = application
        self.monkeypatch = monkeypatch
        self.provider = Provider()
        monkeypatch.setattr(ai_bridge, "LocalSTTProcess", lambda *a, **k: self.provider)
        self.writes = Writes(monkeypatch)  # installed before recording starts
        self.source = Source()
        self.root = tmp_path / "library"
        self.library = Library(self.root)
        self.recorder = DesktopRecorder(self.library, lambda device, loopback: self.source)
        self.window = MainWindow(self.library, recorder=self.recorder)
        self.window.timer.stop()  # every tick is driven by the test
        self.window.show()
        self.bridge = self.window.ai_bridge
        self.transcribe_calls = 0
        self.texts: list[str] = []
        window = self.window
        model = tmp_path / "model"
        model.mkdir()
        for name in ("model.bin", "config.json", "tokenizer.json"):
            (model / name).write_bytes(b"synthetic-" + name.encode())
        window.local_model.setText(str(model))
        registry = window.model_panel.confirmations
        snapshot = window.model_panel.model_snapshot(model)
        assert registry.confirm(
            snapshot, shown=registry.key(snapshot), accepted=True, acknowledged=True
        )
        real_transcribe = self.bridge._transcribe

        def counted(**kwargs: Any) -> None:
            self.transcribe_calls += 1
            real_transcribe(**kwargs)

        monkeypatch.setattr(self.bridge, "_transcribe", counted)
        status = self.bridge.panel.job_status
        real_set = status.setText

        def recorded(text: str) -> None:
            self.texts.append(text)
            real_set(text)

        monkeypatch.setattr(status, "setText", recorded)
        window.microphone.addItem("fake mic", "fake-id")
        window.microphone.setCurrentIndex(window.microphone.count() - 1)
        assert wait(application, lambda: not (window.busy or window._inventory_loading))
        window.start_recording()
        assert wait(application, lambda: not window.busy)
        assert self.recorder.capture_progress().control_mode == "ACTIVE"
        self.session = self.recorder.session_id
        self.recording = self.recorder.recording
        assert wait(application, lambda: self.writes.snapshot() == (self.source.sequence, []))
        assert self.library.deletion_history_status() == READY  # receipt premise (RV-02)

    @property
    def residue(self) -> Path:
        return self.root / "deletion-journal" / RESIDUE

    def holds(self) -> list[str]:
        return [text for text in self.texts if text in HOLDS]

    def settle(self) -> None:
        assert wait(self.app, lambda: not self.bridge.busy and not self.window.busy)

    def live(self) -> BaseException | None:
        """One direct DesktopAI._live_tick(); returns what escaped it."""
        try:
            self.bridge._live_tick()
        except Exception as error:  # noqa: BLE001 - the observation itself
            return error
        return None

    def stored_state(self) -> str | None:
        uri = (self.root / "library.sqlite").as_uri() + "?mode=ro"
        connection = sqlite3.connect(uri, uri=True, timeout=1)
        try:
            row = connection.execute(
                "SELECT state FROM sessions WHERE session_id=?", (self.session,)
            ).fetchone()
        finally:
            connection.close()
        return None if row is None else str(row[0])

    def main_tick(self) -> dict[str, Any]:
        """One MainWindow._tick() (with or without X1); the escaped error and its recoryn frames."""
        error: BaseException | None = None
        try:
            self.window._tick()
        except Exception as caught:  # noqa: BLE001 - the observation itself
            error = caught
        self.app.processEvents()
        return {
            "error": error,
            "frames": [] if error is None else recoryn_frames(error.__traceback__),
            "indicator": self.window.indicator.text(),
            "warning": self.window.warning.text(),
        }

    def timer_emit(self) -> list[list[tuple[str, str]]]:
        seen: list[list[tuple[str, str]]] = []
        with self.monkeypatch.context() as patch:
            patch.setattr(
                sys, "excepthook", lambda kind, value, tb: seen.append(recoryn_frames(tb))
            )
            self.window.timer.timeout.emit()
            self.app.processEvents()
        return seen

    def release(self) -> None:
        window = self.window
        if self.residue.exists():
            self.residue.unlink()
        for _ in range(3):
            if window._closing:
                break
            window.busy = False  # cleanup-only rescue
            window._pending_suspend = False
            try:
                window.close()
            except Exception:  # noqa: BLE001 - cleanup only
                pass
            wait(self.app, lambda: window._closing, timeout=10)
        if not window._closing:
            window._closing = True
            window.close()
        if self.recorder.recording is not None:
            try:
                self.recorder.recording.join_writer()
            except Exception:  # noqa: BLE001 - cleanup only
                pass
        self.library.close()


@pytest.fixture
def rig(
    application: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Rig]:
    owner = Rig(application, tmp_path, monkeypatch)
    try:
        yield owner
    finally:
        owner.release()


def no_canary(rig: Rig) -> None:
    for text in (rig.bridge.panel.job_status.text(), rig.window.warning.text(), *rig.texts):
        assert CANARY not in text and "G11B_CANARY" not in text


# --- LA: _live_tick alone -------------------------------------------------------------------

LA: dict[str, tuple[str, Callable[[], BaseException] | None, str | None]] = {
    "G11B-LA-01": ("residue", None, HOLD_HISTORY),
    "G11B-LA-02": ("get_session", lambda: StateConflict(DHU), HOLD_HISTORY),
    "G11B-LA-03": ("get_session", lambda: StateConflict("CONTENT_SESSION_MISSING"), HOLD_OTHER),
    "G11B-LA-04": ("get_session", lambda: KeyError(CANARY), HOLD_OTHER),
    "G11B-LA-05": ("get_session", lambda: OSError(CANARY), HOLD_OTHER),
    "G11B-LA-06": ("get_session", lambda: sqlite3.OperationalError(CANARY), HOLD_OTHER),
    "G11B-LA-07": ("history", lambda: sqlite3.OperationalError(CANARY), HOLD_OTHER),
    "G11B-LA-08": ("job", lambda: KeyError(CANARY), HOLD_OTHER),
    "G11B-LA-09": ("chunks", lambda: ValidationError(DHU), HOLD_HISTORY),
    "G11B-LA-10": ("get_session", lambda: TypeError(CANARY), None),
}


@pytest.mark.parametrize("case", list(LA), ids=list(LA))
def test_live_tick_holds_a_refused_read(case: str, rig: Rig) -> None:
    point, make, expected = LA[case]
    bridge = rig.bridge
    rig.window.live_stt.setChecked(True)
    if point == "job":
        # A previous live job is recorded for the session, so this tick reads its record
        # through service.jobs.get (no sealed chunk exists yet to start a real one).
        bridge._service()
        bridge._live_jobs[rig.session] = "g11b-previous-live-job"
    jobs_before = dict(bridge._live_jobs)
    calls_before = list(rig.provider.calls)
    refusal: Refusal | None = None
    if point == "residue":
        rig.residue.write_bytes(b"{")
    else:
        assert make is not None
        owner, name, callers = {
            "get_session": (rig.library, "get_session", LIVE_CALLERS),
            "history": (bridge._history, "list_for_session", LIVE_CALLERS),
            "job": (bridge.service.jobs if bridge.service else None, "get", LIVE_CALLERS),
            "chunks": (rig.library, "chunks", ("_transcribe",)),
        }[point]
        assert owner is not None
        refusal = Refusal(rig.monkeypatch, owner, name, callers)
        refusal.error = make()
    escaped = rig.live()
    busy_after = bridge.busy
    rig.app.processEvents()
    if refusal is not None:
        assert refusal.raised == 1  # the named read was the one refused (not vacuous)
    if expected is None:  # outside the safe set: never hidden
        assert type(escaped) is TypeError
        assert rig.holds() == []
        return
    assert escaped is None, repr(escaped)
    assert busy_after is False and bridge._live_jobs == jobs_before
    assert rig.session not in bridge._live_blocked  # held for this tick only
    assert rig.holds() == [expected]
    assert bridge.panel.job_status.text() == expected
    no_canary(rig)
    rig.settle()
    assert rig.provider.calls == calls_before


# --- LN: one notice per state ---------------------------------------------------------------

LN: dict[str, tuple[tuple[str, ...], list[str]]] = {
    "G11B-LN-01": (("H", "H", "H"), [HOLD_HISTORY]),
    "G11B-LN-02": (("H", "H", "G", "H"), [HOLD_HISTORY, HOLD_OTHER, HOLD_HISTORY]),
    "G11B-LN-03": (("H", "ok", "H"), [HOLD_HISTORY, HOLD_HISTORY]),
    "G11B-LN-04": (("H", "off", "on", "H"), [HOLD_HISTORY]),
}


@pytest.mark.parametrize("case", list(LN), ids=list(LN))
def test_live_hold_is_told_once_per_state(case: str, rig: Rig) -> None:
    steps, expected = LN[case]
    rig.window.live_stt.setChecked(True)
    refusal = Refusal(rig.monkeypatch, rig.library, "get_session", LIVE_CALLERS)
    for step in steps:
        if step == "off":
            rig.window.live_stt.setChecked(False)
        elif step == "on":
            rig.window.live_stt.setChecked(True)
            continue
        else:
            refusal.error = {
                "H": StateConflict(DHU),
                "G": KeyError(CANARY),
                "ok": None,
            }[step]
        assert rig.live() is None
        rig.settle()
    assert rig.holds() == expected
    no_canary(rig)


@pytest.mark.parametrize("case", ["G11B-LN-05"], ids=["G11B-LN-05"])
def test_live_hold_state_includes_the_recording_session(case: str, rig: Rig) -> None:
    """Session A held -> stop -> a new recording B held with the same code: told again."""
    rig.window.live_stt.setChecked(True)
    refusal = Refusal(rig.monkeypatch, rig.library, "get_session", LIVE_CALLERS)
    refusal.error = StateConflict(DHU)
    first = rig.session
    assert rig.live() is None
    rig.settle()
    assert rig.holds() == [HOLD_HISTORY]
    rig.window.stop_recording()  # no live tick while stopped: the hold is not cleared
    rig.settle()
    rig.window.start_recording()
    rig.settle()
    second = rig.recorder.session_id
    assert second and second != first
    assert rig.live() is None
    rig.settle()
    assert refusal.raised == 2
    assert rig.holds() == [HOLD_HISTORY, HOLD_HISTORY]  # (session, code) is the state
    no_canary(rig)


# --- LI: independent of the other DesktopAI.tick sections -----------------------------------


@pytest.mark.parametrize(
    "case",
    ["G11B-LI-01", "G11B-LI-02", "G11B-LI-03", "G11B-LI-04"],
    ids=["G11B-LI-01", "G11B-LI-02", "G11B-LI-03", "G11B-LI-04"],
)
def test_live_path_runs_whatever_the_selected_sections_do(case: str, rig: Rig) -> None:
    bridge = rig.bridge
    rig.window.live_stt.setChecked(True)
    order: list[str] = []  # "selected" = a selected-session section ran, "live" = _transcribe
    model_panel = rig.window.model_panel
    real_attest = model_panel.request_attestation_check
    counted = bridge._transcribe  # the rig's counting wrapper

    def attest(*args: Any, **kwargs: Any) -> Any:
        order.append("selected")
        return real_attest(*args, **kwargs)

    def transcribe(**kwargs: Any) -> None:
        order.append("live")
        counted(**kwargs)

    rig.monkeypatch.setattr(model_panel, "request_attestation_check", attest)
    rig.monkeypatch.setattr(bridge, "_transcribe", transcribe)
    calls_before = rig.transcribe_calls
    if case in ("G11B-LI-01", "G11B-LI-02"):
        error = ValueError(CANARY) if case == "G11B-LI-01" else TypeError(CANARY)

        def first_section() -> None:
            raise error

        rig.monkeypatch.setattr(bridge, "_name_policy_control", first_section)
        with pytest.raises(type(error)) as raised:
            bridge.tick()
        assert raised.value is error  # the selected-section failure still propagates
        assert "selected" not in order  # the selected sections stopped at the first one
        assert rig.transcribe_calls == calls_before + 1  # ...and the live path still ran
        assert rig.holds() == []
    elif case == "G11B-LI-04":
        bridge.tick()  # the normal path: the selected sections first, then the live path
        assert order == ["selected", "live"]
        assert rig.transcribe_calls == calls_before + 1
        assert rig.holds() == []
    else:
        refusal = Refusal(rig.monkeypatch, rig.library, "get_session", LIVE_CALLERS)
        refusal.error = StateConflict(DHU)
        bridge.tick()  # nothing escapes
        assert order == ["selected"] and refusal.raised == 1
        assert rig.transcribe_calls == calls_before
        assert rig.holds() == [HOLD_HISTORY]
    rig.settle()
    no_canary(rig)


# --- RS: the X-1 reproduction rows from the ai_bridge side (with or without X1) -------------

RS: dict[str, tuple[bool, bool, str]] = {  # residue, live STT, fault
    "G11B-RS-01": (True, True, "storage"),  # R-S
    "G11B-RS-02": (True, True, "device"),  # R-D
    "G11B-RS-03": (True, False, "storage"),  # R-S-off
    "G11B-RS-04": (False, True, "storage"),  # C-S
    "G11B-RS-05": (False, True, "device"),  # C-D
    "G11B-RS-06": (True, True, "storage"),  # R-S, then the residue disappears
}


def inject(rig: Rig, *, residue: bool, fault: str) -> None:
    if residue:
        rig.residue.write_bytes(b"{")
    if fault == "storage":
        if not residue:
            rig.writes.armed = True  # control: the same failure without any residue
        assert rig.source.emit() is True  # one more block reaches the real writer
        assert wait(rig.app, lambda: rig.recording.storage_failed)
        assert wait(rig.app, lambda: not rig.recording.worker_alive, timeout=30)
    else:
        rig.source.health({"event": "error", "code": DEVICE_CODE})


@pytest.mark.parametrize("case", list(RS), ids=list(RS))
def test_reproduction_rows_hold_with_or_without_x1(case: str, rig: Rig) -> None:
    residue, live, fault = RS[case]
    rig.window.live_stt.setChecked(live)
    baseline = rig.main_tick()
    assert baseline["error"] is None and baseline["indicator"] == REC
    rig.settle()
    inject(rig, residue=residue, fault=fault)
    calls_before = list(rig.provider.calls)
    ticks = [rig.main_tick() for _ in range(3)]
    reports = rig.timer_emit()
    for item in ticks:  # never an ai_bridge frame, with or without X1
        assert all(name != "ai_bridge.py" for name, _ in item["frames"]), item["frames"]
    assert len(reports) <= 1
    assert all(name != "ai_bridge.py" for report in reports for name, _ in report)
    indicator, alert = (
        (STORAGE_INDICATOR, STORAGE_ALERT)
        if fault == "storage"
        else (DEVICE_INDICATOR, DEVICE_ALERT)
    )
    assert all(item["indicator"] == indicator for item in ticks)
    assert all(item["warning"] == alert for item in ticks)
    if residue:
        # X1-independent: either nothing escapes (X1 isolates MainWindow's reads), or only
        # MainWindow's own chunks read refuses (no X1, the R-S-off shape).
        for item in ticks:
            error = item["error"]
            if error is not None:
                assert type(error) is ValidationError and error.args == (DHU,)
                assert item["frames"][0] == ("main.py", "_tick")
                assert item["frames"][1] == ("library.py", "chunks"), item["frames"]
        assert rig.provider.calls == calls_before  # provisional transcription held
    else:
        assert all(item["error"] is None for item in ticks) and reports == []
    if fault == "storage":  # C-L6: the recording path is the BASE one
        refused = rig.writes.snapshot()[1]
        assert len(refused) == 1
        if residue:
            assert "Incomplete deletion intent" in refused[0]
        assert rig.stored_state() == ("RECORDING" if residue else "INTERRUPTED")
    if residue and live:
        assert rig.holds() == [HOLD_HISTORY]  # once, across three ticks and the timer
    else:
        assert rig.holds() == []
    if case == "G11B-RS-05":
        assert rig.transcribe_calls >= 2  # the live path reached _transcribe on every tick
    if case == "G11B-RS-06":
        rig.residue.unlink()  # the cause disappears (a later cleanup or AV release)
        healed = rig.main_tick()
        assert healed["error"] is None, healed["frames"]
        assert healed["indicator"] == STORAGE_INDICATOR
        rig.settle()
        assert rig.holds() == [HOLD_HISTORY]  # not repeated after the residue is gone
    no_canary(rig)
