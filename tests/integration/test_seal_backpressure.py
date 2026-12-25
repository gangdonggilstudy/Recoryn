"""DEF-G15-R3: sealer back-pressure — conservation (R3-C), the pre-loss notice (H2), the seal
FIFO capacity F and the desktop's automatic stop retry (R3F-3).

Rows and hand expectations: build/def-g15-r3/case-space.md (sealed) with its addendum r1, and
docs/testing/g15-seal-mutex-cases.md section 19. Delays are injected only into the sealer
thread's real SQLite WRITE commits (a Connection factory) or at a registration barrier before
Library.register_chunk. Synthetic PCM and temporary libraries; no device, model or network.
Hard verdicts are orders, counts and structure; seconds are lower bounds or records.
"""

from __future__ import annotations

import json
import math
import os
import re
import sqlite3
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

import recoryn.app.desktop as desktop_module
import recoryn.app.recording as recording_module
from recoryn.app.desktop import DesktopRecorder, TrackSelection
from recoryn.app.recording import RecordingError, RecordingService
from recoryn.app.status import track_health_lines
from recoryn.domain import AudioFormat, PCMBlock, SessionState
from recoryn.storage import ChunkWriter, Library

pytestmark = pytest.mark.integration

FMT = AudioFormat(48_000, 1)
FRAMES = 480  # 10 ms blocks, 100 per second per track
DEFAULT_CHUNK = 96_000  # the desktop default: 2 s
LATQ_CHUNK = 48_000  # 1 s
SMALL_CHUNK = 4_800  # 0.1 s: C reaches the upper bound 32 within seconds
QUEUE_BLOCKS = 256  # the default capture queue
TRACKS2 = ("mic", "system")
C_DEFAULT2 = 10  # hand values (SD-13): ceil(10 s x sum(rate / chunk)) in [5, 32]
C_SMALL1 = 32
STAGE1 = re.compile(
    r"^저장 지연 · 봉인 대기 오디오 약 \d+초 · 계속되면 오디오가 유실될 수 있습니다$"
)
STAGE2 = "저장 지연 · 오디오 큐 대기 중 · 곧 오디오가 유실될 수 있습니다"
STOPPING = re.compile(r"^정지 중 · 봉인 대기 \d+개 · 최대 \d+초 남음$")
LOSS_LINE = re.compile(r"^(mic|system): .* · 확인된 앱 큐 유실 [1-9]\d* frame")


def hand_capacity(rates: list[int], chunk_frames: int) -> int:
    value = math.ceil(Fraction(10) * sum(Fraction(rate, chunk_frames) for rate in rates))
    return min(32, max(5, value))


def t_tol(capacity: int, tracks: int, chunk_frames: int) -> float:
    """Addendum r1 A1: one chunk is in flight, the (C+2)-th since the stall blocks the
    hand-off, then the capture queue (256 blocks at 100 K per second) fills."""
    chunk_seconds = chunk_frames / 48_000
    return (math.ceil((capacity + 2) / tracks) - 1) * chunk_seconds + QUEUE_BLOCKS / (100 * tracks)


STALL_OVER = t_tol(C_DEFAULT2, 2, DEFAULT_CHUNK) + 1.5  # 12.78 s (P1 drive)


def block(track: str, epoch: str, index: int, session: str = "rec", rate: int = 48_000) -> PCMBlock:
    stamp = 1_000_000 + index * 10_000_000
    frames = rate // 100  # 10 ms
    return PCMBlock(
        session,
        track,
        epoch,
        index,
        AudioFormat(rate, 1),
        frames,
        bytes([10 + index % 200, 0]) * frames,
        stamp,
        stamp,
        device_frame_position=index * frames,
    )


def capacity_of(service: RecordingService) -> int | None:
    """This recording's FIFO capacity: the public value, or BASE's module constant."""
    value = getattr(service, "seal_capacity", None)
    return value if value is not None else getattr(recording_module, "SEAL_CAPACITY", None)


def wait_for(predicate: Callable[[], bool], seconds: float = 20, label: str = "") -> None:
    deadline = time.monotonic() + seconds
    while not predicate():
        assert time.monotonic() < deadline, f"condition not reached: {label}"
        time.sleep(0.005)


# --- injection -------------------------------------------------------------------------

_PLAN: dict[str, SealerCommits] = {}


class SealerCommits:
    """Delays or holds the sealer thread's real SQLite WRITE commits only.

    A commit is a write when the connection's total_changes moved since its last commit, so
    read-only transactions pass undelayed. ``others`` holds one named non-sealer thread's
    next write commit (R3F-3e's unrelated management write). Product threads never assert
    here; a hold that is never released ends after a bound and the test owns the verdict.
    """

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.delay = 0.0
        self.first_stall = 0.0
        self.hold: threading.Event | None = None
        self.hold_after: threading.Event | None = None
        self.writes = 0
        self.first_at: float | None = None
        self.first_done: float | None = None
        self.entered = threading.Event()
        self.others: dict[str, tuple[threading.Event, threading.Event]] = {}
        self.times: list[tuple[float, float]] = []  # (entry, release) of each sealer write
        self.handoff: HandOffWatch | None = None

    def blocked(self) -> bool:
        return self.handoff is not None and self.handoff.blocked()

    def on_write_commit(self) -> None:
        name = threading.current_thread().name
        other = self.others.pop(name, None)
        if other is not None:
            other[0].set()
            other[1].wait(60)
            return
        if not name.startswith("recoryn-sealer-"):
            return
        entry = time.monotonic()
        with self.lock:
            self.writes += 1
            index = self.writes
            if index == 1:
                self.first_at = entry
        self.entered.set()
        if index == 1 and self.first_stall:
            time.sleep(self.first_stall)
        if self.delay:
            time.sleep(self.delay)
        gate = self.hold_after if index > 1 and self.hold_after is not None else self.hold
        if gate is not None:
            gate.wait(120)
        done = time.monotonic()
        if index == 1:
            self.first_done = done
        with self.lock:
            self.times.append((entry, done))

    def release(self) -> None:
        for gate in (self.hold, self.hold_after):
            if gate is not None:
                gate.set()
        for _, release in list(self.others.values()):
            release.set()


class _PlannedConnection(sqlite3.Connection):
    def commit(self) -> None:
        plan = _PLAN.get("plan")
        if (
            plan is not None
            and self.in_transaction
            and self.total_changes != getattr(self, "_r3_seen", 0)
        ):
            plan.on_write_commit()
        super().commit()
        self._r3_seen = self.total_changes


class HandOffWatch:
    """Is the consumer inside RecordingService._hand_off, i.e. waiting on a full seal FIFO?

    Addendum r2 B5: a rejection while the consumer has waited there for 1 s or more is a
    sealer back-pressure loss (what C and H2 are about); any other rejection is the
    consumer's own per-block disk latency (g15 section 17), counted but not attributed."""

    def __init__(self, patch: pytest.MonkeyPatch) -> None:
        self.since: float | None = None
        real = RecordingService._hand_off
        watch = self

        def hand_off(service: RecordingService, seals: Any, writer: Any) -> None:
            watch.since = time.monotonic()
            try:
                real(service, seals, writer)
            finally:
                watch.since = None

        patch.setattr(RecordingService, "_hand_off", hand_off)

    def blocked(self) -> bool:
        since = self.since
        # An empty capture queue needs 256 / (100 K) >= 1.28 s to fill; a loss sooner into
        # the wait found it already loaded by the consumer's own latency.
        return since is not None and time.monotonic() - since >= 1.0


def install(patch: pytest.MonkeyPatch) -> tuple[SealerCommits, list[str]]:
    plan = SealerCommits()
    real = sqlite3.connect

    def connect(*args: Any, **kwargs: Any) -> sqlite3.Connection:
        kwargs.setdefault("factory", _PlannedConnection)
        return real(*args, **kwargs)

    patch.setattr(sqlite3, "connect", connect)
    patch.setitem(_PLAN, "plan", plan)
    errors: list[str] = []

    def hook(args: threading.ExceptHookArgs) -> None:
        name = args.thread.name if args.thread is not None else "?"
        errors.append(f"{name}: {args.exc_type.__name__}: {args.exc_value}")

    patch.setattr(threading, "excepthook", hook)
    plan.handoff = HandOffWatch(patch)
    return plan, errors


