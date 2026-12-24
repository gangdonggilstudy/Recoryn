"""GS-P09a-FU (decisions-r9 (a)): a new unselected machine transcript is announced once.

Sealed case space: build/gs-p09a-fu/case-space.md (GS09AFU-01..08), r2 addendum A-6
(build/gs-p09a-fu/r2/seal-addenda.md: 05b, 05c, 07b). Real MainWindow through the
G-P12c Rig; the announcements are the ones the panel's announcer actually emitted (its sink,
after the once-per-meaning filter). Expected counts, wording and politeness are hand literals.
"""

from __future__ import annotations

import sqlite3
import sys
import types
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from PySide6.QtWidgets import QApplication

import recoryn.jobs as jobs_module
from recoryn.domain import AudioFormat
from recoryn.ui import a11y
from tests.ui.test_content_deletion_slots_ui import SEGMENTS, Rig, deliver, pump, selection_idle

pytestmark = pytest.mark.ui

MACHINE_NOTICE = "선택되지 않은 새 자동 전사 결과가 있습니다 · 판 목록에서 비교한 뒤 선택하세요."
FMT = AudioFormat(48000, 1)
U, V = "u1", "v1"
# GS09AFU-08: the G12 table, by hand (13 existing kinds unchanged + the new polite one).
TABLE = {
    "PREPARATION_BLOCKED": "assertive",
    "QUEUED": "polite",
    "RUNNING": "polite",
    "CANCEL_REQUESTED": "polite",
    "LOCAL_ACK": "polite",
    "REMOTE_UNKNOWN": "assertive",
    "REVOCATION_PERSISTED": "polite",
    "SELECTION_CONFLICT": "assertive",
    "BLOCKED": "assertive",
    "BACKOFF": "polite",
    "ABANDONED": "polite",
    "FAILED": "assertive",
    "NEW_ACTIVE_SUMMARY": "polite",
    "NEW_MACHINE_RESULT": "polite",
}


@pytest.fixture(scope="module")
def app() -> QApplication:
    existing = QApplication.instance()
    return existing if isinstance(existing, QApplication) else QApplication([])


@pytest.fixture
def rig(app: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Rig]:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)
    built = Rig(app, tmp_path, monkeypatch, (U, V))
    try:
        yield built
    finally:
        built.close()


def attempt(rig: Rig, session: str) -> Any:
    job = rig.jobs.create("transcription", uuid4().hex)
    rig.jobs.bind_session(job.job_id, session)
    return rig.jobs.claim(job.job_id, "gs09a-fu")


def new_machine_result(rig: Rig, session: str, *, select: bool = False) -> str:
    """A later STT result: selected (published against the active one) or an unselected
    candidate (against a stale expectation, so the active transcript is unchanged)."""
    store = rig.panel.store
    active = store.active_transcript(session)["revision_id"]
    return store.publish_transcript(
        rig.jobs,
        attempt(rig, session),
        session,
        SEGMENTS,
        expected_active=active if select else uuid4().hex,
    )


def poll(rig: Rig, session: str = U) -> None:
    """One content panel poll: the panel's load delivered in a Qt slot (GS-P09a A-14)."""
    deliver(rig.app, lambda: rig.panel.load(session))


def show(rig: Rig, session: str = U) -> None:
    rig.select(session)
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(rig.window))
    assert rig.panel.session_id == session


def announced(rig: Rig) -> list[tuple[str, str]]:
    """(message, politeness) of every announcement emitted on the machine notice."""
    target = rig.panel.machine_notice
    return [(message, politeness) for who, message, politeness in rig.said.seen if who is target]


def test_fu01_a_new_unselected_result_is_announced_once(rig: Rig) -> None:
    """GS09AFU-01"""
    show(rig)
    assert announced(rig) == []
    focused = rig.app.focusWidget()
    new_machine_result(rig, U)
    poll(rig)
    assert rig.panel.machine_notice.text() == MACHINE_NOTICE
    assert announced(rig) == [(MACHINE_NOTICE, "polite")]
    assert rig.app.focusWidget() is focused
    assert rig.slot_errors == []


def test_fu02_repeated_polls_stay_silent(rig: Rig) -> None:
    """GS09AFU-02"""
    show(rig)
    new_machine_result(rig, U)
    poll(rig)
    for _ in range(3):
        poll(rig)
    assert announced(rig) == [(MACHINE_NOTICE, "polite")]


def test_fu03_a_newer_result_is_announced_again(rig: Rig) -> None:
    """GS09AFU-03"""
    show(rig)
    new_machine_result(rig, U)
    poll(rig)
    new_machine_result(rig, U)
    poll(rig)
    poll(rig)
    assert announced(rig) == [(MACHINE_NOTICE, "polite"), (MACHINE_NOTICE, "polite")]


def test_fu04_a_selected_result_is_not_announced(rig: Rig) -> None:
    """GS09AFU-04"""
    show(rig)
    new_machine_result(rig, U, select=True)
    poll(rig)
    poll(rig)
    assert rig.panel.machine_notice.text() == ""
    assert announced(rig) == []


