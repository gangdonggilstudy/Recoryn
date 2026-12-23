"""Review probe (pA, non-author): controls after a stop whose finalization is DEFERRED.

The recorder's stop returns successfully (control_mode ENDED) while the session stays
unfinalized (health recovery deferred -> DB PAUSED). Observed on BASE and candidate:
which controls are enabled, and whether a second Stop can finalize. Explicit injection:
capture_health_pending -> True and recover_session raising once (worker thread only).
Reuses the author's module helpers (Source, Windows, wait, controls) by import.
"""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path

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


def test_deferred_stop_controls(application, windows, tmp_path, monkeypatch, reported):
    source = Source()
    window, library = windows.recording(tmp_path / "library", source)
    session = window.recorder.session_id
    calls = {"recover": 0}
    real_pending = library.capture_health_pending
    real_recover = library.recover_session

    def pending(session_id):
        if threading.current_thread() is not threading.main_thread():
            return True
        return real_pending(session_id)

    def recover(session_id, **kwargs):
        calls["recover"] += 1
        if calls["recover"] == 1:
            raise RuntimeError("probe: health recovery deferred once")
        return real_recover(session_id, **kwargs)

    monkeypatch.setattr(library, "capture_health_pending", pending)
    monkeypatch.setattr(library, "recover_session", recover)
    window.stop_recording()
    assert wait(application, lambda: not window.busy), seen(window)
    first = {
        "mode": window.recorder.capture_progress().control_mode,
        "db_state": library.get_session(session).state.value,
        "controls": controls(window),
        "recover_calls": calls["recover"],
    }
    second = None
    after = {}
    from PySide6.QtCore import Qt

    wait(application, lambda: not window._inventory_loading)
    for row in range(window.sessions.count()):
        if str(window.sessions.item(row).data(Qt.ItemDataRole.UserRole)) == session:
            window.sessions.setCurrentRow(row)
    after["selected_current"] = window.selected_session() == session
    after["finalize_allowed"] = window._finalize_allowed()
    if window.record_button.isEnabled():
        window.start_recording()
        assert wait(application, lambda: not window.busy), seen(window)
        after["record_click"] = {
            "warning": window.warning.text(),
            "db_state": library.get_session(session).state.value,
            "controls": controls(window),
            "recorder_session_same": window.recorder.session_id == session,
        }
    if window.stop_button.isEnabled():
        monkeypatch.setattr(library, "capture_health_pending", real_pending)
        window.stop_recording()
        assert wait(application, lambda: not window.busy), seen(window)
        second = {
            "db_state": library.get_session(session).state.value,
            "controls": controls(window),
        }
    record = {"first": first, "after": after, "second_stop": second, "reported": list(reported)}
    (OUT / "deferred-stop.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    print(json.dumps(record))