class RegisterBarrier:
    """Holds the sealer's first registration before Library.register_chunk (no D held)."""

    def __init__(self, patch: pytest.MonkeyPatch, *, fail: bool = False) -> None:
        self.entered, self.release = threading.Event(), threading.Event()
        self.calls = self.returned = 0
        real = Library.register_chunk
        barrier = self

        def register(library: Library, capability: Any, *args: Any, **kwargs: Any) -> Any:
            sealer = threading.current_thread().name.startswith("recoryn-sealer-")
            if sealer:
                barrier.calls += 1
                if barrier.calls == 1:
                    barrier.entered.set()
                    barrier.release.wait(120)
                    if fail:
                        raise OSError("H2-8 injected registration failure")
            result = real(library, capability, *args, **kwargs)
            if sealer:
                barrier.returned += 1
            return result

        patch.setattr(Library, "register_chunk", register)


class EventHold:
    """Addendum r9 F1/F2: hold the sealer's write commits until a back-pressure loss was seen
    1 s ago and, with ``planned``, at least ``planned`` s after the first held write; at most
    ``cap`` s. Afterwards the input goes on 3 s. A slow consumer only makes the hold longer:
    the loss is awaited, not assumed to come within a planned time."""

    def __init__(self, planned: float = 0.0, cap: float = 120.0) -> None:
        self.gate = threading.Event()
        self.planned, self.cap = planned, cap
        self.pressure_at: float | None = None
        self.released_at: float | None = None

    def setup(self, plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.hold = self.gate

    def tick(self, plan: SealerCommits, run: Run, index: int, now: float) -> None:
        moment = time.monotonic()
        if run.first_pressure is not None and self.pressure_at is None:
            self.pressure_at = moment
        if self.gate.is_set() or plan.first_at is None:
            return
        held = moment - plan.first_at
        seen = self.pressure_at is not None and moment - self.pressure_at >= 1.0
        if held >= self.cap or (held >= self.planned and seen):
            self.released_at = moment
            self.gate.set()

    def extend(self, plan: SealerCommits, run: Run) -> bool:
        return self.released_at is None or time.monotonic() - self.released_at < 3.0


class NoticeHold(EventHold):
    """DEF-G15-R3-FU-FLAKE FU-2/FU-3 (post-1 P-1): hold the sealer's write commits at least
    ``planned`` s after the first held write and until 1 s after some track handed ``chunks``
    chunks to the sealer path (the stage 1 premise: the waiting audio is the largest track's;
    counted at RecordingService._hand_off, never read from the notice state, post-2 P-2); at
    most ``cap`` s. Afterwards the input goes on ``after`` s. A slow consumer fills the chunks
    later and only makes the hold longer; a product without the notice is released on its
    premise and still shows none."""

    def __init__(
        self, planned: float = 0.0, chunks: int = 1, after: float = 3.0, cap: float = 120.0
    ) -> None:
        super().__init__(planned, cap)
        self.chunks, self.after = chunks, after
        self.handed: dict[str, int] = {}
        self.premise_at: float | None = None

    def setup(self, plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.hold = self.gate
        real = RecordingService._hand_off  # HandOffWatch's wrapper (install() ran first)
        handed = self.handed

        def hand_off(service: RecordingService, seals: Any, writer: Any) -> None:
            real(service, seals, writer)
            handed[writer.track_id] = handed.get(writer.track_id, 0) + 1

        patch.setattr(RecordingService, "_hand_off", hand_off)

    def tick(self, plan: SealerCommits, run: Run, index: int, now: float) -> None:
        moment = time.monotonic()
        counts = list(self.handed.values())  # one copy: the consumer thread may add a track
        if self.premise_at is None and max(counts, default=0) >= self.chunks:
            self.premise_at = moment
        if self.gate.is_set() or plan.first_at is None:
            return
        held = moment - plan.first_at
        premise = self.premise_at is not None and moment - self.premise_at >= 1.0
        if held >= self.cap or (held >= self.planned and premise):
            self.released_at = moment
            self.gate.set()

    def extend(self, plan: SealerCommits, run: Run) -> bool:
        return self.released_at is None or time.monotonic() - self.released_at < self.after


def room(service: RecordingService, limit: int = 192, seconds: float = 60.0) -> None:
    """FU-1: wait until the capture queue has room (the consumer's own pace, on any host)."""
    assert service._queue is not None
    deadline = time.monotonic() + seconds
    while service._queue.snapshot()["queued_blocks"] >= limit:
        assert time.monotonic() < deadline, "the consumer never made room"
        time.sleep(0.002)


def drained(service: RecordingService, seconds: float = 60.0) -> None:
    """FU-5: wait until the consumer has taken every queued block."""
    queue = service._queue
    assert queue is not None
    wait_for(lambda: queue.snapshot()["queued_blocks"] == 0, seconds, "the consumer caught up")


# --- runs ------------------------------------------------------------------------------


@dataclass
class Run:
    tracks: tuple[str, ...]
    produced: dict[str, int] = field(default_factory=dict)
    rejected: dict[str, list[int]] = field(default_factory=dict)
    first_reject: float | None = None
    pressure: dict[str, list[int]] = field(default_factory=dict)
    first_pressure: float | None = None
    stall_planned: float | None = None
    stall_start: float | None = None
    stall_end: float | None = None
    samples: list[tuple[float, dict[str, Any]]] = field(default_factory=list)
    examples: list[tuple[float, list[str], int]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    storage_failed: bool | None = None
    health_status: str | None = None
    memory_dropped: dict[str, int] = field(default_factory=dict)
    persisted: dict[str, Any] = field(default_factory=dict)
    stored: dict[str, int] = field(default_factory=dict)
    capacity: int | None = None
    result: dict[str, Any] | None = None
    stop_seconds: float | None = None
    stop_attempts: int = 0
    stop_error: str | None = None
    stop_lines: list[list[str]] = field(default_factory=list)
    finalized: int = 0
    frames: int = FRAMES  # per block (rate / 100)
    sealer_writes: list[list[float]] = field(default_factory=list)

    def rejections(self) -> int:
        return sum(len(value) for value in self.rejected.values())

    def pressures(self) -> int:
        return sum(len(value) for value in self.pressure.values())

    def levels(self) -> list[tuple[float, Any]]:
        return [(at, backlog.get("level")) for at, backlog in self.samples]

    def transitions(self) -> list[list[Any]]:
        """Each level change: [t, level, waiting audio s, waiting chunks, in flight]."""
        out: list[list[Any]] = []
        for at, backlog in self.samples:
            if not out or out[-1][1] != backlog.get("level"):
                out.append(
                    [
                        round(at, 2),
                        backlog.get("level"),
                        backlog.get("waiting_audio_s"),
                        backlog.get("seal_waiting"),
                        backlog.get("seal_in_flight"),
                    ]
                )
        return out[:40]

    def record(self, label: str, **extra: Any) -> None:
        print(
            f"R3-MEASURE {label} "
            + json.dumps(
                {
                    "capacity": self.capacity,
                    "rejections": self.rejections(),
                    "first_reject_s": self.first_reject,
                    "pressure_rejections": self.pressures(),
                    "first_pressure_s": self.first_pressure,
                    "stall_planned_s": self.stall_planned,
                    "stall_start_s": self.stall_start,
                    "stall_end_s": self.stall_end,
                    "first_level1_s": next((t for t, v in self.levels() if v in (1, 2)), None),
                    "first_level2_s": next((t for t, v in self.levels() if v == 2), None),
                    "max_waiting_audio_s": max(
                        (b.get("waiting_audio_s") or 0 for _, b in self.samples), default=None
                    ),
                    "stop_seconds": self.stop_seconds,
                    "stop_attempts": self.stop_attempts,
                    "stop_error": self.stop_error,
                    # r2 O-2: consumer-latency rejections mark a contested run
                    "latency_rejections": self.rejections() - self.pressures(),
                    "sealer_writes": self.sealer_writes,
                    "transitions": self.transitions(),
                    **extra,
                },
                ensure_ascii=False,
            )
        )


def drive(
    run: Run,
    seconds: float,
    submit: Callable[[str, int], bool],
    snapshot: Callable[[], dict[str, Any]],
    begin: float,
    on_tick: Callable[[int, float], None] | None = None,
    blocked: Callable[[], bool] = lambda: False,
    extend: Callable[[], bool] | None = None,
    cap: float | None = None,
) -> None:
    """Realtime input: one 10 ms block per track per tick, a public snapshot per tick.

    Addendum r9 (r5): past ``seconds`` the input goes on while ``extend()`` holds, up to
    ``cap`` seconds, so a row waits for its event and not for a host-speed guess."""
    planned, limit = round(seconds * 100), round((cap or seconds) * 100)
    index = -1
    while True:
        index += 1
        if index >= planned and (extend is None or index >= limit or not extend()):
            break
        for track in run.tracks:
            accepted = submit(track, index)
            run.produced[track] = run.produced.get(track, 0) + 1
            if not accepted:
                run.rejected.setdefault(track, []).append(index)
                if run.first_reject is None:
                    run.first_reject = time.monotonic() - begin
                if blocked():
                    run.pressure.setdefault(track, []).append(index)
                    if run.first_pressure is None:
                        run.first_pressure = time.monotonic() - begin
        now = time.monotonic() - begin
        health = snapshot()
        backlog = health.get("storage_backlog")
        run.samples.append((now, dict(backlog) if isinstance(backlog, dict) else {}))
        if isinstance(backlog, dict) and backlog.get("level") in (1, 2):
            dropped = sum(value["dropped_frames"] for value in health["track_health"].values())
            kept = sum(1 for _, _, count in run.examples if (count > 0) == (dropped > 0))
            if kept < 200:  # notice lines before and after the first loss, 200 each
                run.examples.append((now, track_health_lines(health), dropped))
        if on_tick is not None:
            on_tick(index, now)
        delay = begin + (index + 1) * 0.01 - time.monotonic()
        if delay > 0:
            time.sleep(delay)


def collect(
    run: Run,
    library: Library,
    service: RecordingService,
    plan: SealerCommits,
    begin: float,
    errors: list[str],
) -> None:
    health = service.health_snapshot()
    run.storage_failed = health["storage_failed"]
    run.health_status = health["health_status"]
    run.memory_dropped = {
        track: health["track_health"][track]["dropped_frames"] for track in run.tracks
    }
    session = service.session_id
    run.persisted = library.capture_health(session)["epochs"][-1]["tracks"]
    catalog = library.chunks(session)
    run.stored = {
        track: sum(item.frame_count for item in catalog if item.track_id == track)
        for track in run.tracks
    }
    run.stall_start = None if plan.first_at is None else plan.first_at - begin
    run.stall_end = None if plan.first_done is None else plan.first_done - begin
    run.sealer_writes = [[round(a - begin, 2), round(b - begin, 2)] for a, b in plan.times][:60]
    run.errors = list(errors)


def record(
    root: Path,
    *,
    tracks: tuple[str, ...],
    chunk_frames: int,
    seconds: float,
    setup: Callable[[SealerCommits, pytest.MonkeyPatch], None] | None = None,
    on_tick: Callable[[SealerCommits, Run, int, float], None] | None = None,
    prepare: Callable[[SealerCommits, Run], None] | None = None,
    rate: int = 48_000,
    extend: Callable[[SealerCommits, Run], bool] | None = None,
    cap: float | None = None,
) -> Run:
    """RecordingService directly (the desktop's default queue, 10 ms blocks)."""
    run = Run(tracks, frames=rate // 100)
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        if setup is not None:
            setup(plan, patch)
        with Library(root) as library:
            service = RecordingService(
                library,
                dict.fromkeys(tracks, AudioFormat(rate, 1)),
                session_id="rec",
                chunk_frames=chunk_frames,
            )
            run.capacity = capacity_of(service)
            if prepare is not None:
                prepare(plan, run)
            begin = time.monotonic()
            try:
                service.start()
                epochs = service.epochs
                begin = time.monotonic()
                drive(
                    run,
                    seconds,
                    lambda track, index: service.submit(
                        block(track, epochs[track], index, rate=rate)
                    ),
                    service.health_snapshot,
                    begin,
                    None if on_tick is None else lambda i, now: on_tick(plan, run, i, now),
                    plan.blocked,
                    None if extend is None else lambda: extend(plan, run),
                    cap,
                )
                plan.release()
                started = time.monotonic()
                run.result = service.stop(timeout=300)
                run.stop_seconds = round(time.monotonic() - started, 3)
            finally:
                plan.release()
                service.join_writer()
            collect(run, library, service, plan, begin, errors)
    return run


def assert_common(run: Run) -> None:
    """Every produced frame is stored or a counted QUEUE_DROP (hand-counted per track)."""
    assert run.errors == []
    assert run.storage_failed is False
    for track in run.tracks:
        produced = run.produced[track] * run.frames
        rejected = run.rejected.get(track, [])
        dropped = len(rejected) * run.frames
        assert run.stored[track] + dropped == produced, track
        assert run.memory_dropped[track] == dropped, track
        health = run.persisted[track]
        assert health["accepted_frames"] + health["dropped_frames"] == produced, track
        if run.health_status == "OBSERVED":
            assert health["dropped_frames"] == dropped, track
        gaps = health["gaps"]
        assert all(gap["reason"] == "QUEUE_DROP" for gap in gaps)
        if health.get("detail_complete") is not False and not health.get("gap_detail_truncated"):
            covered = [
                sequence
                for gap in gaps
                for sequence in range(gap["first_sequence"], gap["last_sequence"] + 1)
            ]
            assert sorted(covered) == rejected, track  # the coordinates the test rejected
            assert all(
                gap["frame_count"]
                == (gap["last_sequence"] - gap["first_sequence"] + 1) * run.frames
                for gap in gaps
            )


_SHARED: dict[str, Any] = {}


def shared(name: str, factory: Callable[[], Run]) -> Run:
    """One run read by several rows; a broken run fails (not errors) each of them."""
    if name not in _SHARED:
        try:
            _SHARED[name] = factory()
        except Exception as error:
            _SHARED[name] = error
    value = _SHARED[name]
    if isinstance(value, Exception):
        raise AssertionError(f"shared run {name} failed: {value!r}") from value
    assert isinstance(value, Run)
    return value


STALL_SECONDS = {"stall-under": 30, "stall-over": 18}  # addendum r2 B1: the drain is observed


def stalled(factory: pytest.TempPathFactory, name: str) -> Run:
    """R3C-2a/2b (sealed): a first-write stall of T_tol(C) -/+ 1.5 s for this recording's C."""

    over = name == "stall-over"
    # Addendum r9 F1 (over) / FU-3 (under): event holds; under keeps its planned lower bound
    # and waits for the premise of H2-3's notice (three 2 s chunks handed on some track: 6 s >=
    # W1 5 s), then 18 s of input as on a fast host (30 - 12 s).
    hold = EventHold() if over else NoticeHold(chunks=3, after=18.0)

    def prepare(plan: SealerCommits, run: Run) -> None:
        assert run.capacity is not None
        offset = -1.5 if name == "stall-under" else 1.5
        run.stall_planned = t_tol(run.capacity, 2, DEFAULT_CHUNK) + offset
        # over: held past T_tol + 1.5 s until its loss was seen 1 s; under: held T_tol - 1.5 s
        # and until 1 s after the notice premise (FU-3)
        hold.planned = run.stall_planned
        plan.hold = hold.gate

    return shared(
        name,
        lambda: record(
            factory.mktemp(name) / "library",
            tracks=TRACKS2,
            chunk_frames=DEFAULT_CHUNK,
            seconds=STALL_SECONDS[name],
            setup=hold.setup,
            prepare=prepare,
            on_tick=hold.tick,
            extend=hold.extend,
            cap=150.0,
        ),
    )


# --- desktop ---------------------------------------------------------------------------


class PumpSource:
    """A fake CaptureSource: the test pumps blocks through the desktop's own callback."""

    def __init__(self) -> None:
        self.running = False
        self.identity: tuple[str, str, str] | None = None
        self.submit: Callable[[Any], bool] | None = None

    def start(
        self,
        session_id: str,
        track_id: str,
        epoch_id: str,
        submit: Callable[[Any], bool],
        on_health: Callable[[dict[str, Any]], None],
    ) -> AudioFormat:
        self.running = True
        self.identity = (session_id, track_id, epoch_id)
        self.submit = submit
        return FMT

    def stop(self, timeout: float = 5.0) -> None:
        self.running = False

    def emit(self, index: int) -> bool:
        assert self.identity is not None and self.submit is not None
        session, track, epoch = self.identity
        return self.submit(block(track, epoch, index, session=session))


class LineSampler(threading.Thread):
    """Status lines and public snapshots while a stop runs (another thread)."""

    def __init__(self, recording: RecordingService) -> None:
        super().__init__(name="r3-line-sampler", daemon=True)
        self.recording = recording
        self.halt = threading.Event()
        self.lines: list[list[str]] = []
        self.texts: list[str] = []

    def run(self) -> None:
        while not self.halt.is_set():
            try:
                health = self.recording.health_snapshot()
                self.lines.append(track_health_lines(health))
                self.texts.extend(strings(health))
            except Exception as error:
                self.lines.append([f"sampler error {error!r}"])
            self.halt.wait(0.05)

    def finish(self) -> None:
        self.halt.set()
        self.join(10)


def strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from strings(key)
            yield from strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from strings(item)


@dataclass
class Desk:
    recorder: DesktopRecorder
    library: Library
    sources: dict[str, PumpSource]
    plan: SealerCommits
    errors: list[str]
    run: Run
    begin: float = 0.0
    texts: list[str] = field(default_factory=list)

    @property
    def recording(self) -> RecordingService:
        assert self.recorder.recording is not None
        return self.recorder.recording

    def pump(self, seconds: float, on_tick: Callable[[int, float], None] | None = None) -> None:
        self.begin = time.monotonic()
        drive(
            self.run,
            seconds,
            lambda track, index: self.sources[track].emit(index),
            self.recording.health_snapshot,
            self.begin,
            on_tick,
            self.plan.blocked,
        )

    def stop(self) -> None:
        sampler = LineSampler(self.recording)
        sampler.start()
        self.run.result, self.run.stop_error = None, None
        started = time.monotonic()
        try:
            self.run.result = self.recorder.stop()
        except RecordingError as error:
            self.run.stop_error = str(error.args[0]) if error.args else repr(error)
        finally:
            self.run.stop_seconds = round(time.monotonic() - started, 3)
            sampler.finish()
            self.run.stop_lines = sampler.lines
            self.texts = sampler.texts

    def collect(self) -> None:
        collect(self.run, self.library, self.recording, self.plan, self.begin, self.errors)


@contextmanager
def desktop(
    root: Path,
    *,
    device: str = "dev",
    setup: Callable[[SealerCommits, pytest.MonkeyPatch], None] | None = None,
) -> Iterator[Desk]:
    run = Run(TRACKS2)
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        if setup is not None:
            setup(plan, patch)
        real_stop, real_finalize = RecordingService.stop, Library.finalize_session

        def stop(self: RecordingService, *args: Any, **kwargs: Any) -> Any:
            run.stop_attempts += 1
            return real_stop(self, *args, **kwargs)

        def finalize(self: Library, *args: Any, **kwargs: Any) -> Any:
            run.finalized += 1
            return real_finalize(self, *args, **kwargs)

        patch.setattr(RecordingService, "stop", stop)
        patch.setattr(Library, "finalize_session", finalize)
        sources = {track: PumpSource() for track in TRACKS2}
        by_device = {f"{device}-{track}": sources[track] for track in TRACKS2}
        library = Library(root)
        recorder = DesktopRecorder(library, lambda device_id, loopback: by_device[device_id])
        try:
            recorder.start(
                tuple(TrackSelection(t, f"{device}-{t}", t == "system", FMT) for t in TRACKS2)
            )
            desk = Desk(recorder, library, sources, plan, errors, run)
            run.capacity = capacity_of(desk.recording)
            yield desk
        finally:
            # Cleanup must not decide a row: drain without injected delay; BASE has no
            # automatic stop retry, so its close is repeated here (bounded).
            plan.release()
            plan.delay = plan.first_stall = 0.0
            try:
                for _ in range(12):
                    try:
                        recorder.close()
                        break
                    except RecordingError as error:
                        if error.args != ("WRITER_ACK_PENDING",):
                            raise
                else:
                    recorder.close()
            finally:
                library.close()


def desktop_sustained(factory: pytest.TempPathFactory) -> Run:
    """R3F-2/3/3c: two tracks, every sealer write 1.3 s, 24 s, then one desktop.stop()."""

    def make() -> Run:
        def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
            plan.delay = 1.3

        with desktop(factory.mktemp("sustained") / "library", setup=setup) as desk:
            desk.pump(24)
            desk.stop()
            desk.plan.release()
            if desk.run.stop_error is None:
                desk.collect()
        return desk.run

    return shared("desktop-sustained", make)


# --- R3-C: conservation under back-pressure ----------------------------------------------


def test_r3c_1a_rejections_while_the_sealer_is_held_are_counted(tmp_path: Path) -> None:
    hold = EventHold()  # addendum r9 F2: released 1 s after the first loss, at most 120 s

    run = record(
        tmp_path / "library",
        tracks=TRACKS2,
        chunk_frames=LATQ_CHUNK,
        seconds=20,
        setup=hold.setup,
        on_tick=hold.tick,
        extend=hold.extend,
        cap=150.0,
    )
    run.record("R3C-1a")
    assert run.pressures() > 0
    assert_common(run)


def test_r3c_1b_sustained_slow_writes_conserve_every_frame(tmp_path: Path) -> None:
    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.delay = 1.3

    run = record(
        tmp_path / "library", tracks=TRACKS2, chunk_frames=DEFAULT_CHUNK, seconds=30, setup=setup
    )
    run.record("R3C-1b")
    assert_common(run)
    assert run.capacity is not None
    if run.first_pressure is not None:
        assert run.first_pressure >= 0.8 * t_tol(run.capacity, 2, DEFAULT_CHUNK)


def test_r3c_2a_a_stall_below_tolerance_loses_nothing(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = stalled(tmp_path_factory, "stall-under")
    run.record("R3C-2a")
    assert run.pressures() == 0
    assert_common(run)


def test_r3c_2b_a_stall_above_tolerance_drops_late_and_counted(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = stalled(tmp_path_factory, "stall-over")
    run.record("R3C-2b")
    assert run.pressures() > 0 and run.capacity is not None
    assert run.first_pressure is not None and run.stall_start is not None
    assert run.first_pressure - run.stall_start >= 0.8 * t_tol(run.capacity, 2, DEFAULT_CHUNK)
    assert_common(run)


def test_r3c_3_latq_two_tracks_with_slow_writes_conserve(tmp_path: Path) -> None:
    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.delay = 0.7

    run = record(
        tmp_path / "library", tracks=TRACKS2, chunk_frames=LATQ_CHUNK, seconds=20, setup=setup
    )
    run.record("R3C-3")
    assert_common(run)


# --- H2: the pre-loss notice -------------------------------------------------------------


def test_h2_1_stage_one_precedes_the_first_loss(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = stalled(tmp_path_factory, "stall-over")
    assert run.first_pressure is not None
    # Stage one itself (not stage two) comes first, and before the consumer even starts to
    # wait on the FIFO, i.e. before the capture queue can begin to fill (addendum r3 C5).
    first = next((at for at, level in run.levels() if level == 1), None)
    waiting = next((at for at, b in run.samples if (b.get("handoff_wait_s") or 0) > 0), None)
    run.record(
        "H2-1",
        lead_s=None if first is None else round(run.first_pressure - first, 3),
        before_wait_s=None if first is None or waiting is None else round(waiting - first, 3),
    )
    assert first is not None and waiting is not None
    assert first < waiting < run.first_pressure


def test_h2_2_stage_two_precedes_the_first_loss(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = stalled(tmp_path_factory, "stall-over")
    assert run.first_pressure is not None
    first = next((at for at, level in run.levels() if level == 2), None)
    run.record("H2-2", lead_s=None if first is None else round(run.first_pressure - first, 3))
    assert first is not None and first < run.first_pressure


def test_h2_3_the_notice_clears_after_the_stall(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = stalled(tmp_path_factory, "stall-under")
    assert run.stall_end is not None
    end = run.stall_end
    levels = run.levels()
    # Addendum r5 F3 (PB-R3-01): the notice stays while the backlog drains and comes down 2 s
    # into an uninterrupted calm span (waiting audio < W1/2 = 2.5 s, no hand-off wait). The
    # reference is the start s of the calm span that runs up to the final level-0 run z;
    # every earlier, interrupted calm span must not have reached 0.
    after = [(at, b) for at, b in run.samples if at >= end]
    spans: list[list[float]] = []
    for at, backlog in after:
        calm = (backlog.get("waiting_audio_s") or 0) < 2.5 and backlog.get("handoff_wait_s") == 0
        if calm and spans and spans[-1][1] is None:
            continue
        if calm:
            spans.append([at, None])
        elif spans and spans[-1][1] is None:
            spans[-1][1] = at  # interrupted here
    zero = None
    for at, level in reversed(levels):
        if level != 0:
            break
        zero = at
    final = next((s for s in spans if zero is not None and s[0] <= zero and s[1] is None), None)
    run.record(
        "H2-3",
        calm_spans=[
            [round(a - end, 2), None if b is None else round(b - end, 2)] for a, b in spans
        ],
        cleared_after_calm_s=None if zero is None or final is None else round(zero - final[0], 3),
    )
    assert any(level in (1, 2) for at, level in levels if at < end)
    assert zero is not None and zero <= levels[-1][0] - 3.0, "the backlog never drained"
    assert final is not None, "no calm span leads into the final level 0"
    s = final[0]
    assert all(level == 1 for at, level in levels if s <= at <= s + 1.8)
    assert zero - s <= 2.5
    for start, stop in spans:
        if stop is not None:  # an interrupted calm span never reached 0 before it broke
            assert all(level != 0 for at, level in levels if start <= at < stop)
    assert run.pressures() == 0


def test_h2_4_safe_runs_never_warn(tmp_path: Path) -> None:
    quiet = record(tmp_path / "quiet", tracks=TRACKS2, chunk_frames=DEFAULT_CHUNK, seconds=12)

    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.delay = 0.3  # addendum r2 B2: S + the real seal cost stays below d / K = 1 s

    slow = record(
        tmp_path / "slow", tracks=TRACKS2, chunk_frames=DEFAULT_CHUNK, seconds=24, setup=setup
    )
    for label, run in (("H2-4a", quiet), ("H2-4b", slow)):
        run.record(label)
        assert run.samples and {level for _, level in run.levels()} == {0}, label
        assert_common(run)


@pytest.mark.parametrize(
    ("rate", "seconds"),
    [pytest.param(16_000, 20, id="H2-11-16k"), pytest.param(8_000, 30, id="H2-12-8k")],
)
def test_h2_11_12_low_rate_devices_never_warn_in_normal_recording(
    tmp_path: Path, rate: int, seconds: int
) -> None:
    """Addendum r5 F2 (PB-R3-04): 96,000-frame chunks last 6 s at 16 kHz and 12 s at 8 kHz;
    one chunk in flight is not a backlog, so stage 1 stays off without sealer delay (W1 =
    chunk + 2 s here). FU-4: the input goes on until a chunk was seen waiting, then 1 s."""
    chunk_s = 96_000 / rate
    seen: list[float] = []
    checked = [0]  # samples already looked at (extend runs every tick past the planned input)

    def extend(plan: SealerCommits, run: Run) -> bool:
        if not seen:
            fresh = run.samples[checked[0] :]
            checked[0] = len(run.samples)
            if any((b.get("waiting_audio_s") or 0) >= chunk_s - 0.1 for _, b in fresh):
                seen.append(time.monotonic())
        return not seen or time.monotonic() - seen[0] < 1.0

    run = record(
        tmp_path / "library",
        tracks=("mic",),
        chunk_frames=DEFAULT_CHUNK,
        seconds=seconds,
        rate=rate,
        extend=extend,
        cap=120.0,
    )
    run.record(f"H2-low-{rate}")
    assert run.samples and {level for _, level in run.levels()} == {0}
    assert max((b.get("waiting_audio_s") or 0) for _, b in run.samples) >= 96_000 / rate - 0.1
    assert_common(run)


def test_h2_13_a_low_rate_stall_still_warns_within_its_tolerance(tmp_path: Path) -> None:
    """Addendum r5 F2: a real 16 kHz stall (first write 15 s) warns within T_tol(C=5, K=1,
    d=6 s) = 38.56 s of the stall start: one chunk in flight plus one waiting is 12 s >= W1 8 s.
    FU-2: the stall is held at least 15 s and until 1 s after the second chunk was handed (the
    notice premise; at most 60 s)."""
    hold = NoticeHold(planned=15.0, chunks=2, after=3.0, cap=60.0)

    run = record(
        tmp_path / "library",
        tracks=("mic",),
        chunk_frames=DEFAULT_CHUNK,
        seconds=18,
        setup=hold.setup,
        on_tick=hold.tick,
        rate=16_000,
        extend=hold.extend,
        cap=150.0,
    )
    first = next((at for at, level in run.levels() if level in (1, 2)), None)
    assert run.stall_start is not None and run.capacity is not None
    run.record(
        "H2-13", warned_after_stall_s=None if first is None else round(first - run.stall_start, 3)
    )
    assert first is not None and run.stall_start <= first
    assert first - run.stall_start < t_tol(run.capacity, 1, DEFAULT_CHUNK * 3)  # d = 6 s
    assert run.pressures() == 0
    assert_common(run)


def test_h2_14_the_latch_comes_down_after_two_seconds_of_calm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Addendum r5 F2 (PB-R3-02, product fix 1): _Backlog driven with a fixed clock. 32 kHz,
    3 s chunks, W1 = 5: two waiting chunks (6 s) latch stage 1; after the drain and 3 s of calm
    with no event, one waiting chunk (3 s, between W1/2 and W1) must not revive the stale
    latch (contract section 5.2)."""
    now = [100.0]
    monkeypatch.setattr(recording_module, "_backlog_clock", lambda: now[0])
    backlog = recording_module._Backlog({"mic": 32_000}, 10, 1, DEFAULT_CHUNK)

    class Chunk:
        track_id = "mic"
        _frames = DEFAULT_CHUNK

    chunks = [Chunk() for _ in range(3)]

    def level() -> object:
        return backlog.snapshot(False)["level"]

    for chunk in chunks[:2]:
        backlog.handing(chunk)
    latched = level()
    now[0] = 100.5
    for chunk in chunks[:2]:
        backlog.taken(chunk, sealing=True)
        backlog.finished(registered=True)
    drained = level()
    now[0] = 103.5  # 3 s of calm, no event
    backlog.handing(chunks[2])
    final = backlog.snapshot(False)
    print(
        "R3-MEASURE H2-14 " + json.dumps({"latched": latched, "drained": drained, "final": final})
    )
    assert (latched, drained) == (1, 1)  # hand table: latched, then held while calm < 2 s
    assert final["level"] == 0 and final["waiting_audio_s"] == 3.0


def test_h2_5_the_notice_is_separate_from_the_loss_fact(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = stalled(tmp_path_factory, "stall-over")
    lossy = [lines for _, lines, dropped in run.examples if dropped > 0]
    assert lossy, "no notice sample after a loss"
    for lines in lossy:
        notices = [line for line in lines if line.startswith("저장 지연")]
        assert notices and all(line == STAGE2 or STAGE1.match(line) for line in notices)
        assert any(LOSS_LINE.match(line) for line in lines if line not in notices)


def test_h2_6_a_notice_failure_never_reaches_the_recording(tmp_path: Path) -> None:
    real = time.monotonic

    def clock() -> float:
        if threading.current_thread().name.startswith(("recoryn-writer-", "recoryn-sealer-")):
            raise RuntimeError("H2-6 injected notice failure")
        return real()

    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        patch.setattr(recording_module, "_backlog_clock", clock)

    def extend(plan: SealerCommits, run: Run) -> bool:
        """Addendum r9 F3: on until 2.5 s after the first unknown sample (at most 60 s)."""
        first = next((at for at, b in run.samples if "level" in b and b["level"] is None), None)
        return first is None or run.samples[-1][0] - first < 2.5

    run = record(
        tmp_path / "library",
        tracks=TRACKS2,
        chunk_frames=DEFAULT_CHUNK,
        seconds=6,
        setup=setup,
        extend=extend,
        cap=60.0,
    )
    run.record("H2-6")
    # Addendum r7 R7-1: from the first unknown sample (the first writer/sealer clock event, not
    # a wall-clock instant: 2.00-2.74 s measured) to the end, the level stays unknown.
    unknown = [i for i, (_, b) in enumerate(run.samples) if "level" in b and b["level"] is None]
    assert unknown, "the injected failure never reached an event"
    first = unknown[0]
    assert run.samples[-1][0] - run.samples[first][0] >= 2.0
    assert all("level" in b and b["level"] is None for _, b in run.samples[first:])
    assert not any(line.startswith("저장 지연") for _, lines, _ in run.examples for line in lines)
    assert_common(run)


def test_h2_7_the_hand_off_wait_holds_neither_gate_nor_leaf(tmp_path: Path) -> None:
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        plan.hold = threading.Event()
        with Library(tmp_path / "library") as library:
            service = RecordingService(
                library, {"mic": FMT}, session_id="rec", chunk_frames=SMALL_CHUNK
            )
            run = Run(("mic",))
            outcome: list[Any] = []
            try:
                service.start()
                epoch = service.epochs["mic"]
                begin = time.monotonic()
                index = 0
                while not service.health_snapshot()["storage_backlog"]["handoff_wait_s"] > 0.2:
                    assert time.monotonic() - begin < 20, "the consumer never waited"
                    run.produced["mic"] = run.produced.get("mic", 0) + 1
                    if not service.submit(block("mic", epoch, index)):
                        run.rejected.setdefault("mic", []).append(index)
                    index += 1
                    time.sleep(0.01)
                gate = leaf = 0
                for _ in range(20):
                    if service._gate.acquire(blocking=False):
                        service._gate.release()
                        gate += 1
                    if service._backlog.lock.acquire(blocking=False):
                        service._backlog.lock.release()
                        leaf += 1
                    time.sleep(0.01)

                def other() -> None:
                    outcome.append(service.submit(block("mic", epoch, index)))

                caller = threading.Thread(target=other, name="r3-h2-7-submit")
                caller.start()
                caller.join(2)
                returned = not caller.is_alive()
                waiting = service.health_snapshot()["storage_backlog"]["handoff_wait_s"]
                print("R3-MEASURE H2-7 " + json.dumps({"gate": gate, "leaf": leaf}))
                # Addendum r6 R6-1: a lock held through the wait fails almost every sample
                # (measured 1/20); a free one passes them all (20/20). Threshold 15 of 20.
                assert gate >= 15 and leaf >= 15 and returned and waiting > 0.2
            finally:
                plan.release()
                service.join_writer()
            assert errors == []


def test_h2_8_no_notice_after_the_storage_failed(tmp_path: Path) -> None:
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        barrier = RegisterBarrier(patch, fail=True)
        with Library(tmp_path / "library") as library:
            service = RecordingService(
                library, {"mic": FMT}, session_id="rec", chunk_frames=SMALL_CHUNK
            )
            try:
                service.start()
                epoch = service.epochs["mic"]
                begin, index, level = time.monotonic(), 0, None
                while level not in (1, 2):
                    assert time.monotonic() - begin < 20, "no notice before the failure"
                    service.submit(block("mic", epoch, index))
                    index += 1
                    level = service.health_snapshot()["storage_backlog"]["level"]
                    time.sleep(0.01)
                barrier.release.set()
                wait_for(lambda: service.health_snapshot()["storage_failed"], label="failure")
                health = service.health_snapshot()
                lines = track_health_lines(health)
                assert health["storage_failed"] is True
                assert health["storage_backlog"]["level"] is None
                assert not any(line.startswith("저장 지연") for line in lines)
            finally:
                barrier.release.set()
                plan.release()
                service.join_writer()
            assert errors == []


def test_h2_9_the_chunk_in_flight_counts_until_registered(tmp_path: Path) -> None:
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        barrier = RegisterBarrier(patch)
        with Library(tmp_path / "library") as library:
            service = RecordingService(
                library, {"mic": FMT}, session_id="rec", chunk_frames=LATQ_CHUNK
            )
            run = Run(("mic",))
            try:
                service.start()
                epoch = service.epochs["mic"]
                begin = time.monotonic()
                for index in range(100):  # exactly one 1 s chunk
                    assert service.submit(block("mic", epoch, index))
                run.produced["mic"] = 100
                assert barrier.entered.wait(20)
                held = service.health_snapshot()["storage_backlog"]
                assert held["seal_in_flight"] == 1 and held["seal_waiting"] == 0
                assert held["waiting_audio_s"] >= 1.0
                assert held["registered"] == 0
                barrier.release.set()

                def done() -> bool:
                    backlog = service.health_snapshot()["storage_backlog"]
                    return backlog["registered"] == 1 and backlog["seal_in_flight"] == 0

                wait_for(done, label="registered")
                after = service.health_snapshot()["storage_backlog"]
                assert after["waiting_audio_s"] == 0.0 and after["seal_waiting"] == 0
                run.result = service.stop(timeout=60)
            finally:
                barrier.release.set()
                plan.release()
                service.join_writer()
            collect(run, library, service, plan, begin, errors)
    assert_common(run)


def test_h2_10_reads_never_change_the_level(tmp_path: Path) -> None:
    frozen = [time.monotonic()]
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        patch.setattr(recording_module, "_backlog_clock", lambda: frozen[0])
        barrier = RegisterBarrier(patch)
        with Library(tmp_path / "library") as library:
            service = RecordingService(
                library, {"mic": FMT}, session_id="rec", chunk_frames=LATQ_CHUNK
            )
            run = Run(("mic",))
            try:
                service.start()
                epoch = service.epochs["mic"]
                begin = time.monotonic()
                for index in range(600):  # 6 s: one chunk held in flight, five waiting
                    room(service)  # FU-1: the consumer's own pace (no snapshot is read)
                    assert service.submit(block("mic", epoch, index))
                    time.sleep(0.01)
                run.produced["mic"] = 600
                assert barrier.entered.wait(20)
                assert service._seals is not None
                wait_for(lambda: service._seals.qsize() == 5, label="five waiting")
                # No public read happened while waiting audio exceeded W1: only the events
                # can have recorded it (MH9).
                barrier.release.set()
                wait_for(lambda: barrier.returned == 6, label="six registered")
                wait_for(lambda: service._seals.qsize() == 0, label="drained")
                time.sleep(0.2)
                readings: dict[str, list[dict[str, Any]]] = {"fast": [], "slow": []}

                def reader(name: str, count: int, interval: float) -> None:
                    for _ in range(count):
                        readings[name].append(dict(service.health_snapshot()["storage_backlog"]))
                        time.sleep(interval)

                threads = [
                    threading.Thread(target=reader, args=("fast", 1000, 0.001)),
                    threading.Thread(target=reader, args=("slow", 3, 0.5)),
                ]
                for thread in threads:
                    thread.start()
                for thread in threads:
                    thread.join(30)
                first = readings["fast"][0]
                assert first["level"] == 1 and first["registered"] == 6  # latched, calm < 2 s
                assert all(item == first for name in readings for item in readings[name])
                frozen[0] += 2.5  # time alone, no event
                later = [dict(service.health_snapshot()["storage_backlog"]) for _ in range(50)]
                assert all(item["level"] == 0 for item in later)
                assert all(item == later[0] for item in later)
                run.result = service.stop(timeout=60)
            finally:
                barrier.release.set()
                plan.release()
                service.join_writer()
            collect(run, library, service, plan, begin, errors)
    assert_common(run)


# --- P: privacy and literals ---------------------------------------------------------------


def test_p1_no_device_name_or_path_in_notices(tmp_path: Path, caplog: Any) -> None:
    marker = "R3P1MARKER"

    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.first_stall = STALL_OVER

    texts: list[str] = []
    with desktop(tmp_path / f"{marker}-library", device=f"{marker}-device", setup=setup) as desk:

        def tick(index: int, now: float) -> None:
            if index % 10 == 0:
                texts.extend(strings(desk.recording.health_snapshot()))

        desk.pump(18, tick)
        desk.stop()
        texts.extend(desk.texts)
        lines = [line for _, item, _ in desk.run.examples for line in item]
        lines += [line for item in desk.run.stop_lines for line in item]
        outcome = json.dumps(desk.run.result, ensure_ascii=False, default=str)
        desk.run.record("P1", lines=len(lines), texts=len(texts))
        assert lines and texts
        for text in [*lines, *texts, outcome, str(desk.run.stop_error), caplog.text]:
            assert marker not in text


def test_p2_notice_lines_are_fixed_literals() -> None:
    def lines(backlog: dict[str, Any]) -> list[str]:
        return track_health_lines({"track_health": {}, "storage_backlog": backlog})

    base = {"seal_waiting": 3, "seal_in_flight": 1, "stop_retry_left_s": None}
    stage1 = lines({**base, "level": 1, "waiting_audio_s": 6.4})
    stage2 = lines({**base, "level": 2, "waiting_audio_s": 9.0})
    stopping = lines({**base, "level": 0, "waiting_audio_s": 3.0, "stop_retry_left_s": 37})
    assert stage1 == ["저장 지연 · 봉인 대기 오디오 약 6초 · 계속되면 오디오가 유실될 수 있습니다"]
    assert STAGE1.match(stage1[0])
    assert stage2 == [STAGE2]
    assert stopping == ["정지 중 · 봉인 대기 4개 · 최대 37초 남음"]
    assert STOPPING.match(stopping[0])
    assert lines({**base, "level": None, "waiting_audio_s": 9.0}) == []
    assert lines({**base, "level": 0, "waiting_audio_s": 1.0}) == []


# --- F and R3F-3: capacity and the stop retry ------------------------------------------------

CONFIGS = [
    ("1t-48k", {"mic": FMT}, DEFAULT_CHUNK, 5),
    ("2t-48k", dict.fromkeys(TRACKS2, FMT), DEFAULT_CHUNK, 10),
    ("48k+44.1k", {"mic": FMT, "system": AudioFormat(44_100, 1)}, DEFAULT_CHUNK, 10),
    ("latq-1t", {"mic": FMT}, LATQ_CHUNK, 10),
    ("latq-2t", dict.fromkeys(TRACKS2, FMT), LATQ_CHUNK, 20),
    ("small-2t", dict.fromkeys(TRACKS2, FMT), SMALL_CHUNK, 32),
]


def test_r3f_0_capacity_follows_the_formats(tmp_path: Path) -> None:
    for index, (label, formats, chunk, expected) in enumerate(CONFIGS):
        rates = [item.sample_rate for item in formats.values()]
        assert hand_capacity(rates, chunk) == expected, label
        with Library(tmp_path / f"library-{index}") as library:
            service = RecordingService(library, formats, session_id="rec", chunk_frames=chunk)
            assert service.seal_capacity == expected, label
            try:
                service.start()
                assert service._seals is not None and service._seals.maxsize == expected, label
                backlog = service.health_snapshot()["storage_backlog"]
                assert backlog["seal_capacity"] == expected, label
                service.stop(timeout=60)
            finally:
                service.join_writer()
    # The largest C is also counted by filling it: one held in flight, C waiting in the FIFO
    # and one more waiting to be put (SD-6).
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        barrier = RegisterBarrier(patch)
        with Library(tmp_path / "library-fill") as library:
            service = RecordingService(
                library, {"mic": FMT}, session_id="rec", chunk_frames=SMALL_CHUNK
            )
            try:
                service.start()
                epoch, begin, index = service.epochs["mic"], time.monotonic(), 0
                while service.health_snapshot()["storage_backlog"]["handoff_wait_s"] <= 0.2:
                    assert time.monotonic() - begin < 20, "the FIFO never filled"
                    service.submit(block("mic", epoch, index))
                    index += 1
                    time.sleep(0.01)
                assert service._seals is not None and service._seals.qsize() == C_SMALL1
                backlog = service.health_snapshot()["storage_backlog"]
                assert (backlog["seal_waiting"], backlog["seal_in_flight"]) == (C_SMALL1 + 1, 1)
            finally:
                barrier.release.set()
                plan.release()
                service.join_writer()
            assert errors == []


def test_r3f_1_an_eleven_chunk_stall_loses_nothing_now(tmp_path: Path) -> None:
    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.first_stall = 9.0

    run = record(
        tmp_path / "library", tracks=TRACKS2, chunk_frames=DEFAULT_CHUNK, seconds=16, setup=setup
    )
    run.record("R3F-1")
    assert run.pressures() == 0
    assert_common(run)


def test_r3f_2_sustained_slow_writes_lose_late_or_never(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = desktop_sustained(tmp_path_factory)
    run.record("R3F-2")
    # Addendum r3 C1: with every write 1.3 s the backlog grows about 0.4 chunk per second;
    # C = 10 is not reached within the 24 s input (C = 5 was: first loss 15.3 s, probe A1).
    assert run.pressures() == 0


def test_r3f_3_one_desktop_stop_drains_a_full_backlog(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = desktop_sustained(tmp_path_factory)
    run.record("R3F-3")
    assert run.stop_error is None
    assert run.result is not None and run.result["state"] == "FINALIZED"
    assert run.stop_attempts >= 2  # the stop really waited past one attempt
    assert_common(run)


def test_r3f_3c_stop_decomposition_is_recorded(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    run = desktop_sustained(tmp_path_factory)
    run.record("R3F-3c", stop_lines=sum(1 for item in run.stop_lines if item))


def test_r3f_3b_a_stop_without_progress_ends_after_the_window(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(desktop_module, "STOP_RETRY_WINDOW", 8.0)
    monkeypatch.setattr(desktop_module, "STOP_RETRY_CAP", 30.0)
    first, rest = threading.Event(), threading.Event()

    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.hold, plan.hold_after = first, rest

    with desktop(tmp_path / "library", setup=setup) as desk:
        desk.pump(3)
        drained(desk.recording)  # FU-5: no consumer drain inside the stop's first attempt
        timer = threading.Timer(3.0, first.set)  # one registration completes in attempt 1
        timer.start()
        try:
            desk.stop()
        finally:
            timer.cancel()
            first.set()
        progress = desk.recorder.capture_progress()
        state = desk.library.get_session(desk.recording.session_id).state
        desk.run.record("R3F-3b")
        assert desk.run.stop_error == "WRITER_ACK_PENDING"
        assert desk.run.stop_attempts == 3
        assert progress.ack_pending is True
        assert desk.run.finalized == 0 and state == SessionState.RECORDING
        assert desk.recording.health_snapshot()["storage_backlog"]["registered"] == 1
        rest.set()
        desk.recorder.close()
        assert desk.library.get_session(desk.recording.session_id).state == SessionState.FINALIZED
        desk.collect()
        assert_common(desk.run)


def test_r3f_3d_cancel_ends_the_retry_at_the_next_attempt(tmp_path: Path) -> None:
    hold = threading.Event()

    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.hold = hold

    with desktop(tmp_path / "library", setup=setup) as desk:
        desk.pump(3)
        ended: list[float] = []

        def stopper() -> None:
            desk.stop()
            ended.append(time.monotonic())

        thread = threading.Thread(target=stopper, name="r3f-3d-stop")
        thread.start()
        try:
            time.sleep(2.0)
            cancelled = time.monotonic()
            desk.recorder.cancel_stop_retry()
            thread.join(20)
            assert ended and ended[0] - cancelled <= 8.0
        finally:
            hold.set()
            thread.join(120)
        progress = desk.recorder.capture_progress()
        desk.run.record("R3F-3d", cancel_to_end_s=round(ended[0] - cancelled, 3))
        assert desk.run.stop_error == "WRITER_ACK_PENDING"
        assert progress.ack_pending is True and desk.run.finalized == 0
        desk.stop()
        assert desk.run.stop_error is None
        assert desk.run.result is not None and desk.run.result["state"] == "FINALIZED"
        desk.collect()
        assert_common(desk.run)


def test_r3f_3e_an_admission_wait_is_not_a_stall(tmp_path: Path) -> None:
    entered, release = threading.Event(), threading.Event()

    def setup(plan: SealerCommits, patch: pytest.MonkeyPatch) -> None:
        plan.others["r3f3e-management"] = (entered, release)

    with desktop(tmp_path / "library", setup=setup) as desk:
        desk.pump(3)
        writer = threading.Thread(
            target=lambda: desk.library.create_session("unrelated"), name="r3f3e-management"
        )
        writer.start()
        try:
            assert entered.wait(20), "the unrelated write never committed"
            timer = threading.Timer(6.0, release.set)  # D held for 6 s by another writer
            timer.start()
            desk.stop()
        finally:
            release.set()
            writer.join(30)
        desk.run.record("R3F-3e")
        assert desk.run.stop_error is None
        assert desk.run.result is not None and desk.run.result["state"] == "FINALIZED"
        assert desk.run.stop_attempts >= 2
        desk.collect()
        assert_common(desk.run)


_KILL_CHILD = r"""
import json
import os
import sys
import threading
import time
from pathlib import Path

from recoryn.app.recording import RecordingService
from recoryn.domain import AudioFormat, PCMBlock
from recoryn.storage import ChunkWriter, Library

root, ready = Path(sys.argv[1]), Path(sys.argv[2])
FMT = AudioFormat(48000, 1)


def park(self):
    threading.Event().wait()  # the sealer stays on its first chunk until the kill


ChunkWriter._prepare = park
library = Library(root)
service = RecordingService(library, {"mic": FMT}, session_id="rec", chunk_frames=4800)
service.start()
epoch = service.epochs["mic"]
capacity = service._seals.maxsize
accepted = rejected = 0
for index in range((capacity + 1) * 10):
    stamp = 1000000 + index * 10000000
    item = PCMBlock("rec", "mic", epoch, index, FMT, 480, bytes([10 + index % 200, 0]) * 480,
                    stamp, stamp, device_frame_position=index * 480)
    room = time.monotonic() + 60  # addendum r9 F4: the consumer's own pace, on any host
    while service._queue.snapshot()["queued_blocks"] >= 192 and time.monotonic() < room:
        time.sleep(0.002)
    if service.submit(item):
        accepted += 1
    else:
        rejected += 1
    time.sleep(0.002)
staging = root / "sessions" / "rec" / "staging"
deadline = time.monotonic() + 60
while time.monotonic() < deadline:
    journals = sorted(staging.glob("*/blocks.jsonl")) if staging.exists() else []
    lines = sum(len(path.read_bytes().splitlines()) for path in journals)
    queued = service._queue.snapshot()["queued_blocks"]
    if service._seals.qsize() == capacity and queued == 0 and lines == accepted:
        break
    time.sleep(0.01)
temporary = ready.with_name(ready.name + ".tmp")
temporary.write_text(json.dumps({"capacity": capacity, "accepted": accepted,
                                 "rejected": rejected, "journal_lines": lines,
                                 "waiting": service._seals.qsize()}), encoding="ascii")
os.replace(temporary, ready)
threading.Event().wait()
"""


def test_r3f_4_a_kill_with_a_full_fifo_recovers_every_accepted_frame(tmp_path: Path) -> None:
    root, marker = tmp_path / "library", tmp_path / "ready"
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(Path(__file__).resolve().parents[2] / "src")
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONNOUSERSITE"] = "1"
    process = subprocess.Popen(
        [sys.executable, "-c", _KILL_CHILD, str(root), str(marker)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        env=environment,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    try:
        deadline = time.monotonic() + 90
        while not marker.exists() and process.poll() is None and time.monotonic() < deadline:
            time.sleep(0.01)
        if not marker.exists():
            process.kill()
            stdout, stderr = process.communicate(timeout=10)
            pytest.fail(f"child failed before its barrier: {stdout}\n{stderr}")
        facts = json.loads(marker.read_text("ascii"))
    finally:
        process.kill()
        process.communicate(timeout=10)
    print("R3-MEASURE R3F-4 " + json.dumps(facts))
    assert facts["rejected"] == 0 and facts["waiting"] == facts["capacity"]
    assert facts["journal_lines"] == facts["accepted"] == (facts["capacity"] + 1) * 10
    staging = root / "sessions" / "rec" / "staging"
    candidates = len([path for path in staging.iterdir() if path.is_dir()])
    assert candidates == facts["capacity"] + 1  # one in flight, C waiting
    with Library(root) as library:
        first = library.recover_session("rec")
        second = library.recover_session("rec")
        assert first["recovered"] == candidates
        assert (second["adopted"], second["recovered"]) == (0, 0)
        stored = sum(item.frame_count for item in library.chunks("rec"))
        assert stored == facts["accepted"] * FRAMES


def test_r3f_5_deletion_waits_for_the_backlog_writer(tmp_path: Path) -> None:
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        barrier = RegisterBarrier(patch)
        root = tmp_path / "library"
        with Library(root) as library:
            service = RecordingService(
                library, {"mic": FMT}, session_id="rec", chunk_frames=SMALL_CHUNK
            )
            try:
                service.start()
                epoch = service.epochs["mic"]
                for index in range(200):  # 2 s: one held in flight, the rest waiting
                    service.submit(block("mic", epoch, index))
                    time.sleep(0.01)
                assert barrier.entered.wait(20)
                first = library.delete_session("rec")
                assert (first["state"], first["deleted"], first["reason"]) == (
                    "DELETE_PENDING",
                    False,
                    "SESSION_LIVE",
                )
                barrier.release.set()
                service.join_writer()
                assert service.health_snapshot()["storage_failed"] is True
                assert library.delete_session("rec")["state"] == "DELETED_LOCAL"
            finally:
                barrier.release.set()
                plan.release()
                service.join_writer()
        assert not (root / "sessions" / "rec").exists()
        assert errors == []


def test_r3f_6_open_staging_handles_stay_bounded(tmp_path: Path) -> None:
    writers: list[ChunkWriter] = []
    real_init = ChunkWriter.__init__

    def init(self: ChunkWriter, *args: Any, **kwargs: Any) -> None:
        real_init(self, *args, **kwargs)
        writers.append(self)

    def handles() -> int:
        return sum(
            1
            for writer in writers
            for value in list(getattr(writer, "__dict__", {}).values())
            if hasattr(value, "fileno") and hasattr(value, "closed") and not value.closed
        )

    bound = 2 * (C_SMALL1 + 1 + 1)
    with pytest.MonkeyPatch.context() as patch:
        plan, errors = install(patch)
        patch.setattr(ChunkWriter, "__init__", init)
        barrier = RegisterBarrier(patch)
        with Library(tmp_path / "library") as library:
            service = RecordingService(
                library, {"mic": FMT}, session_id="rec", chunk_frames=SMALL_CHUNK
            )
            run = Run(("mic",))
            highest = 0
            try:
                service.start()
                epoch, begin, index = service.epochs["mic"], time.monotonic(), 0
                assert service._seals is not None
                while not service._seals.full():
                    assert time.monotonic() - begin < 30, "the FIFO never filled"
                    run.produced["mic"] = run.produced.get("mic", 0) + 1
                    if not service.submit(block("mic", epoch, index)):
                        run.rejected.setdefault("mic", []).append(index)
                    index += 1
                    highest = max(highest, handles())
                    time.sleep(0.01)
                for _ in range(50):  # the consumer is now waiting on the full FIFO
                    run.produced["mic"] = run.produced.get("mic", 0) + 1
                    if not service.submit(block("mic", epoch, index)):
                        run.rejected.setdefault("mic", []).append(index)
                    index += 1
                    highest = max(highest, handles())
                    time.sleep(0.01)
                barrier.release.set()
                run.result = service.stop(timeout=120)
            finally:
                barrier.release.set()
                plan.release()
                service.join_writer()
            collect(run, library, service, plan, begin, errors)
    print("R3-MEASURE R3F-6 " + json.dumps({"highest": highest, "bound": bound}))
    assert 0 < highest <= bound
    assert_common(run)
