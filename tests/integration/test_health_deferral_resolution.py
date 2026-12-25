"""G-P08b: resolving a write-deferred health checkpoint (G17R-03) and the health busy_timeout
(G08R-13). Sealed case space build/g-p08b/case-space.md; g08 document section G-P08b.

Real Library, RecordingService and SQLite. Seams only choose when a real refusal happens:
a held root mutex (A1), an external BEGIN EXCLUSIVE (A2), or a library call that raises a
chosen error class. Hand counts: rejected blocks per track x 480 frames.

G-P08b r4 (build/g-p08b/r4/case-space-addenda.md AD-4/AD-5): rows G08B-C-5* keep a health
bound's own refusal resolvable through the capture authority.
"""

from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

import recoryn.storage.library as library_module
from recoryn.app.recording import RecordingService
from recoryn.domain import AudioFormat, PCMBlock, StateConflict, ValidationError
from recoryn.storage import Library

pytestmark = pytest.mark.integration

FMT = AudioFormat(48000, 1)
FRAMES = 480
TWO = ("mic", "system")
KEYS = ("health_status", "health_error", "deferred_run_id", "deferred_prior")
FIELDS = ("dropped_frames", "media_loss_unknown", "known_loss_frames", "detail_complete")
FOREIGN = "f" * 32


def until(condition: Any, what: str, timeout: float = 15.0) -> None:
    deadline = time.monotonic() + timeout
    while not condition():
        assert time.monotonic() < deadline, what
        time.sleep(0.005)


def busy(code: int = 5, message: str = "database is locked") -> sqlite3.OperationalError:
    error = sqlite3.OperationalError(message)
    error.sqlite_errorcode = code  # type: ignore[attr-defined]
    return error


def refused() -> library_module._HealthDeferred:
    return library_module._HealthDeferred("HEALTH_WRITE_DEFERRED")


def retry_busy(operation: Any) -> Any:
    """A direct test-thread health write may meet the recorder's own transaction (busy 0)."""
    deadline = time.monotonic() + 10
    while True:
        try:
            return operation()
        except sqlite3.OperationalError:
            if time.monotonic() > deadline:
                raise
            time.sleep(0.01)


@contextmanager
def lane_held(library: Library) -> Any:
    """A1: another thread holds the health lane (I14's lower try boundary H); the health
    try-only bound refuses with _HealthDeferred. PCM append (root write fence) and the
    sealer do not use this lane."""
    held, release = threading.Event(), threading.Event()

    def hold() -> None:
        with library._sql_h._mutex:
            held.set()
            release.wait(30)

    thread = threading.Thread(target=hold, name="g08b-lane")
    thread.start()
    assert held.wait(10)
    try:
        yield
    finally:
        release.set()
        thread.join(10)
        assert not thread.is_alive()


@contextmanager
def root_held(library: Library) -> Any:
    """Another thread owns the actual root mutex (K-1 only: no recorder runs)."""
    held, release = threading.Event(), threading.Event()

    def hold() -> None:
        with library._mutex:
            held.set()
            release.wait(30)

    thread = threading.Thread(target=hold, name="g08b-root")
    thread.start()
    assert held.wait(10)
    try:
        yield
    finally:
        release.set()
        thread.join(10)
        assert not thread.is_alive()


@contextmanager
def sqlite_lock(library: Library) -> Any:
    """A2: an external writer; health SQL sees SQLITE_BUSY (errorcode 5) with busy 0."""
    connection = sqlite3.connect(library.db_path, timeout=1, isolation_level=None)
    try:
        connection.execute("BEGIN EXCLUSIVE")
        yield connection
    finally:
        connection.rollback()
        connection.close()


