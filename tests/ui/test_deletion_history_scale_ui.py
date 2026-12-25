"""GS-P11b D family (gs11-deletion-history-scale-cases.md §21.3, §21.4): the desktop session
list is one keyset page read off the GUI thread and drawn at most 128 rows at a time.

Each D row: data (6) x UI action (5) x result (2). A page read is held at an Event right
after the real read, so the held result is the data before a later change. Expected rows
are the ids this module created (minus hidden ones), never the product's own list.
Offscreen Qt, real SQLite in temporary folders; no device, model or network.
"""

from __future__ import annotations

import json
import os
import shutil
import sqlite3
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import closing
from itertools import product
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from recoryn.app.desktop import DesktopRecorder
from recoryn.jobs import JobStore
from recoryn.storage import Library
from recoryn.storage.deletion_history import HistoryClockSample
from recoryn.ui.main import MainWindow

pytestmark = pytest.mark.ui

DATA = ("d1-empty", "d2-plain", "d3-pending", "d4-large", "d5-history", "d6-withheld")
ACTIONS = ("u1-refresh", "u2-select", "u3-reversal", "u4-authority", "u5-close")
RESULTS = ("ok", "fail")
D_ROWS = [
    pytest.param(d, u, r, id=f"GS11-D-{i:03}")
    for i, (d, u, r) in enumerate(product(DATA, ACTIONS, RESULTS), 1)
]
LARGE = [f"s-{i:03}" for i in range(300)]
PLAIN = ["s-001", "s-002", "s-003"]
HISTORY_UI = 256

# Seal §21.2 status texts, typed from the seal (never imported from the product).
LOADING_TEXT = "세션 목록 확인 중"
HISTORY_TEXT = "삭제 이력 확인 불가 — 검사/수선 필요"
FAILED_TEXT = "세션 목록을 확인하지 못했습니다"
KEPT_TAIL = " · 표시된 목록은 마지막 확인 결과(미확인)"
NONE_TAIL = " · 세션 목록 미확인"
RETRY_TAIL = " · ‘새로고침’으로 다시 확인하세요"


def fixed_clock() -> HistoryClockSample:
    return HistoryClockSample(100_000_000_000, 100_000_000_000)


def forbidden(device: str, loopback: bool) -> Any:
    pytest.fail("no device may be opened by the session page UI tests")


def ready_text(ids: list[str], index: int = 0, more: bool = False) -> str:
    text = f"세션 목록 {index + 1}쪽 · {len(ids)}개"
    return text + (" · 다음 쪽 있음" if more else "")


def failed_text(kept: bool) -> str:
    return FAILED_TEXT + (KEPT_TAIL if kept else NONE_TAIL) + RETRY_TAIL


def history_text(kept: bool) -> str:
    return HISTORY_TEXT + (KEPT_TAIL if kept else NONE_TAIL)


@pytest.fixture(scope="module")
def application() -> QApplication:
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def templates(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    """Closed template libraries, copied per row (no row sees another row's changes)."""
    made: dict[str, Path] = {}
    large = tmp_path_factory.mktemp("gs11b-ui-large") / "library"
    with Library(large) as library:
        for sid in LARGE:
            library.create_session(sid)
    made["d4-large"] = large
    history = tmp_path_factory.mktemp("gs11b-ui-history") / "library"
    with Library(history):
        pass
    with closing(sqlite3.connect(history / "library.sqlite")) as db:
        db.executemany(
            "INSERT INTO deleted_sessions VALUES(?,1,'DELETED_LOCAL')",
            [(f"past-{i:05}",) for i in range(HISTORY_UI)],
        )
        db.execute("DELETE FROM storage_pending_deletions")
        db.commit()
    for i in range(HISTORY_UI):
        sid = f"past-{i:05}"
        (history / f"deletion-journal/{sid}.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "session_id": sid,
                    "generation": 1,
                    "state": "DELETE_REQUESTED",
                }
            ),
            encoding="utf-8",
        )
    old = time.time_ns() - 10_000_000_000
    os.utime(history / "deletion-journal", ns=(old, old))
    with Library(history, history_clock=fixed_clock) as library:
        for sid in PLAIN:
            library.create_session(sid)
    os.utime(history / "deletion-journal", ns=(old, old))
    made["d5-history"] = history
    return made


_page_thread = threading.local()


