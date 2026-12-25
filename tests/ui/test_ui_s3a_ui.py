"""UI-S3-A (unit UI-S3-AB): the panel and details once no session is selected, and content
slots that meet the store's own I/O or SQLite failure.

OBS-G12C-R2-3 (a selection that disappeared leaves no earlier session on screen),
OBS-G12C-R2-1 (no provider prompt in the summary area without a session) and OBS-G12C-1
(eleven ContentPanel read sites take ``OSError``/``sqlite3.Error`` like the other refusals,
driven through real signals, clicks and completion callbacks, never the tick).

Hand table: docs/testing/ui-s3-ab-cases.md, section "UI-S3-A" -- 36 rows (sealed case space
build/ui-s3-a/case-space.md 0142ca045554ebc0 and its UI-S3-AB addendum). G-P12c's World
(panel only), Split, deliver and Rig (a real MainWindow) are reused; every expected text is a
hand literal, nothing is imported from the boundary under test.
"""

from __future__ import annotations

import errno
import os
import sqlite3
import sys
import threading
import types
from collections.abc import Callable, Iterator
from functools import partial
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt, QUrl
from PySide6.QtWidgets import QApplication, QMessageBox

from recoryn.domain import AudioFormat, StateConflict
from recoryn.ui.main import MainWindow
from tests.ui.test_content_deletion_slots_ui import (
    SEGMENTS,
    Rig,
    Split,
    World,
    deliver,
    pump,
    selection_idle,
    view,
)

pytestmark = pytest.mark.ui

# Hand literals (seal sections 3 and 6; D-S3A-1 (A), D-S3A-2 (A), D-S3A-4 (a)).
NEUTRAL = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요."
PROMPT = "요약 결과가 없습니다. 요약 제공업체와 전송 범위를 설정하세요."
REVIEW_NONE = "해당 없음"
DETAILS_NONE = ""
GENERIC = "지금 이 내용을 읽을 수 없어 다시 표시하지 못했습니다."
UNAVAILABLE = "세션 삭제 진행 중이거나 요약을 읽을 수 없어 선택할 수 없습니다."
EVIDENCE = "근거 확인 불가 — 요약 또는 원 전사를 읽을 수 없습니다. 재생하지 않습니다."
CLAIM = "근거 확인 불가 · 원 전사를 읽을 수 없어 재생하지 않습니다."
EDIT_SAVED = "편집은 저장됐습니다 · "
SELECTION_SAVED = "요약 선택은 저장됐습니다 · "
SELECTION_SAFE = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."
DELETE_DONE = "로컬 삭제를 완료했습니다."
LIST_FAILED = "미확정 세션을 확인하지 못했습니다. ‘새로고침’으로 다시 확인하세요."
HISTORY_TOKEN = "삭제 이력을 확인할 수 없어"
FMT = AudioFormat(48000, 1)

KINDS: dict[str, Callable[[], BaseException]] = {
    "OS": lambda: OSError(errno.EIO, "fixture: content read failed"),
    "SQL": lambda: sqlite3.OperationalError("fixture: disk I/O error"),
}


def history_code_error() -> BaseException:
    """A SQLite error that happens to carry the history code: still not a refusal."""
    return sqlite3.OperationalError("DELETION_HISTORY_UNAVAILABLE")


SITES = ("LS", "LC", "V", "SV", "E", "SC2", "N", "CC", "SC1", "SS", "CL")
ROWS_R23 = [f"S3A-R23-0{n}" for n in range(1, 7)]
ROWS_R21 = [f"S3A-R21-0{n}" for n in range(1, 7)]
ROWS_G1 = [f"S3A-G1-{site}-{kind}" for site in SITES for kind in KINDS] + [
    "S3A-G1-V-REAL",
    "S3A-G1-V-CLS",
]
ROWS = ROWS_R23 + ROWS_R21 + ROWS_G1


def test_s3a_census() -> None:
    assert (len(ROWS_R23), len(ROWS_R21), len(ROWS_G1)) == (6, 6, 24)
    assert len(ROWS) == 36 and len(set(ROWS)) == 36


# --- fixtures ---------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def app() -> QApplication:
    existing = QApplication.instance()
    return existing if isinstance(existing, QApplication) else QApplication([])