def test_fu05_session_entry_records_only(rig: Rig) -> None:
    """GS09AFU-05: entering a session (or coming back) is a first observation (SD-1)."""
    show(rig, U)
    new_machine_result(rig, V)  # waiting in V before V is shown
    show(rig, V)
    assert rig.panel.machine_notice.text() == MACHINE_NOTICE
    show(rig, U)
    assert announced(rig) == []
    new_machine_result(rig, U)
    poll(rig, U)
    assert announced(rig) == [(MACHINE_NOTICE, "polite")]


def test_fu06_a_selection_change_alone_is_not_new(rig: Rig) -> None:
    """GS09AFU-06: the latest result stays the same revision; only the selection moved (SD-2)."""
    show(rig)
    store = rig.panel.store
    older = store.active_transcript(U)["revision_id"]
    latest = new_machine_result(rig, U, select=True)
    poll(rig)
    assert rig.panel.machine_notice.text() == ""
    assert store.select_transcript(U, older, expected_active=latest)
    poll(rig)
    assert rig.panel.machine_notice.text() == MACHINE_NOTICE
    assert announced(rig) == []


def test_fu07_a_read_failure_neither_announces_nor_resets(
    rig: Rig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09AFU-07"""
    show(rig)
    new_machine_result(rig, U)
    poll(rig)
    assert announced(rig) == [(MACHINE_NOTICE, "polite")]
    real = jobs_module._origin_rows

    def failing(connection: Any, sql: str, parameters: Any) -> Any:
        if "attempts" in sql:
            raise sqlite3.DatabaseError("database disk image is malformed")
        return real(connection, sql, parameters)

    monkeypatch.setattr(jobs_module, "_origin_rows", failing)
    mark = len(rig.events)
    poll(rig)
    assert "load-end" in rig.events[mark:] and "load-raised" not in rig.events[mark:]
    assert rig.panel.machine_notice.text() == ""
    assert rig.slot_errors == []
    monkeypatch.setattr(jobs_module, "_origin_rows", real)
    poll(rig)
    assert rig.panel.machine_notice.text() == MACHINE_NOTICE
    assert announced(rig) == [(MACHINE_NOTICE, "polite")]


def test_fu08_the_g12_table() -> None:
    """GS09AFU-08"""
    assert a11y.ANNOUNCEMENTS == TABLE


def _failing_attempts(monkeypatch: pytest.MonkeyPatch) -> Any:
    """The origin read of the content pointers fails (the panel's slot rule drops the notice)."""
    real = jobs_module._origin_rows

    def failing(connection: Any, sql: str, parameters: Any) -> Any:
        if "attempts" in sql:
            raise sqlite3.DatabaseError("database disk image is malformed")
        return real(connection, sql, parameters)

    monkeypatch.setattr(jobs_module, "_origin_rows", failing)
    return real


def test_fu05b_back_after_a_session_with_unreadable_pointers_records_only(
    rig: Rig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09AFU-05b (r2 A-5/A-6, pA probe): V's pointers are unreadable, so V's observation is
    never recorded; coming back to U is still an entry and a result that arrived meanwhile is
    not announced (SD-1)."""
    show(rig, U)
    real = _failing_attempts(monkeypatch)
    show(rig, V)
    assert rig.panel.machine_notice.text() == ""
    monkeypatch.setattr(jobs_module, "_origin_rows", real)
    new_machine_result(rig, U)
    show(rig, U)
    assert rig.panel.machine_notice.text() == MACHINE_NOTICE
    assert announced(rig) == []


def test_fu05c_back_after_an_unreadable_session_records_only(
    rig: Rig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09AFU-05c (r2 A-5/A-6): V's whole load is unreadable (_show_unavailable); coming
    back to U is an entry and only records."""
    show(rig, U)
    store = rig.panel.store
    real = store.active_transcript

    def failing(session_id: str, *args: Any, **kwargs: Any) -> Any:
        if session_id == V:
            raise sqlite3.DatabaseError("database disk image is malformed")
        return real(session_id, *args, **kwargs)

    monkeypatch.setattr(store, "active_transcript", failing)
    show(rig, V)
    assert rig.panel.revision is None  # unavailable: nothing is shown for V
    monkeypatch.setattr(store, "active_transcript", real)
    new_machine_result(rig, U)
    show(rig, U)
    assert rig.panel.machine_notice.text() == MACHINE_NOTICE
    assert announced(rig) == []
    assert rig.slot_errors == []


def test_fu07b_a_result_arriving_during_a_read_failure_is_announced(
    rig: Rig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09AFU-07b (r2 A-6, pA probe): a same-session read failure keeps the record, so a
    result that arrived during the failure is new on the recovery poll (kills MA-6')."""
    show(rig)
    new_machine_result(rig, U)
    poll(rig)
    assert announced(rig) == [(MACHINE_NOTICE, "polite")]
    real = _failing_attempts(monkeypatch)
    poll(rig)
    new_machine_result(rig, U)
    poll(rig)
    monkeypatch.setattr(jobs_module, "_origin_rows", real)
    poll(rig)
    assert announced(rig) == [(MACHINE_NOTICE, "polite"), (MACHINE_NOTICE, "polite")]