class Rec:
    """One RecordingService with hand-counted accepted bytes, rejected blocks, library call
    log and per-call fault seams (one-shot errors, or ("always", error))."""

    WRAPPED = (
        "resolve_capture_health_deferral",
        "checkpoint_capture_health",
        "defer_capture_health",
        "_checkpoint_control_health",
        "recover_session",
        "record_capture_health",
        "begin_capture_health",
    )

    def __init__(
        self,
        library: Library,
        patch: pytest.MonkeyPatch,
        tracks: tuple[str, ...] = TWO,
        chunk_frames: int = 10**8,
    ) -> None:
        self.library = library
        self.originals = {name: getattr(library, name, None) for name in self.WRAPPED}
        self.log: list[tuple[float, str, str]] = []
        self.ops: list[tuple[int | None, str, str]] = []  # (opportunity, call, outcome)
        self.opportunity = 0
        self._local = threading.local()
        self.faults: dict[str, list[Any]] = {name: [] for name in self.WRAPPED}
        self.hooks: dict[str, Any] = {}
        for name in self.WRAPPED:
            self._wrap(patch, name)
        self.service = RecordingService(
            library, {t: FMT for t in tracks}, chunk_frames=chunk_frames, max_blocks=4096
        )
        self.sid = self.service.session_id
        self.accepted: dict[str, list[bytes]] = {t: [] for t in tracks}
        self.rejected = {t: 0 for t in tracks}
        self.seq = 0
        real_checkpoint = self.service._checkpoint_health

        def opportunity(*, force: bool = False) -> None:
            self.opportunity += 1
            self._local.op = self.opportunity
            try:
                real_checkpoint(force=force)
            finally:
                self._local.op = None

        patch.setattr(self.service, "_checkpoint_health", opportunity)
        real_call = self.service._health_call

        def health_call(operation: Any, *args: Any, **kwargs: Any) -> Any:
            # Every attempt, also one a bound refuses before the library call itself.
            name = getattr(operation, "__name__", "?")
            self.ops.append((getattr(self._local, "op", None), "call:" + name, "start"))
            return real_call(operation, *args, **kwargs)

        patch.setattr(self.service, "_health_call", health_call)

    def one_write_per_b1_opportunity(self) -> None:
        """P08bI-05: an opportunity that attempted B1 made no marker write."""
        resolving = {
            op
            for op, n, _ in self.ops
            if op is not None and n == "call:resolve_capture_health_deferral"
        }
        markers = {op for op, n, _ in self.ops if n == "call:defer_capture_health"}
        assert not resolving & markers, self.ops

    def _wrap(self, patch: pytest.MonkeyPatch, name: str) -> None:
        original = getattr(self.library, name, None)
        if original is None:
            return  # an API the tree under test lacks (BASE): the row fails on its own oracle

        def wrapper(*args: Any, **kwargs: Any) -> Any:
            hook = self.hooks.get(name)
            if hook is not None:
                hook(*args, **kwargs)
            fault = None
            queue = self.faults[name]
            if queue:
                head = queue[0]
                if isinstance(head, tuple) and head[0] == "always":
                    fault = head[1]
                else:
                    fault = queue.pop(0)
            started = time.monotonic()
            op = getattr(self._local, "op", None)
            if fault is not None:
                self.log.append((started, name, "fault:" + type(fault).__name__))
                self.ops.append((op, name, "fault"))
                raise fault
            try:
                result = original(*args, **kwargs)
            except BaseException as error:
                self.log.append((started, name, type(error).__name__))
                self.ops.append((op, name, type(error).__name__))
                raise
            self.log.append((started, name, "ok"))
            self.ops.append((op, name, "ok"))
            return result

        wrapper.__name__ = name
        patch.setattr(self.library, name, wrapper)

    # --- driving ------------------------------------------------------------------------

    @property
    def run(self) -> str:
        return self.service._capture_run_id

    def feed(self, count: int = 1, reject: Any = ()) -> None:
        service = self.service
        for _ in range(count):
            sequence = self.seq
            self.seq += 1
            for index, track in enumerate(service.formats):
                data = bytes([sequence % 251, index + 7]) * FRAMES
                block = PCMBlock(
                    self.sid,
                    track,
                    service.epochs[track],
                    sequence,
                    FMT,
                    FRAMES,
                    data,
                    sequence * 10_000_000,
                    sequence * 10_000_000,
                    sequence * FRAMES,
                )
                if track in reject:
                    pending = service._queue
                    assert pending is not None
                    limit = pending._max_bytes
                    pending._max_bytes = 0  # the real queue refuses: real drop accounting
                    try:
                        assert service.submit(block) is False
                    finally:
                        pending._max_bytes = limit
                    self.rejected[track] += 1
                else:
                    assert service.submit(block) is True
                    self.accepted[track].append(data)

    def checkpoint_now(self) -> None:
        self.service._last_checkpoint = time.monotonic() - 2

    def start(self) -> None:
        self.service.start()
        self.feed(2)
        until(lambda: self.service._persisted_checkpoint is not None, "begin persisted")

    def first_checkpoint(self, reject: Any = ()) -> None:
        self.feed(1, reject)
        self.checkpoint_now()
        self.feed(1)
        until(
            lambda: (self.service._persisted_checkpoint or {}).get("checkpoint_seq", 0) >= 1,
            "a regular checkpoint persisted",
        )

    def suppress_b1(self) -> None:
        self.service._next_resolve_attempt = float("inf")

    def quiesce(self) -> None:
        """Stop B1 and marker retries; an attempt already started may reset its own
        schedule when it ends, so wait and suppress again."""
        for _ in range(2):
            self.service._next_resolve_attempt = float("inf")
            self.service._next_defer_retry = float("inf")
            time.sleep(0.3)

    def allow_b1(self) -> None:
        self.service._next_resolve_attempt = 0.0

    def new_run(self) -> None:
        self.rejected = {t: 0 for t in self.rejected}

    def defer_by_fault(
        self, error: BaseException, reject: Any = (), marker: Any = None, feed: bool = True
    ) -> None:
        """A write deferral from a chosen checkpoint error (and optional marker fault)."""
        self.faults["checkpoint_capture_health"] = [("always", error)]
        if marker is not None:
            self.faults["defer_capture_health"] = [("always", marker)]
        self.checkpoint_now()
        if feed:
            self.feed(1, reject)
        until(
            lambda: (
                self.run in self.service._write_deferred_runs
                or self.run in self.service._observation_unknown_runs
            ),
            "the checkpoint deferred",
        )
        self.faults["checkpoint_capture_health"] = []

    def wait_resolved(self, run: str | None = None) -> None:
        run = run or self.run
        until(
            lambda: (
                run not in self.service._write_deferred_runs
                and run not in self.service._deferred_health_runs
            ),
            "resolved",
        )

    def stop(self, **options: Any) -> dict[str, Any]:
        return self.service.stop(timeout=30, **options)

    # --- reading ------------------------------------------------------------------------

    def _ro(self) -> sqlite3.Connection:
        return sqlite3.connect(self.library.db_path.as_uri() + "?mode=ro", uri=True, timeout=5)

    def raw(self) -> dict[str, Any]:
        connection = self._ro()
        try:
            return json.loads(
                connection.execute(
                    "SELECT capture_health FROM sessions WHERE session_id=?", (self.sid,)
                ).fetchone()[0]
            )
        finally:
            connection.close()

    def status(self, run: str) -> str | None:
        connection = self._ro()
        try:
            row = connection.execute(
                "SELECT status FROM capture_health_runs WHERE session_id=? AND capture_run_id=?",
                (self.sid, run),
            ).fetchone()
            return row[0] if row else None
        finally:
            connection.close()

    def run_payload(self, run: str) -> dict[str, Any]:
        connection = self._ro()
        try:
            return json.loads(
                connection.execute(
                    "SELECT payload FROM capture_health_runs WHERE session_id=? AND capture_run_id=?",
                    (self.sid, run),
                ).fetchone()[0]
            )
        finally:
            connection.close()

    def facts(self) -> set[Any]:
        return self.library._deferred_facts(self.sid)

    def count(self, name: str, outcome: str | None = None) -> int:
        return sum(1 for _, n, o in self.log if n == name and (outcome is None or o == outcome))

    def hand(self, track: str) -> int:
        return self.rejected[track] * FRAMES

    # --- oracles ------------------------------------------------------------------------

    def assert_live(self) -> None:
        snap = self.service.health_snapshot()
        assert snap["storage_failed"] is False and snap["accepting"] is True

    def assert_bytes(self) -> None:
        descriptors = self.library.chunks(self.sid)
        for track, blocks in self.accepted.items():
            saved = b"".join(
                (self.library.root / d.relative_path / "audio.pcm").read_bytes()
                for d in descriptors
                if d.track_id == track
            )
            assert saved == b"".join(blocks), track

    def assert_flags_clear(self, run: str) -> None:
        service = self.service
        assert run not in service._write_deferred_runs
        assert run not in service._deferred_health_runs
        assert run not in service._pending_health_markers
        assert run not in service._observation_unknown_runs

    def assert_resolved(
        self, health: dict[str, Any], *, has_unknown: bool = False, closed: bool = False
    ) -> None:
        assert not set(KEYS) & set(health), health
        assert health["has_unknown"] is has_unknown
        assert health["run_status"] == ("CLOSED" if closed else "OPEN")
        for track in self.rejected:
            value = health["tracks"][track]
            assert value["dropped_frames"] == self.hand(track), track
            assert value["media_loss_unknown"] is False, track
            assert value["known_loss_frames"] == self.hand(track), track
            assert value["count_complete"] is closed, track
        assert self.facts() == set()

    def assert_unresolved(self, health: dict[str, Any]) -> None:
        assert health["has_unknown"] is True
        for track in self.rejected:
            value = health["tracks"][track]
            assert value["count_complete"] is False, track
            assert value["known_loss_frames"] is None, track
            assert value["media_loss_unknown"] is True, track
            assert value["dropped_frames"] <= self.hand(track), track


