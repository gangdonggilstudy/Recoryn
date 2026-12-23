"""G-P12c (G12R-11): ContentPanel slots meet an unreadable session as a fact on their own area.

A deletion intent, an unverifiable deletion history or a vanished row read inside a Qt slot or
a completion callback stays inside the slot: the area says which of the three it is, announces
it once, keeps (or, on a failed switch, empties) the view consistently and writes nothing.

Hand table: docs/testing/g12-basis-a11y-cases.md, section "G-P12c" -- 38 rows, a family of its
own outside the G12 census (``G12C-*`` ids; ``test_g12c_census`` asserts the denominator).
Offscreen Qt, real Library/ContentStore/JobStore (and a real MainWindow for the T rows) in OS
TEMP; no device, model or network. Expected texts are hand tokens: nothing is imported from
the boundary under test.
"""

from __future__ import annotations

import contextlib
import os
import re
import sqlite3
import sys
import threading
import time
import types
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt, QThreadPool, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox, QPushButton, QVBoxLayout, QWidget

from recoryn.app.desktop import DesktopRecorder
from recoryn.content import Claim, ContentStore, Segment
from recoryn.domain import AudioFormat, StateConflict, ValidationError
from recoryn.jobs import JobStore
from recoryn.storage import Library
from recoryn.ui import a11y
from recoryn.ui.ai_bridge import DesktopAI
from recoryn.ui.content import ContentPanel
from recoryn.ui.main import MainWindow

pytestmark = pytest.mark.ui

SEGMENTS = [Segment("a", 0, 10, "x", track_id="mic", timing_quality="clip")]
RESIDUE = ".tmp-g12c"
FMT = AudioFormat(48000, 1)

# --- the hand table (section G-P12c) ----------------------------------------------------------

PATHS = ("A", "B", "C1", "C2", "D", "E")
FAMILIES: dict[str, list[str]] = {
    "core": [f"G12C-{path}-{fault}" for path in PATHS for fault in ("INTENT", "HISTORY")],
    "control": [f"G12C-{path}-NONE" for path in PATHS],
    "gone": [f"G12C-{path}-GONE" for path in ("A", "B", "C2", "E")],
    "real": ["G12C-A-INTENT-REAL", "G12C-A-HISTORY-REAL"],
    "focus": ["G12C-A-INTENT-U-MOVED", "G12C-A-HISTORY-U-MOVED"],
    "missing": ["G12C-C3-MISSING-T"],
    "tick": ["G12C-C1-INTENT-T", "G12C-C1-HISTORY-T"],
    "outside": ["G12C-A-OUTSIDE", "G12C-C2-OUTSIDE"],
    "completion": ["G12C-D2-INTENT"],
    # P9 (decisions-r2), re-fixed on the publish-order stack (decisions-r3): the selection
    # loads t (C2) and GS-P01b's selection read of t refuses (AP-1 reset); one row per order.
    "combined": ["G12C-C2-INTENT-AP1-T", "G12C-C2-INTENT-T-AP1"],
    # decisions-r3 N1/N2: the panel with no session (each main.py reset path) and the
    # live session without a revision (control).
    "no_session": ["G12C-N-GUARD-T", "G12C-N-DELETE-T", "G12C-N-PANEL", "G12C-N-EMPTY-T"],
}
FAMILY_SIZES = {
    "core": 12,
    "control": 6,
    "gone": 4,
    "real": 2,
    "focus": 2,
    "missing": 1,
    "tick": 2,
    "outside": 2,
    "completion": 1,
    "combined": 2,
    "no_session": 4,
}
ROWS = [row for rows in FAMILIES.values() for row in rows]
TICK_ROWS = FAMILIES["missing"] + FAMILIES["tick"]
COMBINED_ROWS = FAMILIES["combined"]
NO_SESSION_ROWS = FAMILIES["no_session"]
PANEL_ROWS = [row for row in ROWS if row not in TICK_ROWS + COMBINED_ROWS + NO_SESSION_ROWS]
ROW_ID = re.compile(
    r"^G12C-(A|B|C1|C2|C3|D|D2|E|N)"
    r"-(NONE|INTENT|HISTORY|GONE|MISSING|OUTSIDE|GUARD|DELETE|PANEL|EMPTY)"
    r"(-(REAL|U-MOVED|T-AP1|AP1-T|T))?$"
)

# Hand tokens per refusal code (P7): the deletion intent / DHU (both classes) / a vanished row.
DELETED = ("삭제됐거나 삭제가 진행 중",)
HISTORY = ("삭제 이력을 확인할 수 없어",)
MISSING = ("찾을 수 없습니다", "목록이 바뀌었을 수 있습니다")
TOKENS = DELETED + HISTORY + MISSING
RUN_TRANSCRIPTION = "전체 전사를 실행하세요"  # the empty transcript's own prompt (Q4 a)
SELECTION_SAVED = "요약 선택은 저장됐습니다"
EDIT_SAVED = "편집은 저장됐습니다"
ASSERTIVE = "assertive"  # the existing unreadable notice (content.py:486-495, G-P12b)
GENERIC = ("지금 이 내용을 읽을 수 없어",)  # neither a deletion nor a history fact (P7)
# decisions-r3 (hand literals): the panel without a session, the live empty prompt, the
# GS-P01b C-R2 details text and the finished deletion's warning.
NEUTRAL = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요."
RUN_PROMPT = "전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요."
SELECTION_SAFE = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."
DELETE_DONE = "로컬 삭제를 완료했습니다."


def parse(row: str) -> tuple[str, str, str | None]:
    match = ROW_ID.match(row)
    assert match, row
    return match.group(1), match.group(2), match.group(4)