@pytest.fixture
def world(app: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[World]:
    built = World(app, tmp_path, monkeypatch)
    try:
        yield built
    finally:
        built.close()


@pytest.fixture
def rig_factory(
    app: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Callable[..., Rig]]:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)
    built: list[Rig] = []

    def make(*sessions: str) -> Rig:
        rig = Rig(app, tmp_path, monkeypatch, sessions)
        built.append(rig)
        return rig

    try:
        yield make
    finally:
        for rig in built:
            rig.close()


class Refusal:
    """One ContentStore method fails at its own call (``when``) while armed; counts hits."""

    def __init__(
        self,
        store: Any,
        name: str,
        error: Callable[[], BaseException],
        when: Callable[..., bool] = lambda *args, **kwargs: True,
    ) -> None:
        self.hits = 0
        self.armed = True
        real = getattr(store, name)

        def refusing(*args: Any, **kwargs: Any) -> Any:
            if self.armed and when(*args, **kwargs):
                self.hits += 1
                raise error()
            return real(*args, **kwargs)

        setattr(store, name, refusing)


class ClosedUnder:
    """S3A-G1-V-REAL: the store's own read meets its connection closed underneath it.

    ``store._db`` is closed as before; since U2 each ContentStore read borrows its own readonly
    connection (``store._db`` names it only during that read), so the first ``_load`` also
    closes the connection it was handed -- sqlite3 itself then raises ProgrammingError. The
    real ``transcript`` is observed, not replaced: ``raised`` is the reach oracle.
    """

    def __init__(self, store: Any, monkeypatch: pytest.MonkeyPatch) -> None:
        self.closed_store_db: list[bool] = []
        self.raised: list[BaseException] = []
        store._db.close()  # the real store raises sqlite3.ProgrammingError
        load, transcript = store._load, store.transcript

        def closing_load(connection: Any, *args: Any, **kwargs: Any) -> Any:
            if not self.closed_store_db:
                self.closed_store_db.append(connection is store._db)
                connection.close()
            return load(connection, *args, **kwargs)

        def observed(*args: Any, **kwargs: Any) -> Any:
            try:
                return transcript(*args, **kwargs)
            except BaseException as error:
                self.raised.append(error)
                raise

        monkeypatch.setattr(store, "_load", closing_load)
        monkeypatch.setattr(store, "transcript", observed)


def for_session(name: str) -> Callable[..., bool]:
    return lambda session_id, *args, **kwargs: session_id == name


def listed(window: MainWindow) -> list[str]:
    role = Qt.ItemDataRole.UserRole
    return [window.sessions.item(i).data(role) for i in range(window.sessions.count())]


def show(rig: Rig, name: str) -> None:
    rig.select(name)
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(rig.window))


def transcript_only(rig: Rig, name: str) -> None:
    """A live session with a transcript and no summary (the provider prompt is its own)."""
    rig.library.create_session(name)
    rig.panel.store.create_transcript(name, SEGMENTS)
    rig.window.refresh_sessions()
    assert rig.settle()


def assert_no_session(rig: Rig) -> None:
    panel, window = rig.panel, rig.window
    assert not panel.isEnabled()
    assert panel.session_id is None
    assert panel.versions.count() == 0 and panel.summary_candidates.count() == 0
    assert panel.status.text() == NEUTRAL
    assert panel.claims.toPlainText() == NEUTRAL
    assert panel.review_claims.toPlainText() == REVIEW_NONE
    assert window.details.toPlainText() == DETAILS_NONE
    assert panel.candidate_info.text() == ""
    assert not panel.select_summary_button.isEnabledTo(panel)


# --- R2-3: the selection disappears (6) -------------------------------------------------------