class Gate:
    """sessions_page spy: thread of every call, an optional hold right after the real read,
    an optional failure after the hold, and journal I/O counted inside page reads."""

    def __init__(self, library: Library) -> None:
        self.real = library.sessions_page
        self.gui_calls = 0
        self.calls = 0
        self.hold: threading.Event | None = None
        self.entered = threading.Event()
        self.fail_calls: set[int] = set()  # 1-based call numbers that raise after any hold
        library.sessions_page = self  # type: ignore[method-assign]

    def __call__(self, **kwargs: Any) -> dict[str, Any]:
        self.calls += 1
        number = self.calls
        if threading.current_thread() is threading.main_thread():
            self.gui_calls += 1
        _page_thread.inside = True
        try:
            result = self.real(**kwargs)
        finally:
            _page_thread.inside = False
        hold = self.hold
        if hold is not None:
            self.entered.set()
            assert hold.wait(10), "a held page read was never released"
        if number in self.fail_calls:
            raise OSError("fixture: page read failed")
        return result

    def arm(self) -> threading.Event:
        self.entered.clear()
        self.hold = threading.Event()
        return self.hold


class Audit:
    """verify_deletion_history spy for d6 and u4: hold, then pass or report UNAVAILABLE."""

    def __init__(self, library: Library) -> None:
        self.real = library.verify_deletion_history
        self.hold: threading.Event | None = None
        self.entered = threading.Event()
        self.fail = False
        library.verify_deletion_history = self  # type: ignore[method-assign]

    def __call__(self, **kwargs: Any) -> dict[str, str]:
        hold = self.hold
        if hold is not None:
            self.entered.set()
            assert hold.wait(10), "a held audit was never released"
        if self.fail:
            return {"status": "UNAVAILABLE", "code": "DELETION_HISTORY_UNAVAILABLE"}
        return self.real(**kwargs)


class Rig:
    def __init__(self, application: QApplication, root: Path, data: str) -> None:
        self.app = application
        self.data = data
        self.library = Library(root, history_clock=fixed_clock, defer_history=data == "d6-withheld")
        self.jobs: JobStore | None = None
        self.held: list[Any] = []
        self.visible = list(PLAIN)
        if data == "d1-empty":
            self.visible = []
        elif data == "d2-plain" or data == "d6-withheld":
            for sid in PLAIN:
                self.library.create_session(sid)
        elif data == "d3-pending":
            self.jobs = JobStore(self.library.db_path)
            for sid in [*PLAIN, "p-001", "p-002"]:
                self.library.create_session(sid)
            for sid in ("p-001", "p-002"):
                job = self.jobs.create("summarization", f"{sid}-reader")
                self.jobs.bind_session(job.job_id, sid)
                self.held.append((job, self.jobs.claim(job.job_id, "reader")))
                assert self.library.delete_session(sid)["state"] == "DELETE_PENDING"
        elif data == "d4-large":
            self.visible = list(LARGE)
        self.gate = Gate(self.library)
        self.audit = Audit(self.library)
        self.list_gui_calls = 0
        real_list = self.library.list_sessions

        def listing() -> Any:
            if threading.current_thread() is threading.main_thread():
                self.list_gui_calls += 1
            return real_list()

        self.library.list_sessions = listing  # type: ignore[method-assign]
        self.journal_io = 0
        if data == "d6-withheld":
            self.audit.hold = threading.Event()
        self.window = MainWindow(self.library, recorder=DesktopRecorder(self.library, forbidden))
        self.window.timer.stop()
        self.shown: list[tuple[str, ...]] = []
        self.closed_at: int | None = None
        original = self.window._render_sessions

        def render(items: list[dict[str, Any]]) -> None:
            original(items)
            self.shown.append(tuple(self.listed()))

        self.window._render_sessions = render  # type: ignore[method-assign]
        self.none_selections = 0
        self.window.sessions.currentItemChanged.connect(self._changed)
        if data != "d6-withheld":
            assert self.settle()

    def _changed(self, current: Any, previous: Any) -> None:
        if current is None:
            self.none_selections += 1

    def listed(self) -> list[str]:
        widget = self.window.sessions
        return [str(widget.item(i).data(Qt.ItemDataRole.UserRole)) for i in range(widget.count())]

    def pump(self, predicate: Callable[[], bool], timeout: float = 15) -> bool:
        deadline = time.monotonic() + timeout
        while not predicate() and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(0.001)
        self.app.processEvents()
        return predicate()

    def settle(self, timeout: float = 15) -> bool:
        window = self.window
        return self.pump(
            lambda: (
                window._closing
                or not (
                    window.busy
                    or window._inventory_loading
                    or window._selection_tasks
                    or window._history_tasks
                )
            ),
            timeout,
        )

    def page(self, ids: list[str]) -> list[str]:
        return sorted(ids)[:128]

    def add(self, sid: str) -> None:
        self.library.create_session(sid)
        self.visible.append(sid)

    def close(self) -> None:
        window = self.window
        if self.gate.hold is not None:
            self.gate.hold.set()
        if self.audit.hold is not None:
            self.audit.hold.set()
        if not window._closing:
            self.pump(lambda: not window.busy, 10)
            window.close()
            self.settle(10)
            window.close()
            assert self.pump(lambda: window._closing, 10)
        window.deleteLater()
        self.app.processEvents()
        if self.jobs is not None:
            for job, held in self.held:
                self.jobs.fail(job.job_id, held.attempt_id, held.fence, "DONE")
            self.jobs.close()
        self.library.close()


