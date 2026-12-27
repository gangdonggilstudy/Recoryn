"""DEF-G15-R1: health checkpoints on a dedicated thread (SLOW-4), with W, P, T_post, K and
the health thread's lifetime. Sealed case space build/def-g15-r1/case-space.md.

Slow disk (S), lifetime (L), end paths (T), failure isolation and W/P/T_post (F), the G-P08b
boundary (D) and order/ordering (O, A). A health COMMIT is delayed or held inside the native
COMMIT of a transaction that wrote a health statement (a Connection factory: root is
released and D held there, thread independent), so the same row runs on BASE and candidate.
"""

from __future__ import annotations

import json
import logging
import math
import os
import re
import sqlite3
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

import recoryn.app.recording as recording_module
import recoryn.storage.library as library_module
from recoryn.app.recording import RecordingError, RecordingService
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.storage import ChunkWriter, Library
from tests.stall_diagnostics import stall_note

pytestmark = pytest.mark.integration

FMT = AudioFormat(48000, 1)
FRAMES = 480
HEALTH = "recoryn-health-"
CONSUMER = "recoryn-writer-"
SEALER = "recoryn-sealer-"
LATQ, DEFAULT_CHUNK = 48_000, 96_000  # 1 s and 2 s chunks (contract §7)
# decisions-r3 PB-R1P-02 (나): the S rows' real-time thresholds (refusals 0, checkpoints,
# duty) are asserted only in the local HEAVY run that sets this; elsewhere (the CI suite)
# they are recorded as characteristics. The common invariants are asserted everywhere.
STRICT_TIMING = os.environ.get("RECORYN_R1_STRICT_TIMING") == "1"
# DEF-G15-R1-FU-F4 (decisions-r1): a numeric deadline that polls for a condition is a wait
# budget (until's 15 s); a latency bound under test (F4's 4 within 6 s, F8 W_cap, F11's
# cumulative wait, O2 p99) is asserted only with STRICT_TIMING, and a structural assertion of
# the same property stays in the default run.
# DEF-CI-FLAKE-R18 (decision-ci-flake-r18): a drain's worker join (stop, pause, join_writer)
# is such a wait budget too: a CI runner stalled the sealer for 30+ s (r18), so every drain
# that waits for the sealer gets this budget. R1-L5's 0.5 s stop is the bound under test and
# keeps its value. A WRITER_ACK_PENDING carries stall diagnostics as a note (rig fixture).
DRAIN_BUDGET = 120.0
_WRITES = ("INSERT", "UPDATE", "DELETE", "REPLACE")


class CommitSeam:
    """Delay, hold or observe the native COMMIT of a health transaction (root released)."""

    def __init__(self) -> None:
        self.hold: threading.Event | None = None
        self.holding = threading.Event()
        self.delay = 0.0
        self.delays: list[float] = []  # one-shot delays, used before `delay`
        self.sealer_delay = 0.0
        self.after_commit: Any = None  # one-shot, right after a health COMMIT returned
        self.on_commit: Any = None  # every health COMMIT, after `after_commit`
        self.commits: list[tuple[str, float, float]] = []  # (thread, began, ended)
        # FU-F4: every health COMMIT's begin time, appended before its hold/delay is read
        self.begins: list[float] = []
        # DEF-CI-FLAKE-R17: the pause each health COMMIT read, appended before its sleep
        self.pauses: list[float] = []
        self.transactions: list[tuple[str, bool, float]] = []  # (thread, health, at)


SEAMS: list[CommitSeam] = []


class SeamConnection(sqlite3.Connection):
    """Statement based: a transaction that writes a capture_health statement is marked."""

    def execute(self, sql: str, *args: Any) -> sqlite3.Cursor:  # type: ignore[override]
        head = sql.lstrip()[:8].upper()
        if head.startswith("BEGIN"):
            self.r1_health = False
            self.r1_thread = threading.current_thread().name
        elif "capture_health" in sql and head.startswith(_WRITES):
            self.r1_health = True
        elif not self.in_transaction and not head.startswith(("PRAGMA", "COMMIT", "ROLLBACK")):
            seam = SEAMS[-1] if SEAMS else None
            if seam is not None:  # an autocommit statement is its own transaction
                seam.transactions.append((threading.current_thread().name, False, time.monotonic()))
        return super().execute(sql, *args)

    def commit(self) -> None:
        seam = SEAMS[-1] if SEAMS else None
        name = threading.current_thread().name
        open_ = self.in_transaction
        health = open_ and getattr(self, "r1_health", False)
        self.r1_health = False
        began = time.monotonic()
        if seam is not None and health:
            seam.begins.append(began)
            if seam.hold is not None:
                seam.holding.set()
                assert seam.hold.wait(30)
            pause = seam.delays.pop(0) if seam.delays else seam.delay
            seam.pauses.append(pause)
            if pause:
                time.sleep(pause)
        elif seam is not None and open_ and name.startswith(SEALER) and seam.sealer_delay:
            time.sleep(seam.sealer_delay)
        super().commit()
        if seam is not None and open_:
            seam.transactions.append((getattr(self, "r1_thread", name), health, began))
            if health:
                seam.commits.append((name, began, time.monotonic()))
                hook, seam.after_commit = seam.after_commit, None
                if hook is not None:
                    hook()
                if seam.on_commit is not None:
                    seam.on_commit()

    def rollback(self) -> None:
        self.r1_health = False
        super().rollback()


def until(condition: Any, what: str, timeout: float = 15.0) -> None:
    deadline = time.monotonic() + timeout
    while not condition():
        assert time.monotonic() < deadline, what
        time.sleep(0.005)


def health_thread(service: RecordingService) -> threading.Thread | None:
    """The run's health thread; None on BASE (no such thread) or before it started."""
    return getattr(service, "_health_thread", None)


def health_threads() -> list[threading.Thread]:
    return [t for t in threading.enumerate() if t.name.startswith(HEALTH) and t.is_alive()]


@contextmanager
def held_root(library: Library, seconds: float, release: threading.Event | None = None) -> Any:
    """A helper thread owns the actual root mutex for a fixed time, or until `release` is set
    (then `seconds` is only a safety bound). Yields the holder thread."""
    taken = threading.Event()

    def hold() -> None:
        with library._mutex:
            taken.set()
            if release is None:
                time.sleep(seconds)
            else:
                release.wait(seconds)

    thread = threading.Thread(target=hold, name="r1-root-holder")
    thread.start()
    assert taken.wait(15)
    try:
        yield thread
    finally:
        if release is not None:
            release.set()
        thread.join(10)


