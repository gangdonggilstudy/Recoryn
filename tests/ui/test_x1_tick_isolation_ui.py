"""GS-P01-X1-TICK-FIX: recording facts are shown before, and apart from, the AI tick.

Case space: docs/testing/gs-p01-x1-tick-cases.md (16 rows). A deletion-journal ``.tmp-``
residue during a recording makes the writer refuse appends; with live transcription on,
``DesktopAI._live_tick`` used to raise on every tick and hide the storage failure (X-1, S1).
The rig (device-free source, synthetic model, fake STT, ChunkWriter seam) is the root
reproduction's (build/x1-live-tick/test_x1_live_tick.py). Hand oracles; every tick is
driven by the test, except one lenient real-timer row.
"""

from __future__ import annotations

import os
import sqlite3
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

import recoryn.app.recording as recording_module
from recoryn.app.desktop import DesktopRecorder
from recoryn.domain import AudioFormat, PCMBlock, StateConflict
from recoryn.providers import STTResult, TranscriptSegment
from recoryn.storage import Library
from recoryn.ui import ai_bridge
from recoryn.ui.main import MainWindow

FMT = AudioFormat(48000, 1)
RESIDUE = ".tmp-x1-live-tick"
REC = "● REC · 녹음 중 · 로컬 저장"
STORAGE_INDICATOR = "저장 오류 · 녹음 지속을 확인할 수 없습니다"
STORAGE_ALERT = "확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요."
DEVICE_CODE = "DEVICE_INVALIDATED_FIXTURE"
DEVICE_ALERT = "장치 상태: " + DEVICE_CODE
DEVICE_INDICATOR = "장치 오류 · 일부 원본 보존 · 상태 확인 필요"


@pytest.fixture(scope="module")
def application() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def fake_devices(monkeypatch: pytest.MonkeyPatch) -> None:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)


class Provider:
    """Fake local STT worker (test_live_ui pattern); counts calls, never touches a network."""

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


# --- device-free capture source and writer seam -------------------------------------------


class Source:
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