def expected_tokens(path: str, fault: str) -> tuple[str, ...] | None:
    """The hand table: which text a fault shows on which path (None: no notice)."""
    if fault in ("NONE", "OUTSIDE"):
        return None
    if fault == "INTENT":
        return DELETED
    if fault == "HISTORY":
        return HISTORY
    if fault == "GONE":
        return MISSING if path == "B" else DELETED  # a deleted revision is a KeyError on B
    return MISSING


def test_g12c_census() -> None:
    assert {name: len(rows) for name, rows in FAMILIES.items()} == FAMILY_SIZES
    # 32 (decisions-r1) + 1 combined (r2 P9) + 1 combined order + 4 no-session (decisions-r3)
    assert len(ROWS) == 38 and len(set(ROWS)) == 38
    assert all(ROW_ID.match(row) for row in ROWS)
    groups = (PANEL_ROWS, TICK_ROWS, COMBINED_ROWS, NO_SESSION_ROWS)
    assert set().union(*map(set, groups)) == set(ROWS)
    assert sum(map(len, groups)) == len(ROWS)  # disjoint
    # The T axis keeps the real _tick rows apart from the C1 rows driven by a public call.
    assert {"G12C-C1-INTENT", "G12C-C1-INTENT-T", "G12C-C2-INTENT"} <= set(ROWS)
    assert tuple(map(len, groups)) == (29, 3, 2, 4)


# --- shared helpers ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def app() -> QApplication:
    existing = QApplication.instance()
    return existing if isinstance(existing, QApplication) else QApplication([])


def pump(app: QApplication, predicate: Callable[[], bool], timeout: float = 10.0) -> bool:
    deadline = time.monotonic() + timeout
    while not predicate() and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.002)
    app.processEvents()
    return predicate()


def deliver(app: QApplication, call: Callable[[], Any]) -> None:
    """Run ``call`` inside a Qt timer slot; an escaping exception goes to sys.excepthook."""
    box = {"ran": False}

    def slot() -> None:
        try:
            call()
        finally:
            box["ran"] = True

    QTimer.singleShot(0, slot)
    assert pump(app, lambda: box["ran"], timeout=10)


def raw_content(db_path: Path) -> dict[str, Any]:
    """Read-only SQLite, outside the product: the content tables as they are on disk."""
    uri = Path(db_path).resolve().as_uri() + "?mode=ro"
    with contextlib.closing(sqlite3.connect(uri, uri=True)) as db:
        return {
            "revisions": sorted(
                db.execute("SELECT revision_id, session_id FROM content_revisions")
            ),
            "selections": sorted(
                db.execute(
                    "SELECT session_id, transcript_id, summary_id, transcript_version,"
                    " summary_version FROM content_selections"
                )
            ),
            "events": db.execute("SELECT COUNT(*) FROM content_events").fetchone()[0],
        }


class Announcements:
    """Records what the panel's announcer actually emits (its sink, after the announcer's
    own once-per-meaning filter) and calls through."""

    def __init__(self, panel: ContentPanel) -> None:
        self.seen: list[tuple[Any, str, str]] = []
        self.areas = (panel.status, panel.candidate_info)
        real = panel.announcer.sink

        def sink(target: Any, message: str, politeness: str) -> None:
            self.seen.append((target, message, politeness))
            real(target, message, politeness)

        panel.announcer.sink = sink

    def unreadable(self, since: int = 0) -> list[str]:
        """Assertive notices on the panel's own areas (not the AI block's job_status)."""
        return [
            message
            for target, message, politeness in self.seen[since:]
            if politeness == ASSERTIVE and any(target is area for area in self.areas)
        ]