class Rig:
    """A RecordingService with the COMMIT seam, a library call log and attempt starts."""

    LOGGED = (
        "checkpoint_capture_health",
        "resolve_capture_health_deferral",
        "defer_capture_health",
        "finish_capture_health",
        "_checkpoint_control_health",
        "recover_session",
    )

    def __init__(
        self,
        library: Library,
        patch: pytest.MonkeyPatch,
        tracks: tuple[str, ...],
        *,
        chunk_frames: int = 10**8,
        max_blocks: int = 4096,
    ):
        self.library = library
        self.patch = patch
        self.log: list[tuple[float, str, str, str]] = []
        self.faults: dict[str, list[Any]] = {name: [] for name in self.LOGGED}
        self.seam = CommitSeam()
        SEAMS.append(self.seam)
        for name in self.LOGGED:
            self._wrap(name)
        self.service = RecordingService(
            library, {t: FMT for t in tracks}, chunk_frames=chunk_frames, max_blocks=max_blocks
        )
        self.sid = self.service.session_id
        self.accepted: dict[str, list[bytes]] = {t: [] for t in tracks}
        self.rejected: dict[str, int] = dict.fromkeys(tracks, 0)
        self.seq = 0
        # Attempt starts: every _checkpoint_health entry (thread, time); `local.attempt` is
        # set on the attempting thread for the attempt's duration.
        self.attempts: list[tuple[str, float]] = []
        self.ends: list[tuple[str, float]] = []  # FU-F4: attempt ends (thread, time)
        self.local = threading.local()
        real_checkpoint = self.service._checkpoint_health

        def checkpoint(*args: Any, **kwargs: Any) -> Any:
            self.attempts.append((threading.current_thread().name, time.monotonic()))
            self.local.attempt = True
            try:
                return real_checkpoint(*args, **kwargs)
            finally:
                self.local.attempt = False
                self.ends.append((threading.current_thread().name, time.monotonic()))

        patch.setattr(self.service, "_checkpoint_health", checkpoint)

    # The seam's controls, under the names batch 1 used.
    hold = property(
        lambda self: self.seam.hold, lambda self, value: setattr(self.seam, "hold", value)
    )
    holding = property(lambda self: self.seam.holding)
    delay = property(
        lambda self: self.seam.delay, lambda self, value: setattr(self.seam, "delay", value)
    )
    after_commit = property(
        lambda self: self.seam.after_commit,
        lambda self, value: setattr(self.seam, "after_commit", value),
    )

    def _wrap(self, name: str) -> None:
        original = getattr(self.library, name, None)
        if original is None:
            return

        def wrapper(*args: Any, **kwargs: Any) -> Any:
            started, who = time.monotonic(), threading.current_thread().name
            queue = self.faults[name]
            if queue:
                head = queue[0]
                fault = head[1] if isinstance(head, tuple) else queue.pop(0)
                self.log.append((started, who, name, "fault:" + type(fault).__name__))
                raise fault
            try:
                result = original(*args, **kwargs)
            except BaseException as error:
                self.log.append((started, who, name, type(error).__name__))
                raise
            self.log.append((started, who, name, "ok"))
            return result

        self.patch.setattr(self.library, name, wrapper)

    @property
    def run(self) -> str:
        return self.service._capture_run_id

    def block(self, track: str, index: int, sequence: int) -> PCMBlock:
        data = bytes([sequence % 251, index + 7]) * FRAMES
        return PCMBlock(
            self.sid,
            track,
            self.service.epochs[track],
            sequence,
            FMT,
            FRAMES,
            data,
            sequence * 10_000_000,
            sequence * 10_000_000,
            sequence * FRAMES,
        )

    def feed(self, count: int = 1) -> None:
        service = self.service
        for _ in range(count):
            sequence = self.seq
            self.seq += 1
            for index, track in enumerate(service.formats):
                block = self.block(track, index, sequence)
                assert service.submit(block) is True
                self.accepted[track].append(block.payload)

    def produce(self, seconds: float, latencies: list[float] | None = None) -> int:
        """Real-time producer: one 480-frame block per track every 10 ms; refusals counted."""
        service = self.service
        started = time.perf_counter()
        steps = 0
        while time.perf_counter() - started < seconds:
            sequence = self.seq
            self.seq += 1
            for index, track in enumerate(service.formats):
                block = self.block(track, index, sequence)
                before = time.perf_counter()
                accepted = service.submit(block)
                if latencies is not None:
                    latencies.append(time.perf_counter() - before)
                if accepted:
                    self.accepted[track].append(block.payload)
                else:
                    self.rejected[track] += 1
            steps += 1
            pause = started + steps * 0.01 - time.perf_counter()
            if pause > 0:
                time.sleep(pause)
        return sum(self.rejected.values())

    def common(self) -> None:
        """Every recording row after stop (cases-plan §2): saved = accepted, refusals x 480 =
        memory drops, and the precise/unknown branch of the persisted totals (I2)."""
        self.assert_bytes()
        snap = self.service.health_snapshot()
        assert not snap["storage_failed"]
        for track, count in self.rejected.items():
            assert snap["tracks"][track]["dropped_frames"] == count * FRAMES, track
        health = self.library.capture_health(self.sid)
        unresolved = health.get("deferred_run_id") is not None
        for track, memory in snap["tracks"].items():
            persisted = health["tracks"][track]
            claimed = (
                persisted.get("count_complete") is True
                and persisted.get("media_loss_unknown") is not True
            )
            if claimed:  # a complete count is the real one (no 0 confirmed, I2)
                assert not unresolved, (track, health)
                assert persisted["dropped_frames"] == memory["dropped_frames"], (track, health)
            else:  # unknown: never above the memory total
                assert persisted["dropped_frames"] <= memory["dropped_frames"], (track, health)

    def health_attempts(self, since: float = 0.0, until_: float = math.inf) -> list[float]:
        """Attempt starts by a non-control thread (health thread, or BASE's consumer)."""
        return [
            at
            for name, at in self.attempts
            if name.startswith((HEALTH, CONSUMER)) and since <= at < until_
        ]

    def calls(self, name: str, outcome: str | None = None, who: str | None = None) -> int:
        return sum(
            1
            for _, w, n, o in self.log
            if n == name
            and (outcome is None or o == outcome)
            and (who is None or w.startswith(who))
        )

    def start(self) -> None:
        self.service.start()
        self.feed(2)

    def wait_checkpoint(self, seq: int = 1) -> None:
        until(
            lambda: (self.service._persisted_checkpoint or {}).get("checkpoint_seq", 0) >= seq,
            f"checkpoint {seq}",
        )

    def status(self, run: str) -> str | None:
        connection = sqlite3.connect(
            self.library.db_path.as_uri() + "?mode=ro", uri=True, timeout=5
        )
        try:
            row = connection.execute(
                "SELECT status FROM capture_health_runs WHERE session_id=? AND capture_run_id=?",
                (self.sid, run),
            ).fetchone()
            return row[0] if row else None
        finally:
            connection.close()

    def assert_bytes(self) -> None:
        descriptors = self.library.chunks(self.sid)
        for track, blocks in self.accepted.items():
            saved = b"".join(
                (self.library.root / d.relative_path / "audio.pcm").read_bytes()
                for d in descriptors
                if d.track_id == track
            )
            assert saved == b"".join(blocks), track


