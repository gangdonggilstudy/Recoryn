"""Bounded recording pipeline with an explicit cutoff and writer acknowledgement.

This first increment accepts PCM blocks from an external source. It does not open
audio devices and makes no hard real-time or power-loss durability guarantees.
"""

from __future__ import annotations

import copy
import math
import queue
import sqlite3
import threading
import time
import uuid
from collections import deque
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import recoryn.storage.chunks as storage_chunks
from recoryn.capture import BoundedCaptureQueue
from recoryn.capture.queue import CaptureItem, packet_blocks, queue_byte_budget
from recoryn.domain import (
    AudioFormat,
    PCMBlock,
    Session,
    SessionState,
    StateConflict,
    ValidationError,
)
from recoryn.domain.capture_health import (
    CaptureReceipt,
    GapFact,
    stable_id,
    track_loss,
    transition_track,
)
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import _coordination as _coord
from recoryn.storage.library import (
    _HEALTH_ROOT_BUDGET,
    _HEALTH_ROOT_WAIT,
    CaptureControlContext,
    _HealthDeferred,
)

# DEF-G15-R3 (F): full chunks waiting for the sealer hold about SEAL_SECONDS of audio over
# all tracks, between these bounds. When the FIFO is full the consumer waits; the capture
# queue records any drops.
SEAL_CAPACITY_MIN = 5
SEAL_CAPACITY_MAX = 32
SEAL_SECONDS = 10.0
# H2 (notice before loss): stage 1 from about half of the FIFO's audio (at least 2 s) or a
# FIFO depth of C - K + 1 for 1 s; stage 2 after 0.5 s of hand-off wait; down after 2 s calm.
# Stage 1 also needs more than the longest track's one chunk in flight plus a margin, so a
# 16 kHz or 8 kHz device (6 s / 12 s chunks) does not warn in normal recording; 48 kHz and
# 44.1 kHz keep W1 = 5 s (decisions-r4, SD-9 (a)).
_BACKLOG_W1 = max(2.0, SEAL_SECONDS / 2)
_BACKLOG_CHUNK_MARGIN_S = 2.0
_backlog_clock = time.monotonic
# DEF-WRITER-THROUGHPUT N1 (proposal r3 section 5.2): the writer-load notice.
_LOAD_WINDOW_S = 2.0  # batches whose end lies in the last 2 s
_LOAD_UTILIZATION = 0.8  # S2: the utilization at k_max batches, held 2 s
_LOAD_UTILIZATION_HOLD_S = 2.0
_LOAD_QUEUE_FRACTION = 0.5  # S3 (N2): queue occupancy at takes, held 0.5 s
_LOAD_QUEUE_HOLD_S = 0.5
_LOAD_STALL_S = 1.0  # S4: one batch in progress this long
_LOAD_CALM_S = 2.0  # level 0 after every signal was off this long
_LOAD_MIN_FIT = 10
_STOP = object()
# DEF-G15-R1 K: the health thread's next attempt starts max(1 s, 2 x the last attempt's
# wall time) after it ended; it checks its end conditions every 0.1 s.
_HEALTH_PERIOD = 1.0
_HEALTH_FACTOR = 2.0
_HEALTH_SLICE = 0.1
_PROCESS_CLOCK_ID = uuid.uuid4().hex


def seal_capacity_for(formats: dict[str, AudioFormat], chunk_frames: int) -> int:
    """C = clamp(ceil(SEAL_SECONDS x sum(rate / chunk_frames)), MIN, MAX); MIN on failure."""
    try:
        per_second = sum(
            (Fraction(fmt.sample_rate, chunk_frames) for fmt in formats.values()), Fraction(0)
        )
        value = math.ceil(Fraction(SEAL_SECONDS) * per_second)
        return min(SEAL_CAPACITY_MAX, max(SEAL_CAPACITY_MIN, value))
    except Exception:
        return SEAL_CAPACITY_MIN


class _Backlog:
    """DEF-G15-R3 H2: RAM-only sealer backlog facts and the notice level.

    One leaf lock (contract r2 I7): while it is held nothing else is taken, awaited or
    called, and it is never held while waiting for the FIFO or a registration. History is
    updated only at consumer/sealer events; level() is a pure function of (state, now), so
    callers and their intervals never change it. Any failure sets broken (level null) and
    never reaches the recording path.
    """

    def __init__(
        self, rates: dict[str, int], capacity: int, tracks: int, chunk_frames: int
    ) -> None:
        self.lock = threading.Lock()
        self.rates = dict(rates)
        self.capacity = capacity
        self.tracks = max(1, tracks)
        self.chunk_frames = chunk_frames
        self.w1 = _BACKLOG_W1
        self.reset()

    def reset(self) -> None:
        """Epoch start: W1 from this recording's track formats (decisions-r4, SD-9 (a))."""
        with self.lock:
            longest = max(
                (self.chunk_frames / rate for rate in self.rates.values() if rate > 0),
                default=0.0,
            )
            self.w1 = max(_BACKLOG_W1, longest + _BACKLOG_CHUNK_MARGIN_S)
            # id(writer) -> (track, frames): handed to the sealer path, not yet taken.
            self.pending: dict[int, tuple[str, int]] = {}
            self.in_flight: tuple[str, int] | None = None
            self.registered = 0
            self.handoff_since: float | None = None
            self.deep_since: float | None = None
            self.calm_since: float | None = None
            self.latch = False
            self.broken = False
            self.stop_deadline: float | None = None

    def _waiting_audio(self) -> float:
        frames: dict[str, int] = {}
        for track, count in self.pending.values():
            frames[track] = frames.get(track, 0) + count
        if self.in_flight is not None:
            track, count = self.in_flight
            frames[track] = frames.get(track, 0) + count
        return max(
            (count / self.rates[track] for track, count in frames.items() if self.rates.get(track)),
            default=0.0,
        )

    def _raw1(self, now: float) -> bool:
        return self._waiting_audio() >= self.w1 or (
            self.deep_since is not None and now - self.deep_since >= 1.0
        )

    def _settle(self, now: float) -> None:
        """After an event changed the counts: history from the previous period first."""
        if self.calm_since is not None and now - self.calm_since >= 2.0:
            self.latch = False  # calm lasted 2 s before this event
        if self.deep_since is not None and now - self.deep_since >= 1.0:
            self.latch = True  # the depth condition held 1 s up to this event
        if len(self.pending) >= self.capacity - self.tracks + 1:
            self.deep_since = now if self.deep_since is None else self.deep_since
        else:
            self.deep_since = None
        if self._waiting_audio() < self.w1 / 2 and self.handoff_since is None:
            self.calm_since = now if self.calm_since is None else self.calm_since
        else:
            self.calm_since = None
        if self._raw1(now):
            self.latch = True

    def level(self, now: float, storage_failed: bool) -> int | None:
        """Pure: lock held by the caller; never changes the state."""
        if storage_failed or self.broken:
            return None
        if self.handoff_since is not None and now - self.handoff_since >= 0.5:
            return 2
        if self._raw1(now) or (
            self.latch and (self.calm_since is None or now - self.calm_since < 2.0)
        ):
            return 1
        return 0

    def clock(self) -> float | None:
        try:
            return _backlog_clock()
        except Exception:
            self.broken = True
            return None

    def _event(self, update: Callable[[float], None]) -> None:
        try:
            with self.lock:
                now = _backlog_clock()
                update(now)
                self._settle(now)
        except Exception:
            self.broken = True  # I1: the notice becomes unknown, the recording goes on

    def handing(self, writer: ChunkWriter) -> None:
        """Consumer, before the first put: counted before the sealer can take it."""

        def update(now: float) -> None:  # the entry is read inside the guard too (O-1)
            self.pending[id(writer)] = (writer.track_id, int(getattr(writer, "_frames", 0)))

        self._event(update)

    def blocked(self, since: float | None) -> None:
        """Consumer: the first put timed out; the wait began at since (just before it)."""

        def update(now: float) -> None:
            if self.handoff_since is None:
                self.handoff_since = now if since is None else since

        self._event(update)

    def handed(self) -> None:
        self._event(lambda now: setattr(self, "handoff_since", None))

    def withdrawn(self, writer: ChunkWriter) -> None:
        """Consumer: the put never succeeded (the sealer failed)."""

        def update(now: float) -> None:
            self.pending.pop(id(writer), None)
            self.handoff_since = None

        self._event(update)

    def taken(self, writer: object, sealing: bool) -> None:
        """Sealer: out of the FIFO; in flight until its registration returns or fails."""

        def update(now: float) -> None:
            entry = self.pending.pop(id(writer), None)
            self.in_flight = entry if sealing else None

        self._event(update)

    def finished(self, registered: bool) -> None:
        def update(now: float) -> None:
            self.in_flight = None
            if registered:
                self.registered += 1

        self._event(update)

    def note_stop(self, deadline: float | None) -> None:
        self._event(lambda now: setattr(self, "stop_deadline", deadline))

    def snapshot(self, storage_failed: bool) -> dict[str, Any]:
        try:
            with self.lock:
                now = _backlog_clock()
                return {
                    "seal_waiting": len(self.pending),
                    "seal_in_flight": 0 if self.in_flight is None else 1,
                    "seal_capacity": self.capacity,
                    "waiting_audio_s": round(self._waiting_audio(), 1),
                    "handoff_wait_s": 0.0
                    if self.handoff_since is None
                    else round(now - self.handoff_since, 3),
                    "registered": self.registered,
                    "level": self.level(now, storage_failed),
                    "stop_retry_left_s": None
                    if self.stop_deadline is None
                    else max(0, math.ceil(self.stop_deadline - now)),
                }
        except Exception:
            self.broken = True
            return {"seal_capacity": self.capacity, "level": None, "stop_retry_left_s": None}