@pytest.mark.parametrize("row", ROWS_R23)
def test_s3a_disappeared_selection_leaves_no_session(
    row: str,
    app: QApplication,
    rig_factory: Callable[..., Rig],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rig = rig_factory("o", "s")
    window, panel = rig.window, rig.panel
    if row == "S3A-R23-04":
        assert window.selected_session() is None
        # The start itself is a None -> None render: the panel stays as it always opened
        # (enabled), so an unconditional reset (MA-4) shows here, not only after a refresh.
        assert panel.isEnabled()
        before = (
            panel.isEnabled(),
            window.details.toPlainText(),
            panel.status.text(),
            panel.claims.toPlainText(),
        )
        window.refresh_sessions()
        assert rig.settle() and pump(app, lambda: selection_idle(window))
        assert window.selected_session() is None
        after = (
            panel.isEnabled(),
            window.details.toPlainText(),
            panel.status.text(),
            panel.claims.toPlainText(),
        )
        assert after == before  # None -> None changes nothing (the start state stays)
        assert rig.slot_errors == []
        return
    show(rig, "s")
    assert panel.session_id == "s" and panel.isEnabled()
    assert window.details.toPlainText().startswith("세션: s\n")
    if row == "S3A-R23-06":
        window.show_track_health_details()
        assert rig.settle()
        shown = window.details.toPlainText()
        assert shown and not shown.startswith("세션: s\n")  # an explicit, non-selection detail
    errors, announced = len(rig.slot_errors), len(rig.said.seen)
    if row in ("S3A-R23-01", "S3A-R23-05", "S3A-R23-06"):
        window.delete_selected()  # QMessageBox.question answers Yes (Rig)
        assert rig.settle(15) and pump(app, lambda: selection_idle(window))
        rig.tick()
        assert listed(window) == ["o"]
        assert window.warning.text() == DELETE_DONE
    elif row == "S3A-R23-02":
        rig.reader_job("s")
        assert rig.library.delete_session("s")["state"] == "DELETE_PENDING"
        window.refresh_sessions()
        assert rig.settle(15) and pump(app, lambda: selection_idle(window))
        assert listed(window) == ["o"]  # an intent hides the session
    else:
        assert row == "S3A-R23-03", row
        # GS-P11b (gs11 §21.2, M17): a failed page read keeps the shown rows, marked
        # unconfirmed; the selection does not disappear and the GUI reads no list.
        real = rig.library.sessions_page
        left = [1]

        def failing(*args: Any, **kwargs: Any) -> Any:
            if left[0]:
                left[0] -= 1
                raise OSError("fixture: page read failed")
            return real(*args, **kwargs)

        monkeypatch.setattr(rig.library, "sessions_page", failing)
        window.refresh_sessions()
        assert rig.settle(15) and pump(app, lambda: selection_idle(window))
        assert left == [0]  # the injected failure was reached
        assert listed(window) == ["o", "s"]
        # GS-P11b seal §21.2 failure text + kept tail + retry tail, typed from the seal.
        assert window.session_page_status.text() == (
            "세션 목록을 확인하지 못했습니다"
            " · 표시된 목록은 마지막 확인 결과(미확인)"
            " · ‘새로고침’으로 다시 확인하세요"
        )
        assert window.selected_session() == "s" and panel.session_id == "s"
        assert rig.said.unreadable(announced) == []  # the shared tail's check (S3-2)
        assert rig.slot_errors[errors:] == []
        return
    assert window.selected_session() is None
    if row == "S3A-R23-05":
        # Its oracle is the next selection only (a regression row): the panel comes back.
        show(rig, "o")
        assert panel.isEnabled() and panel.session_id == "o"
        assert window.details.toPlainText().startswith("세션: o\n")
        assert panel.versions.count() >= 1 and "o-SUM" in panel.claims.toPlainText()
        assert rig.slot_errors[errors:] == []
        return
    assert_no_session(rig)
    assert rig.said.unreadable(announced) == []  # the neutral texts are not announced
    assert rig.slot_errors[errors:] == []


# --- R2-1: the summary area without a session (6) ---------------------------------------------


def assert_neutral_summary(rig: Rig) -> None:
    panel = rig.panel
    assert panel.session_id is None
    assert panel.claims.toPlainText() == NEUTRAL
    assert panel.review_claims.toPlainText() == REVIEW_NONE
    assert panel.candidate_info.text() == ""
    assert not panel.select_summary_button.isEnabledTo(panel)


@pytest.mark.parametrize("row", [row for row in ROWS_R21 if row != "S3A-R21-06"])
def test_s3a_summary_area_without_a_session(
    row: str, app: QApplication, rig_factory: Callable[..., Rig]
) -> None:
    if row in ("S3A-R21-01", "S3A-R21-03"):
        rig = rig_factory("o", "t")
    else:
        rig = rig_factory("o")
        transcript_only(rig, {"S3A-R21-02": "t", "S3A-R21-04": "s", "S3A-R21-05": "e"}[row])
    window, panel = rig.window, rig.panel
    errors = len(rig.slot_errors)
    if row == "S3A-R21-05":
        show(rig, "e")
        assert panel.session_id == "e" and panel.claims.toPlainText() == PROMPT
        assert rig.slot_errors[errors:] == []
        return
    if row == "S3A-R21-04":
        show(rig, "s")
        assert panel.claims.toPlainText() == PROMPT  # the live session's own prompt first
        window.delete_selected()
        assert rig.settle(15) and pump(app, lambda: selection_idle(window))
        rig.tick()
        assert_neutral_summary(rig)
        assert rig.slot_errors[errors:] == []
        return
    show(rig, "o")
    if row == "S3A-R21-03":
        store = panel.store
        real = store.active_transcript

        def refusing(session_id: str, *args: Any, **kwargs: Any) -> Any:
            if session_id == "t":
                raise ValueError("fixture: outside the panel's set")
            return real(session_id, *args, **kwargs)

        store.active_transcript = refusing  # type: ignore[method-assign]
        mark = len(rig.events)
        rig.select("t")
        assert pump(app, lambda: selection_idle(window))
        assert "load-raised" in rig.events[mark:]  # the main.py guard reset the panel
        assert_neutral_summary(rig)
        assert rig.slot_errors[errors:] == []
        return
    go = threading.Event()
    real_read = window._read_selection

    def failing(session_id: str) -> Any:
        if session_id == "t":
            if row == "S3A-R21-02":
                assert go.wait(10)
            raise OSError("fixture: selection read failed")
        return real_read(session_id)

    window._read_selection = failing  # type: ignore[method-assign]
    try:
        rig.select("t")
        if row == "S3A-R21-02":
            app.processEvents()
            assert panel.session_id == "t" and panel.claims.toPlainText() == PROMPT
            go.set()
        assert pump(app, lambda: selection_idle(window))
        assert window.details.toPlainText() == SELECTION_SAFE  # the AP-1 reset ran
        assert_neutral_summary(rig)
    finally:
        go.set()
        del window._read_selection
    assert rig.slot_errors[errors:] == []


def test_s3a_summary_rule_on_the_panel(world: World, app: QApplication) -> None:
    """S3A-R21-06: the rule itself, as the resets drive the panel (same view generation)."""
    world.session("a")
    panel, said = world.panel(Split())
    panel.load("a")
    errors = len(world.slot_errors)
    panel.session_id = None
    panel._show_summary(None)
    assert panel.claims.toPlainText() == NEUTRAL
    panel.session_id = "a"
    panel._show_summary(None)
    assert panel.claims.toPlainText() == PROMPT
    assert said.unreadable() == []
    assert world.slot_errors[errors:] == []


# --- OBS-G12C-1: the store's I/O and SQLite failures on real slot paths (24) -------------------


def g1_ls(rig_factory: Callable[..., Rig], app: QApplication, error: Callable[[], Any]) -> None:
    rig = rig_factory("o", "t")
    window, panel = rig.window, rig.panel
    show(rig, "o")
    refusal = Refusal(panel.store, "active_transcript", error, for_session("t"))
    mark, errors, announced = len(rig.events), len(rig.slot_errors), len(rig.said.seen)
    rig.select("t")
    assert pump(app, lambda: selection_idle(window))
    assert "load-raised" not in rig.events[mark:]  # the panel itself took it
    assert panel.session_id == "t" and panel.table.rowCount() == 0
    assert panel.status.text() == GENERIC
    assert panel.isEnabled()
    assert window.details.toPlainText().startswith("세션: t\n")
    assert rig.said.unreadable(announced) == [GENERIC]
    events = rig.tick()
    assert "load-raised" not in events and "tick-raised" not in events
    assert panel.status.text() == GENERIC
    assert rig.said.unreadable(announced) == [GENERIC]  # the same screen: announced once
    assert refusal.hits >= 1
    assert rig.slot_errors[errors:] == []


def g1_n(rig_factory: Callable[..., Rig], app: QApplication, error: Callable[[], Any]) -> None:
    rig = rig_factory("s")
    window, panel = rig.window, rig.panel
    show(rig, "s")
    store = panel.store

    def refused_edit(*args: Any, **kwargs: Any) -> Any:
        raise StateConflict("fixture: edit refused")

    store.edit_segment = refused_edit
    item = panel.table.item(0, 1)
    assert item is not None
    item.setText("edited")  # the edit fails: the input is kept as an unsaved edit
    assert pump(app, lambda: not rig.ai.busy and panel._unsaved_edit)
    refusal = Refusal(store, "selection_state", error, for_session("s"))
    mark, errors, announced = len(rig.events), len(rig.slot_errors), len(rig.said.seen)
    window.refresh_sessions()  # the same selection again: load -> _note_active
    assert rig.settle() and pump(app, lambda: selection_idle(window))
    assert "load-raised" not in rig.events[mark:]
    assert refusal.hits >= 1
    assert panel.isEnabled() and panel.session_id == "s"
    assert panel._unsaved_edit and panel.table.item(0, 1).text() == "edited"
    assert window.details.toPlainText().startswith("세션: s\n")
    assert rig.said.unreadable(announced) == []  # silent, as for the other refusals
    assert rig.slot_errors[errors:] == []


def g1_panel(
    site: str,
    world: World,
    app: QApplication,
    error: Callable[[], Any],
    monkeypatch: pytest.MonkeyPatch,
    *,
    real: bool = False,
) -> None:
    store = world.content
    split = Split()
    if site in ("V", "SV", "LC"):
        world.session("v", versions=2)
        panel, said = world.panel(split)
        panel.load("v")
    elif site == "E" or site == "CL":
        world.session("e")
        panel, said = world.panel(split)
        panel.load("e")
    else:
        ids = world.session("a", candidate=True)
        panel, said = world.panel(split)
        panel.load("a")
        cand_index = panel.summary_candidates.findData(ids["cand"])
    before_status = panel.status.text()
    refusal: Refusal | None = None
    closed: ClosedUnder | None = None
    lc_view: dict[str, Any] | None = None
    if site == "V":
        shown, shown_index = view(panel)["revision"], panel.versions.currentIndex()
        if real:
            closed = ClosedUnder(store, monkeypatch)
        else:
            refusal = Refusal(store, "transcript", error)
        action: Callable[[], Any] = partial(panel.versions.setCurrentIndex, 1 - shown_index)
    elif site == "SV":
        assert panel.select_button.isEnabled()
        refusal = Refusal(store, "active_transcript", error)
        action = panel.select_button.click
    elif site == "LC":
        other_index = 1 - panel.versions.currentIndex()
        panel.versions.setCurrentIndex(other_index)
        app.processEvents()
        before_status = panel.status.text()  # the version now shown
        panel.select_button.click()
        app.processEvents()
        assert len(split.held) == 1
        done, value = split.held.pop()
        # PB-01 (seal A section 3.3): the refused same-session load keeps that version on
        # screen -- session, revision, table rows, the version list and its index.
        lc_view = view(panel)
        assert lc_view["session"] == "v" and lc_view["rows"] == len(SEGMENTS)
        refusal = Refusal(store, "active_transcript", error)
        action = partial(done, value)
    elif site == "E":
        item = panel.table.item(0, 1)
        assert item is not None
        item.setText("edited")  # itemChanged -> _edited -> operation(edit_segment, saved)
        app.processEvents()
        assert len(split.held) == 1
        saved, value = split.held.pop()
        refusal = Refusal(store, "active_transcript", error)
        action = partial(saved, value)
    elif site == "SC2":
        panel.summary_candidates.setCurrentIndex(cand_index)
        app.processEvents()
        assert panel.select_summary_button.isEnabled()
        deliver(app, panel.select_summary_button.click)  # the confirmation answers Yes
        assert len(split.held) == 1
        done, value = split.held.pop()
        assert value is True
        refusal = Refusal(store, "selection_state", error)
        action = partial(done, value)
    elif site == "CC":
        shown_index = panel.summary_candidates.findData(panel._shown_summary)
        assert panel.summary_candidates.currentIndex() == shown_index != cand_index
        refusal = Refusal(store, "summary", error)
        action = partial(panel.summary_candidates.setCurrentIndex, cand_index)
    elif site == "SC1":
        panel.summary_candidates.setCurrentIndex(cand_index)
        app.processEvents()
        assert panel.select_summary_button.isEnabled()
        questions: list[Any] = []
        monkeypatch.setattr(
            QMessageBox,
            "question",
            staticmethod(lambda *a, **k: questions.append(a) or QMessageBox.StandardButton.Yes),
        )
        refusal = Refusal(store, "summary", error)
        action = panel.select_summary_button.click
    elif site == "SS":
        refusal = Refusal(store, "claim_evidence", error)
        action = partial(panel.summary_candidates.setCurrentIndex, cand_index)
    else:
        assert site == "CL", site
        keys = list(panel._claim_refs)
        assert keys and QUrl(keys[0]).toString() == keys[0]
        shown = view(panel)["revision"]
        seeks: list[Any] = []
        panel.seekRequested.connect(lambda *args: seeks.append(args))
        refusal = Refusal(store, "transcript", error)
        action = partial(panel.claims.anchorClicked.emit, QUrl(keys[0]))
    restores, errors, announced = len(world.restores), len(world.slot_errors), len(said.seen)
    snapshot = world.raw()
    deliver(app, action)
    assert world.slot_errors[errors:] == []
    assert real or (refusal is not None and refusal.hits == 1)
    if real:  # reach: the real read failed in sqlite3 itself, once, on its own connection
        assert closed is not None and closed.closed_store_db == [True]
        assert [(type(e), str(e)) for e in closed.raised] == [
            (sqlite3.ProgrammingError, "Cannot operate on a closed database.")
        ]
    assert world.raw() == snapshot
    seen = said.unreadable(announced)
    if site == "V":
        assert view(panel)["revision"] == shown and panel.versions.currentIndex() == shown_index
        assert panel.status.text() == GENERIC and HISTORY_TOKEN not in panel.status.text()
        assert seen == [GENERIC]
    elif site == "SV":
        assert split.started == 0  # no operation without its expectation
        assert panel.status.text() == GENERIC and seen == [GENERIC]
    elif site == "LC":
        assert view(panel) == lc_view  # the table keeps that version (PB-01)
        assert panel.status.text() == GENERIC and seen == [GENERIC]
        assert refusal is not None
        refusal.armed = False
        deliver(app, lambda: panel.load("v"))  # the next good load repaints (OBS-AIB-01)
        assert panel.status.text() == before_status
    elif site == "E":
        assert panel._edit_pending is False
        assert panel.status.text() == EDIT_SAVED + GENERIC and seen == [EDIT_SAVED + GENERIC]
    elif site == "SC2":
        assert panel.candidate_info.text() == SELECTION_SAVED + GENERIC
        assert seen == [SELECTION_SAVED + GENERIC]
        assert len(world.restores) - restores == 1
    elif site == "CC":
        assert panel.summary_candidates.currentIndex() == shown_index
        assert panel.candidate_info.text() == UNAVAILABLE and seen == [UNAVAILABLE]
    elif site == "SC1":
        assert questions == [] and split.started == 0
        assert panel.candidate_info.text() == UNAVAILABLE and seen == [UNAVAILABLE]
    elif site == "SS":
        assert panel._shown_summary == ids["cand"]
        assert EVIDENCE in panel.review_claims.toPlainText()
        assert panel._claim_refs == {} and seen == []
    else:
        assert panel.status.text() == CLAIM and seeks == []
        assert view(panel)["revision"] == shown and seen == []


WINDOW_SITES = ("LS", "N")


@pytest.mark.parametrize("row", [r for r in ROWS_G1 if r.split("-")[2] not in WINDOW_SITES])
def test_s3a_store_failures_on_panel_slots(
    row: str, app: QApplication, world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, _, site, kind = row.split("-")
    if kind == "REAL":
        g1_panel(site, world, app, KINDS["SQL"], monkeypatch, real=True)
    elif kind == "CLS":
        g1_panel(site, world, app, history_code_error, monkeypatch)
    else:
        g1_panel(site, world, app, KINDS[kind], monkeypatch)


@pytest.mark.parametrize("row", [r for r in ROWS_G1 if r.split("-")[2] in WINDOW_SITES])
def test_s3a_store_failures_on_window_slots(
    row: str, app: QApplication, rig_factory: Callable[..., Rig]
) -> None:
    _, _, site, kind = row.split("-")
    if site == "LS":
        g1_ls(rig_factory, app, KINDS[kind])
    else:
        g1_n(rig_factory, app, KINDS[kind])