def wait(application: QApplication, predicate: Callable[[], bool], timeout: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.002)
    application.processEvents()
    return predicate()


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
        self.reported: list[str] = []
        self.transcribe_calls = 0
        window = self.window
        # Live transcription configured with a synthetic model and this run's confirmation.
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
        real_transcribe = window.ai_bridge._transcribe

        def counted(**kwargs: Any) -> None:
            self.transcribe_calls += 1
            real_transcribe(**kwargs)

        monkeypatch.setattr(window.ai_bridge, "_transcribe", counted)
        window.microphone.addItem("fake mic", "fake-id")
        window.microphone.setCurrentIndex(window.microphone.count() - 1)
        assert wait(application, lambda: not (window.busy or window._inventory_loading))
        window.start_recording()
        assert wait(application, lambda: not window.busy)
        assert self.recorder.capture_progress().control_mode == "ACTIVE"
        self.session = self.recorder.session_id
        self.recording = self.recorder.recording
        # W0: every block emitted so far was appended before any fault.
        assert wait(application, lambda: self.writes.snapshot() == (self.source.sequence, []))

    @property
    def residue(self) -> Path:
        return self.root / "deletion-journal" / RESIDUE

    def stored_state(self) -> str | None:
        """Session state straight from SQLite (read-only); get_session itself may refuse."""
        uri = (self.root / "library.sqlite").as_uri() + "?mode=ro"
        connection = sqlite3.connect(uri, uri=True, timeout=1)
        try:
            row = connection.execute(
                "SELECT state FROM sessions WHERE session_id=?", (self.session,)
            ).fetchone()
        finally:
            connection.close()
        return None if row is None else str(row[0])

    def facts(self) -> dict[str, Any]:
        window = self.window
        progress = self.recorder.capture_progress()
        health = self.recording.health_snapshot()
        return {
            "indicator": window.indicator.text(),
            "warning": window.warning.text(),
            "elapsed": window.elapsed.text(),
            "track_health": window.track_health.text(),
            "captured": window.captured.text(),
            "history_status": window.history_status.text(),
            "meter_mic": window.meters["mic"].value() if "mic" in window.meters else None,
            "control_mode": progress.control_mode,
            "accepting": bool(health["accepting"]),
            "storage_failed": bool(health["storage_failed"]),
            "worker_alive": self.recording.worker_alive,
            "source_running": self.source.running,
            "stored_state": self.stored_state(),
            "busy": window.busy,
            "stop_enabled": window.stop_button.isEnabled(),
            "writes": self.writes.snapshot(),
            "transcribe_calls": self.transcribe_calls,
            "stt_calls": list(self.provider.calls),
        }

    def tick(self, *, sentinels: bool = False) -> dict[str, Any]:
        """One deterministic MainWindow._tick(); returns the exception chain and the facts.

        With ``sentinels`` every field _tick may write is set to a marker first, so the
        result shows which _tick sections actually ran (a marker left = section skipped).
        """
        window = self.window
        if sentinels:
            window.indicator.setText("SENTINEL-INDICATOR")
            window.warning.setText("SENTINEL-WARNING")
            window.track_health.setText("SENTINEL-TRACK-HEALTH")
            window.captured.setText("SENTINEL-CAPTURED")
            if "mic" in window.meters:
                window.meters["mic"].setValue(77)
        window.elapsed.setText("SENTINEL-ELAPSED")
        calls_before = self.transcribe_calls
        error: BaseException | None = None
        try:
            window._tick()
        except Exception as caught:  # noqa: BLE001 - the observation itself
            error = caught
        self.app.processEvents()
        frames = (
            [
                f"{Path(f.filename).parent.name}/{Path(f.filename).name}:{f.lineno}:{f.name}"
                for f in traceback.extract_tb(error.__traceback__)
                if f"{os.sep}recoryn{os.sep}" in f.filename
            ]
            if error is not None
            else []
        )
        result = {
            "error": None if error is None else repr(error),
            "error_type": None if error is None else type(error).__name__,
            "error_args": None if error is None else list(error.args),
            "frames": frames,
            "live_tick_reached_transcribe": self.transcribe_calls > calls_before,
            "sentinels": sentinels,
            **self.facts(),
        }
        if sentinels:
            result["sections"] = {
                "S0 elapsed": result["elapsed"] != "SENTINEL-ELAPSED",
                "S2/S3/S5 indicator": result["indicator"] != "SENTINEL-INDICATOR",
                "S2/S5/S6 warning(alert)": result["warning"] != "SENTINEL-WARNING",
                "S4 track_health": result["track_health"] != "SENTINEL-TRACK-HEALTH",
                "S7 captured": result["captured"] != "SENTINEL-CAPTURED",
                "S8 meter": result["meter_mic"] != 77,
            }
        return result

    def timer_emit(self) -> dict[str, Any]:
        """The production entry: QTimer.timeout -> _tick, with PySide6's slot error report."""
        seen: list[str] = []
        before = (self.window.indicator.text(), self.window.warning.text())
        with self.monkeypatch.context() as patch:
            patch.setattr(sys, "excepthook", lambda kind, value, tb: seen.append(repr(value)))
            self.window.timer.timeout.emit()
            self.app.processEvents()
        return {
            "excepthook": seen,
            "indicator_changed": self.window.indicator.text() != before[0],
            "warning_changed": self.window.warning.text() != before[1],
            **self.facts(),
        }

    def stop_click(self) -> dict[str, Any]:
        seen: list[str] = []
        with self.monkeypatch.context() as patch:
            patch.setattr(sys, "excepthook", lambda kind, value, tb: seen.append(repr(value)))
            direct = ""
            try:
                self.window.stop_button.click()
            except Exception as error:  # noqa: BLE001
                direct = repr(error)
            settled = wait(self.app, lambda: not self.window.busy)
        return {"direct": direct, "settled": settled, "excepthook": seen, **self.facts()}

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


def inject(rig: Rig, *, residue: bool, fault: str) -> dict[str, Any]:
    """Create the residue (optional) and then the storage or device fault."""
    if residue:
        rig.residue.write_bytes(b"{")
    timing: dict[str, float] = {}
    if fault == "storage":
        if not residue:
            rig.writes.armed = True  # control: the same failure without any residue
        started = time.monotonic()
        assert rig.source.emit() is True  # one more block reaches the real writer
        assert wait(rig.app, lambda: rig.recording.storage_failed), rig.facts()
        timing["storage_failed_s"] = round(time.monotonic() - started, 3)
        assert wait(rig.app, lambda: not rig.recording.worker_alive, timeout=30), rig.facts()
        timing["writer_exit_s"] = round(time.monotonic() - started, 3)
    elif fault == "device":
        rig.source.health({"event": "error", "code": DEVICE_CODE})
    return {"timing": timing, **rig.facts()}


# --- rows (docs/testing/gs-p01-x1-tick-cases.md section 3) ---------------------------------

