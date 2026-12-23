"""Review probe (pA, non-author): controls while memory says ACTIVE but storage INTERRUPTED.

A mid-recording seal failure (library.register_chunk raising once, explicit injection)
makes the writer fail: the recording stops accepting and the session becomes INTERRUPTED,
while the desktop control_mode stays ACTIVE. Observed on BASE and candidate: controls after
a refresh, finalize permission, and the outcome of the enabled primary control.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from PySide6.QtCore import Qt

from tests.ui.test_operation_busy_ui import (  # noqa: F401 - fixtures by import
    Source,
    application,
    controls,
    fake_devices,
    reported,
    seen,
    wait,
    windows,
)

OUT = Path(os.environ.get("PROBE_OUT", "."))


def test_interrupted_while_memory_active(application, windows, tmp_path, monkeypatch, reported):
    source = Source()
    window, library = windows.recording(tmp_path / "library", source)
    session = window.recorder.session_id
    real_register = library.register_chunk
    calls = {"register": 0}

    def register(*args, **kwargs):
        calls["register"] += 1
        if calls["register"] == 1:
            raise OSError("probe: chunk registration failed once")
        return real_register(*args, **kwargs)

    monkeypatch.setattr(library, "register_chunk", register)
    deadline = time.monotonic() + 20
    emitted = 0
    refused = ""
    while time.monotonic() < deadline and not refused:
        for _ in range(200):
            try:
                source.emit()
            except Exception as error:  # noqa: BLE001 - submit refuses after storage failure
                refused = repr(error)
                break
            emitted += 1
        application.processEvents()
        if window.recorder.capture_progress().storage_failed:
            break
        time.sleep(0.01)
    assert wait(application, lambda: library.get_session(session).state.value == "INTERRUPTED")
    record = {
        "emitted": emitted,
        "submit_refused": refused,
        "mode": window.recorder.capture_progress().control_mode,
        "storage_failed": window.recorder.capture_progress().storage_failed,
        "db_state": library.get_session(session).state.value,
    }
    window.refresh_sessions()
    wait(application, lambda: not window._inventory_loading)
    for row in range(window.sessions.count()):
        if str(window.sessions.item(row).data(Qt.ItemDataRole.UserRole)) == session:
            window.sessions.setCurrentRow(row)
    window._update_controls()
    record["controls"] = controls(window)
    record["selected_current"] = window.selected_session() == session
    record["finalize_allowed"] = window._finalize_allowed()
    if window.stop_button.isEnabled():
        window.stop_recording()
        assert wait(application, lambda: not window.busy), seen(window)
        record["stop_click"] = {
            "warning": window.warning.text(),
            "mode": window.recorder.capture_progress().control_mode,
            "db_state": library.get_session(session).state.value,
            "controls": controls(window),
            "source_running": source.running,
        }
    if window.record_button.isEnabled():
        window.start_recording()
        assert wait(application, lambda: not window.busy), seen(window)
        record["record_click"] = {
            "warning": window.warning.text(),
            "mode": window.recorder.capture_progress().control_mode,
            "new_session": window.recorder.session_id != session,
            "old_db_state": library.get_session(session).state.value,
            "controls": controls(window),
        }
    record["reported"] = list(reported)
    (OUT / "interrupted.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), "utf8")
