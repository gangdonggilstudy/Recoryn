"""Review probe (pA, non-author): which branch OB-05's first stop takes, and the heal-close.

Repeats the OB-05 flow (real deletion-journal residue while recording -> Stop -> heal ->
Close) and records, per run: storage_failed after the first stop, the DB state, whether the
first close after healing finished, and if not, whether a second close finished. No
assertion on the branch; the record is the observation.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from tests.ui.test_operation_busy_ui import (  # noqa: F401 - fixtures by import
    RESIDUE,
    Source,
    application,
    fake_devices,
    reported,
    wait,
    windows,
)

OUT = Path(os.environ.get("PROBE_OUT", "."))


@pytest.mark.parametrize("run", range(24))
def test_ob05_branch(run, application, windows, tmp_path, monkeypatch, reported):
    source = Source()
    root = tmp_path / "library"
    window, library = windows.recording(root, source)
    session = window.recorder.session_id
    residue = root / "deletion-journal" / RESIDUE
    residue.write_bytes(b"{")
    window.stop_button.click()
    assert wait(application, lambda: not window.busy)
    progress = window.recorder.capture_progress()
    record = {
        "run": run,
        "after_stop": {
            "mode": progress.control_mode,
            "storage_failed": progress.storage_failed,
            "warning": window.warning.text(),
        },
    }
    residue.unlink()
    record["db_after_heal"] = library.get_session(session).state.value
    window.close()
    first = wait(application, lambda: window._closing, timeout=15)
    record["first_close"] = {"closed": first, "warning": window.warning.text()}
    if not first:
        window.close()
        record["second_close"] = {"closed": wait(application, lambda: window._closing, timeout=15)}
    record["reported"] = list(reported)
    with (OUT / "ob05-branch.jsonl").open("a", encoding="utf8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