UNKNOWN_CAPTURED = "수락된 오디오 (저장 확정과 별개): 확인 불가"
CAPTURED_PREFIX = "수락된 오디오 (저장 확정과 별개): mic "
ALL_SECTIONS = {
    "S0 elapsed": True,
    "S2/S3/S5 indicator": True,
    "S2/S5/S6 warning(alert)": True,
    "S4 track_health": True,
    "S7 captured": True,
    "S8 meter": True,
    "S9 pending deletions": True,
    "S9 before the AI tick": True,
}
PENDING_MARK = "SENTINEL-PENDING"
PENDING_UNCONFIRMED = "삭제 이력 확인 불가 · 마지막으로 확인한 목록을 확인 전 상태로 보여줍니다. "


def order_spy(owner: Any, name: str, label: str, order: list[str]) -> Callable[[], None]:
    """Wrap ``owner.name`` to append ``label`` and call the real code; returns the undo."""
    had = name in vars(owner)
    saved = vars(owner).get(name)
    real = getattr(owner, name)

    def spy(*args: Any, **kwargs: Any) -> Any:
        order.append(label)
        return real(*args, **kwargs)

    setattr(owner, name, spy)

    def undo() -> None:
        if had:
            setattr(owner, name, saved)
        else:
            delattr(owner, name)

    return undo


def marked_tick(rig: Rig) -> dict[str, Any]:
    """``rig.tick(sentinels=True)`` plus the pending-deletion area (S9, pB X1R-PB-01).

    An unconfirmed pending entry is shown for this one tick (that branch reads only the
    count). deletion_status is read right after _tick, before rig.tick's processEvents,
    so only _tick could have replaced its marker. An order spy shows the area refreshed
    before the AI tick was called, also when the AI tick does not fail.
    """
    window = rig.window
    saved = (window._pending_deletions, window._pending_unconfirmed)
    window._pending_deletions = {"x1-ghost": {"session_id": "x1-ghost", "media_present": False}}
    window._pending_unconfirmed = True
    window.deletion_status.setText(PENDING_MARK)
    original = window._tick
    seen: dict[str, str] = {}
    order: list[str] = []
    undo = [
        order_spy(window, "_show_pending_deletions", "pending", order),
        order_spy(window.ai_bridge, "tick", "ai_tick", order),
    ]

    def tick_then_read() -> None:
        try:
            original()
        finally:
            seen["pending"] = window.deletion_status.text()

    window._tick = tick_then_read  # type: ignore[method-assign]
    try:
        result = rig.tick(sentinels=True)
    finally:
        del window._tick
        for step in reversed(undo):
            step()
        window._pending_deletions, window._pending_unconfirmed = saved
    result["pending_text"] = seen["pending"]
    result["order"] = order
    result["sections"]["S9 pending deletions"] = seen["pending"] != PENDING_MARK
    result["sections"]["S9 before the AI tick"] = order[:2] == ["pending", "ai_tick"]
    if result["sections"]["S9 pending deletions"]:
        assert PENDING_UNCONFIRMED in seen["pending"]  # hand literal of the shown branch
    return result


READY = {"status": "READY", "code": ""}

# case: (residue, live transcription, fault)
FACT_ROWS: dict[str, tuple[bool, bool, str]] = {
    "X1-R-S": (True, True, "storage"),
    "X1-R-S-off": (True, False, "storage"),
    "X1-R-D": (True, True, "device"),
    "X1-R-D-off": (True, False, "device"),
    "X1-C-S": (False, True, "storage"),
    "X1-C-D": (False, True, "device"),
}
KINDS: dict[str, Callable[[], BaseException]] = {
    "KeyError": lambda: KeyError("x1-fixture"),
    "StateConflict": lambda: StateConflict("X1_FIXTURE_CONFLICT"),
    "OSError": lambda: OSError("fixture: storage read failed"),
    "sqlite3": lambda: sqlite3.OperationalError("fixture: database is locked"),
}


def start(rig: Rig, *, live: bool) -> None:
    rig.window.live_stt.setChecked(live)
    baseline = rig.tick()
    assert baseline["error"] is None and baseline["indicator"] == REC
    if live:
        assert baseline["live_tick_reached_transcribe"]  # the live path is engaged
    assert rig.library.deletion_history_status() == READY  # receipt premise (RV-02)


def expected_texts(fault: str) -> tuple[str, str]:
    if fault == "storage":
        return STORAGE_INDICATOR, STORAGE_ALERT
    return DEVICE_INDICATOR, DEVICE_ALERT