class Root(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.session: str | None = None

    def selected_session(self) -> str | None:
        return self.session


class Split:
    """A panel operation that runs the work now and holds its completion callback."""

    def __init__(self) -> None:
        self.held: list[tuple[Callable[[Any], None], Any]] = []
        self.started = 0

    def __call__(
        self, fn: Callable[[], Any], done: Callable[[Any], None], failed: Any = None
    ) -> bool:
        self.started += 1
        self.held.append((done, fn()))
        return True


class World:
    def __init__(self, app: QApplication, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.app = app
        self.library = Library(root / "library")
        self.content = ContentStore(self.library)
        self.jobs = JobStore(self.library.db_path)
        self.held_jobs: list[tuple[Any, Any]] = []
        self.slot_errors: list[str] = []
        monkeypatch.setattr(
            sys, "excepthook", lambda kind, value, tb: self.slot_errors.append(repr(value))
        )
        monkeypatch.setattr(
            QMessageBox, "question", staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
        )
        self.restores: list[str] = []
        original = a11y.FocusReturn.restore
        world = self

        def restore(focus: Any, fallback: Any = None) -> Any:
            world.restores.append(type(fallback).__name__ if fallback is not None else "None")
            return original(focus, fallback)

        monkeypatch.setattr(a11y.FocusReturn, "restore", restore)
        self.window = Root()
        layout = QVBoxLayout(self.window)
        self.other = QPushButton("elsewhere")
        layout.addWidget(self.other)
        self.window.show()
        self.window.activateWindow()
        self.panels: list[ContentPanel] = []
        self.residue = self.library.root / "deletion-journal" / RESIDUE

    def session(self, name: str, *, candidate: bool = False, versions: int = 1) -> dict[str, Any]:
        self.library.create_session(name)
        source = self.content.create_transcript(name, SEGMENTS)
        latest = source
        for _ in range(versions - 1):
            latest = self.content.create_transcript(name, SEGMENTS, expected_active=latest)
        first = self.content.create_summary(
            name, latest, [Claim(f"{name}-FIRST", ("a",))], expected_transcript=latest
        )
        cand = None
        if candidate:
            cand = self.content.create_summary(
                name, latest, [Claim(f"{name}-CAND", ("a",))], expected_summary="z" * 32
            )
        return {"source": source, "latest": latest, "first": first, "cand": cand}

    def panel(self, operation: Callable[..., Any]) -> tuple[ContentPanel, Announcements]:
        panel = ContentPanel(self.content, operation)
        self.window.layout().addWidget(panel)
        self.panels.append(panel)
        self.app.processEvents()
        return panel, Announcements(panel)

    def fault(self, fault: str, session: str) -> None:
        if fault == "INTENT":  # a claimed reader Job keeps the deletion an intent
            job = self.jobs.create("summarization", f"{session}-reader-{time.monotonic_ns()}")
            self.jobs.bind_session(job.job_id, session)
            held = self.jobs.claim(job.job_id, "reader")
            self.held_jobs.append((job, held))
            assert self.library.delete_session(session)["state"] == "DELETE_PENDING"
        elif fault == "HISTORY":  # an unverifiable deletion history (DHU)
            self.residue.write_bytes(b"{")
        elif fault == "GONE":  # nothing blocks: the deletion completes at once
            assert self.library.delete_session(session)["state"] != "DELETE_PENDING"
        else:
            assert fault == "NONE", fault

    def raw(self) -> dict[str, Any]:
        return raw_content(self.library.db_path)

    def close(self) -> None:
        if self.residue.exists():
            self.residue.unlink()
        for job, held in self.held_jobs:
            with contextlib.suppress(Exception):
                self.jobs.fail(job.job_id, held.attempt_id, held.fence, "DONE")
        for panel in self.panels:
            panel.close()
            panel.deleteLater()
        self.window.close()
        self.app.processEvents()
        self.jobs.close()
        self.content.close()
        self.library.close()


@pytest.fixture
def world(app: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[World]:
    built = World(app, tmp_path, monkeypatch)
    try:
        yield built
    finally:
        built.close()


def bridge_for(world: World) -> DesktopAI:
    """The real DesktopAI.operation (thread pool, finished slot) without a MainWindow."""
    bridge = DesktopAI.__new__(DesktopAI)
    bridge.window = world.window  # type: ignore[assignment]
    bridge.busy = False
    bridge._shutting_down = False
    bridge._tasks = set()
    bridge.pool = QThreadPool()
    bridge.privacy = None  # type: ignore[assignment]
    bridge._selected_ai_session = None
    return bridge


def view(panel: ContentPanel) -> dict[str, Any]:
    return {
        "session": panel.session_id,
        "revision": panel.revision["revision_id"] if panel.revision else None,
        "rows": panel.table.rowCount(),
        "versions": [
            (panel.versions.itemText(index), panel.versions.itemData(index))
            for index in range(panel.versions.count())
        ],
        "version_index": panel.versions.currentIndex(),
    }


def assert_fact(
    text: str, tokens: tuple[str, ...], seen: list[str], *, prefix: str | None = None
) -> None:
    """The area holds the hand tokens of exactly this fault, announced exactly once."""
    assert all(token in text for token in tokens), text
    assert not any(token in text for token in TOKENS if token not in tokens), text
    if tokens == MISSING:
        assert "삭제" not in text, text  # a vanished row is no deletion notice (F6)
    if prefix is not None:
        assert prefix in text, text
    assert seen == [text]


def assert_no_fact(text: str, seen: list[str]) -> None:
    assert not any(token in text for token in TOKENS), text
    assert seen == []


# --- panel rows (29) --------------------------------------------------------------------------


def run_a(world: World, app: QApplication, fault: str, axis: str | None) -> None:
    """A: select_candidate -> (worker commit) -> done -> _refresh_candidates; focus restore."""
    ids = world.session("a", candidate=True)
    world.window.session = "a"
    bridge = None
    written, go = threading.Event(), threading.Event()
    workers: list[str] = []
    if axis == "REAL":
        bridge = bridge_for(world)
        panel, said = world.panel(bridge.operation)
        bridge.panel = panel
        real_select = world.content.select_summary_candidate

        def held_select(*args: Any, **kwargs: Any) -> Any:
            value = real_select(*args, **kwargs)  # the write commits on the worker thread
            workers.append(threading.current_thread().name)
            written.set()
            assert go.wait(10), "the GUI never released the worker"
            return value

        world.content.select_summary_candidate = held_select  # type: ignore[method-assign]
        split = None
    else:
        split = Split()
        panel, said = world.panel(split)
    panel.load("a")
    panel.summary_candidates.setCurrentIndex(panel.summary_candidates.findData(ids["cand"]))
    panel.select_summary_button.setFocus()
    app.processEvents()
    assert QApplication.focusWidget() is panel.select_summary_button
    restores, errors, announced = len(world.restores), len(world.slot_errors), len(said.seen)
    panel.select_candidate()
    if bridge is not None:
        assert pump(app, written.is_set)  # committed on the worker, completion not yet run
    else:
        assert split is not None and len(split.held) == 1  # committed, completion held
    world.fault(fault if fault != "OUTSIDE" else "NONE", "a")
    if fault == "OUTSIDE":

        def outside(session_id: str) -> Any:
            raise RuntimeError("G12C outside the read boundary")

        world.content.selection_state = outside  # type: ignore[method-assign]
    if axis == "U-MOVED":
        world.other.setFocus()  # the user moved on after confirming
        app.processEvents()
        assert QApplication.focusWidget() is world.other
    snapshot = world.raw()
    if bridge is not None:
        go.set()
        pump(
            app,
            lambda: (
                not bridge.busy
                and (len(world.restores) > restores or len(world.slot_errors) > errors)
            ),
        )
        bridge.pool.waitForDone(5000)
        app.processEvents()
        assert workers and workers[0] != threading.main_thread().name
        assert bridge.busy is False
    else:
        assert split is not None
        done, value = split.held.pop()
        deliver(app, lambda: done(value))
    new_errors = world.slot_errors[errors:]
    if fault == "OUTSIDE":
        assert len(new_errors) == 1 and "RuntimeError" in new_errors[0]  # outside: still leaves
    else:
        assert new_errors == []
    assert len(world.restores) - restores == 1  # exactly once, even when the refresh fails (K1)
    if axis == "U-MOVED":
        assert QApplication.focusWidget() is world.other  # a late completion never steals focus
    elif fault == "NONE":
        # The control's success disables the select button and Qt moves focus on inside the
        # panel before the restore keeps it there (the BASE success path, outside G-P12c).
        focused = QApplication.focusWidget()
        assert focused is not None and panel.isAncestorOf(focused)
    else:
        assert QApplication.focusWidget() is panel.select_summary_button  # back on the opener
    assert world.raw() == snapshot  # the boundary writes nothing (K7)
    tokens = expected_tokens("A", fault)
    seen = said.unreadable(announced)
    if tokens is None:
        assert_no_fact(panel.candidate_info.text(), seen)
    else:
        assert_fact(panel.candidate_info.text(), tokens, seen, prefix=SELECTION_SAVED)
    # The selection itself was committed before the fault (K7: gone checks only no writes).
    if fault in ("NONE", "INTENT", "OUTSIDE"):
        assert [row[2] for row in snapshot["selections"] if row[0] == "a"] == [ids["cand"]]
    elif fault == "HISTORY":  # the store reads again once the residue is gone
        world.residue.unlink()
        assert world.content.selection_state("a")["summary_id"] == ids["cand"]


def run_b(world: World, app: QApplication, fault: str) -> None:
    """B: the version combo -> _version_changed -> store.transcript."""
    world.session("b", versions=2)
    panel, said = world.panel(Split())
    panel.load("b")
    assert panel.versions.count() == 2
    shown, shown_index = view(panel)["revision"], panel.versions.currentIndex()
    other_index = 1 - shown_index
    other = panel.versions.itemData(other_index)
    world.fault(fault, "b")
    world.other.setFocus()
    app.processEvents()
    focused, errors, announced = QApplication.focusWidget(), len(world.slot_errors), len(said.seen)
    snapshot = world.raw()
    deliver(app, lambda: panel.versions.setCurrentIndex(other_index))
    assert world.slot_errors[errors:] == []
    assert QApplication.focusWidget() is focused
    assert world.raw() == snapshot
    tokens = expected_tokens("B", fault)
    seen = said.unreadable(announced)
    if tokens is None:
        assert view(panel)["revision"] == other and panel.versions.currentIndex() == other_index
        assert_no_fact(panel.status.text(), seen)
        return
    assert view(panel)["revision"] == shown
    assert panel.versions.currentIndex() == shown_index  # the combo names what is shown
    assert panel.versions.itemData(panel.versions.currentIndex()) == shown
    assert_fact(panel.status.text(), tokens, seen)


def run_c1(world: World, app: QApplication, fault: str) -> None:
    """C1: the same session's poll load (the tick shape, driven by a public call)."""
    world.session("c", versions=2)
    panel, said = world.panel(Split())
    panel.load("c")
    before = view(panel)
    world.fault(fault, "c")
    world.other.setFocus()
    app.processEvents()
    focused, errors, announced = QApplication.focusWidget(), len(world.slot_errors), len(said.seen)
    snapshot = world.raw()
    deliver(app, lambda: panel.load("c"))
    assert world.slot_errors[errors:] == []
    assert QApplication.focusWidget() is focused
    assert world.raw() == snapshot
    assert view(panel) == before  # the shown revision, its rows and the combo are kept (K5)
    tokens = expected_tokens("C1", fault)
    seen = said.unreadable(announced)
    if tokens is None:
        assert_no_fact(panel.status.text(), seen)
    else:
        assert_fact(panel.status.text(), tokens, seen)
        # The same refusal on the same screen is announced once (the G-P12b rule).
        deliver(app, lambda: panel.load("c"))
        assert world.slot_errors[errors:] == [] and view(panel) == before
        assert said.unreadable(announced) == seen


def run_c2(world: World, app: QApplication, fault: str) -> None:
    """C2: switching to another session whose read fails (OBS-3 / Q4)."""
    world.session("o")
    world.session("t")
    panel, said = world.panel(Split())
    panel.load("o")
    assert view(panel)["session"] == "o" and "o-FIRST" in panel.claims.toPlainText()
    world.fault(fault if fault != "OUTSIDE" else "NONE", "t")
    if fault == "OUTSIDE":
        real_list = world.content.list_revisions

        def listing(session_id: str, *args: Any, **kwargs: Any) -> Any:
            if session_id == "t":
                raise RuntimeError("G12C outside the read boundary")
            return real_list(session_id, *args, **kwargs)

        world.content.list_revisions = listing  # type: ignore[method-assign]
    world.other.setFocus()
    app.processEvents()
    focused, errors, announced = QApplication.focusWidget(), len(world.slot_errors), len(said.seen)
    snapshot = world.raw()
    deliver(app, lambda: panel.load("t"))
    assert QApplication.focusWidget() is focused
    assert world.raw() == snapshot
    seen = said.unreadable(announced)
    if fault == "OUTSIDE":
        new_errors = world.slot_errors[errors:]
        assert len(new_errors) == 1 and "RuntimeError" in new_errors[0]
        # Nothing was assigned before the reads: the id and the shown content still agree.
        assert panel.session_id == "o"
        assert panel.revision is not None and panel.revision["session_id"] == "o"
        assert seen == []
        return
    assert world.slot_errors[errors:] == []
    assert panel.session_id == "t"
    tokens = expected_tokens("C2", fault)
    if tokens is None:
        assert panel.revision is not None and panel.revision["session_id"] == "t"
        assert_no_fact(panel.status.text(), seen)
        return
    # The listed session is held, shown empty: nothing of session o under t's id (Q4, K11).
    assert panel.revision is None
    assert panel.table.rowCount() == 0
    assert panel.versions.count() == 0
    assert panel.summary_candidates.count() == 0
    assert "o-FIRST" not in panel.claims.toPlainText()
    assert RUN_TRANSCRIPTION not in panel.status.text()
    assert_fact(panel.status.text(), tokens, seen)


def run_d(world: World, app: QApplication, fault: str) -> None:
    """D: the select-version button reads the active transcript before its operation."""
    world.session("d", versions=2)
    split = Split()
    panel, said = world.panel(split)
    panel.load("d")
    assert panel.select_button.isEnabled()
    world.fault(fault, "d")
    world.other.setFocus()
    app.processEvents()
    focused, errors, announced = QApplication.focusWidget(), len(world.slot_errors), len(said.seen)
    snapshot = world.raw()
    deliver(app, panel.select_button.click)
    assert world.slot_errors[errors:] == []
    assert QApplication.focusWidget() is focused
    tokens = expected_tokens("D", fault)
    seen = said.unreadable(announced)
    if tokens is None:
        assert split.started == 1  # the selection operation started
        assert_no_fact(panel.status.text(), seen)
        return
    assert split.started == 0  # no operation without its expectation
    assert world.raw() == snapshot
    assert_fact(panel.status.text(), tokens, seen)


def run_d2(world: World, app: QApplication, fault: str) -> None:
    """D2: select_version's completion callback reloads the session (content.py:686, F7)."""
    world.session("v", versions=2)
    split = Split()
    panel, said = world.panel(split)
    panel.load("v")
    other_index = 1 - panel.versions.currentIndex()
    other = panel.versions.itemData(other_index)
    panel.versions.setCurrentIndex(other_index)
    app.processEvents()
    assert view(panel)["revision"] == other
    panel.select_button.click()
    app.processEvents()
    assert len(split.held) == 1  # committed: the older version is now the active one
    world.fault(fault, "v")
    before = view(panel)
    world.other.setFocus()
    app.processEvents()
    focused, errors, announced = QApplication.focusWidget(), len(world.slot_errors), len(said.seen)
    snapshot = world.raw()
    assert [row[1] for row in snapshot["selections"] if row[0] == "v"] == [other]
    done, value = split.held.pop()
    deliver(app, lambda: done(value))
    assert world.slot_errors[errors:] == []
    assert QApplication.focusWidget() is focused
    assert world.raw() == snapshot
    assert view(panel) == before
    tokens = expected_tokens("D2", fault)
    assert tokens is not None
    assert_fact(panel.status.text(), tokens, said.unreadable(announced))


def run_e(world: World, app: QApplication, fault: str) -> None:
    """E: the edit's saved callback re-reads the edited and the active transcript."""
    world.session("e")
    split = Split()
    panel, said = world.panel(split)
    panel.load("e")
    item = panel.table.item(0, 1)
    assert item is not None
    item.setText("edited")  # itemChanged -> _edited -> operation(edit_segment, saved)
    app.processEvents()
    assert len(split.held) == 1
    world.fault(fault, "e")
    world.other.setFocus()
    app.processEvents()
    focused, errors, announced = QApplication.focusWidget(), len(world.slot_errors), len(said.seen)
    snapshot = world.raw()
    saved, value = split.held.pop()
    deliver(app, lambda: saved(value))
    assert world.slot_errors[errors:] == []
    assert QApplication.focusWidget() is focused
    assert world.raw() == snapshot
    assert panel._edit_pending is False
    tokens = expected_tokens("E", fault)
    seen = said.unreadable(announced)
    if tokens is None:
        assert view(panel)["revision"] == value
        assert_no_fact(panel.status.text(), seen)
        return
    assert_fact(panel.status.text(), tokens, seen, prefix=EDIT_SAVED)
    if fault in ("INTENT", "HISTORY"):  # the edit itself is on disk (K7)
        assert (value, "e") in snapshot["revisions"]


@pytest.mark.parametrize("row", PANEL_ROWS)
def test_g12c_panel_row(row: str, world: World, app: QApplication) -> None:
    path, fault, axis = parse(row)
    if path == "A":
        run_a(world, app, fault, axis)
    elif path == "B":
        run_b(world, app, fault)
    elif path == "C1":
        run_c1(world, app, fault)
    elif path == "C2":
        run_c2(world, app, fault)
    elif path == "D":
        run_d(world, app, fault)
    elif path == "D2":
        run_d2(world, app, fault)
    else:
        assert path == "E", row
        run_e(world, app, fault)


# --- text table (outside the 38 rows): the text follows the refusal code, not the class ------

TEXT_TABLE: list[tuple[BaseException, tuple[str, ...]]] = [
    (StateConflict("Session has a deletion intent"), DELETED),
    (StateConflict("CONTENT_SESSION_DELETED"), DELETED),
    (StateConflict("DELETION_HISTORY_UNAVAILABLE"), HISTORY),  # Library raises both classes
    (ValidationError("DELETION_HISTORY_UNAVAILABLE"), HISTORY),
    (KeyError("vanished"), MISSING),
    (StateConflict("CONTENT_SESSION_MISSING"), MISSING),
    (ValidationError("CONTENT_REVISION_INTEGRITY"), GENERIC),  # damaged: no deletion notice
    (StateConflict("CONTENT_STORE_CLOSED"), GENERIC),
]


class Refusing:
    """A store double whose first read refuses with one given exception."""

    def __init__(self, error: BaseException) -> None:
        self.error = error

    def active_transcript(self, session_id: str) -> Any:
        raise self.error


@pytest.mark.parametrize(
    ("error", "tokens"), TEXT_TABLE, ids=[repr(error) for error, _ in TEXT_TABLE]
)
def test_g12c_text_follows_code(
    error: BaseException, tokens: tuple[str, ...], app: QApplication
) -> None:
    panel = ContentPanel(Refusing(error), Split())  # type: ignore[arg-type]
    said = Announcements(panel)
    try:
        panel.load("x")  # a switch whose first read refuses
        text = panel.status.text()
        assert all(token in text for token in tokens), text
        others = [token for token in TOKENS + GENERIC if token not in tokens]
        assert not any(token in text for token in others), text
        if tokens != DELETED and tokens != HISTORY:
            assert "삭제" not in text, text
        assert said.unreadable() == [text]
        assert panel.session_id == "x" and panel.revision is None
    finally:
        panel.close()
        panel.deleteLater()
        app.processEvents()


# --- T rows (3): the real MainWindow._tick -> DesktopAI.tick -> ContentPanel.load ------------


@pytest.fixture
def fake_devices(monkeypatch: pytest.MonkeyPatch) -> None:
    devices = types.ModuleType("recoryn.capture.devices")
    devices.probe_device = lambda device, loopback=False: FMT  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "recoryn.capture.devices", devices)


def forbidden(device: str, loopback: bool) -> Any:
    pytest.fail("no capture device may be opened by G-P12c")


class Rig:
    """A real MainWindow whose timer the test drives; spies only count and call through."""

    def __init__(
        self,
        app: QApplication,
        root: Path,
        monkeypatch: pytest.MonkeyPatch,
        sessions: tuple[str, ...],
        folder_only: tuple[str, ...] = (),
    ) -> None:
        self.app = app
        self.library = Library(root / "library")
        setup = ContentStore(self.library)
        try:
            for name in sessions:
                self.library.create_session(name)
                source = setup.create_transcript(name, SEGMENTS)
                setup.create_summary(
                    name, source, [Claim(f"{name}-SUM", ("a",))], expected_transcript=source
                )
        finally:
            setup.close()
        for name in folder_only:  # a session folder without a catalog row: DIRECTORY_ONLY
            (self.library.root / "sessions" / name).mkdir(parents=True)
        self.jobs = JobStore(self.library.db_path)
        self.held_jobs: list[tuple[Any, Any]] = []
        self.slot_errors: list[str] = []
        monkeypatch.setattr(
            sys, "excepthook", lambda kind, value, tb: self.slot_errors.append(repr(value))
        )
        monkeypatch.setattr(
            QMessageBox, "question", staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
        )
        self.residue = self.library.root / "deletion-journal" / RESIDUE
        self.window = MainWindow(self.library, recorder=DesktopRecorder(self.library, forbidden))
        self.window.timer.stop()  # the test delivers each tick through a Qt slot
        assert self.settle(), "the window did not settle after construction"
        self.ai = self.window.ai_bridge
        self.panel = self.ai.panel
        self.said = Announcements(self.panel)
        self.events: list[str] = []
        real_load = self.panel.load
        real_tick = self.ai.tick
        real_live = self.ai._live_tick
        real_status = self.panel.show_ai_status
        events = self.events

        def load(session_id: str) -> None:
            events.append("load:" + session_id)
            try:
                real_load(session_id)
            except Exception:
                events.append("load-raised")
                raise
            events.append("load-end")

        def tick() -> None:
            events.append("tick")
            try:
                real_tick()
            except Exception:
                events.append("tick-raised")
                raise
            events.append("tick-end")

        def live_tick() -> None:
            events.append("live")
            real_live()

        def show_ai_status(status: Any) -> None:
            events.append("ai_status")
            real_status(status)

        self.panel.load = load  # type: ignore[method-assign]
        self.ai.tick = tick  # type: ignore[method-assign]
        self.ai._live_tick = live_tick  # type: ignore[method-assign]
        self.panel.show_ai_status = show_ai_status  # type: ignore[method-assign]

    def settle(self, timeout: float = 10.0) -> bool:
        w = self.window
        return pump(
            self.app,
            lambda: (
                not (
                    w.busy
                    or w._inventory_loading
                    or w._pending_loading
                    or w._history_tasks
                    or w._inventory_tasks
                    or w._pending_tasks
                    or w._policy_tasks
                )
            ),
            timeout,
        )

    def select(self, session: str) -> None:
        for row in range(self.window.sessions.count()):
            item = self.window.sessions.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == session:
                self.window.sessions.setCurrentItem(item)
                self.app.processEvents()
                return
        raise AssertionError(f"session {session} is not listed")

    def tick(self) -> list[str]:
        """One MainWindow._tick delivered as the 250 ms timer delivers it (a Qt slot)."""
        mark = len(self.events)
        QTimer.singleShot(0, self.window._tick)
        assert pump(
            self.app, lambda: any(e in ("tick-end", "tick-raised") for e in self.events[mark:])
        )
        return self.events[mark:]

    def reader_job(self, session: str) -> None:
        job = self.jobs.create("summarization", f"{session}-reader-{time.monotonic_ns()}")
        self.jobs.bind_session(job.job_id, session)
        self.held_jobs.append((job, self.jobs.claim(job.job_id, "reader")))

    def close(self) -> None:
        if self.residue.exists():
            self.residue.unlink()
        for job, held in self.held_jobs:
            with contextlib.suppress(Exception):
                self.jobs.fail(job.job_id, held.attempt_id, held.fence, "DONE")
        window = self.window
        window.timer.stop()
        pump(self.app, lambda: not window.busy, 10)
        window.close()
        self.settle(10)
        window.close()
        pump(self.app, lambda: window._closing, 10)
        window.deleteLater()
        self.app.processEvents()
        self.jobs.close()
        self.library.close()


@pytest.fixture
def rig_factory(
    app: QApplication, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_devices: None
) -> Iterator[Callable[..., Rig]]:
    built: list[Rig] = []

    def make(*sessions: str, folder_only: tuple[str, ...] = ()) -> Rig:
        rig = Rig(app, tmp_path, monkeypatch, sessions, folder_only)
        built.append(rig)
        return rig

    try:
        yield make
    finally:
        for rig in built:
            rig.close()


def assert_tick_completed(events: list[str], loaded: str) -> None:
    """K6: the oracle sits inside DesktopAI.tick, so a reordered or isolated MainWindow._tick
    (X1-TICK-FIX, GS-P01b C-R4) cannot make these rows pass without the panel boundary."""
    assert events.count("load:" + loaded) == 1
    assert "load-raised" not in events and "tick-raised" not in events
    assert events.index("load-end") > events.index("load:" + loaded)
    assert events.count("live") == 1 and events.index("live") > events.index("load-end")
    assert events[-1] == "tick-end"


@pytest.mark.parametrize("row", TICK_ROWS)
def test_g12c_tick_row(row: str, rig_factory: Callable[..., Rig]) -> None:
    path, fault, axis = parse(row)
    assert axis == "T"
    if path == "C3":
        rig = rig_factory("o", folder_only=("f",))
        rig.select("o")
        rig.tick()  # absorb the selection's key
        rig.select("f")  # "폴더만 있음": the selection slot disables the panel, loads nothing
        assert rig.panel.session_id == "o" and not rig.panel.isEnabled()
        session = "f"
    else:
        rig = rig_factory("s")
        if fault == "HISTORY":
            rig.reader_job("s")  # a running Job before the residue; its ACK changes the key
        rig.select("s")
        rig.tick()
        # r2b (decisions-r4): GS-P01b's selection read of s finishes before the fault, so the
        # tick's load stays a same-session load (C1) whatever the reader pool's timing.
        assert pump(rig.app, lambda: selection_idle(rig.window))
        session = "s"
    before = view(rig.panel)
    warning = rig.window.warning.text()
    if fault == "INTENT":
        rig.reader_job("s")
        assert rig.library.delete_session("s")["state"] == "DELETE_PENDING"
    elif fault == "HISTORY":
        rig.residue.write_bytes(b"{")
        assert not any(e.startswith("load:") for e in rig.tick())  # the key holds: no load
        job, held = rig.held_jobs.pop()
        rig.jobs.fail(job.job_id, held.attempt_id, held.fence, "TASK_FAILED")
    errors, announced = len(rig.slot_errors), len(rig.said.seen)
    events = rig.tick()
    assert rig.slot_errors[errors:] == []
    assert_tick_completed(events, session)
    assert rig.window.warning.text() == warning  # the notice stays on the panel (GS-P01c)
    tokens = expected_tokens(path, fault)
    assert tokens is not None
    assert_fact(rig.panel.status.text(), tokens, rig.said.unreadable(announced))
    if path == "C3":
        assert rig.panel.session_id == "f" and rig.panel.revision is None
        assert rig.panel.table.rowCount() == 0 and rig.panel.versions.count() == 0
    else:
        assert view(rig.panel) == before  # the same session's view is kept (K5)
        # The tick went on to show the Job's AI status after the failed load (K6).
        assert "ai_status" in events[events.index("load-end") :]


def selection_idle(window: MainWindow) -> bool:
    """GS-P01b's selection read (reader pool) has finished and nothing newer waits."""
    return not window._selection_tasks and window._selection_requested is None


def shows_no_previous_session(rig: Rig) -> None:
    panel = rig.panel
    assert panel.revision is None and panel.table.rowCount() == 0
    assert panel.versions.count() == 0 and panel.summary_candidates.count() == 0
    assert "o-SUM" not in panel.claims.toPlainText()


@pytest.mark.parametrize("row", COMBINED_ROWS)
def test_g12c_combined_row(row: str, rig_factory: Callable[..., Rig]) -> None:
    """decisions-r3 on the publish-order stack (main -> X1 -> GS-P01b -> G-P12c): selecting t
    loads it and the load absorbs the deletion refusal (C2), so the main.py guard stays quiet;
    GS-P01b's selection read of t then refuses and resets the panel (AP-1, session None). The
    worker is held so that each order is one row: AP1-T (the reset first, the tick's load of t
    last: C2's notice is final) and T-AP1 (the tick's load first, the reset last: the neutral
    no-session text is final). Neither order may show the empty transcript's run prompt, and
    the final status keeps the deletion fact."""
    path, fault, axis = parse(row)
    assert (path, fault) == ("C2", "INTENT") and axis in ("AP1-T", "T-AP1")
    rig = rig_factory("o", "t")
    window, panel = rig.window, rig.panel
    rig.select("o")
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(window))
    assert panel.session_id == "o" and "o-SUM" in panel.claims.toPlainText()
    rig.reader_job("t")
    assert rig.library.delete_session("t")["state"] == "DELETE_PENDING"  # t is still listed
    warning = window.warning.text()
    errors, announced, mark = len(rig.slot_errors), len(rig.said.seen), len(rig.events)
    gate = threading.Event()
    reads: list[str] = []
    real_read = window._read_selection

    def held_read(session_id: str) -> Any:
        reads.append(session_id)
        assert gate.wait(10), "the held selection read was never released"
        return real_read(session_id)

    window._read_selection = held_read  # type: ignore[method-assign]
    try:
        rig.select("t")
        selected = rig.events[mark:]
        # The load ran and absorbed the refusal: C2 with t's deletion notice, once.
        assert selected.count("load:t") == 1 and "load-end" in selected, selected
        assert "load-raised" not in selected, selected
        assert panel.session_id == "t"
        assert RUN_TRANSCRIPTION not in panel.status.text()
        assert_fact(panel.status.text(), DELETED, rig.said.unreadable(announced))
        if axis == "AP1-T":
            gate.set()
            assert pump(rig.app, lambda: selection_idle(window))  # the read refuses: AP-1
            assert panel.session_id is None and not panel.isEnabled()
            assert panel.status.text() == NEUTRAL  # never the run prompt without a session
            shows_no_previous_session(rig)
            events = rig.tick()  # the tick loads t again and that read refuses (C2)
            assert_tick_completed(events, "t")
            assert panel.session_id == "t"
            # A new screen of t: its notice is announced again (the G-P12b version rule).
            notices = rig.said.unreadable(announced)
            assert len(notices) == 2 and all(DELETED[0] in notice for notice in notices)
            assert notices[1] == panel.status.text()
            final_notice = True
        else:
            events = rig.tick()  # the tick's load of t refuses first (C2 again, same screen)
            assert_tick_completed(events, "t")
            assert panel.session_id == "t"
            assert RUN_TRANSCRIPTION not in panel.status.text()
            gate.set()
            assert pump(rig.app, lambda: selection_idle(window))  # the reset comes last
            assert panel.session_id is None
            assert panel.status.text() == NEUTRAL
            assert len(rig.said.unreadable(announced)) == 1  # the neutral text is not announced
            final_notice = False
    finally:
        gate.set()
        del window._read_selection
    assert reads == ["t"]
    status = panel.status.text()
    # decisions-r3: no run prompt, and the deletion fact survives in either final state.
    assert RUN_TRANSCRIPTION not in status
    assert (DELETED[0] in status) if final_notice else (status == NEUTRAL)
    assert "삭제" in status
    shows_no_previous_session(rig)
    assert not panel.isEnabled()
    assert window.warning.text() == warning
    assert rig.slot_errors[errors:] == []


# --- no-session rows (decisions-r3 N1/N2): the panel's own empty texts -------------------------


def run_n_guard(rig: Rig) -> None:
    """P2: the load of t raises outside the panel's set (a plain ValueError: UI-S3-AB moved
    sqlite3/OSError into the set, OBS-G12C-1); the main.py selection guard resets the panel
    (GS-P01b AP-1). The tick's load of t fails again, isolated by X1."""
    window, panel = rig.window, rig.panel
    rig.select("o")
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(window))
    store = panel.store
    real = store.active_transcript
    hits: list[str] = []

    def refusing(session_id: str, *args: Any, **kwargs: Any) -> Any:
        if session_id == "t":
            hits.append(session_id)
            raise ValueError("fixture: outside the panel's set")
        return real(session_id, *args, **kwargs)

    store.active_transcript = refusing  # type: ignore[method-assign]
    errors, announced, mark = len(rig.slot_errors), len(rig.said.seen), len(rig.events)
    rig.select("t")
    assert pump(rig.app, lambda: selection_idle(window))
    assert "load-raised" in rig.events[mark:]  # the guard, not the panel, caught it
    assert panel.session_id is None and not panel.isEnabled()
    assert panel.status.text() == NEUTRAL
    assert window.details.toPlainText() == SELECTION_SAFE
    events = rig.tick()
    assert "load:t" in events and "load-raised" in events  # fails again, isolated (X1)
    assert panel.session_id is None and panel.status.text() == NEUTRAL
    assert len(hits) >= 2  # the injection point was reached by both loads
    assert rig.said.unreadable(announced) == []  # outside the set: no unreadable notice
    assert rig.slot_errors[errors:] == []