@pytest.fixture
def rigs(
    application: QApplication, templates: dict[str, Path], tmp_path: Path
) -> Iterator[Callable[[str], Rig]]:
    made: list[Rig] = []

    def open_rig(data: str) -> Rig:
        root = tmp_path / "library"
        if data in templates:
            shutil.copytree(templates[data], root)
        rig = Rig(application, root, data)
        made.append(rig)
        return rig

    yield open_rig
    for rig in made:
        rig.close()


def count_journal_io(monkeypatch: pytest.MonkeyPatch, rig: Rig) -> None:
    """Journal body opens and directory scans made inside a page read (§21.4-6, AD-3: the
    receipt check's stat of the journal directory itself is O(1) per page and allowed)."""
    for name in ("open", "scandir"):
        original = getattr(os, name)

        def observed(*args: Any, _original: Any = original, **kwargs: Any) -> Any:
            if getattr(_page_thread, "inside", False) and args:
                path = args[0]
                if isinstance(path, (str, os.PathLike)) and "deletion-journal" in os.fspath(path):
                    rig.journal_io += 1
            return _original(*args, **kwargs)

        monkeypatch.setattr(os, name, observed)


def held(rig: Rig) -> bool:
    return rig.pump(lambda: rig.gate.entered.is_set(), 10)


@pytest.mark.parametrize("data,action,result", D_ROWS)
def test_the_session_page_is_read_off_the_gui_and_kept_on_failure(
    rigs: Callable[[str], Rig],
    monkeypatch: pytest.MonkeyPatch,
    data: str,
    action: str,
    result: str,
) -> None:
    rig = rigs(data)
    window = rig.window
    count_journal_io(monkeypatch, rig)
    withheld = data == "d6-withheld"
    ok = result == "ok"
    if withheld:
        # The first page read finds no authority; the window's audit is held (§21.3 d6).
        assert rig.pump(lambda: rig.audit.entered.is_set(), 10)
        assert rig.pump(lambda: window.session_page_status.text() == history_text(False), 10)
        assert rig.listed() == []
        before: list[str] = []
    else:
        before = rig.page(rig.visible)
        assert rig.listed() == before
        more = len(rig.visible) > 128
        assert window.session_page_status.text() == ready_text(before, more=more)
    never: tuple[str, ...] | None = None  # a result that must never be shown
    final_kept = before

    if action == "u1-refresh":
        rig.add("a-new")
        if withheld:
            window.refresh_sessions()
            assert window.session_page_status.text() == LOADING_TEXT
            assert rig.listed() == []
        else:
            rig.gate.arm()
            if not ok:
                rig.gate.fail_calls.add(rig.gate.calls + 1)
            window.refresh_sessions()
            assert held(rig)
            window._tick()
            assert window.session_page_status.text() == LOADING_TEXT
            assert rig.listed() == before  # the last rows stay while reading
            assert not rig.gate.hold.is_set()  # every GUI call above returned while held
    elif action == "u2-select":
        target = before[1] if len(before) > 1 else None
        if before:
            window.sessions.setCurrentRow(0)
            assert rig.settle()
        if not withheld:
            rig.gate.arm()
            if not ok:
                rig.gate.fail_calls.add(rig.gate.calls + 1)
        window.refresh_sessions()
        if not withheld:
            assert held(rig)
        if target is not None:
            window.sessions.setCurrentRow(1)  # the keyboard moves on while the read is held
            assert window.selected_session() == target
        rig.none_selections = 0
    elif action == "u3-reversal":
        rig.add("a-1")
        if not withheld:
            rig.gate.arm()
        window.refresh_sessions()  # A: reads the catalog with a-1, then waits
        if not withheld:
            assert held(rig)
            never = tuple(rig.page(rig.visible))
        rig.add("a-2")
        if not withheld and not ok:
            rig.gate.fail_calls.add(rig.gate.calls + 1)  # B fails
        window.refresh_sessions()  # B: the newest request
        assert window.session_page_status.text() == LOADING_TEXT
    elif action == "u4-authority":
        rig.add("a-1")
        if not withheld:
            rig.gate.arm()
            window.refresh_sessions()  # A: reads the catalog with a-1, then waits
            assert held(rig)
            never = tuple(rig.page(rig.visible))
            rig.add("a-2")
        rig.audit.fail = not ok
        window.refresh_sessions(fresh_history=True)  # the authority is replaced
        assert window.session_page_status.text() == LOADING_TEXT
    else:
        assert action == "u5-close"
        if not withheld:
            rig.gate.arm()
            if not ok:
                rig.gate.fail_calls.add(rig.gate.calls + 1)
            window.refresh_sessions()
            assert held(rig)
        rendered = len(rig.shown)
        window.close()  # shutdown waits for the held read on the reader pool

    # Release, then let every queued result settle.
    if withheld:
        rig.audit.fail = not ok
        rig.audit.hold.set()
    if rig.gate.hold is not None:
        rig.gate.hold.set()
    if action == "u5-close":
        assert rig.pump(lambda: window._closing, 15)
        assert len(rig.shown) == rendered, "a page was drawn after the window closed"
    else:
        assert rig.settle()

    # Common oracles (§21.4).
    assert rig.gate.gui_calls == 0 and rig.list_gui_calls == 0  # M16
    assert all(len(shown) <= 128 for shown in rig.shown)
    assert rig.journal_io == 0
    if never is not None:
        assert never not in rig.shown, "a superseded read was drawn (M18)"
    if before:
        seen = rig.shown[rig.shown.index(tuple(before)) :] if tuple(before) in rig.shown else []
        assert () not in seen, "rows turned into an empty list (M17)"
    if action == "u5-close":
        return

    expected = rig.page(rig.visible)
    more = len(rig.visible) > 128
    status = window.session_page_status.text()
    if withheld and not ok:
        assert rig.listed() == [] and status == history_text(False)
        return
    if action == "u4-authority" and not ok:
        assert rig.listed() == final_kept and status == history_text(bool(final_kept))
        return
    if ok:
        assert rig.listed() == expected and status == ready_text(expected, more=more)
    else:
        assert rig.listed() == final_kept and status == failed_text(bool(final_kept))
    if action == "u2-select" and before and len(before) > 1:
        assert window.selected_session() == before[1]  # the moved selection stays
        assert rig.none_selections == 0