def _fit_batches(samples: list[tuple[int, float]]) -> tuple[float, float] | None:
    """S2: least squares t = F + v * n over (blocks, seconds) of the window's batches.

    None when there are fewer than ten batches or the batch size never varies (a consumer
    that keeps up writes single blocks: not applicable, never unknown, proposal r3 R-2)."""
    if len(samples) < _LOAD_MIN_FIT:
        return None
    mean_n = sum(n for n, _ in samples) / len(samples)
    mean_t = sum(t for _, t in samples) / len(samples)
    spread = sum((n - mean_n) ** 2 for n, _ in samples)
    if spread == 0:
        return None
    slope = sum((n - mean_n) * (t - mean_t) for n, t in samples) / spread
    return max(0.0, mean_t - slope * mean_n), max(0.0, slope)


class _WriterLoad:
    """DEF-WRITER-THROUGHPUT N1: RAM-only writer-load facts and the notice level.

    One leaf lock, never held while writing or waiting. State changes only at consumer
    events (a batch begins or ends, a take observes the queue); level() is a pure function of
    (state, now), so reads never change it. Signals (all to level 1): S1 the window's mean
    batch reaches k_max/2; S2 the utilization a k_max batch would have reaches 0.8 for 2 s;
    S3 the queue is half full for 0.5 s; S4 one batch has been in progress 1 s. Level 0 once
    every signal was off for 2 s. A failure makes the level unknown (None) and never reaches
    the recording path; a failed S2 fit only makes that signal unknown.
    """

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        with self.lock:
            # (end, seconds, blocks, frames, rate) of each finished batch, newest last.
            self.records: deque[tuple[float, float, int, int, int]] = deque()
            self.batch_since: float | None = None
            self.queue_fraction = 0.0
            self.queue_since: float | None = None
            self.utilization: float | None = None
            self.utilization_state = "not_applicable"
            self.utilization_since: float | None = None
            self.calm_since: float | None = None
            self.latch = False
            self.broken = False

    @staticmethod
    def _limit_ms() -> float:
        return float(storage_chunks.WRITE_BATCH_MS)

    def _window(self, now: float) -> list[tuple[float, float, int, int, int]]:
        return [record for record in self.records if now - record[0] <= _LOAD_WINDOW_S]

    def _batch_ms(self, now: float) -> float | None:
        window = self._window(now)
        if not window:
            return None
        return sum(frames / rate * 1000 for _, _, _, frames, rate in window) / len(window)

    def _raw(self, now: float) -> bool:
        batch_ms = self._batch_ms(now)
        return (
            (batch_ms is not None and batch_ms >= self._limit_ms() / 2)
            or (
                self.utilization_since is not None
                and now - self.utilization_since >= _LOAD_UTILIZATION_HOLD_S
            )
            or (self.queue_since is not None and now - self.queue_since >= _LOAD_QUEUE_HOLD_S)
            or (self.batch_since is not None and now - self.batch_since >= _LOAD_STALL_S)
        )

    def level(self, now: float, storage_failed: bool) -> int | None:
        """Pure: lock held by the caller; never changes the state."""
        if storage_failed or self.broken:
            return None
        if self._raw(now) or (
            self.latch and (self.calm_since is None or now - self.calm_since < _LOAD_CALM_S)
        ):
            return 1
        return 0

    def _fit(self, now: float) -> None:
        window = self._window(now)
        try:
            fit = _fit_batches([(blocks, seconds) for _, seconds, blocks, _, _ in window])
            if fit is None:
                self.utilization, self.utilization_state = None, "not_applicable"
            else:
                fixed, per_block = fit
                arrivals = sum(blocks for _, _, blocks, _, _ in window) / _LOAD_WINDOW_S
                k_blocks = sum(
                    (self._limit_ms() * rate / 1000) / (frames / blocks)
                    for _, _, blocks, frames, rate in window
                ) / len(window)
                k_blocks = max(1.0, k_blocks)
                self.utilization = arrivals * (fixed / k_blocks + per_block)
                self.utilization_state = "ok"
        except Exception:
            self.utilization, self.utilization_state = None, "unknown"
        if self.utilization is not None and self.utilization >= _LOAD_UTILIZATION:
            self.utilization_since = (
                now if self.utilization_since is None else self.utilization_since
            )
        else:
            self.utilization_since = None

    def _event(self, update: Callable[[float], None]) -> None:
        try:
            with self.lock:
                now = _backlog_clock()
                if self.calm_since is not None and now - self.calm_since >= _LOAD_CALM_S:
                    self.latch = False  # calm lasted 2 s before this event
                if self._raw(now):
                    # A signal held up to this event (S2-S4 can switch on between events and
                    # stay on until one): calm restarts from the first event that sees it off.
                    self.latch, self.calm_since = True, None
                update(now)
                while self.records and now - self.records[0][0] > _LOAD_WINDOW_S:
                    self.records.popleft()
                self._fit(now)
                if self.queue_fraction >= _LOAD_QUEUE_FRACTION:
                    self.queue_since = now if self.queue_since is None else self.queue_since
                else:
                    self.queue_since = None
                if self._raw(now):
                    self.latch, self.calm_since = True, None
                elif self.calm_since is None:
                    self.calm_since = now
        except Exception:
            self.broken = True  # the notice becomes unknown, the recording goes on

    def begin(self) -> None:
        self._event(lambda now: setattr(self, "batch_since", now))

    def end(self, blocks: int, frames: int, rate: int, seconds: float) -> None:
        def update(now: float) -> None:
            self.batch_since = None
            self.records.append((now, seconds, blocks, frames, rate))

        self._event(update)

    def took(self, fraction: float) -> None:
        self._event(lambda now: setattr(self, "queue_fraction", fraction))

    def snapshot(self, storage_failed: bool) -> dict[str, Any]:
        try:
            with self.lock:
                now = _backlog_clock()
                batch_ms = self._batch_ms(now)
                return {
                    "level": self.level(now, storage_failed),
                    "batch_ms": None if batch_ms is None else round(batch_ms, 1),
                    "batches": len(self._window(now)),
                    "utilization": None if self.utilization is None else round(self.utilization, 3),
                    "utilization_state": self.utilization_state,
                    "queue_fraction": round(self.queue_fraction, 3),
                    "in_batch_s": 0.0
                    if self.batch_since is None
                    else round(now - self.batch_since, 3),
                }
        except Exception:
            self.broken = True
            return {"level": None, "utilization_state": "unknown"}


def _copy_track(value: dict[str, Any]) -> dict[str, Any]:
    """Copy the closed RAM DTO without recursively walking scalar gap fields."""
    return {
        **value,
        "gaps": [dict(gap) for gap in value.get("gaps", [])],
        "loss_ranges": [list(pair) for pair in value.get("loss_ranges", [])],
    }


