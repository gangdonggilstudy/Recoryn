"""Root R2 reviewer probe: BASE vs r1 vs r2 controls for a live window (records, not judges).

Own harness and own injections (not the author's or pA's):
- S1 normal stop
- S2 DEFERRED stop: worker-thread record_capture_health fails once (product _defer_health),
  then capture_health_details fails once inside the library's _recover_capture_health, so the
  library's own except returns the DEFERRED health_recovery.
- S3 writer failure while ACTIVE: the second chunk append raises OSError (DB INTERRUPTED).
- S4 ENDED + real deletion-journal .tmp- residue after a normal stop, then healed.
Results go to the JSON file named by RCY_PROBE_OUT (one key per scenario).
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
import types
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

import recoryn.app.recording as rec_mod
from recoryn.app.desktop import DesktopRecorder
from recoryn.domain import AudioFormat, PCMBlock
from recoryn.storage import Library
from recoryn.ui.main import MainWindow

FMT = AudioFormat(48000, 1)
OUT = Path(os.environ["RCY_PROBE_OUT"])


def save(key: str, value: Any) -> None:
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    data[key] = value
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


@pytest.fixture(scope="module")
def app() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def devices(monkeypatch: pytest.MonkeyPatch) -> None:
    module = types.ModuleType("recoryn.capture.devices")
    module.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    module.list_devices = lambda: []  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", module)


class FakeSource:
    def __init__(self) -> None:
        self.ident: tuple[str, str, str] | None = None
        self.submit: Any = None
        self.seq = 0

    def start(self, session: str, track: str, epoch: str, submit: Any, on_health: Any) -> Any:
        self.ident, self.submit = (session, track, epoch), submit
        self.push()
        return FMT

    def push(self) -> bool:
        assert self.ident is not None
        t = time.monotonic_ns()
        block = PCMBlock(*self.ident, self.seq, FMT, 48, b"\x01\x00" * 48, t, t)
        self.seq += 1
        return bool(self.submit(block))

    def stop(self, timeout: float = 5.0) -> None:
        pass


def until(app: QApplication, pred: Any, timeout: float = 10.0) -> bool:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        app.processEvents()
        if pred():
            return True
        time.sleep(0.003)
    app.processEvents()
    return bool(pred())


def buttons(w: MainWindow) -> dict[str, bool]:
    return {
        "record": w.record_button.isEnabled(),
        "pause": w.pause_button.isEnabled(),
        "stop": w.stop_button.isEnabled(),
        "mic": w.microphone.isEnabled(),
        "devices": w.devices_button.isEnabled(),
    }


class Reads:
    def __init__(self, lib: Library, mp: pytest.MonkeyPatch) -> None:
        self.real = lib.get_session
        self.count = 0
        mp.setattr(lib, "get_session", self)

    def __call__(self, sid: str) -> Any:
        if threading.current_thread() is threading.main_thread():
            self.count += 1
        return self.real(sid)


def refresh(w: MainWindow, reads: Reads) -> dict[str, Any]:
    before = reads.count
    try:
        w._update_controls()
        err = ""
    except Exception as e:  # noqa: BLE001 - BASE raises here
        err = repr(e)
    return {"raised": err, "reads": reads.count - before, "controls": buttons(w)}


class Harness:
    def __init__(self, app: QApplication, root: Path) -> None:
        self.app = app
        self.root = root
        self.lib = Library(root)
        self.source = FakeSource()
        self.recorder = DesktopRecorder(self.lib, lambda device, loopback: self.source)
        self.w = MainWindow(self.lib, recorder=self.recorder)
        self.w.timer.stop()
        self.w.show()
        self.w.microphone.addItem("probe mic", "probe-mic")
        self.w.microphone.setCurrentIndex(self.w.microphone.count() - 1)
        assert until(app, lambda: not (self.w.busy or self.w._inventory_loading))

    def start(self) -> str:
        self.w.start_recording()
        assert until(self.app, lambda: not self.w.busy)
        assert self.recorder.capture_progress().control_mode == "ACTIVE"
        sid = self.recorder.session_id
        assert sid
        return sid

    def click_stop(self) -> None:
        self.w.stop_button.click()
        until(self.app, lambda: not self.w.busy)

    def state(self, reads: Reads, sid: str) -> str:
        try:
            return reads.real(sid).state.value
        except Exception as e:  # noqa: BLE001
            return "READ_FAILED " + repr(e)

    def select(self, sid: str) -> bool:
        until(self.app, lambda: not (self.w.busy or self.w._inventory_loading))
        for row in range(self.w.sessions.count()):
            if self.w.sessions.item(row).data(Qt.ItemDataRole.UserRole) == sid:
                self.w.sessions.setCurrentRow(row)
                return until(self.app, lambda: self.w.selected_session() == sid)
        return False

    def close(self) -> None:
        residue = self.root / "deletion-journal" / ".tmp-rr2-probe"
        if residue.exists():
            residue.unlink()
        for _ in range(3):
            if self.w._closing:
                break
            self.w.busy = False
            self.w._pending_suspend = False
            self.w.close()
            until(self.app, lambda: self.w._closing, timeout=8)
        if not self.w._closing:
            self.w._closing = True
            self.w.close()
        if self.recorder.recording is not None:
            try:
                self.recorder.recording.join_writer()
            except Exception:  # noqa: BLE001
                pass
        self.lib.close()


@pytest.fixture
def harness(app: QApplication, tmp_path: Path) -> Any:
    h = Harness(app, tmp_path / "lib")
    try:
        yield h
    finally:
        h.close()


def test_s1_normal_stop(harness: Harness, monkeypatch: pytest.MonkeyPatch) -> None:
    sid = harness.start()
    harness.click_stop()
    reads = Reads(harness.lib, monkeypatch)
    save("S1_normal_stop", {
        "mode": harness.recorder.capture_progress().control_mode,
        "db": harness.state(reads, sid),
        "refresh": refresh(harness.w, reads),
    })


def test_s2_deferred_stop(harness: Harness, monkeypatch: pytest.MonkeyPatch) -> None:
    lib = harness.lib
    sid = harness.start()
    fired = {"health": 0, "details": 0}
    real_record, real_details = lib.record_capture_health, lib.capture_health_details

    def record(session_id: str, health: Any) -> Any:
        if threading.current_thread() is not threading.main_thread() and not fired["health"]:
            fired["health"] += 1
            raise OSError("probe: health write failed once")
        return real_record(session_id, health)

    def details(session_id: str, **kw: Any) -> Any:
        frame = sys._getframe(1)
        inside = False
        while frame is not None:
            if frame.f_code.co_name == "_recover_capture_health":
                inside = True
                break
            frame = frame.f_back
        if inside and not fired["details"]:
            fired["details"] += 1
            raise OSError("probe: health detail read failed once")
        return real_details(session_id, **kw)

    monkeypatch.setattr(lib, "record_capture_health", record)
    monkeypatch.setattr(lib, "capture_health_details", details)
    harness.click_stop()
    reads = Reads(lib, monkeypatch)
    first = {
        "fired": dict(fired),
        "mode": harness.recorder.capture_progress().control_mode,
        "db": harness.state(reads, sid),
        "indicator": harness.w.indicator.text(),
        "warning": harness.w.warning.text(),
        "refresh": refresh(harness.w, reads),
    }
    first["selected_current"] = harness.select(sid)
    first["after_select_controls"] = buttons(harness.w)
    first["finalize_enabled_for_current"] = harness.w.finalize_button.isEnabled()
    nxt: dict[str, Any] = {}
    if harness.w.stop_button.isEnabled():
        harness.click_stop()
        nxt = {"action": "stop", "db": harness.state(reads, sid),
               "mode": harness.recorder.capture_progress().control_mode,
               "controls": buttons(harness.w), "warning": harness.w.warning.text()}
    elif harness.w.record_button.isEnabled():
        harness.w.record_button.click()
        until(harness.app, lambda: not harness.w.busy)
        nxt = {"action": "record", "db": harness.state(reads, sid),
               "session_now": harness.recorder.session_id == sid,
               "controls": buttons(harness.w), "warning": harness.w.warning.text()}
    first["next"] = nxt
    save("S2_deferred_stop", first)


def test_s3_writer_failure_active(harness: Harness, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = {"n": 0}
    base = rec_mod.ChunkWriter

    class Failing(base):  # type: ignore[misc, valid-type]
        def append(self, block: PCMBlock) -> None:
            calls["n"] += 1
            if calls["n"] == 2:
                raise OSError("probe: chunk append failed")
            super().append(block)

    monkeypatch.setattr(rec_mod, "ChunkWriter", Failing)
    sid = harness.start()
    harness.source.push()
    ok = until(harness.app, lambda: harness.recorder.capture_progress().storage_failed)
    reads = Reads(harness.lib, monkeypatch)
    until(harness.app, lambda: harness.state(reads, sid) == "INTERRUPTED", timeout=5)
    out: dict[str, Any] = {
        "storage_failed": ok,
        "mode": harness.recorder.capture_progress().control_mode,
        "db": harness.state(reads, sid),
        "refresh": refresh(harness.w, reads),
    }
    if harness.w.stop_button.isEnabled():
        harness.click_stop()
        out["after_stop"] = {"mode": harness.recorder.capture_progress().control_mode,
                             "warning": harness.w.warning.text(),
                             "refresh": refresh(harness.w, reads)}
    if harness.w.record_button.isEnabled():
        harness.w.record_button.click()
        until(harness.app, lambda: not harness.w.busy)
        out["after_record"] = {"new_session": harness.recorder.session_id not in (None, sid),
                               "mode": harness.recorder.capture_progress().control_mode,
                               "warning": harness.w.warning.text()}
    save("S3_writer_failure_active", out)


def test_s4_ended_residue(harness: Harness, monkeypatch: pytest.MonkeyPatch) -> None:
    sid = harness.start()
    harness.click_stop()
    reads = Reads(harness.lib, monkeypatch)
    residue = harness.root / "deletion-journal" / ".tmp-rr2-probe"
    residue.write_bytes(b"{")
    during = refresh(harness.w, reads)
    residue.unlink()
    healed = refresh(harness.w, reads)
    save("S4_ended_residue", {
        "mode": harness.recorder.capture_progress().control_mode,
        "db": harness.state(reads, sid),
        "during_residue": during,
        "healed": healed,
    })


def test_s5_ended_residue_press_stop(harness: Harness, monkeypatch: pytest.MonkeyPatch) -> None:
    """r2-only side path (author report 4.1): finalized + residue -> unknown -> Stop pressed."""
    sid = harness.start()
    harness.click_stop()
    reads = Reads(harness.lib, monkeypatch)
    residue = harness.root / "deletion-journal" / ".tmp-rr2-probe"
    residue.write_bytes(b"{")
    during = refresh(harness.w, reads)
    out: dict[str, Any] = {"during_residue": during, "stop_clicked": False}
    if harness.w.stop_button.isEnabled():
        harness.w.stop_button.click()
        until(harness.app, lambda: not harness.w.busy)
        progress = harness.recorder.capture_progress()
        out.update(
            stop_clicked=True,
            busy=harness.w.busy,
            mode=progress.control_mode,
            ack_pending=progress.ack_pending,
            warning=harness.w.warning.text(),
            indicator=harness.w.indicator.text(),
        )
    residue.unlink()
    out["healed"] = refresh(harness.w, reads)
    out["db_after_heal"] = harness.state(reads, sid)
    harness.w.close()
    out["first_close_done"] = until(harness.app, lambda: harness.w._closing, timeout=8)
    out["db_after_close"] = harness.state(reads, sid)
    save("S5_ended_residue_press_stop", out)
