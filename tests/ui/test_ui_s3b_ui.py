"""UI-S3-B (unit UI-S3-AB): recording control texts and the GUI's default library location.

DEF-GS01-15a (a busy resume keeps the accepted time), DEF-GS01-R9S (a pause/resume that can
decide nothing says so), DEF-P03-1 (an empty LOCALAPPDATA never puts the library below the
current folder) and GPB-R1-08 (the literal tuple of ``_recording_live``).

Hand table: docs/testing/ui-s3-ab-cases.md, section "UI-S3-B" -- 21 rows (sealed case space
build/ui-s3-b/case-space.md 8bab4d53ffbd80f0 and its UI-S3-AB addendum). A real MainWindow
with GS-P01b's device-free sources; every expected text and path is a hand literal.
"""

from __future__ import annotations

import ast
import importlib.util
import os
import sqlite3
import sys
import threading
import types
from collections.abc import Callable, Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication, QMessageBox

import recoryn.ui.main as main_module
from recoryn.ui.main import MainWindow
from tests.ui.test_gsp01b_safe_reads_ui import (
    MIC,
    SYSTEM,
    Expect,
    Reads,
    Rig,
    Rigs,
    attempt,
    receipt,
    sealed_frames,
    settle,
    start,
    stop,
    toggle,
    wait,
)

pytestmark = pytest.mark.ui

CAPTURED = "수락된 오디오 (저장 확정과 별개): "
UNKNOWN = "수락된 오디오 (저장 확정과 별개): 확인 불가"
# D-S3B-1 (the sealed proposal): the closed notice of a pause/resume that decided nothing.
PAUSE_UNKNOWN = (
    "녹음 상태를 확인하지 못해 일시정지·재개를 하지 않았습니다 · 새로고침한 뒤 다시 시도하세요."
)
ALERT = "장치 상태: S3B_ALERT_FIXTURE"

ROWS_15A = [f"S3B-15A-0{n}" for n in range(1, 7)]
ROWS_R9S = [f"S3B-R9S-0{n}" for n in range(1, 9)]
ROWS_P03 = [f"S3B-P03-0{n}" for n in range(1, 7)]
ROWS_R108 = ["S3B-R108-01"]
ROWS = ROWS_15A + ROWS_R9S + ROWS_P03 + ROWS_R108

R9S_CASES: dict[str, tuple[Callable[[str], BaseException], str, bool]] = {
    # row: (read failure, mode, an alert shows)
    "S3B-R9S-01": (lambda s: OSError("s3b read"), "ENDED", False),
    "S3B-R9S-02": (lambda s: OSError("s3b read"), "STOPPING", False),
    "S3B-R9S-03": (lambda s: OSError("s3b read"), "START_FAILED", False),
    "S3B-R9S-04": (lambda s: OSError("s3b read"), "IDLE", False),
    "S3B-R9S-05": (lambda s: KeyError(s), "ENDED", False),
    "S3B-R9S-06": (lambda s: ValueError("s3b read"), "ENDED", False),
    "S3B-R9S-07": (lambda s: sqlite3.OperationalError("s3b read"), "ENDED", False),
    "S3B-R9S-08": (lambda s: OSError("s3b read"), "ENDED", True),
}


def test_s3b_census() -> None:
    assert len(ROWS) == 21 and len(set(ROWS)) == 21
    assert set(R9S_CASES) == set(ROWS_R9S)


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


@pytest.fixture
def rigs(application: QApplication, monkeypatch: pytest.MonkeyPatch) -> Iterator[Rigs]:
    owner = Rigs(application, monkeypatch)
    try:
        yield owner
    finally:
        owner.release()


def recording_rig(rigs: Rigs, tmp_path: Path) -> Rig:
    return rigs.open(tmp_path / "library", sessions=(), content=False)


class HeldResume:
    """The real resume runs; its operation then waits, so busy holds with new epochs."""

    def __init__(self, window: MainWindow) -> None:
        self.window = window
        self.entered = threading.Event()
        self.go = threading.Event()
        real = window.power.resume

        def resume() -> Any:
            value = real()
            self.entered.set()
            assert self.go.wait(15), "the test never released the resume"
            return value

        window.power.resume = resume  # type: ignore[method-assign]

    def begin(self, application: QApplication) -> None:
        self.window.pause_resume()
        assert wait(application, self.entered.is_set)
        assert self.window.busy  # the epochs changed while the operation still runs

    def release(self, application: QApplication) -> None:
        self.go.set()
        assert wait(application, lambda: not self.window.busy)


def captured(window: MainWindow) -> str:
    return window.captured.text()


# --- 15a (6) ------------------------------------------------------------------------------