class RecordingError(RuntimeError):
    """A safe application error, separate from the underlying diagnostic cause."""


class RecordingService:
    """Own the capture gate, a consumer thread and a sealer thread for a session.

    Control calls (start/pause/resume/stop) must be serialized by the caller.
    submit may be called by multiple producers. The consumer only appends blocks;
    full chunks go through a bounded FIFO to the sealer, which verifies, publishes
    and registers them in order, so sealing never stops the capture queue from
    draining. Pause waits for accepted blocks to be sealed and registered before
    acknowledging; resuming always creates fresh epochs.
    """

    def __init__(
        self,
        library: Library,
        formats: dict[str, AudioFormat],
        *,
        session_id: str | None = None,
        chunk_frames: int = 96_000,
        max_blocks: int = 256,
        max_bytes: int | None = None,
        source_managed: bool = False,
    ) -> None:
        if not formats or chunk_frames <= 0:
            raise ValidationError("Tracks and a positive chunk frame target are required")
        self.library = library
        self.formats = dict(formats)
        self.session_id = session_id or uuid.uuid4().hex
        self.chunk_frames = chunk_frames
        self.max_blocks = max_blocks
        self.max_bytes = (
            queue_byte_budget(self.formats.values()) if max_bytes is None else max_bytes
        )
        self._gate = threading.Lock()
        self._accepting = False
        self._queue: BoundedCaptureQueue | None = None
        self._thread: threading.Thread | None = None
        self._sealer: threading.Thread | None = None
        self._seals: queue.Queue[Any] | None = None
        self._error_lock = threading.Lock()
        self._writer_error: Exception | None = None
        self._epochs: dict[str, str] = {}
        self._history: list[dict[str, Any]] = []
        self._track_health: dict[str, dict[str, Any]] = {}
        self._capture_run_id = ""
        self._health_version = 0
        self._checkpoint_seq = 0
        self._pending_events: list[dict[str, Any]] = []
        self._event_ordinal = 0
        self._health_started = False
        self._last_checkpoint = time.monotonic()
        self._source_managed = source_managed
        self._sources_ack = not source_managed
        self._last_positions: dict[str, int] = {}
        self._control_reason = "STOP"
        self._gate_open_ns: int | None = None
        self._health_deferred = False
        self._control_health_pending = False
        self._defer_marker_pending = False
        self._deferred_health_runs: set[str] = set()
        self._pending_health_markers: set[str] = set()
        self._next_defer_retry = 0.0
        # G-P08b: why a run is deferred. Only a write deferral (closed allow list) whose
        # RAM facts are complete can be resolved; an observation gap never can.
        self._write_deferred_runs: set[str] = set()
        self._observation_unknown_runs: set[str] = set()
        self._next_resolve_attempt = 0.0
        self._display_unknown_latch = False
        # DEF-G15-R1: health checkpoints run on one thread per run, never the consumer.
        self._health_thread: threading.Thread | None = None
        self._health_stop = threading.Event()
        self._health_local = threading.local()
        self._health_abnormal: str | None = None
        self._persisted_checkpoint: dict[str, Any] | None = None
        self._open_observation_gaps: dict[str, dict[str, Any]] = {}
        self._cutoff_ns: int | None = None
        self._seal_capacity = seal_capacity_for(self.formats, self.chunk_frames)
        self._backlog = _Backlog(
            {track: fmt.sample_rate for track, fmt in self.formats.items()},
            self._seal_capacity,
            len(self.formats),
            self.chunk_frames,
        )
        self._writer_load = _WriterLoad()
        # G09a a-2b1: a child birth of the Library's actual use before the first effect
        # (create_session); retired only when the writer has really stopped (join_writer).
        library_scope = getattr(library, "_resource", None)
        self._resource: _coord._BirthScope | None = _coord._birth_open(
            _coord.ProducerKind.RECORDING_RUN,
            library.db_path,
            "recording",
            parent=None if library_scope is None or library_scope.use.closed else library_scope.use,
        )
        try:
            library.create_session(self.session_id)
            # Recovery and finalization refuse a session this service may still write.
            library.register_live_owner(self.session_id, self)
            self._control_root = library.root
            self._control_instance = library.deletion_history_instance
            self._control_session = self.session_id
            self._control_registration = library.register_capture_controller(self.session_id, self)
            _coord._birth_finish(self._resource)
        except BaseException:
            self._retire_resource()
            raise

    def _retire_resource(self) -> None:
        scope, self._resource = self._resource, None
        _coord._birth_close(scope)

    @property
    def seal_capacity(self) -> int:
        """DEF-G15-R3: this recording's FIFO capacity C (public, read only)."""
        return self._seal_capacity

    def note_stop_retry(self, deadline: float | None) -> None:
        """DEF-G15-R3: the desktop's automatic stop retry deadline (monotonic) or None."""
        self._backlog.note_stop(deadline)

    def is_live(self) -> bool:
        """Accepting input, or a consumer or sealer still holds unregistered chunks.

        Library calls this under its root mutex, so it reads state without taking
        the capture gate (whose holders may wait for that mutex).
        """
        return self._accepting or self.worker_alive

    def capture_control_state(self) -> tuple[str, bool, bool, bool]:
        """Observe real termination ACKs without a gate, wait or filesystem I/O.

        Library calls this under its root mutex and separately verifies the
        registered controller, session fence and absence of active storage work.
        Control methods are caller-serialized; every resumed run has a new ID.
        """
        return (
            self._capture_run_id,
            self._sources_ack and not self._accepting,
            # Format unchanged: the consumer and the health thread have both ended.
            (self._thread is None or not self._thread.is_alive())
            and (self._health_thread is None or not self._health_thread.is_alive()),
            self._sealer is None or not self._sealer.is_alive(),
        )

    def _capture_control(self) -> CaptureControlContext:
        """Mint a local stop proof only after this instance's real drain ACK."""
        if (
            self.library.root != self._control_root
            or self.library.deletion_history_instance != self._control_instance
            or self.session_id != self._control_session
            or not all(self.capture_control_state()[1:])
        ):
            raise StateConflict("SESSION_LIVE")
        return self.library.capture_control(self.session_id, self, self._control_registration)

    def _capture_session(self, *, quiesce: Callable[[], None] | None = None) -> Session:
        """An uncertain query needs this run's real ACK before R reconciliation."""
        try:
            return self.library.get_session(self.session_id)
        except StateConflict as original:
            if original.args != ("SESSION_OPERATION_IN_PROGRESS",):
                raise
            if (
                self.library.root != self._control_root
                or self.library.deletion_history_instance != self._control_instance
                or self.session_id != self._control_session
            ):
                raise
            # Registration permits only quiescing our own workers, not admission.
            self.library._validate_capture_registration(
                self.session_id, self, self._control_registration
            )
            if not all(self.capture_control_state()[1:]):
                if quiesce is None:
                    raise
                quiesce()
            if not all(self.capture_control_state()[1:]):
                raise original
            self._capture_control()
            return self.library.get_session(self.session_id)

    @property
    def epochs(self) -> dict[str, str]:
        with self._gate:
            return dict(self._epochs)

    @property
    def worker_alive(self) -> bool:
        return any(
            thread is not None and thread.is_alive()
            for thread in (self._thread, self._health_thread, self._sealer)
        )

    def _fail(self, error: Exception) -> None:
        """Keep the first storage failure and stop accepting input."""
        with self._error_lock:
            if self._writer_error is None:
                self._writer_error = error
        with self._gate:
            self._accepting = False
            for track in self._track_health:
                self._track_event(track, "STORAGE_FAILED")

    def health_snapshot(self) -> dict[str, Any]:
        """Nonpersistent health for UI observation; durable totals are sealed on drain."""
        with self._gate:
            latch = self._display_unknown_latch
            result: dict[str, Any] = {
                "accepting": self._accepting,
                "storage_failed": self._writer_error is not None,
                "health_status": "DEFERRED"
                if self._health_deferred or self._deferred_health_runs
                else "OBSERVED",
                "memory_observation": True,
                "persisted_checkpoint": copy.deepcopy(self._persisted_checkpoint),
                "queue": self._queue.snapshot() if self._queue is not None else None,
                "track_health": {
                    track: {
                        **_copy_track(value),
                    }
                    for track, value in self._track_health.items()
                },
            }
        for value in result["track_health"].values():
            # D-5: after an unresolved stop the persisted result (latch) decides the
            # track fields; the status string still follows the control flags.
            if result["health_status"] == "DEFERRED" or latch:
                value.update(detail_complete=False, media_loss_unknown=True, count_complete=False)
            value.update(track_loss(value))
        result["tracks"] = {
            track: {
                "accepted_frames": value["accepted_frames"],
                "dropped_frames": value["dropped_frames"],
            }
            for track, value in result["track_health"].items()
        }
        # DEF-G15-R3 H2: built outside the gate with its own leaf lock only (SD-10).
        result["storage_backlog"] = self._backlog.snapshot(result["storage_failed"])
        # DEF-WRITER-THROUGHPUT N1: its own leaf lock only, outside the gate.
        result["writer_load"] = self._writer_load.snapshot(result["storage_failed"])
        return result

    @property
    def storage_failed(self) -> bool:
        return self._writer_error is not None

    def _health_call(
        self, operation: Callable[..., Any], *args: Any, force: bool = False, **kwargs: Any
    ) -> Any:
        if force:
            return operation(*args, **kwargs)
        if getattr(self._health_local, "on", False):
            # DEF-G15-R1 W: the health thread may wait briefly for root (bounded).
            scope = self.library._sql_bound_scope(
                "health", root_wait=_HEALTH_ROOT_WAIT, root_budget=_HEALTH_ROOT_BUDGET
            )
        else:
            scope = self.library._sql_bound_scope("health")
        with scope:
            return operation(*args, **kwargs)

    @staticmethod
    def _resolvable(error: BaseException | None) -> bool:
        """The closed allow list (contract section 3.2): no message matching."""
        if isinstance(error, _HealthDeferred):
            return True
        code = getattr(error, "sqlite_errorcode", None)
        return (
            isinstance(error, sqlite3.OperationalError)
            and type(code) is int
            and code & 0xFF in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
        )

    def _observation_failed(self) -> None:
        """Caller holds _gate: an observation fact is missing, so this run never resolves."""
        self._observation_unknown_runs.add(self._capture_run_id)
        self._health_deferred = self._defer_marker_pending = True

    def _health_write_deferred(self) -> None:
        """A health thread that could not start or ended abnormally: RAM facts are
        complete and only persistence is missing (write deferral). No SQL here; the
        drain's blocking marker retry writes the marker."""
        with self._gate:
            run_id = self._capture_run_id
            self._write_deferred_runs.add(run_id)
            self._health_deferred = True
            self._deferred_health_runs.add(run_id)
            self._pending_health_markers.add(run_id)
            self._defer_marker_pending = True
        try:
            self.library.note_capture_health_deferred(self.session_id, run_id)
        except Exception:
            pass

    def _health_loop(
        self,
        run_id: str,
        stop: threading.Event,
        consumer: threading.Thread,
        pending: BoundedCaptureQueue,
    ) -> None:
        """DEF-G15-R1: one run's health checkpoints, never longer than its consumer."""
        self._health_local.on = True
        try:
            next_at = time.monotonic() + _HEALTH_PERIOD
            while True:
                while True:
                    if (
                        stop.is_set()
                        or self._writer_error is not None
                        or self._capture_run_id != run_id
                        or not consumer.is_alive()
                        or pending.snapshot()["closed"]
                    ):
                        return
                    left = next_at - time.monotonic()
                    if left <= 0:
                        break
                    stop.wait(min(_HEALTH_SLICE, left))
                started = time.monotonic()
                try:
                    self._checkpoint_health()
                except Exception as error:  # classified, never ends the thread
                    try:
                        self._defer_health(error)
                    except Exception:
                        pass
                ended = time.monotonic()
                next_at = ended + max(_HEALTH_PERIOD, _HEALTH_FACTOR * (ended - started))
        except BaseException:
            # Abnormal end: the drain classifies it as a write deferral (no excepthook).
            self._health_abnormal = run_id

    def _defer_health(self, error: BaseException | None = None) -> None:
        """Ancillary observation failure never closes the PCM gate."""
        with self._gate:
            run_id = self._capture_run_id
            if error is not None and self._resolvable(error):
                self._write_deferred_runs.add(run_id)
            elif error is not None or run_id not in self._write_deferred_runs:
                self._observation_unknown_runs.add(run_id)
            self._health_deferred = True
            self._deferred_health_runs.add(run_id)
            self._pending_health_markers.add(run_id)
            self._defer_marker_pending = True
        try:
            # This negative-only RAM fact has no SQL/root lane to acquire.
            self.library.note_capture_health_deferred(self.session_id, run_id)
        except Exception:
            pass
        self._retry_defer_markers(force=True)

    def _retry_defer_markers(self, *, force: bool = False, blocking: bool = False) -> None:
        """Bound attempts; retain failed facts for the next control/consumer opportunity."""
        started = time.monotonic()
        if not force and started < self._next_defer_retry:
            return
        deadline = started + 0.05
        for _ in range(2):
            with self._gate:
                if not self._pending_health_markers or time.monotonic() >= deadline:
                    break
                run_id = next(iter(self._pending_health_markers))
                version = self._health_version  # a resolution raises it: a late marker is refused
            try:
                self._health_call(
                    self.library.defer_capture_health,
                    self.session_id,
                    run_id,
                    expected_health_version=version,
                    force=blocking,
                )
            except StateConflict as error:
                if str(error) == "HEALTH_SNAPSHOT_CHANGED":
                    self._marker_refused(run_id, blocking)
                continue
            except Exception:
                continue
            with self._gate:
                self._pending_health_markers.discard(run_id)
        with self._gate:
            self._defer_marker_pending = bool(self._pending_health_markers)
            self._next_defer_retry = started + 1.0 if self._defer_marker_pending else 0.0

    def _marker_refused(self, run_id: str, blocking: bool) -> None:
        """A version CAS refusal sets no flag: drop a resolved run's marker, else adopt.

        Called inside the marker retry's except handler: nothing here may escape."""
        try:
            with self._gate:
                if run_id not in self._pending_health_markers:
                    return  # resolved meanwhile: nothing more to persist for it
            current = self._health_call(
                self.library.capture_health, self.session_id, for_capture=True, force=blocking
            )
            version = current.get("health_version")
            with self._gate:
                if (
                    type(version) is int
                    and current.get("capture_run_id") == self._capture_run_id
                    and current.get("run_status") == "OPEN"
                ):
                    self._health_version = version
        except Exception:
            return  # the marker stays pending for the next opportunity

    def _resolve_attempt(self, run_id: str, event: str | None) -> bool:
        """One resolution opportunity; raises. B1 (event None) writes OPEN try-only;
        B2/B3 confirm the pause/stop and close the run in the same write (force)."""
        for attempt in range(2):
            with self._gate:
                if run_id != self._capture_run_id:
                    return False
                self._checkpoint_seq += 1  # every attempt: never one seq with two payloads
            snapshot = self._health_record()
            receipt = None
            if event is not None:
                for value in snapshot["tracks"].values():
                    value["state"], value["reason"] = transition_track(
                        value["state"], value["reason"], event
                    )
                receipt = CaptureReceipt(
                    run_id, not self._accepting, self._sources_ack, not self.worker_alive, False
                )
            try:
                version = self._health_call(
                    self.library.resolve_capture_health_deferral,
                    self.session_id,
                    snapshot,
                    expected_health_version=self._health_version,
                    run_id=run_id,
                    receipt=receipt,
                    force=event is not None,
                )
            except StateConflict as error:
                if str(error) != "HEALTH_SNAPSHOT_CHANGED" or attempt:
                    raise
                current = self._health_call(
                    self.library.capture_health,
                    self.session_id,
                    for_capture=True,
                    force=event is not None,
                )
                with self._gate:
                    if (
                        current.get("capture_run_id") != run_id
                        or current.get("run_status") != "OPEN"
                    ):
                        raise StateConflict("HEALTH_EVENT_CONFLICT") from error
                    self._health_version = current["health_version"]
                    self._checkpoint_seq = max(self._checkpoint_seq, current["checkpoint_seq"])
                continue
            self._resolved(run_id, snapshot, version, event)
            return True
        return False

    def _resolve_or_classify(self, run_id: str, event: str | None) -> bool:
        """Every Exception of a resolution opportunity is classified and swallowed (I1)."""
        try:
            return self._resolve_attempt(run_id, event)
        except Exception as error:
            with self._gate:
                if self._resolvable(error):
                    self._next_resolve_attempt = time.monotonic() + 1.0
                else:
                    self._observation_unknown_runs.add(run_id)
            return False

    def _resolvable_run(self) -> str | None:
        run_id = self._capture_run_id
        if (
            self._writer_error is not None
            or run_id not in self._write_deferred_runs
            or run_id in self._observation_unknown_runs
            or not self._health_started
        ):
            return None
        return run_id

    def _try_resolve_open(self) -> bool | None:
        """B1: at most one try-only resolution per second, before any marker retry.

        None: not attempted; otherwise whether it resolved. Either way an attempted
        opportunity makes no other health write (one COMMIT per opportunity)."""
        run_id = self._resolvable_run()
        if run_id is None or time.monotonic() < self._next_resolve_attempt:
            return None
        return self._resolve_or_classify(run_id, None)

    def _resolve_closing(self, event: str) -> bool:
        """B2/B3: independent of _control_health_pending (P08bR3-01)."""
        run_id = self._resolvable_run()
        if run_id is None:
            return False
        return self._resolve_or_classify(run_id, event)

    def _resolved(
        self, run_id: str, snapshot: dict[str, Any], version: int, event: str | None
    ) -> None:
        """One _gate block: drop this run's debt and record the write as its checkpoint."""
        with self._gate:
            self._pending_health_markers.discard(run_id)
            self._defer_marker_pending = (
                bool(self._pending_health_markers) or run_id in self._observation_unknown_runs
            )
            self._deferred_health_runs.discard(run_id)
            self._write_deferred_runs.discard(run_id)
            self._health_deferred = run_id in self._observation_unknown_runs
            self._next_resolve_attempt = 0.0
            self._health_version = version
            committed = {e["event_id"] for e in snapshot["events"]}
            self._pending_events = [
                e for e in self._pending_events if e["event_id"] not in committed
            ]
            self._persisted_checkpoint = {
                "checkpoint_seq": snapshot["checkpoint_seq"],
                "health_version": version,
                "tracks": {k: v["dropped_frames"] for k, v in snapshot["tracks"].items()},
            }
            if event is None:
                self._last_checkpoint = time.monotonic()  # this second's checkpoint
            else:
                for track in self._track_health:
                    self._track_event(track, event)
                self._pending_events = []
                self._health_started = False
                self._queue = None
                self._control_health_pending = False

    def _persisted_unknown(self) -> bool:
        """D-5 latch input: the persisted result after recovery, not the control flags."""
        try:
            health = self.library.capture_health(self.session_id)
        except Exception:
            return True
        if health.get("run_status") == "RECOVERED_UNCLEAN":
            return True
        return any(
            value.get("media_loss_unknown") is True or value.get("count_complete") is False
            for value in health.get("tracks", {}).values()
        )

    def _transition(self, target: SessionState) -> None:
        session = self._capture_session()
        self.library.transition(self.session_id, target, session.state_version)

    def _mark_interrupted(self) -> None:
        session = self._capture_session()
        if session.state != SessionState.INTERRUPTED:
            self.library.transition(
                self.session_id, SessionState.INTERRUPTED, session.state_version
            )

    def start(self) -> None:
        if self._capture_session().state != SessionState.CREATED:
            raise RecordingError("START_REQUIRES_CREATED")
        self._begin_epoch()

    def _begin_epoch(self) -> None:
        self._retry_defer_markers(force=True)
        # Resolve the old run before replacing its actual ACK and pending facts.
        if self.session_id in self.library._sql_fenced:
            self._capture_session()
        with self._gate:
            self._queue = BoundedCaptureQueue(self.max_blocks, self.max_bytes)
            self._epochs = {track: uuid.uuid4().hex for track in self.formats}
            self._track_health = {
                track: {
                    "epoch_id": epoch,
                    "accepted_frames": 0,
                    "dropped_frames": 0,
                    "last_accepted_sequence": None,
                    "gaps": [],
                    "state": "UNAVAILABLE",
                    "reason": "STARTING",
                    "detail_complete": True,
                    "device_lost_frames": 0,
                    "media_loss_unknown": False,
                    "loss_ranges": [],
                }
                for track, epoch in self._epochs.items()
            }
            self._writer_error = None
            self._capture_run_id = uuid.uuid4().hex
            self._checkpoint_seq = self._event_ordinal = 0
            self._pending_events = []
            self._last_positions = {}
            self._sources_ack = not self._source_managed
            self._health_started = False
            self._gate_open_ns = None
            self._health_deferred = False
            self._next_resolve_attempt = 0.0
            self._display_unknown_latch = False
            self._defer_marker_pending = bool(self._pending_health_markers)
            self._persisted_checkpoint = None
            self._open_observation_gaps = {}
            self._cutoff_ns = None
            self._seals = queue.Queue(maxsize=self._seal_capacity)
            self._backlog.reset()  # leaf lock under the gate (I7 allows; never reversed)
            self._writer_load.reset()  # DEF-WRITER-THROUGHPUT N1, the same rule
            self._sealer = threading.Thread(
                target=self._seal_loop,
                args=(self._seals,),
                name=f"recoryn-sealer-{self.session_id}",
                daemon=False,
            )
            self._thread = threading.Thread(
                target=self._consume, name=f"recoryn-writer-{self.session_id}", daemon=False
            )
        try:
            self._sealer.start()
            self._thread.start()
        except BaseException:
            # G15R-02: a thread that cannot start leaves nothing running that keeps
            # the session live. The sealer only stops on _STOP, which the consumer
            # would have sent; the handles go so join and is_live see no workers.
            self._health_stop.set()
            if self._sealer.is_alive():
                self._seals.put(_STOP)
                self._sealer.join()
            self._queue.close()
            self._sealer = self._thread = None
            raise
        try:
            session = self._capture_session()
            self._health_version = self.library.begin_capture_health(
                self.session_id, self._health_record(), expected_state_version=session.state_version
            )
        except Exception:
            # Health is ancillary; only the session state is required for capture.
            self._defer_health()
            try:
                if self._capture_session().state != SessionState.RECORDING:
                    self._transition(SessionState.RECORDING)
            except BaseException:
                self._health_stop.set()
                self._queue.close()
                self._thread.join()
                self._sealer.join()
                raise
        with self._gate:
            self._health_started = True
            self._last_checkpoint = time.monotonic()
            if not self._health_deferred:
                self._persisted_checkpoint = {
                    "checkpoint_seq": 0,
                    "health_version": self._health_version,
                    "tracks": {track: 0 for track in self.formats},
                }
            self._gate_open_ns = time.monotonic_ns()
            self._accepting = True
        # DEF-G15-R1: the health thread starts after begin (I6), in its own try; a
        # failure is a write deferral and start() still succeeds.
        stop = threading.Event()
        assert self._thread is not None and self._queue is not None
        health = threading.Thread(
            target=self._health_loop,
            args=(self._capture_run_id, stop, self._thread, self._queue),
            name=f"recoryn-health-{self.session_id}",
            daemon=False,
        )
        self._health_stop, self._health_abnormal = stop, None
        try:
            health.start()
        except Exception:
            self._health_thread = None
            self._health_write_deferred()
        else:
            self._health_thread = health

    def _health_record(self) -> dict[str, Any]:
        with self._gate:
            return {
                "schema_version": 2,
                "session_id": self.session_id,
                "capture_run_id": self._capture_run_id,
                "process_clock_id": _PROCESS_CLOCK_ID,
                "checkpoint_seq": self._checkpoint_seq,
                "event_ordinal": self._event_ordinal,
                "gate_open_mono_ns": self._gate_open_ns,
                "observed_mono_ns": time.monotonic_ns(),
                "tracks": {
                    track: _copy_track(value) for track, value in self._track_health.items()
                },
                "events": [dict(event) for event in self._pending_events],
                "queue": self._queue.snapshot() if self._queue is not None else None,
            }

    def _gap(
        self,
        track: str,
        reason: str,
        *,
        start: int | None = None,
        end: int | None = None,
        frames: int | None = None,
        source_clock: bool = False,
    ) -> None:
        health = self._track_health[track]
        if reason == "NO_PACKETS" and track in self._open_observation_gaps:
            return
        self._event_ordinal += 1
        identity = stable_id(self.session_id, self._capture_run_id, track, self._event_ordinal)
        source = {
            "QUEUE_DROP": "APP_QUEUE",
            "STORAGE_FAILED": "STORAGE",
            "PAUSE": "CONTROL",
            "SUSPEND": "CONTROL",
        }.get(reason, "DEVICE")
        quality = (
            "EXACT_SOURCE"
            if source_clock and start is not None and end is not None
            else "OBSERVED_CONTROL"
            if source == "CONTROL"
            else "UNKNOWN"
        )
        if source == "DEVICE" and frames is not None:
            health["device_lost_frames"] += frames
        if source != "CONTROL":
            if quality == "EXACT_SOURCE":
                assert start is not None and end is not None
                ranges = health["loss_ranges"]
                if ranges and start <= ranges[-1][1] and end >= ranges[-1][0]:
                    ranges[-1][0] = min(ranges[-1][0], start)
                    ranges[-1][1] = max(ranges[-1][1], end)
                elif len(ranges) < 256:
                    ranges.append([start, end])
                else:
                    health["media_loss_unknown"] = True
                while (
                    len(ranges) > 1
                    and ranges[-1][0] <= ranges[-2][1]
                    and ranges[-1][1] >= ranges[-2][0]
                ):
                    end_range = ranges.pop()
                    ranges[-1] = [
                        min(ranges[-1][0], end_range[0]),
                        max(ranges[-1][1], end_range[1]),
                    ]
            else:
                health["media_loss_unknown"] = True
        if len(self._pending_events) >= 256 and reason not in {
            "PAUSE",
            "SUSPEND",
            "DEVICE_LOST",
            "STORAGE_FAILED",
        }:
            health["detail_complete"] = False
            return
        fact = GapFact(
            self.session_id,
            self._capture_run_id,
            track,
            health["epoch_id"],
            identity,
            identity,
            self._event_ordinal,
            reason,
            source,
            "source" if quality == "EXACT_SOURCE" else _PROCESS_CLOCK_ID,
            start,
            end,
            quality,
            frames,
            "EXACT" if frames is not None else "UNKNOWN",
            end is None,
            True,
            observation_bounds=(None, None)
            if quality == "EXACT_SOURCE"
            else (health.get("last_observed_mono_ns"), time.monotonic_ns()),
        ).to_dict()
        if reason == "NO_PACKETS":
            self._open_observation_gaps[track] = fact
        if len(self._pending_events) < 256:
            self._pending_events.append(fact)
        else:
            health["detail_complete"] = False
            if reason in {"PAUSE", "SUSPEND", "DEVICE_LOST", "STORAGE_FAILED"}:
                # Keep control/lifetime facts; omitted detail is explicit, counters remain.
                for index, old in enumerate(self._pending_events):
                    if old["reason"] in {"QUEUE_DROP", "DEVICE_DISCONTINUITY", "NO_PACKETS"}:
                        self._pending_events.pop(index)
                        self._pending_events.append(fact)
                        break

    def _close_observation_gap(self, track: str) -> None:
        opening = self._open_observation_gaps.pop(track, None)
        if opening is None:
            return
        self._event_ordinal += 1
        event = {
            **opening,
            "event_id": stable_id(opening["gap_id"], "close"),
            "kind": "CLOSE",
            "open": False,
            "ordinal": self._event_ordinal,
            "observation_bounds": (opening["observation_bounds"][0], time.monotonic_ns()),
        }
        if len(self._pending_events) < 256:
            self._pending_events.append(event)
        else:
            self._track_health[track]["detail_complete"] = False

    def _track_event(self, track: str, event: str) -> None:
        health = self._track_health[track]
        health["state"], health["reason"] = transition_track(
            health["state"], health["reason"], event
        )

    def observe_health(self, track: str, epoch: str, event: dict[str, Any]) -> bool:
        """Current source observations only; backend rejected totals are never re-added."""
        with self._gate:
            if self._epochs.get(track) != epoch or not self._health_started or not self._accepting:
                return False
            try:
                kind = event.get("event")
                if kind == "ready":
                    self._track_event(track, "READY")
                elif kind == "error":
                    if self._track_health[track]["reason"] != "DEVICE_LOST":
                        self._track_event(track, "DEVICE_LOST")
                        self._gap(track, "DEVICE_LOST")
                elif kind == "idle":
                    self._track_event(track, "NO_PACKETS")
                    self._gap(track, "NO_PACKETS")
            except Exception:
                self._observation_failed()
            return True

    def sources_released(self) -> None:
        """Called by the control owner only after every source.stop returned."""
        with self._gate:
            self._sources_ack = True

    def _checkpoint_health(self, *, force: bool = False) -> None:
        if self._try_resolve_open() is not None:
            return
        if self._defer_marker_pending:
            if self._health_deferred and self._capture_run_id not in self._deferred_health_runs:
                self._defer_health()
            else:
                self._retry_defer_markers(force=force)
        if self._health_deferred:
            return
        try:
            self._write_health_checkpoint(force=force)
        except Exception as error:
            self._defer_health(error)

    def _write_health_checkpoint(self, *, force: bool = False) -> None:
        if self._health_deferred:
            return
        if not self._health_started or (not force and time.monotonic() - self._last_checkpoint < 1):
            return
        with self._gate:
            self._checkpoint_seq += 1
        snapshot = self._health_record()
        try:
            version = self._health_call(
                self.library.checkpoint_capture_health,
                self.session_id,
                snapshot,
                expected_health_version=self._health_version,
                force=force,
            )
        except StateConflict as error:
            if str(error) != "HEALTH_SNAPSHOT_CHANGED":
                raise
            # An opportunistic checkpoint may be deferred; pending facts stay in RAM.
            try:
                current = self._health_call(
                    self.library.capture_health, self.session_id, for_capture=True, force=force
                )
            except StateConflict as changed:
                if str(changed) != "HEALTH_SNAPSHOT_CHANGED":
                    raise
                return
            with self._gate:
                if (
                    current.get("capture_run_id") != self._capture_run_id
                    or current.get("run_status") != "OPEN"
                ):
                    raise StateConflict("HEALTH_EVENT_CONFLICT") from error
                self._health_version = current["health_version"]
                self._checkpoint_seq = max(self._checkpoint_seq, current["checkpoint_seq"])
            return
        with self._gate:
            self._health_version = version
            committed = {e["event_id"] for e in snapshot["events"]}
            self._pending_events = [
                e for e in self._pending_events if e["event_id"] not in committed
            ]
            self._last_checkpoint = time.monotonic()
            self._persisted_checkpoint = {
                "checkpoint_seq": snapshot["checkpoint_seq"],
                "health_version": version,
                "tracks": {k: v["dropped_frames"] for k, v in snapshot["tracks"].items()},
            }

    def submit(self, item: CaptureItem) -> bool:
        fragments = packet_blocks(item)
        block = fragments[0]
        with self._gate:
            if not self._accepting:
                return False
            if (
                block.session_id != self.session_id
                or block.track_id not in self.formats
                or block.format != self.formats[block.track_id]
                or block.epoch_id != self._epochs[block.track_id]
            ):
                raise ValidationError("Block does not match the active track and epoch")
            assert self._queue is not None
            if self._track_health[block.track_id]["reason"] == "DEVICE_LOST":
                return False
            accepted = (
                self._queue.offer(block)
                if isinstance(item, PCMBlock)
                else self._queue.offer_packet(fragments)
            )
            try:
                if isinstance(item, PCMBlock):
                    self._observe_block(block, accepted)
                else:
                    self._observe_block(
                        block, accepted, packet_frames=sum(part.frame_count for part in fragments)
                    )
            except Exception:
                self._observation_failed()
            return accepted

    def _observe_block(
        self, block: PCMBlock, accepted: bool, *, packet_frames: int | None = None
    ) -> None:
        frame_count = block.frame_count if packet_frames is None else packet_frames
        position = block.device_frame_position
        if position is not None and position + frame_count >= 2**63:
            position = None
        health = self._track_health[block.track_id]
        if accepted:
            self._close_observation_gap(block.track_id)
            health["accepted_frames"] += frame_count
            health["last_accepted_sequence"] = block.sequence
            health["last_observed_mono_ns"] = time.monotonic_ns()
            self._track_event(
                block.track_id,
                "BAD_CLOCK" if "TIMESTAMP_ERROR" in block.flags else "ACCEPT_GOOD",
            )
        else:
            health["dropped_frames"] += frame_count
            self._track_event(block.track_id, "QUEUE_REJECT")
            position = None if "TIMESTAMP_ERROR" in block.flags else position
            self._gap(
                block.track_id,
                "QUEUE_DROP",
                start=position,
                end=position + frame_count if position is not None else None,
                frames=frame_count,
                source_clock=True,
            )
            gaps: list[dict[str, Any]] = health["gaps"]
            # Coalesce adjacent drops to keep metadata bounded under sustained overload.
            if gaps and gaps[-1]["last_sequence"] + 1 == block.sequence:
                gaps[-1]["last_sequence"] = block.sequence
                gaps[-1]["frame_count"] += frame_count
            elif len(gaps) < 256:
                gaps.append(
                    {
                        "reason": "QUEUE_DROP",
                        "first_sequence": block.sequence,
                        "last_sequence": block.sequence,
                        "frame_count": frame_count,
                        "capture_mono_ns": block.capture_mono_ns,
                    }
                )
            else:
                health["gap_detail_truncated"] = True
        previous = self._last_positions.get(block.track_id)
        if position is not None and "TIMESTAMP_ERROR" not in block.flags:
            if previous is not None and position > previous:
                self._track_event(block.track_id, "DEVICE_DISCONTINUITY")
                self._gap(
                    block.track_id,
                    "DEVICE_DISCONTINUITY",
                    start=previous,
                    end=position,
                    frames=position - previous,
                    source_clock=True,
                )
            elif (
                "DATA_DISCONTINUITY" in block.flags or previous is not None and position < previous
            ):
                self._track_event(block.track_id, "DEVICE_DISCONTINUITY")
                self._gap(block.track_id, "DEVICE_DISCONTINUITY")
            self._last_positions[block.track_id] = position + frame_count
        elif "DATA_DISCONTINUITY" in block.flags:
            self._last_positions.pop(block.track_id, None)
            self._gap(block.track_id, "DEVICE_DISCONTINUITY")
        else:
            # A bad/missing clock packet still contains accepted PCM; do not
            # bridge over it and falsely count those frames as device loss.
            self._last_positions.pop(block.track_id, None)
            if not health["media_loss_unknown"]:
                self._gap(block.track_id, "DEVICE_DISCONTINUITY")

    def _hand_off(self, seals: queue.Queue[Any], writer: ChunkWriter) -> None:
        """Give a full chunk to the sealer; wait while its FIFO is full."""
        self._backlog.handing(writer)  # counted first: the sealer may take it at once
        started, blocked = self._backlog.clock(), False
        try:
            while True:
                if self._writer_error is not None:
                    raise RecordingError("SEALER_FAILED")
                try:
                    seals.put(writer, timeout=0.1)
                    break
                except queue.Full:
                    if not blocked:
                        blocked = True
                        self._backlog.blocked(started)  # SD-2: since the first put
                    continue
        except BaseException:
            self._backlog.withdrawn(writer)
            raise
        self._backlog.handed()

    def _batch_cap(self, block: PCMBlock) -> int:
        """W1: a writer's frame limit in one take (k_max per track, read at each take)."""
        rate = self.formats[block.track_id].sample_rate
        return max(0, int(float(storage_chunks.WRITE_BATCH_MS) * rate / 1000))

    def _append_staged(self, writer: ChunkWriter, blocks: list[PCMBlock]) -> None:
        load = self._writer_load
        load.begin()
        started = time.monotonic()
        try:
            writer.append_batch(blocks)
        finally:
            load.end(
                len(blocks),
                sum(block.frame_count for block in blocks),
                self.formats[blocks[0].track_id].sample_rate,
                time.monotonic() - started,
            )

    def _consume(self) -> None:
        writers: dict[tuple[str, str], ChunkWriter] = {}
        frames: dict[tuple[str, str], int] = {}
        pending = self._queue
        seals = self._seals
        assert pending is not None and seals is not None
        load = self._writer_load
        try:
            while True:
                if self._writer_error is not None:
                    raise RecordingError("SEALER_FAILED")
                try:
                    taken = pending.get_many(self._batch_cap, timeout=0.1)
                except queue.Empty:
                    load.took(0.0)
                    continue
                except EOFError:
                    break
                facts = pending.snapshot()
                load.took(float(facts["queued_blocks"]) / max(1, int(facts["max_blocks"])))
                # W1: blocks gather per writer in queue order; a writer that completes its
                # chunk writes and hands off at once (the hand-off order stays the queue
                # order of completing blocks); the rest write at the end of the take.
                staged: dict[tuple[str, str], list[PCMBlock]] = {}
                for block in taken:
                    key = (block.track_id, block.epoch_id)
                    if key not in writers:
                        writers[key] = ChunkWriter(self.library.root, block)
                        frames[key] = 0
                    staged.setdefault(key, []).append(block)
                    frames[key] += block.frame_count
                    if (
                        frames[key] >= self.chunk_frames
                        and block.fragment_index + 1 == block.fragment_count
                    ):
                        self._append_staged(writers[key], staged.pop(key))
                        # The sealer owns it from here; the writer stays active until
                        # its catalog registration, so a delete waits for it.
                        self._hand_off(seals, writers[key])
                        del writers[key]
                        frames.pop(key)
                for key, blocks in staged.items():
                    self._append_staged(writers[key], blocks)
            for key in list(writers):
                self._hand_off(seals, writers[key])
                del writers[key]
        except Exception as error:
            self._fail(error)
            pending.close()
            for writer in writers.values():
                try:
                    writer.abort()
                except Exception:
                    # The original failure remains primary. Recovery inspects staging.
                    pass
            try:
                self._mark_interrupted()
            except Exception:
                # A failed metadata store/deletion intent must not restart capture.
                # health_snapshot still reports the in-memory storage failure.
                pass
        finally:
            # The sealer drains everything handed off before this marker.
            seals.put(_STOP)

    def _seal_loop(self, seals: queue.Queue[Any]) -> None:
        """Verify, publish and register handed-off chunks in FIFO order."""
        failed = False
        while True:
            item = seals.get()
            if item is _STOP:
                return
            if failed or self._writer_error is not None:
                self._backlog.taken(item, sealing=False)
                try:
                    item.abort()  # staging stays for recovery
                except Exception:
                    pass
                continue
            self._backlog.taken(item, sealing=True)
            item.hold()
            try:
                item.seal()
                # The held writer's capability lets registration skip a second full
                # verification of the bundle this sealer verified once.
                capability = item.capability
                if capability is None:
                    raise RecordingError("SEALER_CAPABILITY_MISSING")
                with self.library._capture_registration(
                    self, self._control_registration, capability
                ):
                    self.library.register_chunk(capability)
                self._backlog.finished(registered=True)
            except Exception as error:
                self._backlog.finished(registered=False)
                failed = True
                self._fail(error)
                try:
                    item.abort()  # idempotent; an unsealed staging stays for recovery
                except Exception:
                    pass
                try:
                    self._mark_interrupted()
                except Exception:
                    pass
            finally:
                item.unhold()

    def _join_workers(self, timeout: float | None) -> None:
        deadline = None if timeout is None else time.monotonic() + timeout
        for thread in (self._thread, self._health_thread, self._sealer):
            if thread is None:
                continue
            thread.join(None if deadline is None else max(0.0, deadline - time.monotonic()))
            if thread.is_alive():
                # Keep storage ownership until the caller has joined the writer.
                raise RecordingError("WRITER_ACK_PENDING")

    def _flush_control_health(self) -> None:
        """Persist known drained facts, retaining conservative uncertainty/debt."""
        if self.worker_alive:
            raise RecordingError("WRITER_ACK_PENDING")
        current = self.library.capture_health(self.session_id, for_capture=True)
        if (
            current.get("capture_run_id") not in (None, self._capture_run_id)
            and current.get("run_status") == "OPEN"
        ):
            raise StateConflict("HEALTH_EVENT_CONFLICT")
        with self._gate:
            self._checkpoint_seq = (
                max(
                    self._checkpoint_seq,
                    current.get("checkpoint_seq", 0)
                    if current.get("capture_run_id") == self._capture_run_id
                    else 0,
                )
                + 1
            )
        snapshot = self._health_record()
        for track, value in snapshot["tracks"].items():
            prior = current.get("tracks", {}).get(track, {})
            if prior.get("media_loss_unknown") is True:
                value["media_loss_unknown"] = True
            if prior.get("detail_complete") is False:
                value["detail_complete"] = False
        version = self.library._checkpoint_control_health(
            self.session_id,
            snapshot,
            expected_health_version=current.get("health_version", 0),
            receipt=CaptureReceipt(
                self._capture_run_id,
                not self._accepting,
                self._sources_ack,
                not self.worker_alive,
                self._writer_error is not None,
            ),
        )
        with self._gate:
            self._health_version = version
            committed = {event["event_id"] for event in snapshot["events"]}
            self._pending_events = [
                event for event in self._pending_events if event["event_id"] not in committed
            ]
            self._control_health_pending = False
            # OPEN is intentional: explicit recovery retains UNKNOWN/debt. This
            # successful known-fact CAS is not a fabricated CLOSED receipt.

    def _drain(self, timeout: float | None) -> None:
        self._health_stop.set()
        with self._gate:
            self._accepting = False
            if self._queue is not None:
                self._queue.close()
            first_cutoff = self._cutoff_ns is None
            if first_cutoff:
                self._cutoff_ns = time.monotonic_ns()
                try:
                    for track in self._track_health:
                        self._close_observation_gap(track)
                except Exception:
                    self._observation_failed()
            cutoff = self._cutoff_ns
            if first_cutoff and self._control_reason in {"PAUSE", "SUSPEND"}:
                try:
                    for track in self._track_health:
                        self._gap(track, self._control_reason, start=cutoff)
                except Exception:
                    self._observation_failed()
        self._join_workers(timeout)
        if self._health_abnormal == self._capture_run_id:
            self._health_write_deferred()  # DEF-G15-R1: an abnormal health thread end
        # B3: resolution and the PAUSE/STOP close in one write; a success skips the
        # marker retry, the control flush and the finish below (P08bR3-01).
        resolved = self._resolve_closing(
            "PAUSE_CONFIRMED" if self._control_reason in {"PAUSE", "SUSPEND"} else "STOP_CONFIRMED"
        )
        if not resolved and self._defer_marker_pending:
            if self._health_deferred and self._capture_run_id not in self._deferred_health_runs:
                self._defer_health()
            self._retry_defer_markers(force=True, blocking=True)
        try:
            if resolved:
                pass
            elif self._writer_error is None and self._health_deferred:
                self._control_health_pending = True
                self._flush_control_health()
            if not resolved and self._writer_error is None and not self._health_deferred:
                with self._gate:
                    for track in self._track_health:
                        self._track_event(
                            track,
                            "PAUSE_CONFIRMED"
                            if self._control_reason in {"PAUSE", "SUSPEND"}
                            else "STOP_CONFIRMED",
                        )
                    self._checkpoint_seq += 1
                snapshot = self._health_record()
                self._health_version = self.library.finish_capture_health(
                    self.session_id,
                    snapshot,
                    expected_health_version=self._health_version,
                    receipt=CaptureReceipt(
                        self._capture_run_id,
                        not self._accepting,
                        self._sources_ack,
                        not self.worker_alive,
                        False,
                    ),
                )
                with self._gate:
                    self._persisted_checkpoint = {
                        "checkpoint_seq": snapshot["checkpoint_seq"],
                        "health_version": self._health_version,
                        "tracks": {k: v["dropped_frames"] for k, v in snapshot["tracks"].items()},
                    }
                    self._pending_events = []
                    self._health_started = False
                    self._queue = None
            elif not resolved and self._writer_error is not None:
                # Preserve the last observable failure/prefix without issuing a close ACK.
                self._checkpoint_health(force=True)
        except Exception as error:
            self._defer_health(error)
        if self._writer_error is not None:
            self._mark_interrupted()
            raise RecordingError("STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED") from self._writer_error

    def pause(self, timeout: float | None = 5.0, *, reason: str = "PAUSE") -> None:
        drained = False

        def quiesce() -> None:
            nonlocal drained
            self._control_reason = reason
            self._drain(timeout)
            drained = True

        if (
            self._capture_session(quiesce=quiesce if reason in {"PAUSE", "SUSPEND"} else None).state
            != SessionState.RECORDING
        ):
            raise RecordingError("PAUSE_REQUIRES_RECORDING")
        if reason not in {"PAUSE", "SUSPEND"}:
            raise ValidationError("HEALTH_UNREADABLE")
        self._control_reason = reason
        if not drained:
            self._drain(timeout)
        self._transition(SessionState.PAUSED)

    def resume(self) -> None:
        if self._capture_session().state != SessionState.PAUSED:
            raise RecordingError("RESUME_REQUIRES_PAUSED")
        self._resolve_closing("PAUSE_CONFIRMED")  # B2 (i): the paused run, before a new run
        if self._control_health_pending:
            self._flush_control_health()
        self._begin_epoch()

    def stop(
        self, timeout: float | None = 5.0, *, health_extra: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        drained = False

        def quiesce() -> None:
            nonlocal drained
            self._control_reason = "STOP"
            self._drain(timeout)
            drained = True

        state = self._capture_session(quiesce=quiesce).state
        if state == SessionState.FINALIZED:
            return self.library.finalize_session(
                self.session_id, capture_control=self._capture_control()
            )
        if state not in {SessionState.CREATED, SessionState.RECORDING, SessionState.PAUSED}:
            raise RecordingError("STOP_REQUIRES_ACTIVE_SESSION")
        if state == SessionState.RECORDING:
            self._control_reason = "STOP"
            if not drained:
                self._drain(timeout)
        else:
            if state == SessionState.PAUSED:
                self._resolve_closing("PAUSE_CONFIRMED")  # B2 (ii): before health_extra
            if self._control_health_pending:
                try:
                    self._flush_control_health()
                except Exception as error:
                    self._defer_health(error)
        capture_control = self._capture_control()
        if health_extra is not None:
            try:
                health = self.library.capture_health(self.session_id)
                health.update(health_extra)
                self.library.record_capture_health(self.session_id, health)
            except Exception:
                self._defer_health()
        pending_health = self._health_deferred or bool(self._deferred_health_runs)
        try:
            pending_health = pending_health or self.library.capture_health_pending(self.session_id)
        except Exception:
            self._defer_health()
            pending_health = True
        if pending_health:
            if self._capture_session().state == SessionState.RECORDING:
                self._transition(SessionState.PAUSED)
            if self._control_health_pending:
                recovery = {
                    "health_recovery": {"status": "DEFERRED", "code": "HEALTH_RECOVERY_PENDING"}
                }
            else:
                try:
                    recovery = self.library.recover_session(
                        self.session_id, capture_control=capture_control
                    )
                except Exception:
                    recovery = {
                        "health_recovery": {"status": "DEFERRED", "code": "HEALTH_RECOVERY_PENDING"}
                    }
            if recovery.get("health_recovery", {}).get("status") == "DEFERRED":
                chunks = self.library.chunks(self.session_id)
                return {
                    "session_id": self.session_id,
                    "state": self._capture_session().state.value,
                    "chunk_count": len(chunks),
                    "frame_count": sum(c.frame_count for c in chunks),
                    "manifest_sync_pending": True,
                    "finalized": False,
                    "health_status": "DEFERRED",
                    "health_recovery": recovery["health_recovery"],
                }
            latch = self._persisted_unknown()
            with self._gate:
                self._health_deferred = self._defer_marker_pending = False
                self._deferred_health_runs.clear()
                self._pending_health_markers.clear()
                self._display_unknown_latch = latch
        self._transition(SessionState.FINALIZING)
        return self.library.finalize_session(self.session_id, capture_control=capture_control)

    def join_writer(self) -> None:
        """Retain the Library lock until a timed-out writer has actually stopped."""
        self._health_stop.set()
        with self._gate:
            self._accepting = False
            if self._queue is not None:
                self._queue.close()
        self._join_workers(None)
        self._retire_resource()
