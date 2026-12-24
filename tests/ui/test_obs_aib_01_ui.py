"""OBS-AIB-01: the AI bridge's deletion-history refusals (docs/testing/gs-p01-x1-tick-cases.md).

OBS-4: an AI operation refused by DELETION_HISTORY_UNAVAILABLE shows the same preparation
notice whether the store raised it as StateConflict or as ValidationError (the G11b live path
already treats both forms alike). OBS-3: a selected-session tick whose content load met a
transient history refusal loads again once the history is verified, and a permanent refusal
(a deletion intent) is not re-read on every tick. Real MainWindow (the resource policy UI
fixture), hand-written literals, load calls counted by the test itself.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QApplication

from recoryn.domain import StateConflict, ValidationError
from recoryn.models import ResourceRequest
from tests.e2e.test_ai_workflow import FakeSTT, finished, recording
from tests.ui.test_resource_policy_ui import Window, spin

pytestmark = pytest.mark.ui

HISTORY = "DELETION_HISTORY_UNAVAILABLE"
PREPARATION_BLOCKED = (
    "실행 준비 차단·작업 미접수 · 삭제 이력 확인 불가 · 새 전송 없음; "
    "삭제 이력을 확인한 뒤 다시 요청하세요"
)
HISTORY_REFUSED = "삭제 이력을 확인할 수 없어 내용을 다시 표시하지 못했습니다."
DELETED_REFUSED = "이 세션은 삭제됐거나 삭제가 진행 중이라 내용을 다시 표시하지 못했습니다."
UNREADABLE_REFUSED = "지금 이 내용을 읽을 수 없어 다시 표시하지 못했습니다."
OPERATION_FAILED = "AI 작업 중단: OPERATION_FAILED_MEDIA_PRESERVED · 원본은 보존됩니다."
OPERATION_ROWS = {"OBS-AIB-01-01": StateConflict, "OBS-AIB-01-02": ValidationError}


@pytest.fixture
def lone(tmp_path: Path) -> Iterator[Window]:
    mp = pytest.MonkeyPatch()
    window: Window | None = None
    try:
        window = Window(tmp_path, mp)
        yield window
    finally:
        if window is not None:
            window.close()
        mp.undo()


def counted_loads(panel: Any, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    calls: list[str] = []
    original = panel.load

    def load(session_id: str) -> None:
        calls.append(session_id)
        original(session_id)

    monkeypatch.setattr(panel, "load", load)
    return calls


def counted_paints(panel: Any, monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    calls: list[Any] = []
    original = panel.show_transcript

    def show_transcript(revision: Any) -> None:
        calls.append(revision)
        original(revision)

    monkeypatch.setattr(panel, "show_transcript", show_transcript)
    return calls


@pytest.mark.parametrize("row", list(OPERATION_ROWS), ids=list(OPERATION_ROWS))
def test_obs_aib_01_history_refusal_from_an_operation(lone: Window, row: str) -> None:
    app = QApplication.instance()
    bridge = lone.bridge
    error = OPERATION_ROWS[row](HISTORY)
    failed: list[str] = []

    def action() -> Any:
        raise error

    assert bridge.operation(action, failed=failed.append) is True
    spin(app, lambda: not bridge.busy)
    assert bridge.panel.job_status.text() == PREPARATION_BLOCKED
    assert failed == [HISTORY]


@pytest.mark.parametrize("row", ["OBS-AIB-01-03"], ids=["OBS-AIB-01-03"])
def test_obs_aib_01_transient_history_refusal_loads_again_after_verification(
    lone: Window, row: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    library, bridge, panel = lone.library, lone.bridge, lone.bridge.panel
    loads = counted_loads(panel, monkeypatch)
    painted = counted_paints(panel, monkeypatch)
    broken = break_journal_names(library, monkeypatch, "journal unreadable for this tick")
    bridge._last_snapshot = ""  # a new tick key: the next tick loads
    bridge.tick()
    assert broken["hits"] >= 1  # the injection reached the history check
    assert loads == [lone.session]
    assert panel.status.text() == HISTORY_REFUSED
    assert library.deletion_history_status()["status"] == "UNAVAILABLE"
    broken["on"] = False
    assert library.verify_deletion_history(fresh=True)["status"] == "READY"
    bridge.tick()
    assert loads == [lone.session, lone.session]
    assert panel.status.text() != HISTORY_REFUSED
    assert len(painted) == 1  # the notice was cleared by repainting once
    bridge._last_snapshot = ""  # one more good load of the same session and revision
    bridge.tick()
    assert len(loads) == 3 and len(painted) == 1  # no refusal before it: no repaint


@pytest.mark.parametrize("row", ["OBS-AIB-01-04"], ids=["OBS-AIB-01-04"])
def test_obs_aib_01_permanent_refusal_is_not_read_again_every_tick(
    lone: Window, row: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    library, bridge, panel = lone.library, lone.bridge, lone.bridge.panel
    loads = counted_loads(panel, monkeypatch)
    hits: list[int] = []

    def journal_names() -> frozenset[str]:
        hits.append(1)
        return frozenset({lone.session + ".json"})  # this session's deletion intent

    monkeypatch.setattr(library, "_writer_names", journal_names)
    bridge._last_snapshot = ""
    bridge.tick()
    assert hits  # the injection reached the intent check
    assert loads == [lone.session]
    assert panel.status.text() == DELETED_REFUSED
    assert library.deletion_history_status()["status"] == "READY"
    for _ in range(3):
        bridge.tick()
    assert loads == [lone.session]


def break_journal_names(
    library: Any, monkeypatch: pytest.MonkeyPatch, reason: str
) -> dict[str, Any]:
    """While ``on``, the deletion-intent journal names read raises OSError; counts hits."""
    original = library._writer_names
    state: dict[str, Any] = {"on": True, "hits": 0}

    def writer_names() -> Any:
        if state["on"]:
            state["hits"] += 1
            raise OSError(reason)
        return original()

    monkeypatch.setattr(library, "_writer_names", writer_names)
    return state


def refuse_once(panel: Any, monkeypatch: pytest.MonkeyPatch, error: BaseException) -> None:
    """The next active_transcript read raises ``error`` once, then reads normally."""
    original = panel.store.active_transcript
    pending = [error]

    def active_transcript(session_id: str) -> Any:
        if pending:
            raise pending.pop()
        return original(session_id)

    monkeypatch.setattr(panel.store, "active_transcript", active_transcript)


@pytest.mark.parametrize("row", ["OBS-AIB-01-05"], ids=["OBS-AIB-01-05"])
def test_obs_aib_01_a_jobs_own_history_refusal_keeps_its_notice(
    lone: Window, row: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """P9-01: the job's own read invalidates the receipt; the next ticks reload the content
    but never redraw the previous job's status over the preparation notice."""
    app = QApplication.instance()
    library, bridge, panel = lone.library, lone.bridge, lone.bridge.panel
    window = lone.window
    # The fixture's folder inventory runs off the GUI thread; let it finish first, or its
    # completion during the operation below (with the journal unreadable) empties the list.
    spin(app, lambda: not window._inventory_tasks and window._inventory_requested is None)
    bridge._last_snapshot = ""
    bridge.tick()  # the job-status key and a READY receipt are remembered
    assert library.deletion_history_status()["status"] == "READY"
    loads = counted_loads(panel, monkeypatch)
    broken = break_journal_names(library, monkeypatch, "journal unreadable inside the operation")
    raised: list[BaseException] = []
    failed: list[str] = []

    def action() -> Any:
        try:
            return panel.store.active_transcript(lone.session)  # the job's own read
        except Exception as error:
            raised.append(error)
            raise

    assert bridge.operation(action, failed=failed.append) is True
    spin(app, lambda: not bridge.busy)
    assert broken["hits"] >= 1  # the injection reached the job's own read
    assert [type(e).__name__ for e in raised] == ["ValidationError"]
    assert raised[0].args == (HISTORY,)
    assert library.deletion_history_status()["status"] == "UNAVAILABLE"
    assert panel.job_status.text() == PREPARATION_BLOCKED and failed == [HISTORY]
    assert window.selected_session() == lone.session  # the selection the ticks follow
    bridge.tick()
    assert panel.job_status.text() == PREPARATION_BLOCKED
    broken["on"] = False
    assert library.verify_deletion_history(fresh=True)["status"] == "READY"
    before = len(loads)
    bridge.tick()
    assert len(loads) == before + 1  # one content reload once the receipt is READY
    assert panel.job_status.text() == PREPARATION_BLOCKED
    assert panel.status.text() != HISTORY_REFUSED