def run_n_delete(rig: Rig) -> None:
    """P3: the selected session is deleted; main.py _delete_result resets the panel."""
    window, panel = rig.window, rig.panel
    rig.select("s")
    rig.tick()
    assert pump(rig.app, lambda: selection_idle(window))
    assert panel.session_id == "s"
    errors, announced = len(rig.slot_errors), len(rig.said.seen)
    window.delete_selected()  # QMessageBox.question answers Yes (Rig)
    assert rig.settle(15)
    assert pump(rig.app, lambda: selection_idle(window))
    rig.tick()
    listed = [
        window.sessions.item(index).data(Qt.ItemDataRole.UserRole)
        for index in range(window.sessions.count())
    ]
    assert listed == ["o"] and window.selected_session() is None
    assert window.warning.text() == DELETE_DONE
    assert panel.session_id is None
    assert panel.status.text() == NEUTRAL
    assert rig.said.unreadable(announced) == []
    assert rig.slot_errors[errors:] == []


def run_n_empty(rig: Rig) -> None:
    """N2 control: a live session without a revision keeps the run prompt."""
    window, panel = rig.window, rig.panel
    rig.library.create_session("e")
    window.refresh_sessions()
    assert rig.settle()
    errors, announced = len(rig.slot_errors), len(rig.said.seen)
    rig.select("e")
    assert pump(rig.app, lambda: selection_idle(window))
    events = rig.tick()
    assert "load:e" in events and "load-end" in events
    assert panel.session_id == "e" and panel.revision is None
    assert panel.status.text() == RUN_PROMPT
    assert rig.said.unreadable(announced) == []
    assert rig.slot_errors[errors:] == []


