"""GS-P11b (gs11-deletion-history-scale-cases.md §21): session pages at history scale.

- H rows: a manager walks every keyset page while one or two tracks record; the walk
  touches no deletion-history file and every accepted PCM block is kept.
- I rows: the hot first page costs the same SQL whatever the history size H.
- X-PAGE: page work against the visible session count S, and the cursor across changes.
- X-VIEW: the Qt-free page view (coalescing, stale walk, kept rows on failure).
- X-CLI: the default list streamed page by page in BASE's exact bytes (contract §4.1,
  decisions-r2 S3-3), and the caller-controlled page lines.

Expected sets are the ids this module created, never the product's own page results.
"""

from __future__ import annotations

import json
import os
import sqlite3
import statistics
import threading
import time
import tracemalloc
from collections.abc import Iterator
from contextlib import closing, contextmanager, redirect_stdout
from itertools import product
from pathlib import Path
from typing import Any

import pytest

from recoryn.app.library_view import PageOutcome, PageRequest, SessionPageView
from recoryn.cli import main as cli_main
from recoryn.domain import Session, SessionState, StateConflict, ValidationError
from recoryn.storage import Library
from recoryn.storage.deletion_history import HistoryClockSample

pytestmark = pytest.mark.integration

SIZES = (0, 100, 1000, 10000)
# The same global numbering as GS-P11a (test_deletion_history_races.py:180 and
# tests/property/test_deletion_history_index.py): 11b owns the "page" rows.
H_GLOBAL = list(product(SIZES, (1, 2), ("job", "page", "delete", "compact")))
H_ROWS = [
    pytest.param(h, tracks, id=f"GS11-H-{i:03}")
    for i, (h, tracks, op) in enumerate(H_GLOBAL, 1)
    if op == "page"
]
GLOBAL_I = list(product(SIZES, ("job", "page", "delete")))
I_ROWS = [
    pytest.param(h, id=f"GS11-I-{i:03}") for i, (h, op) in enumerate(GLOBAL_I, 1) if op == "page"
]
SHARED = [f"s-{i:03}" for i in range(300)]  # visible sessions of every H library
HISTORY_ZERO = ("scandir", "names", "body", "full_sql")
# AD-3: each page's receipt check stats the deletion-journal directory itself (O(1) per
# call, _require_history); that count must be exactly the same whatever H.
CONTENTION_BUDGET = 128


def fixed_clock() -> HistoryClockSample:
    return HistoryClockSample(100_000_000_000, 100_000_000_000)


def measure(label: str, facts: dict[str, Any]) -> None:
    print(f"GS11B-MEASURE {label} " + json.dumps(facts, sort_keys=True))