@pytest.mark.parametrize("row", ROWS_15A)
def test_s3b_busy_resume_keeps_the_accepted_time(
    row: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    rig = recording_rig(rigs, tmp_path)
    window = rig.window
    start(application, rig, system=row == "S3B-15A-06")
    receipt(rig)
    held = HeldResume(window)
    mic = rig.devices.mic
    expect = Expect()
    try:
        if row == "S3B-15A-06":
            assert mic.emit(1440)
            for _ in range(2):
                assert rig.devices.system.emit(441)
            window._tick()
            expect.equal("before", captured(window), CAPTURED + "mic 0.03초 · system 0.02초")
        elif row == "S3B-15A-04":
            for _ in range(3):
                assert mic.emit(480)  # no tick: nothing numeric was shown
        else:
            for _ in range(3):
                assert mic.emit(480)
            window._tick()
            expect.equal("before", captured(window), CAPTURED + "mic 0.03초")
            if row == "S3B-15A-03":
                assert mic.emit(480)  # accepted, never shown: the floor stays 0.03
            elif row == "S3B-15A-05":
                reads = Reads(rig.library, monkeypatch)
                reads.fail("chunks", lambda s: OSError("s3b chunks"), callers={"_tick"}, gui=True)
                window._tick()
                expect.equal("unknown tick", captured(window), UNKNOWN)
        toggle(application, window, "PAUSED")
        if row == "S3B-15A-03":
            expect.equal("sealed", sealed_frames(rig), 1920)
        held.begin(application)
        if row == "S3B-15A-06":
            assert rig.devices.mic.emit(480)
            assert rig.devices.system.emit(441)
        else:
            for _ in range(2):
                assert rig.devices.mic.emit(480)
        window._tick()
        busy_expected = {
            "S3B-15A-01": "mic 0.05초",
            "S3B-15A-02": "mic 0.05초",
            "S3B-15A-03": "mic 0.05초",  # the floor; the exact 0.06 comes once busy ends
            "S3B-15A-04": "mic 0.02초",  # nothing to carry, as before
            "S3B-15A-05": "mic 0.05초",
            "S3B-15A-06": "mic 0.04초 · system 0.03초",
        }[row]
        expect.equal("busy tick", captured(window), CAPTURED + busy_expected)
        if row == "S3B-15A-02":
            assert rig.devices.mic.emit(480)
            window._tick()  # the same busy, its key cached: no second floor
            expect.equal("second busy tick", captured(window), CAPTURED + "mic 0.06초")
    finally:
        held.release(application)
    if row == "S3B-15A-03":
        window._tick()
        expect.equal("after busy", captured(window), CAPTURED + "mic 0.06초")  # 1920 + 960
    expect.equal("escaped exceptions", reported, [])
    expect.done()


# --- R9S (8) ------------------------------------------------------------------------------


@pytest.mark.parametrize("row", ROWS_R9S)
def test_s3b_undecidable_pause_resume_says_so(
    row: str,
    application: QApplication,
    rigs: Rigs,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reported: list[str],
) -> None:
    error, mode, alert = R9S_CASES[row]
    rig = recording_rig(rigs, tmp_path)
    window = rig.window
    start(application, rig)
    recorder = window.recorder
    real_progress = recorder.capture_progress
    if mode == "ENDED":
        stop(application, window)  # the real path: the session id stays
    settle(application, window)
    receipt(rig)
    session = recorder.session_id
    assert session
    if mode != "ENDED":
        # The click cannot be pinned to these moments with the rig: only the mode differs.
        monkeypatch.setattr(
            recorder, "capture_progress", lambda: replace(real_progress(), control_mode=mode)
        )
    if alert:
        window._alert(ALERT)
    reads = Reads(rig.library, monkeypatch)
    reads.fail(
        "get_session",
        error,
        callers={"_recording_live", "pause_resume"},
        session=session,
        gui=True,
        times=50,
    )
    window._update_controls()  # an unknown live state keeps Pause usable
    assert window.pause_button.isEnabled()
    calls: list[str] = []
    real_resume, real_pause = window.power.resume, recorder.pause
    monkeypatch.setattr(window.power, "resume", lambda: calls.append("resume") or real_resume())
    monkeypatch.setattr(recorder, "pause", lambda: calls.append("pause") or real_pause())
    request, real_mode = window._capture_request, real_progress().control_mode
    escaped = attempt(window.pause_button.click)
    settle(application, window)
    expect = Expect()
    expect.equal("escaped exceptions", (escaped, reported), ("", []))
    reached = reads.count("get_session", callers={"pause_resume"}, session=session, gui=True)
    expect.equal("injection site reached", reached, 1)
    expect.equal("result area", window.operation_status.text(), PAUSE_UNKNOWN)
    expect.equal("warning", window.warning.text(), ALERT if alert else PAUSE_UNKNOWN)
    expect.equal(
        "nothing started", (calls, window.busy, window._capture_request), ([], False, request)
    )
    expect.equal(
        "recording facts", (real_progress().control_mode, recorder.session_id), (real_mode, session)
    )
    expect.done()


# --- DEF-P03-1 (6) ------------------------------------------------------------------------


def home_and_cwd(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    home, cwd = tmp_path / "home", tmp_path / "cwd"
    home.mkdir()
    cwd.mkdir()
    monkeypatch.setenv("USERPROFILE", str(home))  # Windows Path.home()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(cwd)
    return home, cwd


@pytest.mark.parametrize("row", ["S3B-P03-01", "S3B-P03-02", "S3B-P03-03"])
def test_s3b_default_root_helper(row: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home, _ = home_and_cwd(tmp_path, monkeypatch)
    appdata = tmp_path / "LocalAppData"
    environ = {
        "S3B-P03-01": {"LOCALAPPDATA": str(appdata)},
        "S3B-P03-02": {},
        "S3B-P03-03": {"LOCALAPPDATA": ""},
    }[row]
    expected = appdata / "Recoryn" if row == "S3B-P03-01" else home / "Recoryn"
    assert main_module._default_root(environ) == expected  # type: ignore[attr-defined]


@pytest.mark.parametrize("row", ["S3B-P03-04", "S3B-P03-05", "S3B-P03-06"])
def test_s3b_run_opens_the_library_at_the_default_root(
    row: str, application: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home, cwd = home_and_cwd(tmp_path, monkeypatch)
    appdata = tmp_path / "LocalAppData"
    if row == "S3B-P03-04":
        monkeypatch.setenv("LOCALAPPDATA", "")
        expected = home / "Recoryn"
    elif row == "S3B-P03-05":
        monkeypatch.delenv("LOCALAPPDATA", raising=False)
        expected = home / "Recoryn"
    else:
        monkeypatch.setenv("LOCALAPPDATA", str(appdata))
        expected = appdata / "Recoryn"
    opened: list[Path] = []

    def exec_(self: Any) -> int:
        found = [
            widget
            for widget in QApplication.topLevelWidgets()
            if isinstance(widget, MainWindow) and not widget._closing_requested
        ]
        assert len(found) == 1
        window = found[0]
        window.timer.stop()
        monkeypatch.setattr(window.model_panel, "request_attestation_check", lambda: None)
        settle(application, window)
        opened.append(Path(window.library.root).resolve())
        window.close()
        assert wait(application, lambda: window._closing)
        window.deleteLater()
        application.processEvents()
        return 0

    shown: list[tuple[object, ...]] = []
    monkeypatch.setattr(QApplication, "exec", exec_)
    # The modal dialog is recorded, never shown: an offscreen run must not block.
    monkeypatch.setattr(QMessageBox, "critical", lambda *given: shown.append(given))
    if row == "S3B-P03-06":
        assert main_module.run(None) == 0
        assert opened == [expected.resolve()]
        assert shown == []
    else:
        # G09a a-2b1 (seal addendum r8 R8-1, decisions a-2b r3 R7-3): without LOCALAPPDATA the
        # maintenance control namespace is a closed refusal (BQ-1, no guessed fallback). The
        # start ends with the closed-cause dialog and 1; the root stays where DEF-P03-1 put it
        # and nothing is created there.
        assert main_module.run(None) == 1
        assert opened == []
        assert len(shown) == 1
        parent, title, text = shown[0]
        assert parent is None and title == "Recoryn"
        assert isinstance(text, str) and "LOCALAPPDATA" in text
        assert "녹음 원본은 바꾸지 않았습니다" in text
        assert not expected.exists()
    assert not (cwd / "Recoryn").exists()  # never the current folder


# --- GPB-R1-08 (1) ------------------------------------------------------------------------


def test_s3b_recording_live_uses_the_safe_read_set() -> None:
    """S3B-R108-01: the source itself, parsed (no import of the boundary under test)."""
    spec = importlib.util.find_spec("recoryn.ui.main")
    assert spec is not None and spec.origin is not None
    tree = ast.parse(Path(spec.origin).read_text(encoding="utf-8"))
    window = next(
        node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "MainWindow"
    )
    method = next(
        node
        for node in window.body
        if isinstance(node, ast.FunctionDef) and node.name == "_recording_live"
    )
    handlers = [node for node in ast.walk(method) if isinstance(node, ast.ExceptHandler)]
    assert len(handlers) == 1
    caught = handlers[0].type
    assert isinstance(caught, ast.Name) and caught.id == "_SAFE_READ_ERRORS"