@pytest.mark.parametrize("case", sorted(FACT_ROWS))
def test_recording_facts_show_on_the_first_tick(case: str, rig: Rig) -> None:
    residue, live, fault = FACT_ROWS[case]
    start(rig, live=live)
    inject(rig, residue=residue, fault=fault)
    rig.window._started_at = time.monotonic() - 3661
    ticks = [rig.tick() for _ in range(3)]  # ticks[0] is the very first tick after the fault
    marked = marked_tick(rig)
    timer = rig.timer_emit()
    indicator, warning = expected_texts(fault)
    for item in ticks + [marked]:
        assert item["error"] is None, item["error"]
    for item in ticks:
        assert item["indicator"] == indicator and item["warning"] == warning
        assert item["elapsed"].startswith("01:01:0")
        assert item["control_mode"] == "ACTIVE" and item["source_running"]
        expected_state = "INTERRUPTED" if fault == "storage" and not residue else "RECORDING"
        assert item["stored_state"] == expected_state
        if residue:
            assert item["captured"] == UNKNOWN_CAPTURED
        else:
            assert item["captured"].startswith(CAPTURED_PREFIX)
    assert marked["sections"] == ALL_SECTIONS
    assert timer["excepthook"] == []
    if fault == "storage":
        assert all(item["storage_failed"] and not item["accepting"] for item in ticks)


def test_unisolated_ai_failure_still_follows_the_recording_facts(
    rig: Rig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """X1-XO-tick: an error outside the safe set is not isolated, but comes last."""
    start(rig, live=True)
    inject(rig, residue=False, fault="storage")
    calls: list[int] = []

    def failing() -> None:
        calls.append(1)
        raise RuntimeError("fixture: unexpected AI failure")

    monkeypatch.setattr(rig.window.ai_bridge, "tick", failing)
    marked = marked_tick(rig)
    assert calls == [1]
    assert marked["error_type"] == "RuntimeError"
    assert marked["sections"] == ALL_SECTIONS
    assert marked["indicator"] == STORAGE_INDICATOR and marked["warning"] == STORAGE_ALERT


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_ai_tick_failure_is_isolated(kind: str, rig: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
    """X1-TICK-<kind>"""
    start(rig, live=True)
    inject(rig, residue=False, fault="storage")
    calls: list[int] = []

    def failing() -> None:
        calls.append(1)
        raise KINDS[kind]()

    monkeypatch.setattr(rig.window.ai_bridge, "tick", failing)
    ticks = [rig.tick() for _ in range(2)]
    marked = marked_tick(rig)
    timer = rig.timer_emit()
    assert len(calls) == 4  # every tick reached the AI tick
    for item in ticks + [marked]:
        assert item["error"] is None, item["error"]
    assert all(item["indicator"] == STORAGE_INDICATOR for item in ticks)
    assert all(item["captured"].startswith(CAPTURED_PREFIX) for item in ticks)
    assert marked["sections"] == ALL_SECTIONS
    assert timer["excepthook"] == []


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_chunks_failure_is_isolated(kind: str, rig: Rig, monkeypatch: pytest.MonkeyPatch) -> None:
    """X1-CHUNKS-<kind>: only the tick's own chunks read fails."""
    start(rig, live=False)
    inject(rig, residue=False, fault="storage")
    original = rig.library.chunks
    fired: list[int] = []

    def chunks(session_id: str) -> Any:
        if sys._getframe(1).f_code.co_name == "_tick":
            fired.append(1)
            raise KINDS[kind]()
        return original(session_id)

    monkeypatch.setattr(rig.library, "chunks", chunks)
    ticks = [rig.tick() for _ in range(2)]
    marked = marked_tick(rig)
    timer = rig.timer_emit()
    assert len(fired) == 4
    for item in ticks + [marked]:
        assert item["error"] is None, item["error"]
    assert all(item["captured"] == UNKNOWN_CAPTURED for item in ticks)
    assert all(item["indicator"] == STORAGE_INDICATOR for item in ticks)
    assert marked["sections"] == ALL_SECTIONS
    assert timer["excepthook"] == []


def test_real_timer_shows_the_storage_failure(rig: Rig) -> None:
    """X1-TIMER-R-S (wall clock, lenient): the real 250 ms timer, residue + live STT."""
    start(rig, live=True)
    inject(rig, residue=True, fault="storage")
    seen: list[str] = []
    with rig.monkeypatch.context() as patch:
        patch.setattr(sys, "excepthook", lambda kind, value, tb: seen.append(repr(value)))
        rig.window.timer.start(250)
        started = time.monotonic()
        try:
            wait(rig.app, lambda: time.monotonic() - started >= 1.2, timeout=3)
        finally:
            rig.window.timer.stop()
    facts = rig.facts()
    assert seen == []
    assert facts["indicator"] == STORAGE_INDICATOR and facts["warning"] == STORAGE_ALERT
    assert facts["captured"] == UNKNOWN_CAPTURED