def seed_history(root: Path, count: int) -> None:
    """GS-P11a's template: `count` completed minimal tombstones, DB and journal."""
    with Library(root):
        pass
    with closing(sqlite3.connect(root / "library.sqlite")) as db:
        db.executemany(
            "INSERT INTO deleted_sessions VALUES(?,1,'DELETED_LOCAL')",
            [(f"past-{i:05}",) for i in range(count)],
        )
        db.execute("DELETE FROM storage_pending_deletions")
        db.commit()
    for i in range(count):
        sid = f"past-{i:05}"
        (root / f"deletion-journal/{sid}.json").write_text(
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
    os.utime(root / "deletion-journal", ns=(old, old))


class Scale:
    """One open Library per history size, shared by that size's H and I rows."""

    def __init__(self, factory: pytest.TempPathFactory) -> None:
        self.factory = factory
        self.libraries: dict[int, Library] = {}
        self.visible: dict[int, set[str]] = {}
        self.open_seconds: dict[int, float] = {}

    def get(self, histories: int) -> Library:
        if histories not in self.libraries:
            root = self.factory.mktemp(f"gs11b-history-{histories}") / "library"
            seed_history(root, histories)
            started = time.perf_counter()
            library = Library(root, history_clock=fixed_clock)
            self.open_seconds[histories] = round(time.perf_counter() - started, 3)
            assert library.deletion_history_status()["status"] == "READY"
            for sid in SHARED:
                library.create_session(sid)
            self.libraries[histories] = library
            self.visible[histories] = set(SHARED)
        return self.libraries[histories]

    def close(self) -> None:
        for library in self.libraries.values():
            library.close()


@pytest.fixture(scope="module")
def scale(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Scale]:
    shared = Scale(tmp_path_factory)
    yield shared
    shared.close()


@pytest.fixture(scope="module")
def call_oracle() -> dict[Any, dict[str, int]]:
    return {}


def walk(library: Library, limit: int = 128) -> list[list[str]]:
    """Every page by its cursor; a stale cursor restarts from the first page."""
    for _ in range(3):
        pages: list[list[str]] = []
        cursor = None
        try:
            while True:
                page = library.sessions_page(cursor=cursor, limit=limit)
                pages.append([item.session_id for item in page["sessions"]])
                cursor = page["next"]
                if cursor is None:
                    return pages
        except StateConflict as error:
            assert error.args == ("STALE_SESSION_VERSION",)
    raise AssertionError("the catalog kept changing")


@contextmanager
def hot_calls(library: Library, monkeypatch: pytest.MonkeyPatch) -> Iterator[dict[str, int]]:
    """The calling thread's OS and SQL calls (GS-P11a categories); others are not counted."""
    owner = threading.get_ident()
    counts = dict.fromkeys(
        ("open", "stat", "lstat", "fstat", "scandir", "names", "sql", "body", "full_sql")
        + ("journal_meta",),
        0,
    )
    active = True

    def tick(name: str) -> None:
        if active and threading.get_ident() == owner:
            counts[name] += 1

    with monkeypatch.context() as patch:
        for name in ("open", "stat", "lstat", "fstat"):
            original = getattr(os, name)

            def observed(
                *args: Any, _name: str = name, _original: Any = original, **kw: Any
            ) -> Any:
                tick(_name)
                if _name != "fstat" and args and threading.get_ident() == owner and active:
                    path = args[0]
                    if isinstance(path, (str, os.PathLike)) and "deletion-journal" in os.fspath(
                        path
                    ):
                        tick("body" if _name == "open" else "journal_meta")
                return _original(*args, **kw)

            patch.setattr(os, name, observed)
        scan = os.scandir

        class Entries:
            def __init__(self, entries: Any) -> None:
                self.entries = entries

            def __enter__(self) -> Entries:
                self.entries.__enter__()
                return self

            def __exit__(self, *args: Any) -> Any:
                return self.entries.__exit__(*args)

            def __iter__(self) -> Entries:
                return self

            def __next__(self) -> Any:
                result = next(self.entries)
                tick("names")
                return result

        def scan_counted(*args: Any, **kwargs: Any) -> Entries:
            tick("scandir")
            return Entries(scan(*args, **kwargs))

        patch.setattr(os, "scandir", scan_counted)

        def sql(statement: str) -> None:
            tick("sql")
            if active and threading.get_ident() == owner:
                normalized = " ".join(statement.lower().split())
                if "from deleted_sessions" in normalized and "where" not in normalized:
                    tick("full_sql")

        with library._mutex:
            library._db.set_trace_callback(sql)
        try:
            yield counts
        finally:
            active = False
            with library._mutex:
                library._db.set_trace_callback(None)


def page_peak(library: Library, **kwargs: Any) -> tuple[int, dict[str, Any]]:
    """Peak Python allocation of one page call (bytes). Rows a page fetches or builds are
    Python objects, so a page that processes the whole catalog shows here (AD-2: the
    Library's SQL lanes take no progress handler)."""
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        page = library.sessions_page(**kwargs)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return peak, page


# --- H: page walks while recording ---------------------------------------------------------


@pytest.mark.parametrize("histories,tracks", H_ROWS)
def test_history_scale_page_walks_keep_every_accepted_block(
    scale: Scale,
    histories: int,
    tracks: int,
    call_oracle: dict[Any, dict[str, int]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """GS11-H page rows (§21.3, §21.4-9)."""
    from recoryn.app.recording import RecordingService
    from recoryn.domain import AudioFormat, PCMBlock

    library = scale.get(histories)
    fmt = AudioFormat(48000, 1)
    names = ("mic", "system")[:tracks]
    sid = f"rec-h{histories}-t{tracks}"
    service = RecordingService(library, {track: fmt for track in names}, session_id=sid)
    service.start()
    scale.visible[histories].add(sid)
    epochs = service.epochs
    accepted: dict[str, list[bytes]] = {track: [] for track in names}
    errors: list[BaseException] = []
    go = threading.Event()

    def produce() -> None:
        assert go.wait(5)
        try:
            for i in range(24):
                for track in names:
                    payload = bytes((11 if track == "mic" else 29, i)) * 480
                    block = PCMBlock(
                        sid, track, epochs[track], i, fmt, 480, payload,
                        i * 10_000_000, i * 10_000_000, i * 480,
                    )  # fmt: skip
                    if service.submit(block):
                        accepted[track].append(payload)
                time.sleep(0.001)
        except BaseException as error:
            errors.append(error)

    worker = threading.Thread(target=produce, name="gs11b-capture")
    worker.start()
    durations: list[float] = []
    try:
        go.set()
        with hot_calls(library, monkeypatch) as calls:
            for _ in range(3):
                started = time.perf_counter()
                pages = walk(library)
                durations.append(time.perf_counter() - started)
                listed = [sid for page in pages for sid in page]
                assert len(listed) == len(set(listed))
                assert set(listed) == scale.visible[histories]
                assert all(len(page) <= 128 for page in pages)
        assert {k: calls[k] for k in HISTORY_ZERO} == dict.fromkeys(HISTORY_ZERO, 0), calls
        meta = call_oracle.setdefault(("H-meta", tracks), {"journal_meta": calls["journal_meta"]})
        assert calls["journal_meta"] == meta["journal_meta"], (calls, meta)
        if histories in {1000, 10000}:
            key = ("H", tracks)
            if key in call_oracle:
                expected = call_oracle[key]
                for k in ("open", "fstat", "sql", "stat", "lstat"):
                    assert abs(calls[k] - expected[k]) <= CONTENTION_BUDGET, (k, calls, expected)
            else:
                call_oracle[key] = dict(calls)
        worker.join(10)
        assert not worker.is_alive() and not errors
        memory = service.health_snapshot()
        assert service._writer_error is None and memory["accepting"]
        assert not memory["storage_failed"]
        result = service.stop(timeout=60)
        assert result["state"] == "FINALIZED"
        descriptors = library.chunks(sid)
        for track in names:
            retained = [item for item in descriptors if item.track_id == track]
            stored = b"".join(
                (library.root / item.relative_path / "audio.pcm").read_bytes() for item in retained
            )
            assert stored == b"".join(accepted[track])
            assert memory["tracks"][track] == {
                "accepted_frames": len(accepted[track]) * 480,
                "dropped_frames": (24 - len(accepted[track])) * 480,
            }
        measure(
            f"H h={histories} t={tracks}",
            {
                "calls": calls,
                "walk_seconds": [round(d, 4) for d in durations],
                "open_seconds": scale.open_seconds[histories],
                "rejected": {t: 24 - len(accepted[t]) for t in names},
            },
        )
    finally:
        go.set()
        worker.join(10)
        service.join_writer()


# --- I: the hot first page against H -------------------------------------------------------


@pytest.mark.parametrize("histories", I_ROWS)
def test_hot_page_work_does_not_follow_the_history_size(
    scale: Scale,
    histories: int,
    call_oracle: dict[Any, dict[str, int]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """GS11-I page rows (§21.4-10, AD-2): the same SQL per page whatever H, and the peak
    allocation of one page within 20 % + 32 KiB of H=0."""
    library = scale.get(histories)
    seconds: list[float] = []
    with hot_calls(library, monkeypatch) as calls:
        for _ in range(100):
            started = time.perf_counter()
            page = library.sessions_page(limit=128)
            seconds.append(time.perf_counter() - started)
            assert len(page["sessions"]) == 128
        statements = calls["sql"]
        peak, _ = page_peak(library, limit=128)
        pages = walk(library)
    assert {k: calls[k] for k in HISTORY_ZERO} == dict.fromkeys(HISTORY_ZERO, 0), calls
    assert {sid for page in pages for sid in page} == scale.visible[histories]
    meta = call_oracle.setdefault(("I-meta",), {"journal_meta": calls["journal_meta"]})
    assert calls["journal_meta"] == meta["journal_meta"], (calls, meta)
    per_call = {"sql": statements / 100, "peak": peak}
    if "I" in call_oracle:
        base = call_oracle["I"]
        assert per_call["sql"] == base["sql"], (per_call, base)
        assert peak <= base["peak"] * 1.2 + 32768, (per_call, base)
    else:
        assert histories == 0
        call_oracle["I"] = per_call
    ordered = sorted(seconds)
    measure(
        f"I h={histories}",
        {
            "per_call": per_call,
            "median_ms": round(statistics.median(seconds) * 1000, 3),
            "p95_ms": round(ordered[94] * 1000, 3),
            "p99_ms": round(ordered[98] * 1000, 3),
            "max_ms": round(ordered[-1] * 1000, 3),
        },
    )


# --- X-PAGE: work against S, and the cursor across changes ---------------------------------


S_COUNTS = (32, 300, 3000)


class SLibraries:
    """The S fixtures (s-0000 ...), one Library per size. A CLI row releases one so the
    command can open the same root (the Library holds the root's process lock); the next
    library access reopens it.

    GS-P11b-FU-HISTORY (decision-ci-flake-r13): the deletion-history authority a Library
    holds is valid for LIFETIME_NS (30 s) from its last full validation, and this module
    fixture is used again minutes after it opened on a slow runner. Every access first
    re-establishes the authority the way opening does (a fresh full validation) and
    requires it to be READY, so each row starts from an authority it just established.
    """

    def __init__(self, factory: pytest.TempPathFactory) -> None:
        self.roots: dict[int, Path] = {}
        self.opened: dict[int, Library] = {}
        for count in S_COUNTS:
            root = factory.mktemp(f"gs11b-s-{count}") / "library"
            library = Library(root)
            for i in range(count):
                library.create_session(f"s-{i:04}")
            self.roots[count], self.opened[count] = root, library

    def __getitem__(self, count: int) -> Library:
        if count not in self.opened:
            self.opened[count] = Library(self.roots[count])
        library = self.opened[count]
        assert library.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}
        return library

    def release(self, count: int) -> Path:
        library = self.opened.pop(count, None)
        if library is not None:
            library.close()
        return self.roots[count]

    def close(self) -> None:
        for library in self.opened.values():
            library.close()


@pytest.fixture(scope="module")
def s_libraries(tmp_path_factory: pytest.TempPathFactory) -> Iterator[SLibraries]:
    shared = SLibraries(tmp_path_factory)
    yield shared
    shared.close()


@pytest.mark.parametrize(
    "count", [pytest.param(c, id=f"GS11-X-PAGE-{i:03}") for i, c in enumerate((32, 300, 3000), 1)]
)
def test_page_work_is_bounded_by_the_page_not_the_catalog(
    s_libraries: SLibraries, count: int
) -> None:
    """X-PAGE (§21.4-11, AD-2, M15): one page's peak allocation at S=3000 is at most
    1.2 x + 32 KiB of S=300."""
    library = s_libraries[count]
    started = time.perf_counter()
    steps, page = page_peak(library, limit=128)
    page_seconds = time.perf_counter() - started
    assert [item.session_id for item in page["sessions"]] == [
        f"s-{i:04}" for i in range(min(count, 128))
    ]
    started = time.perf_counter()
    full = library.list_sessions()
    full_seconds = time.perf_counter() - started
    assert [item.session_id for item in full] == [f"s-{i:04}" for i in range(count)]
    if count == 3000:
        # The same row measures its own S=300 reference (rows may run alone).
        reference, _ = page_peak(s_libraries[300], limit=128)
        assert steps <= reference * 1.2 + 32768, (steps, reference)
    measure(
        f"X-PAGE s={count}",
        {"peak": steps, "page_ms": round(page_seconds * 1000, 3), "full_s": round(full_seconds, 4)},
    )


def changed_catalog(library: Library, change: str) -> set[str]:
    if change == "intent":
        assert library.delete_session("s-0010")["deleted"]
        return {f"s-{i:04}" for i in range(300)} - {"s-0010"}
    if change == "insert":
        library.create_session("s-0005a")
        return {f"s-{i:04}" for i in range(300)} | {"s-0005a"}
    return {f"s-{i:04}" for i in range(300)}


@pytest.mark.parametrize(
    "change",
    [
        pytest.param(c, id=f"GS11-X-PAGE-CURSOR-{i:03}")
        for i, c in enumerate(("intent", "insert", "none"), 1)
    ],
)
def test_a_cursor_never_skips_or_repeats_across_a_change(tmp_path: Path, change: str) -> None:
    """X-PAGE-CURSOR (§21.4-12, M19): a change between two pages makes the cursor stale and
    the reread is exact; without a change the cursor continues."""
    with Library(tmp_path / "library", history_clock=fixed_clock) as library:
        for i in range(300):
            library.create_session(f"s-{i:04}")
        first = library.sessions_page(limit=128)
        seen = [item.session_id for item in first["sessions"]]
        expected = changed_catalog(library, change)
        cursor = first["next"]
        stale = False
        try:
            while cursor is not None:
                page = library.sessions_page(cursor=cursor, limit=128)
                seen += [item.session_id for item in page["sessions"]]
                cursor = page["next"]
        except StateConflict as error:
            assert error.args == ("STALE_SESSION_VERSION",)
            stale = True
            seen = [sid for page in walk(library) for sid in page]
        # The exact set first (M19's own symptom), then how the change was detected.
        assert len(seen) == len(set(seen)), "a session was listed twice"
        assert set(seen) == expected
        assert stale is (change != "none")


# --- X-VIEW: the page view state machine (fake source) -------------------------------------


def session(sid: str) -> Session:
    return Session(sid, SessionState.FINALIZED, 1)


class FakeSource:
    """A keyset catalog with a version; scripted failures per call number."""

    def __init__(self, ids: list[str], limit: int = 2) -> None:
        self.ids = sorted(ids)
        self.version = 1
        self.calls: list[tuple[str | None, int | None]] = []
        self.failures: dict[int, BaseException] = {}

    def sessions_page(
        self,
        *,
        cursor: str | None = None,
        limit: int = 128,
        expected_catalog_version: int | None = None,
    ) -> dict[str, Any]:
        self.calls.append((cursor, expected_catalog_version))
        error = self.failures.pop(len(self.calls), None)
        if error is not None:
            raise error
        after = ""
        if cursor is not None:
            version, after = json.loads(cursor)
            if version != self.version:
                raise StateConflict("STALE_SESSION_VERSION")
        if expected_catalog_version not in (None, self.version):
            raise StateConflict("STALE_SESSION_VERSION")
        rows = [sid for sid in self.ids if sid > after][:limit]
        more = len([sid for sid in self.ids if sid > after]) > limit
        return {
            "sessions": [session(sid) for sid in rows],
            "next": json.dumps([self.version, rows[-1]]) if more else None,
            "catalog_version": self.version,
        }


def run(view: SessionPageView, request: PageRequest | None) -> PageRequest | None:
    assert request is not None
    applied, following = view.completed(request, view.execute(request))
    return following


def ids(view: SessionPageView) -> list[str]:
    return [row.session_id for row in view.rows]


def test_GS11_X_VIEW_001_only_the_newest_request_applies() -> None:
    """M18: an older read completing after newer requests is never applied."""
    source = FakeSource(["a", "b", "c", "d"])
    view = SessionPageView(source, limit=2)
    first = view.refresh()
    assert first is not None and view.refresh() is None and view.refresh() is None
    old = view.execute(first)
    source.ids = ["x", "y"]  # the catalog changes before the newest request runs
    source.version = 2
    applied, following = view.completed(first, old)
    assert not applied and ids(view) == [] and following is not None
    assert following.generation == view.generation
    assert run(view, following) is None
    assert ids(view) == ["x", "y"] and view.status == "READY" and view.confirmed


@pytest.mark.parametrize(
    "error", [OSError("disk"), ValidationError("DELETION_HISTORY_UNAVAILABLE")]
)
def test_GS11_X_VIEW_002_003_a_failure_keeps_the_rows_unconfirmed(error: BaseException) -> None:
    """M17: a failed read never turns the shown rows into an empty success."""
    source = FakeSource(["a", "b", "c"])
    view = SessionPageView(source, limit=2)
    run(view, view.refresh())
    assert ids(view) == ["a", "b"] and view.confirmed
    source.failures[2] = error
    run(view, view.refresh())
    assert ids(view) == ["a", "b"] and not view.confirmed
    expected = "FAILED" if isinstance(error, OSError) else "HISTORY_UNAVAILABLE"
    assert view.status == expected
    assert view.code == (
        "STORAGE_ERROR" if expected == "FAILED" else "DELETION_HISTORY_UNAVAILABLE"
    )


def test_GS11_X_VIEW_004_a_stale_walk_restarts_and_gives_up_after_three() -> None:
    source = FakeSource(["a", "b", "c", "d", "e"])
    view = SessionPageView(source, limit=2)
    run(view, view.refresh())
    run(view, view.next_page())
    assert ids(view) == ["c", "d"] and view.index == 1
    source.version = 2  # every stored cursor is stale now
    run(view, view.next_page())
    assert ids(view) == ["e"] and view.index == 2 and view.confirmed  # walked to page 2

    class Moving(FakeSource):
        def sessions_page(self, **kwargs: Any) -> dict[str, Any]:
            page = super().sessions_page(**kwargs)
            self.version += 1  # every page read changes the catalog
            return page

    moving = Moving(["a", "b", "c", "d", "e"])
    view = SessionPageView(moving, limit=2)
    request = view.refresh()
    assert request is not None
    outcome = view.execute(PageRequest(request.generation, "refresh", 2, None, None, (None,)))
    assert outcome == PageOutcome("FAILED", code="STALE_SESSION_VERSION")
    assert sum(1 for cursor, _ in moving.calls if cursor is None) == 3


def test_GS11_X_VIEW_005_an_anchor_selects_its_page() -> None:
    source = FakeSource([f"s{i}" for i in range(7)])  # pages: s0 s1 | s2 s3 | s4 s5 | s6
    view = SessionPageView(source, limit=2)
    run(view, view.refresh("s5"))
    assert ids(view) == ["s4", "s5"] and view.index == 2
    run(view, view.refresh("zz"))  # past every row: the last page
    assert ids(view) == ["s6"] and view.index == 3 and not view.has_next
    source.ids.remove("s3")  # a removed anchor: the first page whose ids pass it
    source.version += 1  # pages now: s0 s1 | s2 s4 | s5 s6
    run(view, view.refresh("s3"))
    assert ids(view) == ["s2", "s4"] and view.index == 1


def test_GS11_X_VIEW_006_previous_uses_its_cursor_or_walks_when_stale() -> None:
    source = FakeSource([f"s{i}" for i in range(6)])
    view = SessionPageView(source, limit=2)
    run(view, view.refresh())
    run(view, view.next_page())
    run(view, view.next_page())
    assert ids(view) == ["s4", "s5"] and view.has_previous
    run(view, view.previous_page())
    assert ids(view) == ["s2", "s3"] and view.index == 1
    source.ids.insert(0, "a")  # page 0 shifts; the stored cursor of page 0 is stale too
    source.version += 1
    run(view, view.previous_page())
    assert ids(view) == ["a", "s0"] and view.index == 0 and not view.has_previous


def test_GS11_X_VIEW_007_nothing_applies_after_close() -> None:
    source = FakeSource(["a", "b", "c"])
    view = SessionPageView(source, limit=2)
    request = view.refresh()
    assert request is not None
    view.refresh()  # a waiting request too
    outcome = view.execute(request)
    view.close()
    assert view.completed(request, outcome) == (False, None)
    assert ids(view) == [] and view.refresh() is None


def test_GS11_X_VIEW_008_an_invalidated_read_is_not_applied() -> None:
    source = FakeSource(["a", "b", "c"])
    view = SessionPageView(source, limit=2)
    request = view.refresh()
    assert request is not None
    outcome = view.execute(request)
    view.invalidate()
    assert view.status == "LOADING" and not view.confirmed
    assert view.completed(request, outcome) == (False, None)
    assert ids(view) == [] and not view.loading
    run(view, view.refresh())
    assert ids(view) == ["a", "b"] and view.status == "READY"


# --- X-CLI: page lines in one command (AD-1) ------------------------------------------------


def cli(capsys: pytest.CaptureFixture[str], root: Path, *args: str) -> tuple[int, list[Any]]:
    code = cli_main(["--root", str(root), *args])
    lines = capsys.readouterr().out.strip().splitlines()
    return code, [json.loads(line) for line in lines]


@pytest.fixture
def cli_root(tmp_path: Path) -> Path:
    root = tmp_path / "library"
    with Library(root) as library:
        for sid in ("c-01", "c-02", "c-03", "c-04", "c-05"):
            library.create_session(sid)
    return root


CLI_IDS = ["c-01", "c-02", "c-03", "c-04", "c-05"]


def test_GS11_X_CLI_001_the_default_list_is_unchanged(capsys: Any, cli_root: Path) -> None:
    code, lines = cli(capsys, cli_root, "list")
    assert code == 0 and lines == [[{"session_id": sid, "state": "CREATED"} for sid in CLI_IDS]]


def test_GS11_X_CLI_002_pages_stream_as_lines(capsys: Any, cli_root: Path) -> None:
    code, lines = cli(capsys, cli_root, "list", "--page-size", "2")
    assert code == 0
    assert [line["page"] for line in lines] == [0, 1, 2]
    assert [line["last"] for line in lines] == [False, False, True]
    assert [[row["session_id"] for row in line["sessions"]] for line in lines] == [
        ["c-01", "c-02"],
        ["c-03", "c-04"],
        ["c-05"],
    ]
    assert len({line["catalog_version"] for line in lines}) == 1
    assert all(set(line) == {"page", "sessions", "catalog_version", "last"} for line in lines)


def test_GS11_X_CLI_003_one_page_holds_up_to_128(capsys: Any, cli_root: Path) -> None:
    code, lines = cli(capsys, cli_root, "list", "--page-size", "128")
    assert code == 0 and len(lines) == 1 and lines[0]["last"] is True
    assert [row["session_id"] for row in lines[0]["sessions"]] == CLI_IDS


def test_GS11_X_CLI_004_a_failed_page_ends_the_stream_with_a_closed_code(
    capsys: Any, cli_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real = Library.sessions_page
    calls = [0]

    def second_fails(self: Library, **kwargs: Any) -> dict[str, Any]:
        calls[0] += 1
        if calls[0] == 2:
            raise ValidationError("DELETION_HISTORY_UNAVAILABLE")
        return real(self, **kwargs)

    monkeypatch.setattr(Library, "sessions_page", second_fails)
    code, lines = cli(capsys, cli_root, "list", "--page-size", "2")
    assert code == 1 and len(lines) == 2
    assert lines[0]["page"] == 0 and lines[0]["last"] is False
    assert lines[1] == {
        "error": "ValidationError",
        "message": "Operation failed; media preserved",
        "code": "DELETION_HISTORY_UNAVAILABLE",
    }


@pytest.mark.parametrize("size", ["0", "129", "x", "-1"])
def test_GS11_X_CLI_005_the_page_size_is_1_to_128(cli_root: Path, size: str) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli_main(["--root", str(cli_root), "list", "--page-size", size])
    assert exit_info.value.code == 2


@pytest.mark.parametrize("other", ["--unfinished", "--delete-pending"])
def test_GS11_X_CLI_006_pages_list_stored_sessions_only(cli_root: Path, other: str) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli_main(["--root", str(cli_root), "list", "--page-size", "5", other])
    assert exit_info.value.code == 2


# --- X-CLI: the default list in BASE's bytes, one page in memory (decisions-r2 S3-3) -------

BASE_ERROR = b'{"error": "ValidationError", "message": "Operation failed; media preserved"}\n'


def hand_list_line(ids: list[str]) -> bytes:
    """BASE `list` output written out by hand (no json): one line, ", " between rows."""
    body = ", ".join(f'{{"session_id": "{sid}", "state": "CREATED"}}' for sid in ids)
    return f"[{body}]\n".encode()


def base_list_line(library: Library) -> bytes:
    """BASE 42e23f41 cli.py `list`: ``_print`` over the 11a compatibility list."""
    rows = [{"session_id": s.session_id, "state": s.state.value} for s in library.list_sessions()]
    text = json.dumps(rows, ensure_ascii=False, sort_keys=True, allow_nan=False)
    return (text + "\n").encode("utf-8")


def probed_list(
    root: Path,
    out: Path,
    monkeypatch: pytest.MonkeyPatch,
    fail_page: int | None = None,
    error: BaseException | None = None,
) -> tuple[int, bytes, dict[str, int]]:
    """Run `recoryn list` into a file (fixed write buffer). Counts the page and full-list
    reads, and traces Python allocation from the first page read to the command's end.
    Page `fail_page` raises `error` (default: a ValidationError)."""
    real_page, real_list = Library.sessions_page, Library.list_sessions
    probe = {"pages": 0, "full": 0, "peak": 0}

    def page(self: Library, **kwargs: Any) -> dict[str, Any]:
        if not tracemalloc.is_tracing():
            tracemalloc.start()
        probe["pages"] += 1
        if probe["pages"] == fail_page:
            raise error if error is not None else ValidationError("fixture: the page read failed")
        return real_page(self, **kwargs)

    def full(self: Library) -> list[Session]:
        probe["full"] += 1
        return real_list(self)

    monkeypatch.setattr(Library, "sessions_page", page)
    monkeypatch.setattr(Library, "list_sessions", full)
    try:
        with open(out, "w", encoding="utf-8", newline="") as stream, redirect_stdout(stream):
            code = cli_main(["--root", str(root), "list"])
        if tracemalloc.is_tracing():
            probe["peak"] = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
        monkeypatch.setattr(Library, "sessions_page", real_page)
        monkeypatch.setattr(Library, "list_sessions", real_list)
    return code, out.read_bytes(), probe


@pytest.mark.parametrize(
    "count", [pytest.param(c, id=f"GS11-X-CLI-{i:03}") for i, c in enumerate(S_COUNTS, 7)]
)
def test_the_default_list_streams_the_base_bytes_one_page_at_a_time(
    s_libraries: SLibraries, count: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """X-CLI-007..009 (contract §4.1, decisions-r2 S3-3): on the S fixtures the default
    `list` prints BASE's exact bytes and order, reads ceil pages and never the full list,
    and its peak at S=3000 is within 1.2 x + 32 KiB of S=300 (one page, not the catalog)."""
    expected = hand_list_line([f"s-{i:04}" for i in range(count)])
    assert base_list_line(s_libraries[count]) == expected  # the BASE formula on this root
    code, out, probe = probed_list(s_libraries.release(count), tmp_path / "out.txt", monkeypatch)
    assert code == 0 and out == expected
    assert probe["full"] == 0 and probe["pages"] == count // 128 + 1, probe
    if count == 3000:
        # The same row measures its own S=300 reference (rows may run alone).
        _, reference_out, reference = probed_list(
            s_libraries.release(300), tmp_path / "reference.txt", monkeypatch
        )
        assert reference_out == hand_list_line([f"s-{i:04}" for i in range(300)])
        assert probe["peak"] <= reference["peak"] * 1.2 + 32768, (probe, reference)
    measure(f"X-CLI list s={count}", {"peak": probe["peak"], "pages": probe["pages"]})


@pytest.mark.parametrize(
    "count", [pytest.param(c, id=f"GS11-X-CLI-{i:03}") for i, c in enumerate((0, 1, 128, 129), 10)]
)
def test_the_default_list_bytes_hold_at_the_page_edges(
    count: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """X-CLI-010..013: empty, one row, a full page with an empty last page, one past it."""
    root = tmp_path / "library"
    ids = [f"e-{i:03}" for i in range(count)]
    with Library(root) as library:
        for sid in reversed(ids):  # created out of order; the list is in id order
            library.create_session(sid)
        assert base_list_line(library) == hand_list_line(ids)
    code, out, probe = probed_list(root, tmp_path / "out.txt", monkeypatch)
    assert code == 0 and out == hand_list_line(ids)
    assert probe["full"] == 0 and probe["pages"] == count // 128 + 1, probe


def test_GS11_X_CLI_014_a_first_page_failure_prints_only_the_base_error_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "library"
    with Library(root) as library:
        for i in range(129):
            library.create_session(f"f-{i:03}")
    code, out, probe = probed_list(root, tmp_path / "out.txt", monkeypatch, fail_page=1)
    assert (code, out) == (1, BASE_ERROR) and probe["pages"] == 1


def test_GS11_X_CLI_015_a_later_page_failure_never_prints_a_valid_partial_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AD-10: rows already written stay, the line is never closed (not valid JSON), and the
    closed BASE error line follows with exit 1."""
    root = tmp_path / "library"
    ids = [f"f-{i:03}" for i in range(129)]
    with Library(root) as library:
        for sid in ids:
            library.create_session(sid)
    code, out, probe = probed_list(root, tmp_path / "out.txt", monkeypatch, fail_page=2)
    assert code == 1 and probe["pages"] == 2
    partial, error = out.split(b"\n", 1)
    assert error == BASE_ERROR
    assert partial == hand_list_line(ids[:128])[: -len(b"]\n")]  # the first page, unclosed
    with pytest.raises(json.JSONDecodeError):
        json.loads(partial)


def test_GS11_X_CLI_016_the_list_help_says_stdout_is_incomplete_on_failure(
    capsys: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """decisions-r3 AD-10: the accepted partial output is stated in the CLI help.

    decisions-r5 S3-2: argparse wraps at the terminal width and may break after the hyphen of
    "non-zero" (COLUMNS 116-120, the Windows console default), so the width is fixed wide."""
    monkeypatch.setenv("COLUMNS", "1000")
    with pytest.raises(SystemExit) as exit_info:
        cli_main(["--root", str(tmp_path / "library"), "list", "--help"])
    assert exit_info.value.code == 0
    text = " ".join(capsys.readouterr().out.split())
    assert "stdout is incomplete whenever the exit code is non-zero." in text
    assert not (tmp_path / "library").exists()  # help opens no Library


def test_GS11_X_CLI_017_ctrl_c_after_the_first_page_leaves_the_unclosed_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """decisions-r5 S3-1: Ctrl+C after the first page leaves the unclosed rows line, then
    the closed INTERRUPTED line, exit 130."""
    root = tmp_path / "library"
    ids = [f"k-{i:03}" for i in range(129)]
    with Library(root) as library:
        for sid in ids:
            library.create_session(sid)
    code, out, probe = probed_list(
        root, tmp_path / "out.txt", monkeypatch, fail_page=2, error=KeyboardInterrupt()
    )
    assert code == 130 and probe["pages"] == 2
    partial, interrupted = out.split(b"\n", 1)
    assert interrupted == b'{"error": "INTERRUPTED", "recovery_available": true}\n'
    assert partial == hand_list_line(ids[:128])[: -len(b"]\n")]
    with pytest.raises(json.JSONDecodeError):
        json.loads(partial)


def test_GS11_X_CLI_018_a_close_failure_after_the_full_list_follows_the_closed_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """decisions-r5 S3-1: the list line is complete and valid, then the closed error line of
    the Library close failure, exit 1 (stdout is still not the whole answer)."""
    root = tmp_path / "library"
    ids = [f"c-{i:03}" for i in range(129)]
    with Library(root) as library:
        for sid in ids:
            library.create_session(sid)
    real_close, raised = Library.close, []

    def close(self: Library) -> None:
        real_close(self)
        if not raised:  # once: a later close of the same object stays quiet
            raised.append(True)
            raise OSError("fixture: the close failed")

    monkeypatch.setattr(Library, "close", close)
    code, out, probe = probed_list(root, tmp_path / "out.txt", monkeypatch)
    assert code == 1 and probe["pages"] == 2 and raised == [True]
    listed, error = out.split(b"\n", 1)
    assert listed + b"\n" == hand_list_line(ids)  # closed and valid
    assert json.loads(listed) == [{"session_id": sid, "state": "CREATED"} for sid in ids]
    assert error == b'{"error": "OSError", "message": "Operation failed; media preserved"}\n'