@pytest.fixture
def rec(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Any:
    made: list[tuple[Rec, Library]] = []

    def make(tracks: tuple[str, ...] = TWO, name: str = "lib", chunk_frames: int = 10**8) -> Rec:
        library = Library(tmp_path / name).__enter__()
        value = Rec(library, monkeypatch, tracks, chunk_frames)
        made.append((value, library))
        return value

    yield make
    for value, library in made:
        try:
            value.service.join_writer()
        finally:
            library.__exit__(None, None, None)


def reopen_tracks(
    library: Library, sid: str, fields: tuple[str, ...] = FIELDS
) -> dict[str, dict[str, Any]]:
    return {
        track: {field: value.get(field) for field in fields}
        for track, value in library.capture_health(sid)["tracks"].items()
    }


def live_tracks(
    service: RecordingService, fields: tuple[str, ...] = FIELDS
) -> dict[str, dict[str, Any]]:
    return {
        track: {field: value.get(field) for field in fields}
        for track, value in service.health_snapshot()["track_health"].items()
    }


# === R: resolution (12) =====================================================================

R_CASES = [
    pytest.param("A1", "B1", TWO, TWO, id="G08B-R-A1-B1"),
    pytest.param("A1", "B2", TWO, TWO, id="G08B-R-A1-B2"),
    pytest.param("A1", "B3", TWO, TWO, id="G08B-R-A1-B3"),
    pytest.param("A2", "B1", TWO, TWO, id="G08B-R-A2-B1"),
    pytest.param("A2", "B2", TWO, TWO, id="G08B-R-A2-B2"),
    pytest.param("A2", "B3", TWO, TWO, id="G08B-R-A2-B3"),
    pytest.param("A2", "B1", ("mic",), ("mic",), id="G08B-R-A2-B1-E1"),
    pytest.param("A2", "B1", TWO, ("mic",), id="G08B-R-A2-B1-E2"),
    pytest.param("A2", "B1", TWO, (), id="G08B-R-A2-B1-E4"),
]


@pytest.mark.parametrize(("cause", "opportunity", "tracks", "rejecters"), R_CASES)
def test_a_write_deferral_is_resolved_at_its_opportunity(
    rec: Any, cause: str, opportunity: str, tracks: tuple[str, ...], rejecters: tuple[str, ...]
) -> None:
    r = rec(tracks)
    service = r.service
    r.start()
    r.first_checkpoint(rejecters)
    run = r.run
    if opportunity != "B1":
        r.suppress_b1()
    held = lane_held(r.library) if cause == "A1" else sqlite_lock(r.library)
    with held:
        r.checkpoint_now()
        r.feed(1, rejecters)
        until(lambda: run in service._write_deferred_runs, "write deferral")
        assert run not in service._observation_unknown_runs
        r.feed(1, rejecters)  # RAM-only facts during the deferral
        r.quiesce()
    assert r.facts() == {run}
    markers = r.count("defer_capture_health", "ok")
    if opportunity == "B1":
        # Both opportunities due; B1 goes first and drops the marker (P08bR3-07).
        assert run in service._pending_health_markers or markers
        r.allow_b1()
        service._next_defer_retry = 0.0
        r.wait_resolved(run)
        resolved_at = max(t for t, n, o in r.log if n.startswith("resolve") and o == "ok")
        r.assert_resolved(r.raw())
        r.assert_flags_clear(run)
        assert r.count("defer_capture_health", "ok") == markers, r.log  # MB30
        assert r.status(run) == "OPEN"
        # A B1 success is that second's checkpoint (P08bR3-03, MB29).
        r.feed(3)
        time.sleep(1.2)
        r.feed(1)
        early = [
            t
            for t, n, _ in r.log
            if n == "checkpoint_capture_health" and resolved_at < t < resolved_at + 0.9
        ]
        assert early == []
        result = r.stop()
    elif opportunity == "B3":
        result = r.stop()
        assert r.count("_checkpoint_control_health") == 0
        r.assert_resolved(r.raw(), closed=True)
    else:
        r.faults["resolve_capture_health_deferral"] = [refused()]  # B3 at pause fails once
        service._next_defer_retry = 0.0
        service.pause(timeout=30)
        assert r.status(run) == "OPEN" and run in service._write_deferred_runs
        service.resume()  # B2 resolves and closes the paused run before a new run
        assert r.status(run) == "CLOSED"
        assert run not in service._write_deferred_runs
        r.new_run()
        r.first_checkpoint()
        r.assert_resolved(r.raw())
        result = r.stop()
    assert result["state"] == "FINALIZED"
    assert r.count("recover_session") == 0, r.log
    r.assert_bytes()
    assert reopen_tracks(r.library, r.sid) == live_tracks(service)


def _commit_then_refused(r: Rec, patch: pytest.MonkeyPatch) -> dict[str, Any]:
    """I14 seam: after the resolution's native COMMIT returns, a peer takes the actual root,
    so the health bound's root reacquisition refuses (_HealthDeferred after COMMIT)."""
    library = r.library
    real_call = library._sql_call
    state: dict[str, Any] = {"armed": False, "fired": False}
    held, release = threading.Event(), threading.Event()

    def call(operation: Any) -> Any:
        current = getattr(library._sql_current, "value", None)

        def observed() -> Any:
            result = operation()
            if (
                state["armed"]
                and not state["fired"]
                and current is not None
                and current.purpose == "_health_authority"
                and current.view.commit_returned
            ):
                state["fired"] = True

                def peer() -> None:
                    with library._mutex:
                        held.set()
                        release.wait(10)

                threading.Thread(target=peer, name="g08b-peer", daemon=True).start()
                assert held.wait(5)
            return result

        return real_call(observed)

    def arm(*a: Any, **k: Any) -> None:
        state["armed"] = not state["fired"]

    patch.setattr(library, "_sql_call", call)
    r.hooks["resolve_capture_health_deferral"] = arm
    state["release"] = release
    return state


@pytest.mark.parametrize("finish", [True, False], ids=["G08B-R-A1c", "G08B-R-A1c-RB"])
def test_a_resolution_refused_after_its_commit_is_finished_by_adoption(
    rec: Any, monkeypatch: pytest.MonkeyPatch, finish: bool
) -> None:
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    service._next_defer_retry = float("inf")  # the marker stays pending
    r.faults["defer_capture_health"] = []
    version = r.raw()["health_version"]
    state = _commit_then_refused(r, monkeypatch)
    r.allow_b1()
    if not finish:
        service._next_defer_retry = 0.0  # due in the same opportunity as B1 (MB32)
    until(lambda: r.count("resolve_capture_health_deferral") >= 1, "first attempt")
    until(lambda: state["fired"] and service._next_resolve_attempt > 0, "classified")
    state["release"].set()
    r.suppress_b1()
    # The durable write is resolved; the RAM fact is back (MB19) and the deferral kept.
    first = r.raw()
    assert not set(KEYS) & set(first) and first["health_version"] == version + 1
    assert r.facts() == {run}
    assert run in service._write_deferred_runs and run not in service._observation_unknown_runs
    r.one_write_per_b1_opportunity()
    if finish:
        r.allow_b1()
        r.wait_resolved(run)
        outcomes = [o for _, n, o in r.log if n == "resolve_capture_health_deferral"]
        assert outcomes == ["_HealthDeferred", "StateConflict", "ok"]
        assert r.raw()["health_version"] == version + 2
        r.assert_resolved(r.raw())
    r.feed(2)
    r.assert_live()
    assert r.stop()["state"] == "FINALIZED"
    r.assert_bytes()


def test_the_ram_fact_is_gone_when_the_resolution_commits(
    rec: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G08B-R-RACE (MB11): the take happens inside the write section, before COMMIT."""
    r = rec(("mic",))
    library = r.library
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    r.faults["defer_capture_health"] = []
    real = library._health_transaction
    at_commit: list[set[Any]] = []
    resolving: list[int] = []

    @contextmanager
    def observed() -> Any:
        with real() as transaction:
            yield transaction
        if resolving:
            at_commit.append(library._deferred_facts(r.sid))

    monkeypatch.setattr(library, "_health_transaction", observed)
    r.hooks["resolve_capture_health_deferral"] = lambda *a, **k: resolving.append(1)
    assert r.facts() == {run}
    r.allow_b1()
    r.wait_resolved(run)
    assert at_commit and at_commit[0] == set()
    assert r.facts() == set()
    assert r.stop()["state"] == "FINALIZED"


# === N: never resolvable (8) =================================================================

N_CASES = [
    pytest.param(n, id=f"G08B-N-{n}") for n in ("A3", "A4", "A5", "A6", "A7", "A8", "A9", "A10")
]


@pytest.mark.parametrize("cause", N_CASES)
def test_an_unresolvable_deferral_is_never_resolved(
    rec: Any, monkeypatch: pytest.MonkeyPatch, cause: str
) -> None:
    r = rec(("mic",), chunk_frames=960 if cause == "A10" else 10**8)
    service = r.service
    if cause == "A6":
        r.faults["begin_capture_health"] = [refused()]  # an allow-listed class, still never
        service.start()
        r.feed(2, ("mic",))
    else:
        r.start()
        r.first_checkpoint(("mic",))
    run = r.run
    if cause in {"A7", "A8"}:
        error = (
            sqlite3.OperationalError("database is locked")
            if cause == "A7"
            else busy(10, "disk I/O error; file locked by scanner")
        )
        r.defer_by_fault(error, ("mic",))
    elif cause in {"A3", "A4", "A5", "A9", "A10"}:
        r.suppress_b1()
        r.defer_by_fault(busy(), ("mic",))
        assert run in service._write_deferred_runs
        if cause == "A3":
            real = service._observe_block

            def broken(*a: Any, **k: Any) -> None:
                raise OSError("observation only")

            monkeypatch.setattr(service, "_observe_block", broken)
            r.feed(1)
            monkeypatch.setattr(service, "_observe_block", real)
        elif cause == "A4":
            real_event = service._track_event
            monkeypatch.setattr(
                service, "_track_event", lambda *a, **k: (_ for _ in ()).throw(OSError("obs"))
            )
            assert service.observe_health("mic", service.epochs["mic"], {"event": "ready"})
            monkeypatch.setattr(service, "_track_event", real_event)
        elif cause == "A9":
            r.faults["resolve_capture_health_deferral"] = [
                ("always", StateConflict("HEALTH_SNAPSHOT_CHANGED"))
            ]
        if cause not in {"A5", "A10"}:
            r.allow_b1()
    if cause == "A9":
        until(lambda: run in service._observation_unknown_runs, "A9 classified")
        assert r.count("resolve_capture_health_deferral") == 2, r.log
        r.faults["resolve_capture_health_deferral"] = []
    elif cause == "A5":
        assert run in service._write_deferred_runs
    elif cause == "A10":
        assert run in service._write_deferred_runs
        monkeypatch.setattr(
            r.library,
            "register_chunk",
            lambda *a, **k: (_ for _ in ()).throw(OSError("sealer fails")),
        )
        r.feed(2)  # one chunk: the sealer's registration fails -> writer_error
        until(lambda: service.storage_failed, "writer_error")
        r.allow_b1()
        time.sleep(1.2)
        assert r.count("resolve_capture_health_deferral") == 0, r.log
        # The sealer's failure marked the session INTERRUPTED; stop refuses either way.
        with pytest.raises(Exception, match="STORAGE_FAILED|STOP_REQUIRES_ACTIVE_SESSION"):
            r.stop()
        assert r.count("resolve_capture_health_deferral") == 0, r.log
        return
    else:
        until(lambda: run in service._observation_unknown_runs, "observation unknown")
        time.sleep(1.2)
        r.feed(2)
        time.sleep(0.3)
        assert r.count("resolve_capture_health_deferral") == 0
    if cause == "A5":
        real_close = service._close_observation_gap

        def close_fails(track: str) -> None:
            raise OSError("gap close")

        monkeypatch.setattr(service, "_close_observation_gap", close_fails)
        result = r.stop()
        monkeypatch.setattr(service, "_close_observation_gap", real_close)
        assert r.count("resolve_capture_health_deferral") == 0
    else:
        result = r.stop()
    assert result["state"] == "FINALIZED"
    assert r.count("recover_session") >= 1
    r.assert_unresolved(r.library.capture_health(r.sid))
    r.assert_bytes()


# === D: debt (5), with the recording continuation oracle ====================================


@pytest.mark.parametrize(
    "debt",
    [pytest.param(d, id=f"G08B-D-{d}") for d in ("D1", "D2", "D3", "D4", "D5")],
)
def test_debt_of_another_run_is_kept(rec: Any, debt: str) -> None:
    r = rec(("mic",))
    service = r.service
    if debt == "D2":
        r.faults["begin_capture_health"] = [RuntimeError("begin fails")]
        service.start()
        r.feed(2)
        service.pause(timeout=30)
        service.resume()
        r.new_run()
        r.feed(2)
        until(lambda: service._persisted_checkpoint is not None, "R1 begin")
    else:
        r.start()
        if debt == "D1":
            assert service.observe_health("mic", service.epochs["mic"], {"event": "idle"})
            r.first_checkpoint()
            service.pause(timeout=30)
            service.resume()
            r.new_run()
            r.feed(2)
            until(lambda: service._persisted_checkpoint is not None, "R1 begin")
        r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    assert run in service._write_deferred_runs
    if debt == "D3":
        service._next_defer_retry = float("inf")
        retry_busy(lambda: r.originals["defer_capture_health"](r.sid, FOREIGN))
    elif debt == "D4":
        r.library.note_capture_health_deferred(r.sid, FOREIGN)
    elif debt == "D5":
        r.library.note_capture_health_deferred(r.sid)
    r.faults["defer_capture_health"] = []
    r.allow_b1()
    if debt == "D1":
        r.wait_resolved(run)
        r.assert_resolved(r.raw(), has_unknown=True)  # the previous run's unknown (MB10)
    else:
        until(lambda: run in service._observation_unknown_runs, "refused: debt kept")
        assert run in service._write_deferred_runs
        assert r.count("resolve_capture_health_deferral", "StateConflict") >= 1
    r.feed(3)
    r.assert_live()
    result = r.stop()
    assert result["state"] == "FINALIZED"
    r.assert_bytes()
    if debt != "D1":
        assert r.library.capture_health(r.sid)["has_unknown"] is True


# === M: marker races (4) ====================================================================


def test_a_pending_marker_is_dropped_by_the_resolution(rec: Any) -> None:
    """G08B-M-1"""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    with sqlite_lock(r.library):
        r.checkpoint_now()
        r.feed(1, ("mic",))
        until(lambda: run in service._pending_health_markers, "marker pending")
        r.quiesce()
    markers = r.count("defer_capture_health")
    r.allow_b1()
    service._next_defer_retry = 0.0
    r.wait_resolved(run)
    time.sleep(1.2)
    r.feed(2)
    assert r.count("defer_capture_health") == markers, r.log  # no retry after it (MB4)
    r.assert_resolved(r.raw())
    assert r.stop()["state"] == "FINALIZED"


def test_a_marker_started_before_the_resolution_is_refused_without_a_flag(rec: Any) -> None:
    """G08B-M-2: version CAS (MB16), no observation flag (MB22)."""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    r.faults["defer_capture_health"] = []
    seen: list[Any] = []

    def resolve_first(*args: Any, **kwargs: Any) -> None:
        if not seen:
            seen.append(kwargs.get("expected_health_version"))
            assert service._resolve_attempt(run, None) is True  # resolution completes now
            r.hooks.pop("defer_capture_health")

    r.hooks["defer_capture_health"] = resolve_first
    service._next_defer_retry = 0.0
    until(lambda: seen and r.count("defer_capture_health") >= 1, "the late marker ran")
    until(lambda: r.count("defer_capture_health", "StateConflict") == 1, "refused by version")
    assert seen[0] is not None
    assert run not in service._observation_unknown_runs
    r.assert_resolved(r.raw())
    r.assert_flags_clear(run)
    assert r.stop()["state"] == "FINALIZED"


def test_a_persisted_marker_is_removed_by_the_resolution(rec: Any) -> None:
    """G08B-M-3"""
    r = rec(("mic",))
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",))
    until(lambda: r.count("defer_capture_health", "ok") >= 1, "marker persisted first")
    assert r.raw()["deferred_run_id"] == run
    markers = r.count("defer_capture_health")
    r.allow_b1()
    r.wait_resolved(run)
    time.sleep(1.2)
    r.feed(2)
    assert r.count("defer_capture_health") == markers
    r.assert_resolved(r.raw())
    assert r.stop()["state"] == "FINALIZED"


def test_a_version_refused_marker_adopts_and_persists_later(rec: Any) -> None:
    """G08B-M-4: no resolution; the refusal sets no flag (MB22)."""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    service._next_defer_retry = float("inf")
    r.faults["defer_capture_health"] = []
    before = r.raw()["health_version"]
    snap = service._health_record()
    snap["checkpoint_seq"] = r.raw()["checkpoint_seq"] + 1
    snap["events"] = []
    version = retry_busy(
        lambda: r.library.checkpoint_capture_health(r.sid, snap, expected_health_version=before)
    )
    assert version == before + 1 and service._health_version == before
    service._next_defer_retry = 0.0
    until(lambda: r.count("defer_capture_health", "StateConflict") >= 1, "refused once")
    assert run not in service._observation_unknown_runs
    until(lambda: service._health_version == version, "adopted")
    service._next_defer_retry = 0.0
    until(lambda: r.count("defer_capture_health", "ok") >= 1, "marker persisted later")
    assert r.raw()["deferred_run_id"] == run
    assert r.stop()["state"] == "FINALIZED"


# === L: deferral again (2) ==================================================================


def test_a_second_lock_defers_again_and_resolves_again(rec: Any) -> None:
    """G08B-L-1"""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    for _ in range(2):
        with sqlite_lock(r.library):
            r.checkpoint_now()
            r.feed(1, ("mic",))
            until(lambda: run in service._write_deferred_runs, "deferred")
        r.wait_resolved(run)
        r.assert_resolved(r.raw())
    assert r.count("resolve_capture_health_deferral", "ok") == 2
    assert r.stop()["state"] == "FINALIZED"


def test_an_observation_failure_after_a_resolution_persists_a_new_marker(
    rec: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G08B-L-2 (MB23)"""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    r.faults["defer_capture_health"] = []
    r.wait_resolved(run)
    markers = r.count("defer_capture_health", "ok")
    real_event = service._track_event
    monkeypatch.setattr(
        service, "_track_event", lambda *a, **k: (_ for _ in ()).throw(OSError("observation"))
    )
    assert service.observe_health("mic", service.epochs["mic"], {"event": "ready"})
    monkeypatch.setattr(service, "_track_event", real_event)
    until(lambda: r.count("defer_capture_health", "ok") > markers, "a new marker")
    raw = r.raw()
    assert raw["health_status"] == "DEFERRED" and raw["deferred_run_id"] == run
    assert r.stop()["state"] == "FINALIZED"
    r.assert_unresolved(r.library.capture_health(r.sid))


def test_an_observation_failure_during_the_resolution_keeps_its_marker(
    rec: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G08B-L-2b (P08bI-02, MB31): the gap observed while B1 writes is not dropped."""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    service._next_defer_retry = float("inf")
    r.faults["defer_capture_health"] = []
    fired: list[int] = []
    real_event = service._track_event

    def during(*a: Any, **k: Any) -> None:
        if fired:
            return
        fired.append(1)
        monkeypatch.setattr(
            service, "_track_event", lambda *x, **y: (_ for _ in ()).throw(OSError("obs"))
        )
        assert service.observe_health("mic", service.epochs["mic"], {"event": "ready"})
        monkeypatch.setattr(service, "_track_event", real_event)

    r.hooks["resolve_capture_health_deferral"] = during
    markers = r.count("defer_capture_health", "ok")
    r.allow_b1()
    r.wait_resolved(run)
    assert fired and run in service._observation_unknown_runs
    service._next_defer_retry = 0.0
    until(lambda: r.count("defer_capture_health", "ok") > markers, "the gap's marker")
    raw = r.raw()
    assert raw["health_status"] == "DEFERRED" and raw["deferred_run_id"] == run
    assert r.stop()["state"] == "FINALIZED"
    r.assert_unresolved(r.library.capture_health(r.sid))


# === P: the paused run (4) ==================================================================


def _deferred_pause(r: Rec) -> str:
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    r.faults["defer_capture_health"] = []
    r.faults["resolve_capture_health_deferral"] = [refused()]  # B3 at pause fails once
    service.pause(timeout=30)
    assert r.status(run) == "OPEN" and run in service._write_deferred_runs
    assert service._control_health_pending is False  # the control flush succeeded
    return run


def test_resume_resolves_the_paused_run_first(rec: Any) -> None:
    """G08B-P-1 (MB24, MB28)"""
    r = rec(("mic",))
    service = r.service
    run = _deferred_pause(r)
    service.resume()
    assert r.status(run) == "CLOSED"
    r.new_run()
    r.first_checkpoint()
    raw = r.raw()
    assert not set(KEYS) & set(raw) and raw["has_unknown"] is False
    assert raw["tracks"]["mic"]["media_loss_unknown"] is False
    assert r.stop()["state"] == "FINALIZED" and r.count("recover_session") == 0


@pytest.mark.parametrize("extra", [False, True], ids=["G08B-P-2", "G08B-P-2b"])
def test_a_paused_stop_resolves_before_health_extra(rec: Any, extra: bool) -> None:
    r = rec(("mic",))
    run = _deferred_pause(r)
    order: list[str] = []
    r.hooks["resolve_capture_health_deferral"] = lambda *a, **k: order.append("B2")
    r.hooks["record_capture_health"] = lambda *a, **k: order.append("extra")
    options = (
        {"health_extra": {"backend_events": [], "native_formats": {"mic": "test"}}} if extra else {}
    )
    result = r.stop(**options)
    assert result["state"] == "FINALIZED" and r.count("recover_session") == 0
    assert r.status(run) == "CLOSED"
    assert order == (["B2", "extra"] if extra else ["B2"])
    health = r.library.capture_health(r.sid)
    r.assert_resolved(health, closed=True)
    if extra:
        assert health["native_formats"] == {"mic": "test"}


def test_a_failed_paused_resolution_still_resumes(rec: Any) -> None:
    """G08B-P-3 (P08bR3-02, MB27): B2 fails; resume, the new run records; the old run's
    debt stays."""
    r = rec(("mic",))
    service = r.service
    run = _deferred_pause(r)
    r.faults["resolve_capture_health_deferral"] = [RuntimeError("B2 fails")]
    service.resume()
    assert run in service._observation_unknown_runs and r.status(run) == "OPEN"
    assert r.facts() >= {run}
    r.new_run()
    r.feed(3)
    r.assert_live()
    r.checkpoint_now()
    r.feed(1)
    until(lambda: r.raw().get("capture_run_id") == r.run, "the new run persisted")
    assert r.raw()["health_status"] == "DEFERRED"  # the old run's debt is kept
    assert r.stop()["state"] == "FINALIZED"
    r.assert_bytes()
    assert r.library.capture_health(r.sid)["has_unknown"] is True


def test_the_desktop_pause_order_keeps_the_write_deferral(rec: Any) -> None:
    """G08B-P-4 (P08bI-06): pause with a failed B3, then the desktop's backend record write
    conflicts and calls _defer_health() without an error; that keeps the write deferral
    (classification rule: no error and already write-deferred -> no observation flag), so
    resume's B2 resolves the paused run."""
    r = rec(("mic",))
    service = r.service
    run = _deferred_pause(r)
    r.faults["record_capture_health"] = [StateConflict("HEALTH_EVENT_CONFLICT")]
    try:  # desktop._persist_backend_health
        snapshot = r.library.capture_health(r.sid)
        snapshot["backend_events"] = []
        snapshot["native_formats"] = {"mic": "test"}
        r.library.record_capture_health(r.sid, snapshot)
    except Exception:
        service._defer_health()
    assert r.count("record_capture_health", "fault:StateConflict") == 1
    assert run in service._write_deferred_runs and run not in service._observation_unknown_runs
    service.resume()
    assert r.status(run) == "CLOSED"
    assert r.stop()["state"] == "FINALIZED"


# === J: prior (3) ===========================================================================


def test_a_second_marker_keeps_the_first_prior(rec: Any) -> None:
    """G08B-J-1 (MB20)"""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",))
    until(lambda: r.count("defer_capture_health", "ok") >= 1, "first marker")
    assert r.raw()["deferred_prior"] == {"run_id": run, "has_unknown": False}
    with service._gate:
        service._pending_health_markers.add(run)
        service._defer_marker_pending = True
    service._next_defer_retry = 0.0
    until(lambda: r.count("defer_capture_health", "ok") >= 2, "second marker")
    assert r.raw()["has_unknown"] is True
    assert r.raw()["deferred_prior"] == {"run_id": run, "has_unknown": False}
    r.allow_b1()
    r.wait_resolved(run)
    r.assert_resolved(r.raw(), has_unknown=False)
    assert r.stop()["state"] == "FINALIZED"


def test_a_view_write_records_the_prior_and_a_later_marker_keeps_it(rec: Any) -> None:
    """G08B-J-2 (MB20): the control flush persists True by view; the prior stays False."""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    r.faults["resolve_capture_health_deferral"] = [refused()]
    service.pause(timeout=30)  # the marker still fails; the control flush is the first write
    raw = r.raw()
    assert raw["has_unknown"] is True and raw["deferred_prior"] == {
        "run_id": run,
        "has_unknown": False,
    }
    r.faults["defer_capture_health"] = []
    service._retry_defer_markers(force=True, blocking=True)  # a re-marker after the view
    assert r.raw()["deferred_prior"] == {"run_id": run, "has_unknown": False}
    service.resume()
    assert r.status(run) == "CLOSED"
    health = r.run_payload(run)
    assert health["capture_run_id"] == run
    r.new_run()
    r.first_checkpoint()
    assert r.raw()["has_unknown"] is False
    assert r.stop()["state"] == "FINALIZED"


@pytest.mark.parametrize("path", ["resolved", "recovered"], ids=["G08B-J-3a", "G08B-J-3b"])
def test_no_key_is_left_after_resolution_or_recovery(
    rec: Any, monkeypatch: pytest.MonkeyPatch, path: str
) -> None:
    """G08B-J-3 (MB21); one sealed row, two observations."""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",))
    until(lambda: r.count("defer_capture_health", "ok") >= 1, "marker with prior")
    assert "deferred_prior" in r.raw()
    if path == "resolved":
        r.allow_b1()
        r.wait_resolved(run)
        assert not set(KEYS) & set(r.raw())
        assert r.stop()["state"] == "FINALIZED"
    else:
        real_event = service._track_event
        monkeypatch.setattr(
            service, "_track_event", lambda *a, **k: (_ for _ in ()).throw(OSError("obs"))
        )
        assert service.observe_health("mic", service.epochs["mic"], {"event": "ready"})
        monkeypatch.setattr(service, "_track_event", real_event)
        assert r.stop()["state"] == "FINALIZED" and r.count("recover_session") == 1
    assert not set(KEYS) & set(r.library.capture_health(r.sid))
    assert not set(KEYS) & set(r.raw())


# === K: the RAM fact lock is a leaf (1) =====================================================


def test_a_note_never_waits_for_root(tmp_path: Path) -> None:
    """G08B-K-1 (MB18)"""
    with Library(tmp_path) as library:
        library.create_session("s")
        done: list[float] = []
        with root_held(library):

            def note() -> None:
                started = time.monotonic()
                library.note_capture_health_deferred("s", "r1")
                done.append(time.monotonic() - started)

            actor = threading.Thread(target=note)
            actor.start()
            actor.join(0.5)
            alive = actor.is_alive()
            facts = library._deferred_facts("s")
        actor.join(10)
        assert not alive and done and done[0] < 0.5
        assert facts == {"r1"}


# === T: throttle (1) ========================================================================


def test_failing_resolutions_are_at_least_a_second_apart(rec: Any) -> None:
    """G08B-T (MB12, MB26)"""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    r.faults["resolve_capture_health_deferral"] = [("always", busy())]
    r.allow_b1()
    window = time.monotonic()
    for _ in range(15):
        r.feed(1)
        time.sleep(0.1)
    times = [t for t, n, _ in r.log if n == "resolve_capture_health_deferral" and t >= window]
    assert 1 <= len(times) <= 2
    assert all(b - a >= 0.95 for a, b in zip(times, times[1:], strict=False))
    assert run in service._write_deferred_runs and run not in service._observation_unknown_runs
    r.assert_live()
    r.faults["resolve_capture_health_deferral"] = []
    r.faults["defer_capture_health"] = []
    r.wait_resolved(run)
    assert r.stop()["state"] == "FINALIZED"
    r.assert_bytes()


# === G: authority refusal (2) ===============================================================


@pytest.mark.parametrize("kind", ["G1", "G2"], ids=["G08B-G-1", "G08B-G-2"])
def test_an_authority_refusal_restores_the_ram_fact(
    rec: Any, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    r = rec(("mic",))
    service = r.service
    library = r.library
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    before = r.raw()
    seen: list[set[Any]] = []
    if kind == "G1":
        real_guard = library._health_commit_guard

        def guard(session_id: str, capture: bool) -> None:
            if r.count("resolve_capture_health_deferral") >= 0 and resolving:
                seen.append(library._deferred_facts(session_id))
                raise StateConflict("DELETE_PENDING")  # an intent appeared before COMMIT
            real_guard(session_id, capture)

        resolving: list[int] = []
        monkeypatch.setattr(library, "_health_commit_guard", guard)
        r.hooks["resolve_capture_health_deferral"] = lambda *a, **k: resolving.append(1)
    else:

        def history_gone(*a: Any, **k: Any) -> None:
            library._missing_deletion_history = True

        r.hooks["resolve_capture_health_deferral"] = history_gone
    r.allow_b1()
    until(lambda: run in service._observation_unknown_runs, "refused")
    library._missing_deletion_history = False
    r.hooks.pop("resolve_capture_health_deferral")
    if kind == "G1":
        monkeypatch.setattr(library, "_health_commit_guard", real_guard)
        assert seen and seen[0] == set()  # taken before the COMMIT ...
    assert r.facts() == {run}  # ... and restored after the refusal
    assert r.raw()["health_version"] == before["health_version"]
    r.faults["defer_capture_health"] = []
    r.feed(3)
    r.assert_live()
    assert r.stop()["state"] == "FINALIZED"
    r.assert_bytes()


# === H: the cause persists to stop (2) ======================================================


@pytest.mark.parametrize("cause", ["A1", "A2"], ids=["G08B-H-A1", "G08B-H-A2"])
def test_a_persistent_refusal_ends_in_conservative_recovery(rec: Any, cause: str) -> None:
    r = rec(("mic",))
    r.start()
    r.first_checkpoint(("mic",))
    error = refused() if cause == "A1" else busy()
    r.defer_by_fault(error, ("mic",))
    r.faults["resolve_capture_health_deferral"] = [("always", error)]
    time.sleep(1.2)
    r.feed(2)
    r.assert_live()
    result = r.stop()
    assert result["state"] == "FINALIZED" and r.count("recover_session") == 1
    assert r.count("resolve_capture_health_deferral") >= 2  # B1 and B3 both refused
    r.assert_unresolved(r.library.capture_health(r.sid))
    r.assert_bytes()


# === X: crash (2) ===========================================================================

CHILD = r"""
import json, sqlite3, sys, time
from pathlib import Path
import recoryn
from recoryn.app.recording import RecordingService
from recoryn.domain import AudioFormat, PCMBlock
from recoryn.storage import Library

root, marker, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
FMT = AudioFormat(48000, 1)
library = Library(root)
service = RecordingService(library, {"mic": FMT}, session_id="s", chunk_frames=10**8)
service.start()
seq = 0

def feed(n):
    global seq
    for _ in range(n):
        data = bytes([seq % 251, 7]) * 480
        block = PCMBlock("s", "mic", service.epochs["mic"], seq, FMT, 480, data,
                         seq * 10_000_000, seq * 10_000_000, seq * 480)
        assert service.submit(block)
        seq += 1

def until(condition):
    deadline = time.monotonic() + 15
    while not condition():
        assert time.monotonic() < deadline
        time.sleep(0.005)

feed(2)
until(lambda: service._persisted_checkpoint is not None)
service._last_checkpoint = time.monotonic() - 2
feed(1)
until(lambda: service._persisted_checkpoint["checkpoint_seq"] >= 1)
real = library.checkpoint_capture_health

def refuse(*a, **k):
    error = sqlite3.OperationalError("database is locked")
    error.sqlite_errorcode = 5
    raise error

library.checkpoint_capture_health = refuse
library.defer_capture_health = refuse
service._next_resolve_attempt = float("inf")
service._last_checkpoint = time.monotonic() - 2
feed(1)
until(lambda: service._capture_run_id in service._write_deferred_runs)
library.checkpoint_capture_health = real
if mode == "resolved":
    service._next_resolve_attempt = 0.0
    until(lambda: service._capture_run_id not in service._write_deferred_runs)
marker.write_text(json.dumps({"import": recoryn.__file__, "mode": mode}), encoding="utf-8")
time.sleep(60)
"""
SRC = Path(__file__).resolve().parents[2] / "src"  # the tree under test


@pytest.mark.parametrize("mode", ["deferred", "resolved"], ids=["G08B-X-F2", "G08B-X-F3"])
def test_a_crash_during_or_after_a_deferral(tmp_path: Path, mode: str) -> None:
    root, marker = tmp_path / "lib", tmp_path / "ready.json"
    env = {**os.environ, "PYTHONPATH": str(SRC), "PYTHONNOUSERSITE": "1"}
    with subprocess.Popen(
        [sys.executable, "-B", "-c", CHILD, str(root), str(marker), mode],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as child:
        try:
            until(lambda: marker.exists() or child.poll() is not None, "child boundary", 30)
            if not marker.exists():
                out, error = child.communicate(timeout=5)
                pytest.fail(f"boundary not reached: {out!r} {error[-2000:]!r}")
            evidence = json.loads(marker.read_text(encoding="utf-8"))
            assert Path(evidence["import"]).resolve().is_relative_to(SRC)
        finally:
            if child.poll() is None:
                child.kill()
            child.communicate(timeout=10)
    with Library(root) as library:
        raw = json.loads(
            library._db.execute(
                "SELECT capture_health FROM sessions WHERE session_id='s'"
            ).fetchone()[0]
        )
        assert not set(KEYS) & set(raw)  # the marker never persisted (or was resolved)
        result = library.recover_session("s")
        assert result["health_recovery"]["status"] == "RECOVERED_UNCLEAN"
        health = library.capture_health("s")
        assert health["has_unknown"] is True and not set(KEYS) & set(health)
        for value in health["tracks"].values():
            assert value["media_loss_unknown"] is True and value["count_complete"] is False


# === V: the live display after stop (5) =====================================================


def test_a_resolved_run_shows_its_persisted_counts_after_stop(rec: Any) -> None:
    """G08B-V-1 (MB5, MB23)"""
    r = rec()
    service = r.service
    r.start()
    r.first_checkpoint(TWO)
    run = r.run
    with sqlite_lock(r.library):
        r.checkpoint_now()
        r.feed(1, TWO)
        until(lambda: run in service._write_deferred_runs, "deferred")
    r.wait_resolved(run)
    assert r.stop()["state"] == "FINALIZED"
    assert r.count("recover_session") == 0, r.log  # a resolved run needs no recovery (4.6)
    snap = service.health_snapshot()
    assert snap["health_status"] == "OBSERVED"
    assert live_tracks(service) == reopen_tracks(r.library, r.sid)


V2_KEYS: set[str] = set()


@pytest.mark.parametrize("cause", ["write", "observation"], ids=["G08B-V-2a", "G08B-V-2b"])
def test_an_unresolved_run_shows_the_persisted_unknown_after_stop(
    rec: Any, monkeypatch: pytest.MonkeyPatch, cause: str
) -> None:
    """G08B-V-2a/2b (MV1, MV2): the latch follows the persisted recovery result."""
    baseline = rec(("mic",), name="base")
    baseline.start()
    normal_keys = set(baseline.stop())
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    if cause == "write":
        r.suppress_b1()
        r.defer_by_fault(busy(), ("mic",), marker=busy())
        r.faults["resolve_capture_health_deferral"] = [("always", busy())]

        def unlock(*a: Any, **k: Any) -> None:  # the seam lock goes before recovery
            r.faults["resolve_capture_health_deferral"] = []
            r.faults["defer_capture_health"] = []

        r.hooks["recover_session"] = unlock
    else:
        real = service._observe_block
        monkeypatch.setattr(
            service, "_observe_block", lambda *a, **k: (_ for _ in ()).throw(OSError("obs"))
        )
        r.feed(1)
        monkeypatch.setattr(service, "_observe_block", real)
    result = r.stop()
    assert result["state"] == "FINALIZED" and r.count("recover_session") == 1
    assert set(result) == normal_keys
    snap = service.health_snapshot()
    assert snap["health_status"] == "OBSERVED"
    decorated = FIELDS + ("count_complete",)
    assert live_tracks(service, decorated) == reopen_tracks(r.library, r.sid, decorated)
    assert snap["track_health"]["mic"]["media_loss_unknown"] is True


def test_a_drain_resolved_run_has_no_latch(rec: Any) -> None:
    """G08B-V-2c"""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    r.faults["defer_capture_health"] = []
    assert r.stop()["state"] == "FINALIZED" and r.count("recover_session") == 0
    assert service._display_unknown_latch is False
    assert live_tracks(service) == reopen_tracks(r.library, r.sid)
    assert service.health_snapshot()["track_health"]["mic"]["media_loss_unknown"] is False


def test_a_late_control_flag_with_a_clean_persisted_result_sets_no_latch(rec: Any) -> None:
    """G08B-V-3 (MV3): health_extra and the marker fail after the run CLOSED."""
    r = rec(("mic",))
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    r.faults["record_capture_health"] = [("always", RuntimeError("extra fails"))]
    r.faults["defer_capture_health"] = [("always", RuntimeError("marker fails"))]
    result = r.stop(health_extra={"backend_events": [], "native_formats": {}})
    assert result["state"] == "FINALIZED" and r.count("recover_session") == 1
    assert service._display_unknown_latch is False
    assert live_tracks(service) == reopen_tracks(r.library, r.sid)
    assert service.health_snapshot()["health_status"] == "OBSERVED"


# === W: the 256 caps (1) ====================================================================


def test_a_resolved_overflow_run_equals_its_undeferred_baseline(rec: Any) -> None:
    """G08B-W (MB2): more than 256 loss ranges and events."""

    def drive(r: Rec, defer: bool) -> dict[str, Any]:
        r.start()
        for index in range(600):
            r.feed(1, ("mic",) if index % 2 else ())
            if defer and index == 300:
                r.suppress_b1()
                r.defer_by_fault(busy(), marker=busy(), feed=False)
                r.faults["defer_capture_health"] = []
                r.allow_b1()
        if defer:
            r.wait_resolved()
        assert r.stop()["state"] == "FINALIZED"
        health = r.library.capture_health(r.sid)
        return {"has_unknown": health["has_unknown"], "tracks": reopen_tracks(r.library, r.sid)}

    baseline = drive(rec(("mic",), name="base"), False)
    resolved = rec(("mic",))
    assert drive(resolved, True) == baseline, (baseline, resolved.log[-12:])
    assert baseline["tracks"]["mic"]["media_loss_unknown"] is True


# === B: busy_timeout (3) ====================================================================


@pytest.mark.parametrize("row", ["H1", "H2"], ids=["G08B-B-H1", "G08B-B-H2"])
def test_the_health_transaction_runs_at_zero_and_restores(
    rec: Any, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    r = rec(("mic",))
    library = r.library
    inside: list[int] = []
    after: list[int] = []
    real = library._health_transaction

    @contextmanager
    def spy() -> Any:
        connection = library._db
        original = connection.execute("PRAGMA busy_timeout").fetchone()[0]
        connection.execute("PRAGMA busy_timeout=1234")
        try:
            with real() as transaction:
                inside.append(connection.execute("PRAGMA busy_timeout").fetchone()[0])
                yield transaction
            after.append(connection.execute("PRAGMA busy_timeout").fetchone()[0])
        finally:
            connection.execute(f"PRAGMA busy_timeout={original}")

    monkeypatch.setattr(library, "_health_transaction", spy)
    r.start()
    r.first_checkpoint()
    assert inside and after
    if row == "H1":
        assert set(inside) == {0}
    else:
        assert set(after) == {1234}
    assert r.stop()["state"] == "FINALIZED"


def test_a_drain_resolution_never_waits_for_an_external_writer(rec: Any) -> None:
    """G08B-B-H3 (MB6, MB8): the B3 opportunity ends under the lock within 0.5 s."""
    r = rec(("mic",))
    r.start()
    r.first_checkpoint(("mic",))
    r.suppress_b1()
    r.defer_by_fault(busy(), ("mic",), marker=busy())
    r.faults["defer_capture_health"] = []
    lock = sqlite3.connect(r.library.db_path, timeout=1, isolation_level=None)
    marks: dict[str, float] = {}

    def b3(*a: Any, **k: Any) -> None:
        if "b3" not in marks:
            lock.execute("BEGIN EXCLUSIVE")  # after the sealer's last registration
            marks["b3"] = time.monotonic()

    def release(*a: Any, **k: Any) -> None:
        if "release" not in marks:
            marks["release"] = time.monotonic()
            lock.rollback()
            lock.close()

    r.hooks["resolve_capture_health_deferral"] = b3
    r.hooks["defer_capture_health"] = release  # the marker retry right after B3
    try:
        result = r.stop()
    finally:
        if "release" not in marks:
            if lock.in_transaction:
                lock.rollback()
            lock.close()
    assert marks["release"] - marks["b3"] < 0.5
    assert any(
        n == "resolve_capture_health_deferral" and o == "OperationalError" for _, n, o in r.log
    )
    assert result["state"] == "FINALIZED"


# === C: a health bound's own refusal through the capture authority (G-P08b r4) ===========


def _health_bound_now(library: Library) -> bool:
    bound = getattr(library._sql_bounds, "current", None)
    return bound is not None and bound.kind == "health"


def _arm_authority_site(r: Rec, patch: pytest.MonkeyPatch, site: str) -> dict[str, Any]:
    """One refusal inside the consumer's health bound, at the chosen site (AD-5).

    intent: the intent query raises the bound's class; contention: the intent query's real
    off-root step lets a helper take root, so the real try-only retake refuses (no class
    injection); guard: the intent query of the commit guard; capture: the capture authority
    branch's own intent call."""
    library, service = r.library, r.service
    state: dict[str, Any] = {"armed": True, "guard": False, "fired": None}
    real_target = library._writer_target
    real_guard = library._health_commit_guard
    real_intent = library._writer_intent

    def due(guard: bool) -> bool:
        # DEF-G15-R1: the recorder's health writes run on its health thread when it has one.
        writer = getattr(service, "_health_thread", None) or service._thread
        return (
            state["armed"]
            and threading.current_thread() is writer
            and _health_bound_now(library)
            and state["guard"] is guard
        )

    def commit_guard(session_id: str, capture: bool) -> None:
        state["guard"] = True
        try:
            real_guard(session_id, capture)
        finally:
            state["guard"] = False

    def target(session_id: str) -> Any:
        if (site == "intent" and due(False)) or (site == "guard" and due(True)):
            state["armed"], state["fired"] = False, site
            raise library_module._HealthDeferred("HEALTH_WRITE_DEFERRED")
        if site == "contention" and due(False):
            state["armed"], state["fired"] = False, site
            held, release = threading.Event(), threading.Event()

            def hold() -> None:
                with library._mutex:
                    held.set()
                    release.wait(10)

            helper = threading.Thread(target=hold, name="g08b-c-root")
            try:
                with library._without_root():  # the real retake at its exit refuses
                    helper.start()
                    assert held.wait(10)
            finally:
                release.set()
                helper.join(10)
        return real_target(session_id)

    def intent(session_id: str) -> bool:
        if site == "capture" and due(False):
            state["armed"], state["fired"] = False, site
            raise library_module._HealthDeferred("HEALTH_WRITE_DEFERRED")
        return real_intent(session_id)

    patch.setattr(library, "_writer_target", target)
    patch.setattr(library, "_health_commit_guard", commit_guard)
    patch.setattr(library, "_writer_intent", intent)
    return state


C_SITES = [
    pytest.param("intent", id="G08B-C-5a"),
    pytest.param("contention", id="G08B-C-5b"),
    pytest.param("guard", id="G08B-C-5c"),
    pytest.param("capture", id="G08B-C-5e"),
]


@pytest.mark.parametrize("site", C_SITES)
def test_a_health_bound_refusal_in_the_capture_authority_stays_resolvable(
    rec: Any, monkeypatch: pytest.MonkeyPatch, site: str
) -> None:
    """G08B-C-5a/5b/5c/5e (MP-I, MP-C): the refusal is a write deferral (contract section
    3.2), not "deletion history unavailable"; B1 resolves it and the cut is exact."""
    r = rec(TWO)
    service = r.service
    r.start()
    r.first_checkpoint(("mic",))
    run = r.run
    r.suppress_b1()
    state = _arm_authority_site(r, monkeypatch, site)
    r.checkpoint_now()
    r.feed(1, ("mic",))
    until(
        lambda: run in service._write_deferred_runs or run in service._observation_unknown_runs,
        "the checkpoint deferred",
    )
    assert state["fired"] == site
    assert run not in service._observation_unknown_runs, site
    assert run in service._write_deferred_runs, site
    r.allow_b1()
    r.wait_resolved(run)
    r.assert_resolved(r.raw())
    r.assert_flags_clear(run)
    result = r.stop()
    assert result["state"] == "FINALIZED"
    r.assert_bytes()
    assert r.library.capture_health(r.sid)["has_unknown"] is False


@pytest.mark.parametrize(
    "bound", ["none", "register"], ids=["G08B-C-5d-none", "G08B-C-5d-register"]
)
def test_outside_a_health_bound_the_refusal_stays_an_unverifiable_intent(
    rec: Any, monkeypatch: pytest.MonkeyPatch, bound: str
) -> None:
    """G08B-C-5d (MP-B): only a health bound keeps its class; elsewhere the intent query
    still refuses with its public error."""
    r = rec(("mic",))
    r.start()
    r.service.pause(timeout=30)  # quiet: no consumer or sealer competes
    library = r.library
    real_target = library._writer_target
    fired: list[bool] = []

    def target(session_id: str) -> Any:
        if not fired:
            fired.append(True)
            raise library_module._HealthDeferred("HEALTH_WRITE_DEFERRED")
        return real_target(session_id)

    monkeypatch.setattr(library, "_writer_target", target)
    with pytest.raises(ValidationError, match="Cannot verify writer deletion intent"):
        if bound == "none":
            library._writer_intent(r.sid)
        else:
            deadline = library_module._registration_clock() + 5
            with library._sql_bound_scope("register", deadline):
                library._writer_intent(r.sid)
    assert fired