@pytest.mark.parametrize("row", [row for row in NO_SESSION_ROWS if row.endswith("-T")])
def test_g12c_no_session_row(row: str, rig_factory: Callable[..., Rig]) -> None:
    path, fault, axis = parse(row)
    assert (path, axis) == ("N", "T")
    if fault == "GUARD":
        run_n_guard(rig_factory("o", "t"))
    elif fault == "DELETE":
        run_n_delete(rig_factory("o", "s"))
    else:
        assert fault == "EMPTY", row
        run_n_empty(rig_factory("o"))


@pytest.mark.parametrize("row", [row for row in NO_SESSION_ROWS if not row.endswith("-T")])
def test_g12c_no_session_panel(row: str, world: World, app: QApplication) -> None:
    """G12C-N-PANEL (P4): the rule itself, as main.py's resets drive the panel members."""
    assert parse(row) == ("N", "PANEL", None)
    world.session("a")
    panel, said = world.panel(Split())
    panel.load("a")
    errors = len(world.slot_errors)
    panel.session_id = None  # what _disable_panel / _delete_result do before show_transcript
    panel.show_transcript(None)
    assert panel.status.text() == NEUTRAL
    panel.session_id = "a"  # a live session that truly has no revision keeps the prompt
    panel.show_transcript(None)
    assert panel.status.text() == RUN_PROMPT
    assert said.unreadable() == []
    assert world.slot_errors[errors:] == []
