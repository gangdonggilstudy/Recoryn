"""Assemble tests/ui/test_x1_tick_isolation_ui.py: root's X-1 rig (build/x1-live-tick,
08fb1151...) verbatim from ``class Provider`` up to ``def dump`` + the new rows."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01-x1-tick-fix")  # r2 copy
SRC = pathlib.Path("D:/project/Recoryn/build/x1-live-tick/test_x1_live_tick.py")
OUT = ROOT / "r2/candidate/tests/ui/test_x1_tick_isolation_ui.py"
src = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest().startswith("08fb1151")
start, end = src.index("class Provider:"), src.index("def dump(")
rig = src[start:end].rstrip("\n") + "\n"
LONG = (
    "def rig(application: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch)"
    " -> Iterator[Rig]:\n"
)
assert rig.count(LONG) == 1  # the only line ruff format would rewrap
rig = rig.replace(
    LONG,
    "def rig(\n    application: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch\n"
    ") -> Iterator[Rig]:\n",
)
HEAD = '''"""GS-P01-X1-TICK-FIX: recording facts are shown before, and apart from, the AI tick.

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


'''
tail = (ROOT / "r2/work/test_tail.py").read_bytes().decode("utf-8")
text = HEAD + rig + tail
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