@pytest.fixture
def hooks(monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    """threading.excepthook calls (every row asserts 0)."""
    seen: list[Any] = []
    monkeypatch.setattr(threading, "excepthook", lambda args: seen.append(args))
    return seen


@pytest.fixture
def rig(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, hooks: list[Any]) -> Any:
    made: list[tuple[Rig, Library]] = []
    native_connect = sqlite3.connect

    def connect(*args: Any, **kwargs: Any) -> sqlite3.Connection:
        kwargs.setdefault("factory", SeamConnection)
        return native_connect(*args, **kwargs)

    # Before any Library opens: every connection of the row carries the COMMIT seam.
    monkeypatch.setattr(sqlite3, "connect", connect)
    real_join = RecordingService._join_workers

    def noted_join(self: RecordingService, timeout: float | None) -> None:
        # DEF-CI-FLAKE-R18: the original join, unchanged; a WRITER_ACK_PENDING keeps its
        # type and text and gains the live workers' frames and the registration waits.
        try:
            real_join(self, timeout)
        except RecordingError as error:
            error.add_note(stall_note())
            raise

    monkeypatch.setattr(RecordingService, "_join_workers", noted_join)

    def make(tracks: tuple[str, ...] = ("mic", "system"), **options: Any) -> Rig:
        library = Library(tmp_path / f"lib{len(made)}").__enter__()
        value = Rig(library, monkeypatch, tracks, **options)
        made.append((value, library))
        return value

    yield make
    stuck: list[Rig] = []
    for value, library in made:
        value.hold = None
        value.seam.delay, value.seam.delays, value.seam.sealer_delay = 0.0, [], 0.0
        # Teardown watchdog (AD-36): a recorder whose workers never end fails the row here
        # instead of hanging the session.
        errors: list[BaseException] = []

        def join(
            service: RecordingService = value.service, sink: list[BaseException] = errors
        ) -> None:
            try:
                service.join_writer()
            except BaseException as error:
                sink.append(error)

        joiner = threading.Thread(target=join, name="r1-teardown-join", daemon=True)
        joiner.start()
        joiner.join(DRAIN_BUDGET)
        if joiner.is_alive():
            stuck.append(value)  # the library stays open: closing it may block on live workers
            continue
        library.__exit__(None, None, None)
        if errors:
            raise errors[0]
    SEAMS.clear()
    assert not stuck, (
        f"join_writer() did not return within {DRAIN_BUDGET} s (teardown watchdog)" + stall_note()
    )
    assert hooks == []


# === L: lifetime and order ==================================================================


def test_a_held_health_commit_holds_the_stop(rig: Any) -> None:
    """R1-L1: the stop waits for the health thread; no finish while it holds its COMMIT."""
    r = rig()
    r.start()
    r.wait_checkpoint()
    run = r.run
    r.hold = threading.Event()
    r.holding.clear()
    until(lambda: r.holding.is_set(), "a health COMMIT held")
    done: list[Any] = []
    stopper = threading.Thread(target=lambda: done.append(r.service.stop(timeout=DRAIN_BUDGET)))
    stopper.start()
    time.sleep(0.5)
    assert not done and r.calls("finish_capture_health") == 0 and r.status(run) == "OPEN"
    r.hold.set()
    r.hold = None
    stopper.join(DRAIN_BUDGET)
    assert done and done[0]["state"] == "FINALIZED" and r.status(run) == "CLOSED"


def test_resume_starts_a_new_health_thread_for_the_new_run(rig: Any) -> None:
    """R1-L2 (MT2)"""
    r = rig()
    r.start()
    r.wait_checkpoint()
    first, old_thread = r.run, health_thread(r.service)
    r.service.pause(timeout=DRAIN_BUDGET)
    assert (old_thread is None or not old_thread.is_alive()) and r.status(first) == "CLOSED"
    r.service.resume()
    assert r.run != first
    assert old_thread is None or health_thread(r.service) is not old_thread
    r.feed(2)
    # FU-F4: the new run's second checkpoint ends about 1 s + 4 x COMMIT after resume
    # (gap max(1 s, 2 x attempt)); a fixed 6 s fails once a COMMIT takes ~1.2 s
    until(lambda: (r.service._persisted_checkpoint or {}).get("checkpoint_seq", 0) >= 2, "new")
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"


def test_a_paused_stop_has_no_live_health_thread(rig: Any) -> None:
    """R1-L3"""
    r = rig()
    r.start()
    r.wait_checkpoint()
    r.service.pause(timeout=DRAIN_BUDGET)
    assert health_threads() == [] and not r.service.worker_alive
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"


def test_a_control_health_write_never_overlaps_the_health_thread(rig: Any) -> None:
    """R1-L4 (I6, MT3)"""
    r = rig()
    r.start()
    r.wait_checkpoint()
    r.hold = threading.Event()
    r.holding.clear()
    until(lambda: r.holding.is_set(), "a health COMMIT held")
    with pytest.raises(RecordingError, match="WRITER_ACK_PENDING"):
        r.service._flush_control_health()
    r.hold.set()
    r.hold = None


def test_a_stop_timeout_during_a_health_commit_leaves_the_writer_ack_pending(rig: Any) -> None:
    """R1-L5 (MO2, AD-37)"""
    r = rig()
    r.start()
    r.wait_checkpoint()
    r.delay = 3.0
    # FU-F4: the next attempt's delayed COMMIT has begun (an event; the gap to it is
    # max(1 s, 2 x the last attempt), longer than a fixed 1.1 s on a slow runner).
    # DEF-CI-FLAKE-R17: judged by the pause the COMMIT read, not by its begin time: on a
    # 15.6 ms clock an undelayed COMMIT that began just before the delay was set can share
    # the clock tick of the setting. A COMMIT that read 3.0 is inside its 3 s sleep.
    until(lambda: any(p == 3.0 for p in r.seam.pauses), "a delayed health COMMIT began")
    with pytest.raises(RecordingError, match="WRITER_ACK_PENDING"):
        r.service.stop(timeout=0.5)
    assert r.calls("finish_capture_health") == 0
    r.delay = 0.0
    r.service.join_writer()
    assert not r.service.worker_alive


def test_a_health_thread_that_cannot_start_is_a_write_deferral(
    rig: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R1-L6 (MS1): start() succeeds; with G-P08b the drain's B3 resolves it."""
    real_start = threading.Thread.start

    def start(self: threading.Thread) -> None:
        if self.name.startswith(HEALTH):
            raise RuntimeError("cannot start the health thread")
        real_start(self)

    monkeypatch.setattr(threading.Thread, "start", start)
    r = rig()
    r.service.start()
    monkeypatch.setattr(threading.Thread, "start", real_start)
    r.feed(3)
    snap = r.service.health_snapshot()
    assert snap["accepting"] and snap["health_status"] == "DEFERRED"
    assert r.run in r.service._write_deferred_runs and r.service._health_thread is None
    result = r.service.stop(timeout=DRAIN_BUDGET)
    assert result["state"] == "FINALIZED" and r.calls("recover_session") == 0
    assert r.calls("resolve_capture_health_deferral", "ok") == 1
    r.assert_bytes()


def test_a_consumer_failure_keeps_the_control_force_checkpoint(
    rig: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R1-L7"""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    real = ChunkWriter.append_batch

    def append(self: ChunkWriter, blocks: Any) -> None:
        for block in blocks:  # DEF-WRITER-THROUGHPUT: the consumer appends batches
            if threading.current_thread().name.startswith("recoryn-writer-"):
                raise OSError("append fails")
            real(self, (block,))

    monkeypatch.setattr(ChunkWriter, "append_batch", append)
    real_mark = r.service._mark_interrupted

    def mark() -> None:
        if threading.current_thread().name.startswith("recoryn-writer-"):
            raise OSError("the consumer cannot mark INTERRUPTED")
        real_mark()

    monkeypatch.setattr(r.service, "_mark_interrupted", mark)
    r.feed(1)
    until(lambda: r.service.storage_failed, "writer_error")
    before = r.calls("checkpoint_capture_health", who="MainThread")
    with pytest.raises(RecordingError, match="STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED"):
        r.service.stop(timeout=DRAIN_BUDGET)
    assert r.calls("checkpoint_capture_health", who="MainThread") == before + 1


def test_a_failed_start_leaves_no_health_thread(rig: Any) -> None:
    """R1-L8"""
    r = rig()
    r.faults["checkpoint_capture_health"] = []
    real_begin = r.library.begin_capture_health
    r.patch.setattr(
        r.library,
        "begin_capture_health",
        lambda *a, **k: (_ for _ in ()).throw(RuntimeError("begin fails")),
    )
    real_transition = r.service._transition
    r.patch.setattr(
        r.service,
        "_transition",
        lambda *a, **k: (_ for _ in ()).throw(RuntimeError("transition fails")),
    )
    with pytest.raises(RuntimeError):
        r.service.start()
    r.patch.setattr(r.library, "begin_capture_health", real_begin)
    r.patch.setattr(r.service, "_transition", real_transition)
    assert health_threads() == [] and health_thread(r.service) is None
    assert not r.service.is_live()


def test_an_abnormal_health_thread_end_is_classified(
    rig: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R1-L10 (MA2): a BaseException ends the thread without excepthook; the drain
    classifies a write deferral (G-P08b B3 then resolves it)."""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    run = r.run
    monkeypatch.setattr(
        r.service, "_checkpoint_health", lambda **k: (_ for _ in ()).throw(SystemExit(3))
    )
    until(lambda: r.service._health_abnormal == run, "abnormal end")
    r.service._health_thread.join(15)
    assert not r.service._health_thread.is_alive()
    monkeypatch.setattr(
        r.service, "_checkpoint_health", RecordingService._checkpoint_health.__get__(r.service)
    )
    r.feed(2)
    result = r.service.stop(timeout=DRAIN_BUDGET)
    assert result["state"] == "FINALIZED" and r.calls("recover_session") == 0
    assert r.calls("resolve_capture_health_deferral", "ok") == 1
    r.assert_bytes()


# === T: end paths ===========================================================================


@pytest.mark.parametrize("point", ["consumer", "begin"], ids=["R1-T3-g15r02", "R1-T3-begin"])
def test_a_failing_begin_epoch_leaves_no_health_thread(
    rig: Any, monkeypatch: pytest.MonkeyPatch, point: str
) -> None:
    """R1-T3"""
    r = rig()
    if point == "consumer":
        real_start = threading.Thread.start

        def start(self: threading.Thread) -> None:
            if self.name.startswith("recoryn-writer-"):
                raise RuntimeError("consumer cannot start")
            real_start(self)

        monkeypatch.setattr(threading.Thread, "start", start)
        with pytest.raises(RuntimeError):
            r.service.start()
        monkeypatch.setattr(threading.Thread, "start", real_start)
    else:
        monkeypatch.setattr(
            r.library,
            "begin_capture_health",
            lambda *a, **k: (_ for _ in ()).throw(RuntimeError("begin")),
        )
        monkeypatch.setattr(
            r.service, "_transition", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("t"))
        )
        with pytest.raises(RuntimeError):
            r.service.start()
    stop = getattr(r.service, "_health_stop", None)
    assert health_threads() == [] and (stop is None or stop.is_set())


def test_the_health_capture_ack_waits_for_the_health_thread(rig: Any) -> None:
    """R1-T4 (R2R-02 a, MJ2): consumer and sealer ended, the health thread holds a COMMIT.
    No block is fed: a chunk to register would wait behind the held D."""
    r = rig()
    r.service.start()
    r.wait_checkpoint()
    r.hold = threading.Event()
    r.holding.clear()
    until(lambda: r.holding.is_set(), "a health COMMIT held")
    joiner = threading.Thread(target=r.service.join_writer)
    joiner.start()
    if health_thread(r.service) is not None:  # BASE: the consumer itself holds the COMMIT
        until(
            lambda: not r.service._thread.is_alive() and not r.service._sealer.is_alive(),
            "consumer and sealer ended",
        )
        assert health_thread(r.service).is_alive()
    assert r.service.capture_control_state()[2] is False
    with pytest.raises(StateConflict, match="SESSION_LIVE"):
        r.service._capture_control()
    r.hold.set()
    r.hold = None
    joiner.join(10)
    assert not joiner.is_alive() and r.service.capture_control_state()[2] is True


def test_a_changed_run_id_ends_the_health_thread(rig: Any) -> None:
    """R1-T5 (MS3)"""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    thread, run = r.service._health_thread, r.run
    writes = r.calls("checkpoint_capture_health")
    r.service._capture_run_id = "e" * 32
    thread.join(15)
    assert not thread.is_alive()
    time.sleep(1.2)
    assert r.calls("checkpoint_capture_health") == writes
    r.service._capture_run_id = run


# === F: failure isolation, W, P, T_post =====================================================


def test_a_refused_health_write_defers_and_recording_goes_on(rig: Any) -> None:
    """R1-F1"""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    r.faults["checkpoint_capture_health"] = [
        library_module._HealthDeferred("HEALTH_WRITE_DEFERRED")
    ]
    until(lambda: r.run in r.service._write_deferred_runs, "write deferral")
    r.feed(3)
    snap = r.service.health_snapshot()
    assert snap["accepting"] and not snap["storage_failed"]
    if hasattr(r.service, "_health_thread"):  # R1: the run's own thread lives on (AD-36)
        thread = health_thread(r.service)
        assert thread is not None and thread.is_alive()
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"
    r.assert_bytes()


def test_an_unexpected_health_error_never_ends_the_thread(rig: Any) -> None:
    """R1-F2 (MF1): classified; the thread lives on and attempts again. AD-38: also an error
    that escapes the opportunity body (the health loop's own classification)."""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    r.faults["checkpoint_capture_health"] = [RuntimeError("unexpected")]
    until(lambda: r.calls("checkpoint_capture_health", "fault:RuntimeError") == 1, "fault")
    if hasattr(r.service, "_health_thread"):  # R1 only: BASE has no health loop
        escaped: list[float] = []
        inner = r.service._checkpoint_health

        def body(*, force: bool = False) -> None:
            if not escaped and threading.current_thread() is health_thread(r.service):
                escaped.append(time.monotonic())
                raise RuntimeError("escapes the opportunity body")
            inner(force=force)

        r.patch.setattr(r.service, "_checkpoint_health", body)
        until(lambda: bool(escaped), "an error escaped the opportunity body")
    attempts = len(r.log)
    time.sleep(1.3)
    if hasattr(r.service, "_health_thread"):  # R1: the run's own thread lives on (AD-36)
        thread = health_thread(r.service)
        assert thread is not None and thread.is_alive()
    assert len(r.log) > attempts or r.service._defer_marker_pending is False
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"


def _intent_refusal(r: Rig, patch: pytest.MonkeyPatch, *, guard_only: bool) -> list[str]:
    """Make the intent query meet a _HealthDeferred instance (P injection)."""
    library = r.library
    real_target = library._writer_target
    real_guard = library._health_commit_guard
    state = {"guard": False, "fired": False}

    def guard(session_id: str, capture: bool) -> None:
        state["guard"] = True
        try:
            real_guard(session_id, capture)
        finally:
            state["guard"] = False

    def target(session_id: str) -> Any:
        if not state["fired"] and (state["guard"] or not guard_only):
            state["fired"] = True
            raise library_module._HealthDeferred("HEALTH_WRITE_DEFERRED")
        return real_target(session_id)

    patch.setattr(library, "_writer_target", target)
    patch.setattr(library, "_health_commit_guard", guard)
    return []


@pytest.mark.parametrize("site", ["intent", "guard"], ids=["R1-F5a", "R1-F5b"])
def test_a_health_bound_keeps_its_own_refusal_through_the_intent_query(
    rig: Any, monkeypatch: pytest.MonkeyPatch, site: str
) -> None:
    """R1-F5a/F5b (MP1): P keeps the class (no conversion to history unavailability)."""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    r.service._next_resolve_attempt = float("inf")
    r.service.pause(timeout=DRAIN_BUDGET)  # quiet: no health thread competes
    r.service._health_version = r.service._health_version  # as persisted
    _intent_refusal(r, monkeypatch, guard_only=site == "guard")
    with pytest.raises(StateConflict) as caught:
        r.service._health_call(
            r.library.defer_capture_health,
            r.sid,
            r.run,
            expected_health_version=r.service._health_version,
        )
    assert type(caught.value) is library_module._HealthDeferred


@pytest.mark.parametrize("bound", ["none", "register"], ids=["R1-F5c-none", "R1-F5c-register"])
def test_other_bounds_still_refuse_an_unverifiable_intent(
    rig: Any, monkeypatch: pytest.MonkeyPatch, bound: str
) -> None:
    """R1-F5c (MP2): the same instance outside a health bound stays a ValidationError."""
    r = rig(("mic",))
    r.service.start()
    r.service.pause(timeout=DRAIN_BUDGET)
    _intent_refusal(r, monkeypatch, guard_only=False)
    with pytest.raises(ValidationError, match="Cannot verify writer deletion intent"):
        if bound == "none":
            r.library._writer_intent(r.sid)
        else:
            deadline = library_module._registration_clock() + 5
            with r.library._sql_bound_scope("register", deadline):
                r.library._writer_intent(r.sid)


def test_real_root_contention_in_the_intent_query_stays_resolvable(
    rig: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R1-F5d (R2R-01 b): the hook sits inside the intent query's native operation, where
    root is released; a helper holds root past W_cap; no injection of the class."""
    r = rig(("mic",))
    r.service.start()
    r.service.pause(timeout=DRAIN_BUDGET)
    library = r.library
    real_call, real_intent = library._sql_call, library._writer_intent
    armed = {"on": True, "intent": False}
    taken, release = threading.Event(), threading.Event()

    def intent(session_id: str) -> bool:
        armed["intent"] = True
        try:
            return real_intent(session_id)
        finally:
            armed["intent"] = False

    def call(operation: Any) -> Any:
        def observed() -> Any:
            result = operation()  # root is released here (_sql_call's _without_root)
            if armed["on"] and armed["intent"]:
                armed["on"] = False

                def hold() -> None:
                    with library._mutex:
                        taken.set()
                        release.wait(2)

                threading.Thread(target=hold, name="r1-f5d", daemon=True).start()
                assert taken.wait(15)
                threading.Timer(0.25, release.set).start()  # > W_cap
            return result

        return real_call(observed)

    monkeypatch.setattr(library, "_sql_call", call)
    monkeypatch.setattr(library, "_writer_intent", intent)
    if not hasattr(r.service, "_health_local"):  # BASE: no W
        r.service._health_local = threading.local()
    r.service._health_local.on = True  # this call is the health thread's (W bound)
    try:
        with pytest.raises(StateConflict) as caught:
            r.service._health_call(library.capture_health, r.sid, for_capture=True)
    finally:
        r.service._health_local.on = False
        release.set()
    assert not armed["on"]  # the hook fired inside the intent query
    assert type(caught.value) is library_module._HealthDeferred


def test_a_long_root_holder_defers_the_health_thread_within_w_cap(
    rig: Any, request: pytest.FixtureRequest
) -> None:
    """R1-F8 (MW2). FU-F4 (decisions-r1): the default run asserts it structurally - the health
    call returns its _HealthDeferred while the holder still owns root (it gave up; it did not
    wait for root); with STRICT_TIMING also within W_cap + 50 ms."""
    r = rig(("mic",))
    r.service.start()
    r.service.pause(timeout=DRAIN_BUDGET)
    if not hasattr(r.service, "_health_local"):  # BASE: no W
        r.service._health_local = threading.local()
    r.service._health_local.on = True
    release = threading.Event()
    try:
        with held_root(r.library, 15.0, release) as holder:
            started = time.monotonic()
            with pytest.raises(StateConflict) as caught:
                r.service._health_call(r.library.capture_health, r.sid, for_capture=True)
            took = time.monotonic() - started
            holding = holder.is_alive() and not release.is_set()
    finally:
        r.service._health_local.on = False
    request.node.user_properties.append(("r1_f8_took_s", round(took, 4)))
    assert type(caught.value) is library_module._HealthDeferred
    assert holding  # returned while root was still owned (structural)
    if STRICT_TIMING:
        assert took <= getattr(library_module, "_HEALTH_ROOT_BUDGET", 0.15) + 0.05


# === DEF-TPOST-OBS: post-COMMIT root wait records (g15-seal-mutex-cases.md §22.6.4) =======

TPOST_KEYS = {"kind", "phase", "point", "seconds", "outcome", "past_deadline"}
TPOST_LINE = r"HEALTH_POST_COMMIT_WAIT point=commit outcome=stalled seconds=\d+\.\d{3}"


def post_records(library: Library) -> list[dict[str, Any]]:
    """O9: a snapshot of the health_post_commit records (TP-03), each with exactly the six
    keys and a closed point."""
    records = [w for w in list(library._publication_waits) if w["phase"] == "health_post_commit"]
    for record in records:
        assert set(record) == TPOST_KEYS, record
        assert record["kind"] == "health" and record["point"] in {"commit", "restore"}, record
    return records


def post_warnings(caplog: pytest.LogCaptureFixture) -> list[logging.LogRecord]:
    return [
        record
        for record in caplog.records
        if record.name == "recoryn.storage.library"
        and record.getMessage().startswith("HEALTH_POST_COMMIT_WAIT")
    ]


def assert_no_ids(r: Rig, records: list[dict[str, Any]], lines: list[logging.LogRecord]) -> None:
    """O9: no session id, run id or root path in any record value or warning."""
    text = repr(records) + "\n".join(line.getMessage() for line in lines)
    for value in (r.sid, r.run, str(r.library.root), r.library.root.as_posix()):
        assert value not in text, value


def _root_after_commit(r: Rig, seconds: float) -> None:
    """At a health COMMIT's return a helper takes root for `seconds` (Barrier-confirmed)."""
    library = r.library

    def hook() -> None:
        taken = threading.Event()

        def hold() -> None:
            with library._mutex:
                taken.set()
                time.sleep(seconds)

        threading.Thread(target=hold, name="r1-post-commit", daemon=True).start()
        assert taken.wait(15)

    r.after_commit = hook


@pytest.mark.parametrize(
    ("seconds", "fenced"), [(0.3, False), (1.5, True)], ids=["R1-F9", "R1-F10"]
)
def test_a_root_holder_at_commit_return_and_t_post(
    rig: Any, seconds: float, fenced: bool, caplog: pytest.LogCaptureFixture
) -> None:
    """R1-F9 (MR3, I5 a): within T_post the attempt succeeds and leaves no fence.
    R1-F10: beyond it the deferral and the fence remain (the residual).
    DEF-TPOST-OBS O3/O4: exactly one record of that wait, and one line for the stall."""
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    before = r.calls("checkpoint_capture_health", "ok")
    _root_after_commit(r, seconds)
    until(lambda: r.after_commit is None, "the hook fired")
    until(
        lambda: (
            r.calls("checkpoint_capture_health") > before + (0 if fenced else 0)
            and r.log[-1][2] == "checkpoint_capture_health"
        ),
        "the attempt ended",
    )
    time.sleep(seconds + 0.2)
    last = [
        o
        for _, w, n, o in r.log
        if n == "checkpoint_capture_health" and w.startswith((HEALTH, CONSUMER))
    ]
    if fenced:
        assert "_HealthDeferred" in last and r.sid in r.library._sql_fenced
    else:
        assert last[-1] == "ok" and r.sid not in r.library._sql_fenced
    records, lines = post_records(r.library), post_warnings(caplog)
    assert_no_ids(r, records, lines)
    assert len(records) == 1 and records[0]["point"] == "commit", records
    if fenced:
        assert records[0]["outcome"] == "stalled" and records[0]["seconds"] >= 1.0
        assert [re.fullmatch(TPOST_LINE, line.getMessage()) is not None for line in lines] == [True]
    else:
        assert records[0]["outcome"] == "acquired" and records[0]["seconds"] >= 0.1
        assert lines == []
    r.feed(2)
    snap = r.service.health_snapshot()
    assert snap["accepting"] and not snap["storage_failed"]


def test_a_control_thread_bound_also_waits_t_post(
    rig: Any, caplog: pytest.LogCaptureFixture
) -> None:
    """R1-F12 (R2R-03 d, MR3): a try-only marker on the control thread.
    DEF-TPOST-OBS O6: one acquired "commit" record, no warning."""
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    r = rig(("mic",))
    r.service.start()
    r.service.pause(timeout=DRAIN_BUDGET)
    _root_after_commit(r, 0.3)
    r.service._health_call(
        r.library.defer_capture_health,
        r.sid,
        r.run,
        expected_health_version=r.service._health_version,
    )
    assert r.sid not in r.library._sql_fenced
    assert (
        json.loads(
            r.library._db.execute(
                "SELECT capture_health FROM sessions WHERE session_id=?", (r.sid,)
            ).fetchone()[0]
        )["deferred_run_id"]
        == r.run
    )
    records, lines = post_records(r.library), post_warnings(caplog)
    assert_no_ids(r, records, lines)
    assert len(records) == 1 and records[0]["point"] == "commit", records
    assert records[0]["outcome"] == "acquired" and records[0]["seconds"] >= 0.1
    assert lines == []


def test_tpost_o1_no_holder_records_nothing(rig: Any, caplog: pytest.LogCaptureFixture) -> None:
    """DEF-TPOST-OBS O1: feed 0 and no root holder: no record and no warning."""
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    r = rig(("mic",))
    r.service.start()
    until(lambda: r.calls("checkpoint_capture_health", "ok", HEALTH) >= 2, "two checkpoints")
    records, lines = post_records(r.library), post_warnings(caplog)
    assert_no_ids(r, records, lines)
    assert records == [] and lines == []


def test_tpost_o2_a_short_holder_stays_under_the_threshold(
    rig: Any, caplog: pytest.LogCaptureFixture
) -> None:
    """DEF-TPOST-OBS O2: a 0.01 s holder at COMMIT return stays under the threshold.
    The 'no record' bound is a wait upper bound: asserted under STRICT_TIMING only (TI-01);
    every run asserts no warning and that any record is at or above the threshold."""
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    r = rig(("mic",))
    r.service.start()
    until(lambda: r.calls("checkpoint_capture_health", "ok", HEALTH) >= 1, "a checkpoint")
    before = r.calls("checkpoint_capture_health", "ok", HEALTH)
    _root_after_commit(r, 0.01)
    until(lambda: r.after_commit is None, "the hook fired", 10)
    until(
        lambda: r.calls("checkpoint_capture_health", "ok", HEALTH) >= before + 2,
        "the hooked attempt ended",
    )
    records, lines = post_records(r.library), post_warnings(caplog)
    assert_no_ids(r, records, lines)
    assert lines == []
    assert all(record["seconds"] >= 0.1 for record in records), records
    if STRICT_TIMING:
        assert records == []


def test_tpost_o5_each_health_commit_has_one_post_commit_acquisition(
    rig: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """DEF-TPOST-OBS O5' (probe P-1): on the health thread every post-COMMIT acquisition is
    the first after its COMMIT ("commit"); "restore" does not occur on this path."""
    r = rig(("mic",))
    points: list[tuple[str, str]] = []
    real = r.library._post_commit_point

    def spy(state: Any) -> str | None:
        point = real(state)
        if point is not None:
            points.append((threading.current_thread().name, point))
        return point

    monkeypatch.setattr(r.library, "_post_commit_point", spy)
    r.service.start()
    until(lambda: r.calls("checkpoint_capture_health", "ok", HEALTH) >= 2, "two checkpoints")
    mine = [point for name, point in list(points) if name.startswith(HEALTH)]
    assert len(mine) >= 2 and set(mine) == {"commit"}, mine
    assert post_records(r.library) == []


def test_tpost_o7_the_ring_keeps_the_last_32(rig: Any) -> None:
    """DEF-TPOST-OBS O7: 32 F2-shaped records, then a stall: the oldest one drops."""
    r = rig(("mic",))
    r.service.start()
    until(lambda: r.calls("checkpoint_capture_health", "ok", HEALTH) >= 1, "a checkpoint")
    prefill = [
        {
            "kind": "register",
            "phase": "publication",
            "point": "root",
            "seconds": float(index),
            "outcome": "acquired",
            "past_deadline": False,
        }
        for index in range(32)
    ]
    r.library._publication_waits.extend(prefill)
    _root_after_commit(r, 1.5)
    until(lambda: r.sid in r.library._sql_fenced, "the stall fenced the session", 10)
    time.sleep(0.2)
    ring = list(r.library._publication_waits)
    assert len(ring) == 32
    assert ring[:31] == prefill[1:]
    assert (ring[-1]["phase"], ring[-1]["point"], ring[-1]["outcome"]) == (
        "health_post_commit",
        "commit",
        "stalled",
    )


def test_tpost_o8_repeated_stalls_are_k_spaced_and_each_warns_once(
    rig: Any, caplog: pytest.LogCaptureFixture
) -> None:
    """DEF-TPOST-OBS O8' (probe P-2): with a 1.5 s holder after every checkpoint COMMIT and
    no feed, stalls repeat every K cycle although the fence stays; one line per stall."""
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    r = rig(("mic",))
    library = r.library
    holding = threading.Event()
    armed = {"on": True}
    holders: list[threading.Thread] = []

    def on_commit() -> None:
        if not armed["on"] or holding.is_set():
            return
        if not threading.current_thread().name.startswith(HEALTH):
            return
        if not getattr(r.local, "attempt", False):
            return  # only the checkpoint attempt's COMMIT, never a deferral marker
        taken = threading.Event()

        def hold() -> None:
            with library._mutex:
                holding.set()
                taken.set()
                time.sleep(1.5)
                holding.clear()

        holder = threading.Thread(target=hold, name="r1-tpost-o8", daemon=True)
        holders.append(holder)
        holder.start()
        assert taken.wait(15)

    r.seam.on_commit = on_commit
    r.service.start()
    # TI-01: wait for the second stall (60 s budget), not a fixed window.
    until(
        lambda: len([w for w in post_records(library) if w["outcome"] == "stalled"]) >= 2,
        "two stalls",
        60,
    )
    armed["on"] = False
    r.seam.on_commit = None
    for holder in holders:
        holder.join(5)
    records, lines = post_records(library), post_warnings(caplog)
    assert_no_ids(r, records, lines)
    stalled = [record for record in records if record["outcome"] == "stalled"]
    assert len(stalled) >= 2 and len(lines) == len(stalled), (records, len(lines))
    assert {record["point"] for record in records} == {"commit"}
    created = [line.created for line in lines]
    assert all(b - a >= 2.9 for a, b in zip(created, created[1:], strict=False)), created
    assert r.sid in library._sql_fenced
    # I5 (p8 check, 22.6.10): the residual fence refuses the public health read at its entry.
    with pytest.raises(StateConflict) as refused:
        library.capture_health(r.sid)
    assert refused.value.args == ("SESSION_OPERATION_IN_PROGRESS",)  # 22.6.10


def test_tpost_o10_a_forced_health_call_has_no_bound_and_no_record(
    rig: Any, caplog: pytest.LogCaptureFixture
) -> None:
    """DEF-TPOST-OBS O10: _health_call(force=True) opens no bound, so a 0.3 s holder at
    its COMMIT return is waited for without a record."""
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    r = rig(("mic",))
    r.service.start()
    r.service.pause(timeout=DRAIN_BUDGET)
    library = r.library
    me = threading.current_thread().name
    fired: list[str] = []

    def hook() -> None:
        fired.append(threading.current_thread().name)
        taken = threading.Event()

        def hold() -> None:
            with library._mutex:
                taken.set()
                time.sleep(0.3)

        threading.Thread(target=hold, name="r1-tpost-o10", daemon=True).start()
        assert taken.wait(15)

    r.after_commit = hook
    r.service._health_call(
        library.defer_capture_health,
        r.sid,
        r.run,
        expected_health_version=r.service._health_version,
        force=True,
    )
    assert fired == [me]
    records, lines = post_records(library), post_warnings(caplog)
    assert_no_ids(r, records, lines)
    assert records == [] and lines == []


# === D: the G-P08b boundary =================================================================


def test_a_b1_resolution_runs_on_the_health_thread(rig: Any) -> None:
    """R1-D1 (MD1): consumer health SQL 0."""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    connection = sqlite3.connect(r.library.db_path, timeout=1, isolation_level=None)
    try:
        connection.execute("BEGIN EXCLUSIVE")
        until(lambda: r.run in r.service._write_deferred_runs, "deferred under the lock")
    finally:
        connection.rollback()
        connection.close()
    until(lambda: r.run not in r.service._write_deferred_runs, "resolved")
    names = {w for _, w, n, o in r.log if n == "resolve_capture_health_deferral" and o == "ok"}
    assert names and all(w.startswith(HEALTH) for w in names)
    assert not any(w.startswith("recoryn-writer-") for _, w, _, _ in r.log)
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"


def test_a_drain_resolution_runs_after_the_health_thread_ended(rig: Any) -> None:
    """R1-D2: B3 on the control thread after the health thread's join (I6)."""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    r.service._next_resolve_attempt = float("inf")
    r.faults["checkpoint_capture_health"] = [
        ("always", library_module._HealthDeferred("HEALTH_WRITE_DEFERRED"))
    ]
    until(lambda: r.run in r.service._write_deferred_runs, "deferred")
    r.faults["checkpoint_capture_health"] = []
    thread = health_thread(r.service) or r.service._thread
    seen: list[bool] = []
    r.patch.setattr(
        r.library,
        "resolve_capture_health_deferral",
        (lambda real: lambda *a, **k: (seen.append(thread.is_alive()), real(*a, **k))[1])(
            r.library.resolve_capture_health_deferral
        ),
    )
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"
    assert seen == [False]
    assert not thread.is_alive()
    assert health_thread(r.service) in (None, thread)
    assert SessionState  # noqa: B018 - imported for the module's typed checks


# === S: slow disk (the health COMMIT delayed inside the native COMMIT) =====================


def t_tol(capacity: int, tracks: int, chunk_frames: int) -> float:
    """Contract §7 (p9): the sealer back-pressure tolerance of one health COMMIT."""
    return math.ceil((capacity + 1) / tracks) * (chunk_frames / 48_000) + 256 / (100 * tracks)


S_ROWS = [
    pytest.param(0.0, 2, LATQ, 0.0, "seq", 6.0, id="R1-S1"),
    pytest.param(0.7, 2, LATQ, 0.0, "zero", 6.0, id="R1-S2"),
    pytest.param(1.5, 2, LATQ, 0.0, "zero", 6.0, id="R1-S3"),
    pytest.param(3.0, 2, LATQ, 0.0, "zero", 6.0, id="R1-S4"),
    pytest.param(3.0, 1, LATQ, 0.0, "zero", 6.0, id="R1-S5"),
    pytest.param(1.5, 1, LATQ, 0.0, "zero", 6.0, id="R1-S6"),
    pytest.param(0.7, 2, LATQ, 0.7, "zero", 6.0, id="R1-S7"),
    pytest.param(None, 2, LATQ, 0.0, "boundary", 8.0, id="R1-S8"),
    pytest.param(0.0, 2, LATQ, 2.0, "record", 6.0, id="R1-S9"),
    pytest.param(1.5, 2, DEFAULT_CHUNK, 0.0, "zero", 6.0, id="R1-S10"),
    pytest.param(1.5, 2, LATQ, 0.0, "duty", 17.0, id="R1-S11"),
    pytest.param(0.7, 2, LATQ, 0.7, "record", 6.0, id="R1-S12"),
]


@pytest.mark.parametrize(("delay", "tracks", "chunk", "sealer", "kind", "seconds"), S_ROWS)
def test_a_slow_health_commit_never_refuses_pcm(
    rig: Any,
    request: pytest.FixtureRequest,
    delay: float | None,
    tracks: int,
    chunk: int,
    sealer: float,
    kind: str,
    seconds: float,
) -> None:
    """R1-S1..S12 (SLOW-4; MT1, MK1, MK2). Every health COMMIT of the capture is delayed
    (S8: one, by T_tol(C) + 0.7 s); the producer runs in real time and counts refusals.
    The real-time thresholds hold only with STRICT_TIMING (local HEAVY, PB-R1P-02)."""
    r = rig(("mic", "system")[:tracks], chunk_frames=chunk, max_blocks=256)
    deferrals: list[float] = []
    real_defer = r.service._defer_health

    def defer(*args: Any, **kwargs: Any) -> Any:
        deferrals.append(time.monotonic())
        return real_defer(*args, **kwargs)

    r.patch.setattr(r.service, "_defer_health", defer)
    r.seam.sealer_delay = sealer
    if kind == "boundary":
        r.service.start()
        # seq-top (AD-41): DEF-G15-R3 sizes the FIFO per recording; before it, a constant.
        capacity = getattr(r.service, "seal_capacity", None) or recording_module.SEAL_CAPACITY
        r.seam.delays = [t_tol(capacity, tracks, chunk) + 0.7]
        seconds = max(seconds, r.seam.delays[0] + 2.0)  # the boundary falls inside the window
    else:
        assert delay is not None
        r.seam.delay = delay
        r.service.start()
    began = time.monotonic()
    rejected = r.produce(seconds)
    ended = time.monotonic()
    seq = (r.service._persisted_checkpoint or {}).get("checkpoint_seq", 0)
    commits = [c for c in r.seam.commits if c[1] >= began]
    starts = r.health_attempts(began, ended)
    r.seam.delay, r.seam.delays, r.seam.sealer_delay = 0.0, [], 0.0
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"
    r.common()
    duty = None
    if len(starts) >= 2:
        # R2R-04: the window is whole cycles [start_1, start_n), attempt starts.
        first, last = starts[0], starts[-1]
        busy = sum(max(0.0, min(end, last) - max(start, first)) for _, start, end in commits)
        duty = round(busy / (last - first), 3)
    # Characteristics of every S row (junit user properties), asserted or not.
    for name, value in (
        ("r1_strict_timing", STRICT_TIMING),
        ("r1_rejected", rejected),
        ("r1_checkpoint_seq", seq),
        ("r1_attempt_starts", len(starts)),
        ("r1_duty", duty),
        ("r1_deferrals_s", [round(at - began, 3) for at in deferrals if at >= began]),
    ):
        request.node.user_properties.append((name, value))
    if not STRICT_TIMING:
        return
    if kind in ("seq", "zero"):
        assert rejected == 0
    if kind == "seq":
        assert seq >= 4
    if kind == "duty":
        assert len(starts) >= 4, starts  # n >= 4: three whole cycles
        assert duty is not None and duty <= 0.4, duty


# === L9, T1, T2: begin order and end paths =================================================


def test_the_health_thread_starts_after_a_slow_begin(rig: Any) -> None:
    """R1-L9 (MS2, I6): no health attempt and no health write before the begin returned."""
    r = rig(("mic",))
    r.seam.delays = [2.0]  # the run's first health COMMIT: the begin's
    r.service.start()
    returned = time.monotonic()
    r.feed(2)
    time.sleep(1.5)
    assert r.seam.commits and r.seam.commits[0][2] - r.seam.commits[0][1] >= 1.9
    assert r.seam.commits[0][2] <= returned
    early = [at for name, at in r.attempts if name.startswith(HEALTH) and at < returned]
    writes = [
        started
        for started, _, name, _ in r.log
        if name
        in ("checkpoint_capture_health", "defer_capture_health", "resolve_capture_health_deferral")
        and started < returned
    ]
    assert early == [] and writes == []
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"


def test_a_writer_error_ends_the_health_thread_before_another_attempt(
    rig: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    """R1-T1 (R2R-02 b; MJ1, MJ3): a sealer writer_error while the consumer is held alive
    for max(1, 2d) + 0.5 s; no health attempt starts after it, the health thread ends and
    join_writer() alone (no drain) returns. With STRICT_TIMING the health thread ends within
    0.5 s of the observed error and join_writer() returns within 5 s; the default run waits
    up to 15 s for its end and DRAIN_BUDGET for the join (DEF-G15-R1-FU-F4 r2, RF-03)."""
    r = rig(("mic",), chunk_frames=10 * FRAMES)
    r.start()
    r.wait_checkpoint()
    library = r.library
    marks: dict[str, float] = {}
    held, release = threading.Event(), threading.Event()
    real_append = ChunkWriter.append_batch
    real_register = library.register_chunk

    def append(self: ChunkWriter, blocks: Any) -> None:
        for block in blocks:  # DEF-WRITER-THROUGHPUT: the consumer appends batches; hold block 10
            if block.sequence == 10 and threading.current_thread().name.startswith(CONSUMER):
                held.set()
                assert release.wait(30)
            real_append(self, (block,))

    def register(capability: Any) -> Any:
        if threading.current_thread().name.startswith(SEALER) and "error" not in marks:
            marks["error"] = time.monotonic()  # before the raise: a conservative mark
            raise OSError("the sealer cannot register")
        return real_register(capability)

    monkeypatch.setattr(ChunkWriter, "append_batch", append)
    monkeypatch.setattr(library, "register_chunk", register)
    try:
        r.feed(9)  # sequences 2..10: the chunk 0..9 reaches the sealer; the consumer holds
        until(
            lambda: held.is_set() and r.service._writer_error is not None,
            "a sealer writer_error while the consumer is held",
        )
        observed = time.monotonic()
        until(lambda: health_threads() == [], "the health thread ended")
        ended_s = time.monotonic() - observed
        attempt = max((e - s for _, s, e in r.seam.commits), default=0.0)
        time.sleep(max(1.0, 2 * attempt) + 0.5)
        late = [at for name, at in r.attempts if name.startswith(HEALTH) and at > marks["error"]]
    finally:
        release.set()
    joiner = threading.Thread(target=r.service.join_writer)
    began = time.monotonic()
    joiner.start()
    joiner.join(DRAIN_BUDGET)
    joined_s = time.monotonic() - began
    request.node.user_properties.append(("r1_t1_ended_s", round(ended_s, 4)))
    request.node.user_properties.append(("r1_t1_joined_s", round(joined_s, 4)))
    assert not joiner.is_alive()
    assert late == []
    if STRICT_TIMING:
        assert ended_s <= 0.5 and joined_s <= 5.0, (ended_s, joined_s)


def test_a_deletion_close_ends_the_health_thread(rig: Any) -> None:
    """R1-T2 (MJ1): desktop.close's deletion branch only calls join_writer() (emulated:
    delete_session from another thread, then join_writer())."""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    outcome: list[Any] = []
    deleter = threading.Thread(target=lambda: outcome.append(r.library.delete_session(r.sid)))
    deleter.start()
    deleter.join(10)
    assert not deleter.is_alive() and outcome
    joiner = threading.Thread(target=r.service.join_writer)
    joiner.start()
    joiner.join(DRAIN_BUDGET)
    assert not joiner.is_alive() and health_threads() == []


# === F4, F6a, F11: W, consumer SQL and the attempt cap =====================================


F4_SECONDS = 6.0  # every repeat records at least this long (the exposure)
F4_CHECKPOINTS = 4  # persisted checkpoints each repeat reaches (an event)
F4_DEADLINE = 30.0  # real-time recording allowed to reach them


def _persisted_seq(r: Rig) -> int:
    return int((r.service._persisted_checkpoint or {}).get("checkpoint_seq", 0))


def test_normal_recording_has_no_root_caused_health_deferral(
    rig: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    """R1-F4 (R2R-04, MW1): five runs of at least 6 s; no health deferral caused by root.
    DEF-G15-R1-FU-F4: each run records on until 4 checkpoints persisted (an event, within
    30 s), so the count does not depend on how many attempts fit in 6 s on this runner (the
    gap is max(1 s, 2 x attempt)). '4 within the 6 s' is a real-time threshold: asserted only
    with STRICT_TIMING and recorded otherwise (PB-R1P-02, AD-29)."""
    for repeat in range(5):
        r = rig()
        library = r.library
        refusals: list[str] = []
        for name in ("_acquire_sql_root", "_acquire_post_commit_root"):
            real = getattr(library, name, None)
            if real is None:
                continue

            def wrapped(
                *args: Any,
                _real: Any = real,
                _name: str = name,
                _seen: list[str] = refusals,
                **kwargs: Any,
            ) -> Any:
                try:
                    return _real(*args, **kwargs)
                except library_module._HealthDeferred:
                    _seen.append(_name)
                    raise

            monkeypatch.setattr(library, name, wrapped)
        r.service.start()
        began = time.monotonic()
        r.produce(F4_SECONDS)
        in_window = _persisted_seq(r)
        while _persisted_seq(r) < F4_CHECKPOINTS and time.monotonic() - began < F4_DEADLINE:
            r.produce(0.25)
        seq = _persisted_seq(r)
        elapsed = round(time.monotonic() - began, 3)
        during = list(refusals)
        assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"
        r.common()
        request.node.user_properties.append(
            (f"r1_f4_repeat_{repeat}", {"seq_in_6s": in_window, "seq": seq, "elapsed_s": elapsed})
        )
        assert during == [], (repeat, during)
        assert seq >= F4_CHECKPOINTS, (repeat, seq, elapsed)
        if STRICT_TIMING:
            assert in_window >= F4_CHECKPOINTS, (repeat, in_window)


def test_the_consumer_writes_no_health_sql(rig: Any, request: pytest.FixtureRequest) -> None:
    """R1-F6a (I5 b; MT1, MI1, MF6a): no consumer health transaction, and every other consumer
    transaction is a U2 target replacement snapshot (Library._read_target_snapshot), each begun
    after a health attempt began (decision-ci-flake-r15-addendum: the I5(b) reading).
    write_fence may replace per block, so their count grows with the time a health attempt
    holds root; the bound "no more than the health attempts of the window" is asserted only
    with STRICT_TIMING (DEF-G15-R1-FU-F6A) and the counts are always recorded."""
    r = rig()
    targets: list[tuple[str, float, float]] = []  # (thread, began, ended) of each snapshot
    real_target = r.library._read_target_snapshot

    def target(*args: Any, **kwargs: Any) -> Any:
        started = time.monotonic()
        try:
            return real_target(*args, **kwargs)
        finally:
            targets.append((threading.current_thread().name, started, time.monotonic()))

    r.patch.setattr(r.library, "_read_target_snapshot", target)
    r.service.start()
    began = time.monotonic()
    r.produce(6.0)
    ended = time.monotonic()
    rows = [(name, health) for name, health, at in r.seam.transactions if began <= at < ended]
    attempts = [at for name, at in r.attempts if name.startswith(HEALTH) and began <= at < ended]
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"
    r.common()
    assert [name for name, health in rows if health and name.startswith(CONSUMER)] == []
    other = [name for name, health in rows if not health and name.startswith(CONSUMER)]
    replaced = [s for name, s, _ in targets if name.startswith(CONSUMER) and began <= s < ended]
    request.node.user_properties.append(
        ("r1_f6a_counts", [len(other), len(replaced), len(attempts)])
    )
    # G2: a consumer transaction outside every target snapshot of its own thread is another path.
    outside = [
        at
        for name, health, at in r.seam.transactions
        if not health
        and name.startswith(CONSUMER)
        and not any(t == name and s <= at <= e for t, s, e in targets)
    ]
    assert outside == [], outside
    # G3: a replacement needs a contended root; none before the first health attempt began.
    first = min((at for name, at in r.attempts if name.startswith(HEALTH)), default=math.inf)
    early = [s for name, s, _ in targets if name.startswith(CONSUMER) and s < first]
    assert early == [], (first, early)
    if STRICT_TIMING:
        assert len(other) <= len(attempts), (len(other), len(attempts))


class HeldRoot:
    """F11 seam (R2R-05): before each non-blocking root try of the attempting thread's first
    health bound, a helper owns the actual root for 40 ms (up to `holds` times). Every root
    acquisition of that bound is timed."""

    def __init__(self, library: Library, local: threading.local, holds: int = 6) -> None:
        self.real = library._mutex
        self.library, self.local, self.left = library, local, holds
        self.bound: Any = None
        self.waits: list[float] = []
        # FU-F4: (requested W wait, the bound's remaining budget then), T_post waits excluded
        self.requests: list[tuple[float, float]] = []

    def _owned(self) -> bool:
        inspect = getattr(self.real, "_is_owned", None)
        return bool(inspect()) if inspect is not None else bool(getattr(self.real, "owned", False))

    def acquire(self, blocking: bool = True, timeout: float = -1) -> bool:
        if not getattr(self.local, "attempt", False) or self._owned():
            return bool(self.real.acquire(blocking, timeout))
        bound = getattr(self.library._sql_bounds, "current", None)
        if bound is not None and self.bound is None:
            self.bound = bound
        if bound is None or bound is not self.bound:
            return bool(self.real.acquire(blocking, timeout))
        if not blocking and self.left > 0:
            self.left -= 1
            taken = threading.Event()

            def hold() -> None:
                with self.real:
                    taken.set()
                    time.sleep(0.04)

            threading.Thread(target=hold, name="r1-f11", daemon=True).start()
            assert taken.wait(15)
        budget = getattr(bound, "root_budget", None)
        returned = getattr(self.library, "_sql_commit_returned", None)
        if blocking and timeout is not None and timeout >= 0 and budget is not None:
            if returned is None or not returned():
                self.requests.append((timeout, budget - bound.root_waited))
        started = time.monotonic()
        try:
            return bool(self.real.acquire(blocking, timeout))
        finally:
            self.waits.append(time.monotonic() - started)

    def release(self) -> None:
        self.real.release()

    def __enter__(self) -> HeldRoot:
        self.acquire()
        return self

    def __exit__(self, *exc: Any) -> None:
        self.release()

    def __getattr__(self, name: str) -> Any:
        return getattr(self.real, name)


def test_repeated_root_holders_stay_within_the_bound_cap(
    rig: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    """R1-F11 (R2R-05, MW3): with a 40 ms holder before each root try (up to six), one
    health bound waits for root at most W_cap + 50 ms in all; it ends in success or
    _HealthDeferred. FU-F4 (decisions-r1): the default run asserts the cap structurally - no
    root wait the bound requests exceeds its remaining budget then; the 50 ms sum bound is
    STRICT_TIMING only."""
    r = rig(("mic",))
    r.start()
    r.wait_checkpoint()
    seam = HeldRoot(r.library, r.local)
    monkeypatch.setattr(r.library, "_mutex", seam)
    until(lambda: seam.bound is not None, "an attempt's health bound met the holder")
    bound = seam.bound
    until(lambda: getattr(bound, "frames", None) is not None, "bound")
    # FU-F4: the attempt of that bound has ended (an event; later bounds pass through)
    detected = time.monotonic()
    until(
        lambda: any(at >= detected for name, at in r.ends if name.startswith((HEALTH, CONSUMER))),
        "the attempt of that bound ended",
    )
    cap = getattr(library_module, "_HEALTH_ROOT_BUDGET", 0.15)
    request.node.user_properties.append(
        ("r1_f11", {"waits_s": [round(w, 4) for w in seam.waits], "requests": seam.requests})
    )
    assert seam.left < 6, "the holder ran at least once"
    over = [(wait, left) for wait, left in seam.requests if wait > left + 1e-9]
    assert over == [], over  # no requested wait beyond the remaining budget (structural cap)
    if STRICT_TIMING:
        assert sum(seam.waits) <= cap + 0.05, seam.waits
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"


# === O, A: control under management writes, submit latency, persisted order ================


def _blocks(service: RecordingService, sequence: int) -> list[PCMBlock]:
    return [
        PCMBlock(
            service.session_id,
            track,
            service.epochs[track],
            sequence,
            FMT,
            FRAMES,
            bytes([sequence % 251, index + 7]) * FRAMES,
            sequence * 10_000_000,
            sequence * 10_000_000,
            sequence * FRAMES,
        )
        for index, track in enumerate(service.formats)
    ]


def test_control_operations_under_management_writes_finish(rig: Any) -> None:
    """R1-O1 (MT3): start/pause/resume/stop five times (20 operations) while another thread
    writes other sessions, every health COMMIT 0.3 s; all within the watchdog
    (DRAIN_BUDGET + 60 s). The management writes are session creations plus the app's
    history audit: a deletion would change the journal and, without the app's audit
    cadence, refuse the next start()."""
    r = rig(("mic",))
    library = r.library
    r.seam.delay = 0.3
    done, errors = threading.Event(), []
    services: list[RecordingService] = []

    def manage() -> None:
        index = 0
        while not done.is_set():
            sid = f"mgmt-{index}"
            index += 1
            try:
                library.create_session(sid)
                library.verify_deletion_history()
            except Exception as error:  # every refusal is a finding
                errors.append(repr(error))

    def cycles() -> None:
        try:
            run_cycles()
        except BaseException as error:  # reported by the assertion, not the excepthook
            errors.append(repr(error))

    def run_cycles() -> None:
        sequence = 0
        for cycle in range(5):
            service = (
                r.service
                if cycle == 0
                else RecordingService(library, {"mic": FMT}, chunk_frames=10**8, max_blocks=4096)
            )
            services.append(service)
            service.start()
            for block in _blocks(service, sequence):
                assert service.submit(block)
            sequence += 1
            service.pause(timeout=DRAIN_BUDGET)
            service.resume()
            for block in _blocks(service, sequence):
                assert service.submit(block)
            sequence += 1
            assert service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"

    manager = threading.Thread(target=manage, name="r1-o1-management")
    runner = threading.Thread(target=cycles, name="r1-o1-control")
    manager.start()
    runner.start()
    runner.join(DRAIN_BUDGET + 60)
    finished = not runner.is_alive()
    done.set()
    manager.join(30)
    r.seam.delay = 0.0
    for service in services[1:]:
        service.join_writer()
    assert finished and not manager.is_alive()
    assert len(services) == 5 and errors == []


def test_a_slow_health_commit_never_delays_submit(rig: Any, request: pytest.FixtureRequest) -> None:
    """R1-O2 (R2R-04, MO2): a health COMMIT never delays submit. FU-F4 (decisions-r1): the
    default run asserts it structurally - while a health COMMIT is held (not finished), 100
    submits complete and are accepted; with STRICT_TIMING also submit p99 with 1.5 s health
    COMMITs <= the same PC's no-delay p99 + 20 ms (the no-delay phase is the reference)."""
    r = rig()
    r.service.start()
    reference: list[float] = []
    slow: list[float] = []
    r.produce(3.0, reference)
    r.hold = threading.Event()
    r.holding.clear()
    until(lambda: r.holding.is_set(), "a health COMMIT held")
    commits = len(r.seam.commits)
    fed = threading.Event()

    def feed() -> None:
        r.feed(100)
        fed.set()

    feeder = threading.Thread(target=feed, name="r1-o2-feeder")
    feeder.start()
    finished = fed.wait(15)  # a wait budget: nothing should block submit meanwhile
    held = len(r.seam.commits) == commits  # the held COMMIT had not finished meanwhile
    r.hold.set()
    r.hold = None
    feeder.join(15)
    r.seam.delay = 1.5
    r.produce(6.0, slow)
    r.seam.delay = 0.0
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"
    r.common()

    def p99(values: list[float]) -> float:
        return sorted(values)[max(0, math.ceil(0.99 * len(values)) - 1)]

    request.node.user_properties.append(
        ("r1_o2_p99_ms", [round(p99(reference) * 1000, 3), round(p99(slow) * 1000, 3)])
    )
    assert finished and held, (finished, held)
    if STRICT_TIMING:
        assert p99(slow) <= p99(reference) + 0.020, (p99(reference), p99(slow))


def test_each_persisted_checkpoint_moves_forward(rig: Any) -> None:
    """R1-A1 (MA1): at every health COMMIT (0.7 s each, 6 s) the persisted run's
    checkpoint_seq and health_version rise strictly when it changed, each track's
    accepted_frames never falls and never exceeds the test's accepted total then."""
    r = rig()
    rows: list[tuple[int, int, dict[str, Any], dict[str, int]]] = []

    def read() -> None:
        connection = sqlite3.connect(r.library.db_path.as_uri() + "?mode=ro", uri=True, timeout=5)
        try:
            row = connection.execute(
                "SELECT health_version, checkpoint_seq, payload FROM capture_health_runs "
                "WHERE session_id=? AND capture_run_id=?",
                (r.sid, r.service._capture_run_id),
            ).fetchone()
        finally:
            connection.close()
        if row is not None:
            # One block per track may be inside submit() as the snapshot is taken.
            bound = {track: (len(data) + 1) * FRAMES for track, data in r.accepted.items()}
            rows.append((row[0], row[1], json.loads(row[2]), bound))

    r.seam.delay = 0.7
    r.seam.on_commit = read  # from the begin's COMMIT on (MA1 reuses its seq)
    r.service.start()
    r.produce(6.0)
    r.seam.on_commit = None
    r.seam.delay = 0.0
    assert r.service.stop(timeout=DRAIN_BUDGET)["state"] == "FINALIZED"
    r.common()
    changed = [row for index, row in enumerate(rows) if index == 0 or row[0] != rows[index - 1][0]]
    assert len(changed) >= 2, rows
    for before, after in zip(changed, changed[1:], strict=False):
        assert after[0] > before[0] and after[1] > before[1], (before[:2], after[:2])
        for track, value in after[2]["tracks"].items():
            assert value["accepted_frames"] >= before[2]["tracks"][track]["accepted_frames"]
    for _, _, payload, bound in changed:
        for track, value in payload["tracks"].items():
            assert value["accepted_frames"] <= bound[track], (track, value, bound)
