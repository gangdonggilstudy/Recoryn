"""GS-P09a U rows: the summary freshness notice, the machine-latest notice and their
failure handling in a real MainWindow (sealed case-space build/gs-p09a/case-space.md).

Expected texts are hand literals; nothing imports the panel's constants. Slot escapes are
counted with sys.excepthook (Rig). The jobs read failure is a test double of one link query.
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
from recoryn.content import Claim
from recoryn.domain import AudioFormat
from tests.ui.test_content_deletion_slots_ui import SEGMENTS, Rig, deliver, pump, selection_idle

pytestmark = pytest.mark.ui

TRANSCRIPT_NOTICE = "이전 전사의 요약입니다. 근거는 당시 버전에 연결됩니다."
SETTINGS_NOTICE = (
    "이전 요약 설정의 결과입니다. 지금 요청한 설정으로 다시 요약하면 달라질 수 있습니다."
)
UNVERIFIED_NOTICE = "요약 설정 기록이 없어 지금 설정과 같은지 확인할 수 없습니다."
MACHINE_NOTICE = "선택되지 않은 새 자동 전사 결과가 있습니다 · 판 목록에서 비교한 뒤 선택하세요."
FMT = AudioFormat(48000, 1)
U = "u1"


@pytest.fixture(scope="module")
def app() -> QApplication:
    existing = QApplication.instance()
    return existing if isinstance(existing, QApplication) else QApplication([])


@pytest.fixture
def rig(app: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Rig]:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)
    built = Rig(app, tmp_path, monkeypatch, (U,))
    try:
        yield built
    finally:
        built.close()


def attempt(rig: Rig, kind: str) -> Any:
    job = rig.jobs.create(kind, uuid4().hex)
    rig.jobs.bind_session(job.job_id, U)
    return rig.jobs.claim(job.job_id, "gs09a-ui")


def keyed_summary(rig: Rig, key: str, *, select: bool = True, text: str = "u1-KEYED") -> str:
    store = rig.panel.store
    source = store.active_transcript(U)["revision_id"]
    state = store.selection_state(U)
    return store.publish_summary(
        rig.jobs,
        attempt(rig, "summarization"),
        U,
        source,
        [Claim(text, ("a",))],
        expected_transcript=source,
        expected_summary=state["summary_id"] if select else uuid4().hex,
        settings_key=key,
    )


def new_machine_latest(rig: Rig, *, edit: bool = True) -> str:
    """A later STT result stays an unselected candidate (after an edit became active, or,
    without the edit, against a stale expectation so the active transcript is unchanged)."""
    store = rig.panel.store
    source = store.active_transcript(U)["revision_id"]
    if edit:
        store.edit_segment(U, source, "a", "edited", expected_active=source)
    return store.publish_transcript(
        rig.jobs,
        attempt(rig, "transcription"),
        U,
        SEGMENTS,
        expected_active=source if edit else uuid4().hex,
    )


def poll(rig: Rig) -> None:
    """One content panel poll: the panel's load delivered in a Qt slot (the same call
    ai_bridge's tick makes when its snapshot changes)."""
    deliver(rig.app, lambda: rig.panel.load(U))


def show(rig: Rig) -> None:
    rig.select(U)
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(rig.window))


def claims(rig: Rig) -> str:
    return rig.panel.claims.toPlainText()


def candidate_labels(rig: Rig) -> list[str]:
    combo = rig.panel.summary_candidates
    return [combo.itemText(index) for index in range(combo.count())]


def test_u01_settings_mismatch_notice(rig: Rig) -> None:
    """GS09A-U-01"""
    keyed_summary(rig, "K1")
    rig.panel.store.request_summary_settings(U, "K2")
    show(rig)
    assert "u1-KEYED" in claims(rig)
    assert SETTINGS_NOTICE in claims(rig)
    assert UNVERIFIED_NOTICE not in claims(rig) and TRANSCRIPT_NOTICE not in claims(rig)
    assert rig.slot_errors == []


def test_u02_unverified_notice(rig: Rig) -> None:
    """GS09A-U-02: the fixture summary has no settings key."""
    show(rig)
    assert "u1-SUM" in claims(rig)
    assert UNVERIFIED_NOTICE in claims(rig)
    assert SETTINGS_NOTICE not in claims(rig)
    assert rig.slot_errors == []


def test_u03_machine_latest_notice(rig: Rig) -> None:
    """GS09A-U-03"""
    new_machine_latest(rig)
    show(rig)
    assert rig.panel.machine_notice.text() == MACHINE_NOTICE
    assert rig.slot_errors == []


def test_u04_candidate_label_previous_settings(rig: Rig) -> None:
    """GS09A-U-04 (G-P12c text, regression)"""
    keyed_summary(rig, "K1")
    rig.panel.store.request_summary_settings(U, "K1")
    keyed_summary(rig, "K0", select=False, text="u1-OLDKEY")
    show(rig)
    labels = [label for label in candidate_labels(rig) if label.startswith("후보")]
    assert any("이전 설정" in label for label in labels)
    assert rig.slot_errors == []


def test_u05_candidate_label_unverifiable_settings(rig: Rig) -> None:
    """GS09A-U-05 (G-P12c text, regression): the key-less fixture summary as a candidate."""
    keyed_summary(rig, "K1")
    rig.panel.store.request_summary_settings(U, "K1")
    show(rig)
    labels = [label for label in candidate_labels(rig) if label.startswith("후보")]
    assert any("설정 비교 불명" in label for label in labels)
    assert rig.slot_errors == []


def test_u06_same_revision_new_request_key_rerenders(rig: Rig) -> None:
    """GS09A-U-06: the render key carries the freshness, not only the revision."""
    keyed_summary(rig, "K1")
    rig.panel.store.request_summary_settings(U, "K1")
    show(rig)
    assert "u1-KEYED" in claims(rig) and SETTINGS_NOTICE not in claims(rig)
    rig.panel.store.request_summary_settings(U, "K2")
    poll(rig)
    assert pump(rig.app, lambda: SETTINGS_NOTICE in claims(rig))
    assert rig.slot_errors == []


def test_u07_job_read_failure_keeps_the_freshness_notice(
    rig: Rig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09A-U-07: a link read failure during a poll drops only the machine-latest notice."""
    keyed_summary(rig, "K1")
    rig.panel.store.request_summary_settings(U, "K2")
    new_machine_latest(rig, edit=False)
    show(rig)
    assert SETTINGS_NOTICE in claims(rig)
    assert rig.panel.machine_notice.text() == MACHINE_NOTICE
    real = jobs_module._origin_rows

    def failing(connection: Any, sql: str, parameters: Any) -> Any:
        if "attempts" in sql:
            raise sqlite3.DatabaseError("database disk image is malformed")
        return real(connection, sql, parameters)

    monkeypatch.setattr(jobs_module, "_origin_rows", failing)
    mark = len(rig.events)
    poll(rig)
    assert "load-end" in rig.events[mark:] and "load-raised" not in rig.events[mark:]
    assert pump(rig.app, lambda: rig.panel.machine_notice.text() == "")
    assert SETTINGS_NOTICE in claims(rig)
    assert rig.panel.isEnabled() and rig.panel.session_id == U
    assert rig.panel.table.rowCount() == 1
    assert rig.slot_errors == []