@pytest.mark.parametrize("row", ["OBS-AIB-01-06"], ids=["OBS-AIB-01-06"])
def test_obs_aib_01_a_non_history_refusal_is_cleared_by_the_next_good_load(
    lone: Window, row: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """P9-02 (a): the flag follows any refusal notice the load wrote, not only the history."""
    panel = lone.bridge.panel
    painted = counted_paints(panel, monkeypatch)
    refuse_once(panel, monkeypatch, ValidationError("OBS_AIB_01_BROKEN"))
    panel.load(lone.session)
    assert panel.status.text() == UNREADABLE_REFUSED and painted == []
    panel.load(lone.session)  # the same session and revision, readable again
    assert len(painted) == 1 and panel.status.text() != UNREADABLE_REFUSED


@pytest.mark.parametrize("row", ["OBS-AIB-01-07"], ids=["OBS-AIB-01-07"])
def test_obs_aib_01_another_sessions_load_lowers_the_flag(
    lone: Window, row: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """P9-02 (b): a refusal on A, then two good loads of B: the second B load repaints 0."""
    panel = lone.bridge.panel
    monkeypatch.setattr(lone.service.runner, "submit", lone.real_submit)
    other = recording(lone.library)
    job = lone.service.transcribe(
        other,
        FakeSTT(),
        config_key="obs-aib-01-other",
        resource_request=ResourceRequest("stt", "LOCAL_CT2", "CPU_ONLY"),
    )
    assert finished(lone.service, job).state.value == "SUCCEEDED"
    refuse_once(panel, monkeypatch, ValidationError(HISTORY))
    panel.load(lone.session)
    assert panel.status.text() == HISTORY_REFUSED
    painted = counted_paints(panel, monkeypatch)
    panel.load(other)
    assert len(painted) == 1  # a new session repaints anyway
    panel.load(other)
    assert len(painted) == 1  # the flag went with the first B load


@pytest.mark.parametrize("row", ["OBS-AIB-01-08"], ids=["OBS-AIB-01-08"])
def test_obs_aib_01_other_error_types_are_not_the_history_notice(lone: Window, row: str) -> None:
    """O-2: like _live_tick, only StateConflict and ValidationError carry the history code."""
    app = QApplication.instance()
    bridge = lone.bridge
    failed: list[str] = []

    def action() -> Any:
        raise RuntimeError(HISTORY)

    assert bridge.operation(action, failed=failed.append) is True
    spin(app, lambda: not bridge.busy)
    assert bridge.panel.job_status.text() == OPERATION_FAILED
    assert failed == ["OPERATION_FAILED_MEDIA_PRESERVED"]


@pytest.mark.parametrize(
    ("row", "owner"),
    [("OBS-AIB-01-09-bridge", "bridge"), ("OBS-AIB-01-09-window", "window")],
    ids=["OBS-AIB-01-09-bridge", "OBS-AIB-01-09-window"],
)
def test_obs_aib_01_a_busy_tick_defers_the_content_reload(
    lone: Window, row: str, owner: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """PB3-01: while the bridge or the window is busy a changed receipt reloads nothing and
    leaves the job status alone; the first free tick reloads once, a receipt that stays
    UNAVAILABLE is not re-read on every tick, and the audit's READY reloads once more."""
    app = QApplication.instance()
    library, bridge, panel, window = lone.library, lone.bridge, lone.bridge.panel, lone.window
    spin(app, lambda: not window._inventory_tasks and window._inventory_requested is None)
    bridge._last_snapshot = ""
    bridge.tick()  # the job-status key and a READY receipt are remembered
    assert library.deletion_history_status()["status"] == "READY"
    job_status = panel.job_status.text()
    loads = counted_loads(panel, monkeypatch)
    broken = break_journal_names(
        library, monkeypatch, "journal unreadable for the panel's own read"
    )
    with pytest.raises(ValidationError) as refused:
        panel.store.active_transcript(lone.session)  # this read invalidates the receipt
    assert refused.value.args == (HISTORY,)
    assert library.deletion_history_status()["status"] == "UNAVAILABLE"
    holder: Any = bridge if owner == "bridge" else window
    holder.busy = True
    try:
        bridge.tick()
        assert len(loads) == 0  # busy: the changed receipt reloads nothing
        assert panel.job_status.text() == job_status
    finally:
        holder.busy = False
    bridge.tick()  # the first free tick: the deferred reload (refused again)
    assert len(loads) == 1 and panel.job_status.text() == job_status
    assert library.deletion_history_status()["status"] == "UNAVAILABLE"
    bridge.tick()  # still UNAVAILABLE: no reload on every tick
    assert len(loads) == 1 and panel.job_status.text() == job_status
    broken["on"] = False
    assert library.verify_deletion_history(fresh=True)["status"] == "READY"
    bridge.tick()
    assert len(loads) == 2 and panel.job_status.text() == job_status