# --- X-UI-NAV: page buttons ----------------------------------------------------------------


def nav_rig(rigs: Callable[[str], Rig]) -> Rig:
    rig = rigs("d4-large")
    assert rig.window.next_page_button.isEnabled()
    assert not rig.window.previous_page_button.isEnabled()
    return rig


def test_GS11_X_UI_NAV_001_next_walks_the_pages(rigs: Callable[[str], Rig]) -> None:
    rig = nav_rig(rigs)
    window = rig.window
    window.next_page_button.click()
    assert rig.settle()
    assert rig.listed() == LARGE[128:256]
    assert window.session_page_status.text() == ready_text(LARGE[128:256], 1, True)
    window.next_page_button.click()
    assert rig.settle()
    assert rig.listed() == LARGE[256:]
    assert window.session_page_status.text() == ready_text(LARGE[256:], 2, False)
    assert not window.next_page_button.isEnabled() and window.previous_page_button.isEnabled()
    assert rig.gate.gui_calls == 0


def test_GS11_X_UI_NAV_002_previous_returns_to_the_first_page(
    rigs: Callable[[str], Rig],
) -> None:
    rig = nav_rig(rigs)
    window = rig.window
    for _ in range(2):
        window.next_page_button.click()
        assert rig.settle()
    for expected, index in ((LARGE[128:256], 1), (LARGE[:128], 0)):
        window.previous_page_button.click()
        assert rig.settle()
        assert rig.listed() == expected and window.session_page_status.text() == ready_text(
            expected, index, True
        )
    assert not window.previous_page_button.isEnabled()


def test_GS11_X_UI_NAV_003_next_after_a_change_walks_from_the_start(
    rigs: Callable[[str], Rig],
) -> None:
    rig = nav_rig(rigs)
    window = rig.window
    window.next_page_button.click()
    assert rig.settle()
    rig.add("a-x")  # the catalog changes; the stored cursor is stale
    window.next_page_button.click()
    assert rig.settle()
    expected = sorted(rig.visible)[256:]
    assert rig.listed() == expected and expected[0] == "s-255"
    assert window.session_page_status.text() == ready_text(expected, 2, False)


def test_GS11_X_UI_NAV_004_a_refresh_keeps_the_selected_row_and_its_page(
    rigs: Callable[[str], Rig],
) -> None:
    rig = nav_rig(rigs)
    window = rig.window
    window.next_page_button.click()
    assert rig.settle()
    row = rig.listed().index("s-200")
    window.sessions.setCurrentRow(row)
    assert rig.settle()
    rig.add("a-y")  # every row moves one place down
    window.refresh_sessions()
    assert rig.settle()
    assert window.selected_session() == "s-200"
    assert rig.listed() == sorted(rig.visible)[128:256]
    assert window.session_page_status.text().startswith("세션 목록 2쪽")
