"""DEF-DESKTOP-RETRY-SPIN (g15-seal-mutex-cases.md §22): neighbouring desktop stop attempts start
at least STOP_RETRY_MIN_INTERVAL apart; a failed attempt shorter than that waits only the
remaining time on the recorder's cancel Event, a longer one does not wait, and a cancel wakes it.

- V rows run the real DesktopRecorder.stop() on a virtual clock (the module's _stop_clock and the
  recorder's _stop_cancel are the seams), so every expectation is an exact hand literal.
- R rows use the real clock and assert lower bounds and event-order inequalities only, plus one
  CPU bound and one cancel latency bound (§22.11).
- L rows record through the real Library and RecordingService: the waits never change what is
  stored, hold no lock, and a cancelled stop keeps the media for the next stop.
- M01 compares generated scripts with an independent model of the §22.2 contract.
"""

from __future__ import annotations

import json
import threading
import time
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import recoryn.app.desktop as desktop_module
from recoryn.app.desktop import DesktopRecorder, TrackSelection
from recoryn.app.recording import RecordingError
from recoryn.domain import AudioFormat, PCMBlock, SessionState
from recoryn.storage import Library

pytestmark = pytest.mark.integration

ACK = "WRITER_ACK_PENDING"
OTHER = "STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED"
CAP = 120.0
Step = tuple[float, str]  # (attempt length, "ack" | "cancel" | "ok" | "err")
# RS-3: up to CPython 3.12, Windows time.monotonic() moves in 15.625 ms ticks (QPC from 3.13),
# and an Event wait may end up to a tick early on that clock. A measured spacing of attempt
# starts is therefore bounded below by MIN less 20 ms and two ticks of the clock in use.
RESOLUTION = time.get_clock_info("monotonic").resolution
GAP_FLOOR = 0.5 - 0.02 - 2 * RESOLUTION


class ScriptEnd(Exception):
    """An attempt beyond the row's script: the loop ran longer than the contract allows."""


def measure(label: str, facts: dict[str, Any]) -> None:
    print(f"DRS-MEASURE {label} " + json.dumps(facts, sort_keys=True))


def prop(request: pytest.FixtureRequest, name: str, value: Any) -> None:
    request.node.user_properties.append((name, value))


# --- fakes -----------------------------------------------------------------------------------


class VirtualClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class FakeEvent:
    """The recorder's _stop_cancel on the virtual clock. wait() records its timeout and moves
    the clock by it; at the scripted wait it moves the clock by the offset and is cancelled."""

    def __init__(self, clock: VirtualClock, cancel_at: tuple[int, float] | None) -> None:
        self.clock = clock
        self.cancel_at = cancel_at
        self.flag = False
        self.waits: list[float] = []

    def clear(self) -> None:
        self.flag = False

    def set(self) -> None:
        self.flag = True

    def is_set(self) -> bool:
        return self.flag

    def wait(self, timeout: float | None = None) -> bool:
        assert timeout is not None
        self.waits.append(timeout)
        if self.flag:
            return True
        if self.cancel_at is not None and len(self.waits) - 1 == self.cancel_at[0]:
            self.clock.advance(self.cancel_at[1])
            self.flag = True
            return True
        self.clock.advance(timeout)
        return False


class SpyEvent(threading.Event):
    """A real Event that records each wait: (timeout, entered, result, left, attempts), where
    attempts is what at_entry() returned when the wait was entered (the ended attempts)."""

    def __init__(self, at_entry: Callable[[], int] | None = None) -> None:
        super().__init__()
        self.calls: list[tuple[float | None, float, bool, float, int | None]] = []
        self.entered = threading.Event()
        self.inside = 0
        self.at_entry = at_entry

    def wait(self, timeout: float | None = None) -> bool:
        entered = time.monotonic()
        attempts = None if self.at_entry is None else self.at_entry()
        self.inside += 1
        self.entered.set()
        try:
            result = super().wait(timeout)
        finally:
            self.inside -= 1
        self.calls.append((timeout, entered, result, time.monotonic(), attempts))
        return result


_NEVER = threading.Event()


def real_pause(seconds: float) -> None:
    if seconds > 0:
        _NEVER.wait(seconds)  # blocks without CPU, like a join


class FakeRecording:
    """A RecordingService stand-in whose stop() follows a script of attempts."""

    session_id = "rec"

    def __init__(
        self,
        steps: tuple[Step, ...],
        *,
        increments: tuple[int, ...] = (),
        now: Callable[[], float] = time.monotonic,
        pause: Callable[[float], None] = real_pause,
        on_attempt: Callable[[int], None] | None = None,
    ) -> None:
        self.steps = steps
        self.increments = increments
        self.now = now
        self.pause = pause
        self.on_attempt = on_attempt
        self.epochs: dict[str, str] = {}
        self.recorder: DesktopRecorder | None = None
        self.starts: list[float] = []
        self.ends: list[float] = []
        self.notes: list[float | None] = []
        self.released = 0
        self.joined = 0

    def stop(self, timeout: float | None = 5.0, *, health_extra: Any = None) -> dict[str, Any]:
        index = len(self.starts)
        if index >= len(self.steps):
            raise ScriptEnd(index)
        length, kind = self.steps[index]
        self.starts.append(self.now())
        if self.on_attempt is not None:
            self.on_attempt(index)
        self.pause(length)
        self.ends.append(self.now())
        if kind == "ok":
            return {"state": "FINALIZED", "frame_count": 0}
        if kind == "err":
            raise RecordingError(OTHER)
        if kind == "cancel":
            assert self.recorder is not None
            self.recorder.cancel_stop_retry()
        raise RecordingError(ACK)

    def health_snapshot(self) -> dict[str, Any]:
        # Registrations follow the ended attempts, never the number of reads.
        registered = sum(self.increments[: len(self.ends)])
        return {
            "accepting": False,
            "storage_failed": False,
            "storage_backlog": {"registered": registered},
        }

    def note_stop_retry(self, deadline: float | None) -> None:
        self.notes.append(deadline)

    def sources_released(self) -> None:
        self.released += 1

    def join_writer(self, timeout: float | None = None) -> None:
        self.joined += 1


class FakeLibrary:
    def get_session(self, session_id: str) -> Any:
        return SimpleNamespace(state=SessionState.RECORDING)


def recorder_for(fake: FakeRecording) -> DesktopRecorder:
    recorder = DesktopRecorder(
        cast(Any, FakeLibrary()), lambda device_id, loopback: cast(Any, None)
    )
    recorder.recording = cast(Any, fake)
    fake.recorder = recorder
    return recorder


def limits(patch: pytest.MonkeyPatch, *, window: float, cap: float, minimum: float) -> None:
    patch.setattr(desktop_module, "STOP_RETRY_WINDOW", window)
    patch.setattr(desktop_module, "STOP_RETRY_CAP", cap)
    # raising=False: R3 r4 (BASE) has no such constant, so the same rows run there too.
    patch.setattr(desktop_module, "STOP_RETRY_MIN_INTERVAL", minimum, raising=False)


def outcome_of(error: BaseException | None) -> str | None:
    if error is None:
        return None
    if isinstance(error, RecordingError):
        return str(error.args[0]) if error.args else repr(error)
    return type(error).__name__


# --- V: virtual time -------------------------------------------------------------------------


def ack(length: float) -> Step:
    return (length, "ack")


def rep(pattern: tuple[float, ...], count: int) -> tuple[Step, ...]:
    return tuple(ack(pattern[i % len(pattern)]) for i in range(count))


def every(count: int) -> tuple[int, ...]:
    return (1,) * count


@dataclass(frozen=True)
class VCase:
    steps: tuple[Step, ...]
    starts: tuple[float, ...]
    waits: tuple[float, ...]
    end: float
    outcome: str | None
    window: float = 65.0
    cap: float = CAP
    minimum: float = 0.5
    increments: tuple[int, ...] = ()
    cancel_at: tuple[int, float] | None = None
    via_close: bool = False


@dataclass
class Trace:
    outcome: str | None
    starts: list[float]
    waits: list[float]
    end: float
    notes: list[float | None]
    ack_pending: bool
    mode: str
    joined: int
    fired: bool = False


def run_virtual(
    steps: tuple[Step, ...],
    *,
    window: float,
    cap: float,
    minimum: float,
    increments: tuple[int, ...],
    cancel_at: tuple[int, float] | None,
    via_close: bool,
) -> Trace:
    clock = VirtualClock()
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(desktop_module, "_stop_clock", clock)
        limits(patch, window=window, cap=cap, minimum=minimum)
        fake = FakeRecording(steps, increments=increments, now=clock, pause=clock.advance)
        recorder = recorder_for(fake)
        event = FakeEvent(clock, cancel_at)
        recorder._stop_cancel = cast(Any, event)
        error: BaseException | None = None
        try:
            if via_close:
                recorder.close()
            else:
                recorder.stop()
        except Exception as caught:
            error = caught
        progress = recorder.capture_progress()
    fired = cancel_at is not None and len(event.waits) > cancel_at[0]
    return Trace(
        outcome_of(error),
        fake.starts,
        event.waits,
        clock.now,
        fake.notes,
        progress.ack_pending,
        progress.control_mode,
        fake.joined,
        fired,
    )


def halves(count: int) -> tuple[float, ...]:
    return tuple(i * 0.5 for i in range(count))


V_CASES: dict[str, VCase] = {
    # f2: immediate failures
    "V01": VCase((ack(0), ack(0), ack(0), (0, "ok")), (0, 0.5, 1, 1.5), (0.5,) * 3, 1.5, None),
    "V02": VCase(rep((0,), 133), halves(131), (0.5,) * 130, 65.0, ACK),
    "V03": VCase(rep((0,), 243), halves(241), (0.5,) * 240, 120.0, ACK, increments=every(243)),
    "V04": VCase(rep((0,), 5), (0, 0.5, 1), (0.5,) * 3, 1.125, ACK, cancel_at=(2, 0.125)),
    "V05": VCase((ack(0), ack(0), (0, "cancel")), (0, 0.5, 1), (0.5, 0.5), 1.0, ACK),
    "V06": VCase((ack(0), ack(0), (0, "err")), (0, 0.5, 1), (0.5, 0.5), 1.0, OTHER),
    # f1: long failures (the product path's shape: no wait at all)
    "V07": VCase((ack(1), ack(1), (1, "ok")), (0, 1, 2), (), 3.0, None),
    "V08": VCase(rep((1.0,), 5), (0, 1, 2), (), 3.0, ACK, window=2.5),
    "V09": VCase(rep((1.0,), 6), (0, 1, 2, 3), (), 4.0, ACK, cap=3.5, increments=every(6)),
    "V10": VCase((ack(1), (1, "cancel")), (0, 1), (), 2.0, ACK),
    "V11": VCase((ack(1), (1, "err")), (0, 1), (), 2.0, OTHER),
    # f4: short failures wait only the remaining time (PA-01)
    "V12": VCase((ack(0.25), ack(0.25), (0.25, "ok")), (0, 0.5, 1), (0.25, 0.25), 1.25, None),
    "V13": VCase(rep((0.25,), 6), (0, 0.5, 1, 1.5), (0.25,) * 3, 1.75, ACK, window=1.75),
    "V14": VCase(
        rep((0.25,), 5), (0, 0.5, 1), (0.25, 0.25), 1.25, ACK, cap=1.25, increments=every(5)
    ),
    "V15": VCase(rep((0.25,), 4), (0, 0.5), (0.25, 0.25), 0.875, ACK, cancel_at=(1, 0.125)),
    "V16": VCase((ack(0.25), (0.25, "cancel")), (0, 0.5), (0.25,), 0.75, ACK),
    "V17": VCase((ack(0.25), (0.25, "err")), (0, 0.5), (0.25,), 0.75, OTHER),
    # f3: mixed
    "V18": VCase((ack(0), ack(0.25), ack(1), (0, "ok")), (0, 0.5, 1, 2), (0.5, 0.25), 2.0, None),
    "V19": VCase(
        rep((0, 0.25, 1), 8), (0, 0.5, 1, 2, 2.5, 3), (0.5, 0.25, 0.5, 0.25), 4.0, ACK, window=3.5
    ),
    "V20": VCase(
        rep((0, 0.25, 1), 7),
        (0, 0.5, 1, 2, 2.5),
        (0.5, 0.25, 0.5),
        2.75,
        ACK,
        cap=2.5,
        increments=every(7),
    ),
    "V21": VCase(
        rep((0, 0.25, 1), 6), (0, 0.5, 1, 2), (0.5, 0.25, 0.5), 2.125, ACK, cancel_at=(2, 0.125)
    ),
    "V22": VCase((ack(0), ack(0.25), (1, "cancel")), (0, 0.5, 1), (0.5, 0.25), 2.0, ACK),
    "V23": VCase((ack(0), ack(0.25), (1, "err")), (0, 0.5, 1), (0.5, 0.25), 2.0, OTHER),
    # p1, boundaries, m0, close, w0, cap overshoot
    "V24": VCase(rep((0,), 9), halves(7), (0.5,) * 6, 3.0, ACK, window=2.0, increments=(0, 0, 1)),
    "V25": VCase(
        (ack(0.5), ack(0.4375), ack(0.5625), (0, "ok")),
        (0, 0.5, 1, 1.5625),
        (0.0625,),
        1.5625,
        None,
    ),
    "V26": VCase(rep((0.25,), 6), (0, 0.25, 0.5, 0.75), (), 1.0, ACK, window=1.0, minimum=0.0),
    "V27": VCase(
        (ack(0), ack(0.25), ack(1), (0, "ok")),
        (0, 0.5, 1, 2),
        (0.5, 0.25),
        2.0,
        None,
        via_close=True,
    ),
    "V28a": VCase(rep((1.0,), 3), (0,), (), 1.0, ACK, window=0.0),
    "V28b": VCase(rep((0,), 3), (0,), (), 0.0, ACK, window=0.0),
    "V28c": VCase(rep((0, 0.25, 1), 3), (0,), (), 0.0, ACK, window=0.0),
    "V28d": VCase(rep((0.25,), 3), (0,), (), 0.25, ACK, window=0.0),
    "V29": VCase(
        rep((0,), 6), (0, 0.5, 1, 1.5), (0.5,) * 3, 1.5, ACK, cap=1.25, increments=every(6)
    ),
}


def check_invariants(case: VCase, trace: Trace) -> None:
    """§22.6 secondary invariants: the definition of 'only the remaining time'."""
    lengths = [case.steps[i][0] for i in range(len(trace.starts))]
    for k in range(len(trace.starts) - 1):
        assert trace.starts[k + 1] - trace.starts[k] == max(lengths[k], case.minimum), k
    waited = [
        case.minimum - lengths[k]
        for k in range(len(trace.starts))
        if case.minimum - lengths[k] > 0 and (k < len(trace.starts) - 1 or trace.fired)
    ]
    assert trace.waits == waited
    for k, (_, kind) in enumerate(case.steps):
        if kind == "cancel" and k < len(trace.starts):
            assert len(trace.starts) == k + 1  # no attempt after a cancel


@pytest.mark.parametrize("row", list(V_CASES), ids=list(V_CASES))
def test_virtual_time_row(row: str) -> None:
    """V01..V29 (§22.6): attempt starts, wait arguments, end, notes and ack_pending."""
    case = V_CASES[row]
    trace = run_virtual(
        case.steps,
        window=case.window,
        cap=case.cap,
        minimum=case.minimum,
        increments=case.increments,
        cancel_at=case.cancel_at,
        via_close=case.via_close,
    )
    assert trace.outcome == case.outcome
    assert trace.starts == list(case.starts)
    assert trace.waits == list(case.waits)
    assert trace.end == case.end
    assert trace.notes == [0.0 + case.cap, None]
    assert trace.ack_pending is (case.outcome is not None)
    if case.outcome is None:
        assert trace.mode == "ENDED"
    assert trace.joined == (1 if case.via_close else 0)
    check_invariants(case, trace)


# --- R: real time ----------------------------------------------------------------------------


@dataclass
class RealRun:
    fake: FakeRecording
    spy: SpyEvent
    recorder: DesktopRecorder
    error: BaseException | None
    called: float
    ended: float
    cpu: float
    cancelled_at: list[float] = field(default_factory=list)

    @property
    def gaps(self) -> list[float]:
        return [b - a for a, b in zip(self.fake.starts, self.fake.starts[1:], strict=False)]


def run_real(
    steps: tuple[Step, ...],
    *,
    window: float = 65.0,
    minimum: float = 0.5,
    cancel_after: float | None = None,
) -> RealRun:
    """The real clock and a real Event; a Timer cancels cancel_after s into the first attempt."""
    timers: list[threading.Timer] = []
    cancelled_at: list[float] = []
    with pytest.MonkeyPatch.context() as patch:
        limits(patch, window=window, cap=CAP, minimum=minimum)
        holder: list[DesktopRecorder] = []

        def cancel() -> None:
            cancelled_at.append(time.monotonic())
            holder[0].cancel_stop_retry()

        def on_attempt(index: int) -> None:
            if cancel_after is not None and index == 0:
                timer = threading.Timer(cancel_after, cancel)
                timer.daemon = True
                timers.append(timer)
                timer.start()

        fake = FakeRecording(steps, on_attempt=on_attempt)
        recorder = recorder_for(fake)
        holder.append(recorder)
        spy = SpyEvent(at_entry=lambda: len(fake.ends))
        recorder._stop_cancel = spy
        error: BaseException | None = None
        called, cpu = time.monotonic(), time.thread_time()
        try:
            recorder.stop()
        except Exception as caught:
            error = caught
        cpu, ended = time.thread_time() - cpu, time.monotonic()
        for timer in timers:
            timer.cancel()
            timer.join(5)
    return RealRun(fake, spy, recorder, error, called, ended, cpu, cancelled_at)


def assert_cancel_result(run: RealRun) -> None:
    """PA-03: the literal result of a cancelled retry."""
    assert isinstance(run.error, RecordingError) and run.error.args == (ACK,)
    assert run.recorder.capture_progress().ack_pending is True
    deadline, last = run.fake.notes
    assert last is None and deadline is not None
    assert run.called + CAP <= deadline <= run.fake.starts[0] + CAP


def test_r01_immediate_failures_do_not_spin(request: pytest.FixtureRequest) -> None:
    """R01 (f2·e2): CPU, attempt count and spacing of immediate failures in a 2 s window."""
    run = run_real(rep((0,), 200), window=2.0)
    facts = {"attempts": len(run.fake.starts), "cpu_s": round(run.cpu, 4)}
    facts |= {"elapsed_s": round(run.ended - run.called, 3), "min_gap": round(min(run.gaps), 4)}
    facts["floor"] = round(GAP_FLOOR, 5)
    prop(request, "r01", facts)
    measure("R01", facts)
    assert outcome_of(run.error) == ACK
    assert run.recorder.capture_progress().ack_pending is True
    assert run.cpu <= 0.2
    assert 2 <= len(run.fake.starts) <= 6
    assert min(run.gaps) >= GAP_FLOOR
    assert run.ended - run.called >= 2.0


def test_r02_a_short_failure_waits_only_the_remaining_time(request: pytest.FixtureRequest) -> None:
    """R02 (f4·e2, PA-01): every wait is at most MIN minus the attempt's own length."""
    run = run_real(rep((0.2,), 40), window=1.5)
    taus = [call[0] for call in run.spy.calls]
    lengths = [end - start for start, end in zip(run.fake.starts, run.fake.ends, strict=False)]
    facts = {"taus": [round(t or 0.0, 4) for t in taus], "gaps": [round(g, 4) for g in run.gaps]}
    facts["lengths"] = [round(x, 4) for x in lengths]
    facts["paired"] = [call[4] for call in run.spy.calls]
    prop(request, "r02", facts)
    measure("R02", facts)
    assert outcome_of(run.error) == ACK
    assert len(taus) >= 1
    for tau, entered, _, _, ended in run.spy.calls:
        # O-1: each wait is paired with the attempt that ended just before it was entered,
        # not by order (a slow 0.2 s attempt under load waits nothing and shifts the order).
        assert ended is not None and ended >= 1
        k = ended - 1
        assert run.fake.ends[k] <= entered  # the same pairing read from the clock
        assert tau is not None and 0 < tau <= 0.5 - lengths[k] + 1e-6, (k, tau, lengths[k])
    assert min(run.gaps) >= GAP_FLOOR
    assert run.ended - run.called >= 1.5


def test_r03_long_failures_never_wait(request: pytest.FixtureRequest) -> None:
    """R03 (f1·e1, PA S-13): two 1 s failures then a success: three attempts, no wait."""
    run = run_real((ack(1.0), ack(1.0), (1.0, "ok")))
    prop(request, "r03_elapsed_s", round(run.ended - run.called, 3))
    assert run.error is None
    assert len(run.fake.starts) == 3
    assert run.spy.calls == []
    progress = run.recorder.capture_progress()
    assert progress.ack_pending is False and progress.control_mode == "ENDED"
    assert run.ended - run.called >= 2.0


def test_r04_a_cancel_wakes_the_wait_at_once(request: pytest.FixtureRequest) -> None:
    """R04 (f2·e4, PA-03): a 3 s wait cancelled 0.3 s in ends the stop at once."""
    run = run_real(rep((0,), 40), minimum=3.0, cancel_after=0.3)
    assert run.cancelled_at, "the cancel timer never fired"
    latency = run.ended - run.cancelled_at[0]
    facts = {"attempts": len(run.fake.starts), "latency_s": round(latency, 4)}
    prop(request, "r04", facts)
    measure("R04", facts)
    assert len(run.fake.starts) == 1
    assert all(start < run.cancelled_at[0] for start in run.fake.starts)
    assert_cancel_result(run)
    assert latency <= 1.0


def test_r05_a_cancel_during_a_long_attempt_adds_no_wait(request: pytest.FixtureRequest) -> None:
    """R05 (f1·e5): a cancel inside a 1 s attempt ends the stop after it, without a wait."""
    run = run_real(rep((1.0,), 5), cancel_after=0.3)
    assert run.cancelled_at, "the cancel timer never fired"
    prop(request, "r05_after_attempt_s", round(run.ended - run.fake.ends[0], 4))
    assert len(run.fake.starts) == 1
    assert run.spy.calls == []
    assert_cancel_result(run)


# --- L: the real recording path --------------------------------------------------------------

FMT = AudioFormat(48_000, 1)
FRAMES = 480  # 10 ms
TRACKS = ("mic", "system")
MARK = {"mic": 1, "system": 2}
BLOCKS = 50


class FeedSource:
    """A fake CaptureSource: the test submits blocks through the desktop's own callback."""

    def __init__(self) -> None:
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
        self.identity = (session_id, track_id, epoch_id)
        self.submit = submit
        return FMT

    def stop(self, timeout: float = 5.0) -> None:
        self.submit = None

    def emit(self, index: int) -> tuple[bool, bytes]:
        assert self.identity is not None and self.submit is not None
        session, track, epoch = self.identity
        payload = bytes([index % 251, MARK[track]]) * FRAMES
        stamp = 1_000_000 + index * 10_000_000
        block = PCMBlock(
            session,
            track,
            epoch,
            index,
            FMT,
            FRAMES,
            payload,
            stamp,
            stamp,
            device_frame_position=index * FRAMES,
        )
        return self.submit(block), payload


@contextmanager
def recorded(root: Path) -> Iterator[tuple[DesktopRecorder, Library, dict[str, list[bytes]]]]:
    """Two tracks, BLOCKS distinct 10 ms blocks each, through the real desktop and storage."""
    sources = {track: FeedSource() for track in TRACKS}
    library = Library(root)
    recorder = DesktopRecorder(library, lambda device_id, loopback: cast(Any, sources[device_id]))
    try:
        recorder.start(tuple(TrackSelection(t, t, t == "system", FMT) for t in TRACKS))
        accepted: dict[str, list[bytes]] = {track: [] for track in TRACKS}
        for index in range(BLOCKS):
            for track in TRACKS:
                ok, payload = sources[track].emit(index)
                if ok:
                    accepted[track].append(payload)
        yield recorder, library, accepted
    finally:
        try:
            for _ in range(6):
                try:
                    recorder.close()
                    break
                except RecordingError as error:
                    if error.args != (ACK,):
                        raise
        finally:
            library.close()


def stored(library: Library, session_id: str, track: str) -> bytes:
    chunks = sorted(
        (c for c in library.chunks(session_id) if c.track_id == track),
        key=lambda c: c.first_sequence,
    )
    return b"".join((library.root / c.relative_path / "audio.pcm").read_bytes() for c in chunks)


def assert_every_accepted_frame_stored(
    library: Library, session_id: str, accepted: dict[str, list[bytes]]
) -> None:
    assert library.get_session(session_id).state is SessionState.FINALIZED
    for track in TRACKS:
        assert accepted[track], track
        # Per track, in sequence order: the mic and system originals stay separate.
        assert stored(library, session_id, track) == b"".join(accepted[track]), track


def immediate_failures(
    patch: pytest.MonkeyPatch, recorder: DesktopRecorder, first: int | None
) -> tuple[list[float], list[bool]]:
    """The service's stop raises WRITER_ACK_PENDING at once (without running) for the first
    `first` calls, or while the switch is on (first=None): a stand-in for a future immediate
    failure path. The real stop runs afterwards."""
    service = recorder.recording
    assert service is not None
    real = service.stop
    calls: list[float] = []
    switch = [True]

    def stop(*args: Any, **kwargs: Any) -> Any:
        calls.append(time.monotonic())
        if (first is None and switch[0]) or (first is not None and len(calls) <= first):
            raise RecordingError(ACK)
        return real(*args, **kwargs)

    patch.setattr(service, "stop", stop)
    return calls, switch


def test_l1_waits_never_change_what_is_stored(
    tmp_path: Path, request: pytest.FixtureRequest
) -> None:
    """L1: three immediate failures, their waits, then the real stop: every accepted frame of
    each track is stored in order, and the stop finalizes."""
    with recorded(tmp_path / "library") as (recorder, library, accepted):
        service = recorder.recording
        assert service is not None
        with pytest.MonkeyPatch.context() as patch:
            calls, _ = immediate_failures(patch, recorder, 3)
            spy = SpyEvent()
            recorder._stop_cancel = spy
            result = recorder.stop()
        gaps = [b - a for a, b in zip(calls, calls[1:], strict=False)]
        facts = {"attempts": len(calls), "gaps": [round(g, 4) for g in gaps]}
        facts["accepted"] = {track: len(accepted[track]) for track in TRACKS}
        prop(request, "l1", facts)
        measure("L1", facts)
        # The storage facts first: they hold on BASE too (§22.8); the waits are the change.
        assert result["state"] == "FINALIZED"
        assert result["frame_count"] == FRAMES * sum(len(accepted[t]) for t in TRACKS)
        assert recorder.capture_progress().ack_pending is False
        assert_every_accepted_frame_stored(library, service.session_id, accepted)
        assert len(calls) == 4
        assert len(spy.calls) == 3
        assert all(timeout is not None and 0 < timeout <= 0.5 for timeout, *_ in spy.calls)
        assert min(gaps) >= GAP_FLOOR


def test_l2_a_cancelled_wait_holds_no_lock_and_keeps_the_media(
    tmp_path: Path, request: pytest.FixtureRequest
) -> None:
    """L2: while the stop thread waits, the desktop and recording snapshots still answer; a
    cancel ends the retry with ack pending, and the next stop stores every accepted frame."""
    with recorded(tmp_path / "library") as (recorder, library, accepted):
        service = recorder.recording
        assert service is not None
        box: dict[str, BaseException] = {}
        with pytest.MonkeyPatch.context() as patch:
            limits(patch, window=5.0, cap=CAP, minimum=3.0)
            calls, switch = immediate_failures(patch, recorder, None)
            spy = SpyEvent()
            recorder._stop_cancel = spy

            def stop() -> None:
                try:
                    recorder.stop()
                except BaseException as error:
                    box["error"] = error

            thread = threading.Thread(target=stop, name="drs-l2-stop", daemon=True)
            thread.start()
            try:
                assert spy.entered.wait(5.0), "the stop never waited between attempts"
                progress = recorder.capture_progress()
                health = service.health_snapshot()
                recorder.observations()
                # All three returned while the stop thread was still inside its first wait.
                assert spy.inside == 1 and spy.calls == []
                left = health["storage_backlog"]["stop_retry_left_s"]
                prop(request, "l2_left_s_during_wait", left)
                assert progress.ack_pending is False and isinstance(left, int)
            finally:
                recorder.cancel_stop_retry()
                thread.join(10)
            assert not thread.is_alive()
            error = box.get("error")
            assert isinstance(error, RecordingError) and error.args == (ACK,)
            assert len(calls) == 1
            assert recorder.capture_progress().ack_pending is True
            assert service.health_snapshot()["storage_backlog"]["stop_retry_left_s"] is None
            switch[0] = False
            result = recorder.stop()
        assert result["state"] == "FINALIZED"
        assert recorder.capture_progress().ack_pending is False
        assert_every_accepted_frame_stored(library, service.session_id, accepted)


# --- M01: an independent model of §22.2 ------------------------------------------------------


@dataclass(frozen=True)
class Expected:
    outcome: str | None
    starts: tuple[float, ...]
    waits: tuple[float, ...]
    end: float
    joined: int


def model(case: dict[str, Any]) -> Expected:
    """§22.2 restated: attempts in order; after a failed attempt the cancel, window and cap
    checks give up first; otherwise wait MIN minus the attempt's length when that is positive,
    and a cancel during that wait gives up at once."""
    clock = last_progress = 0.0
    registered = 0
    starts: list[float] = []
    waits: list[float] = []
    for index, (length, kind) in enumerate(case["steps"]):
        attempt = clock
        starts.append(clock)
        clock += length
        if kind == "ok":
            return Expected(None, tuple(starts), tuple(waits), clock, int(case["via_close"]))
        if kind == "err":
            return Expected(OTHER, tuple(starts), tuple(waits), clock, 0)
        current = sum(case["increments"][: index + 1])
        if current > registered:
            registered, last_progress = current, clock
        if kind == "cancel" or clock - last_progress >= case["window"] or clock >= case["cap"]:
            return Expected(ACK, tuple(starts), tuple(waits), clock, 0)
        remaining = case["minimum"] - (clock - attempt)
        if remaining > 0:
            waits.append(remaining)
            cancel_at = case["cancel_at"]
            if cancel_at is not None and len(waits) - 1 == cancel_at[0]:
                return Expected(ACK, tuple(starts), tuple(waits), clock + cancel_at[1], 0)
            clock += remaining
    return Expected("ScriptEnd", tuple(starts), tuple(waits), clock, 0)


LENGTHS = (0.0, 0.0625, 0.125, 0.25, 0.4375, 0.5, 0.5625, 0.75, 1.0)
CASES = st.fixed_dictionaries(
    {
        "steps": st.lists(
            st.tuples(
                st.sampled_from(LENGTHS),
                st.sampled_from(("ack",) * 6 + ("cancel", "ok", "err")),
            ),
            min_size=1,
            max_size=12,
        ).map(tuple),
        "window": st.sampled_from((0.0, 0.75, 1.5, 2.25, 65.0)),
        "cap": st.sampled_from((1.25, 2.5, 120.0)),
        "minimum": st.sampled_from((0.0, 0.5)),
        "increments": st.lists(st.sampled_from((0, 1)), min_size=12, max_size=12).map(tuple),
        "cancel_at": st.one_of(
            st.none(), st.tuples(st.integers(0, 3), st.sampled_from((0.0625, 0.125)))
        ),
        "via_close": st.booleans(),
    }
)


def cell(case: dict[str, Any], expected: Expected) -> tuple[str, ...]:
    failed = [case["steps"][i][0] for i in range(len(expected.starts)) if i < len(case["steps"])]
    if expected.outcome is None or expected.outcome == OTHER:
        failed = failed[:-1]
    if not failed:
        f = "-"
    elif all(x == 0 for x in failed):  # before f1: with MIN 0 an immediate one is f2 (O-2)
        f = "f2"
    elif all(x >= case["minimum"] for x in failed):
        f = "f1"
    elif all(0 < x < case["minimum"] for x in failed):
        f = "f4"
    else:
        f = "f3"
    window = {0.0: "w0", 65.0: "w65"}.get(case["window"], "ws")
    return (f, str(expected.outcome), window, "m0" if case["minimum"] == 0 else "m")


def test_m01_generated_scripts_match_the_model(request: pytest.FixtureRequest) -> None:
    """M01 (§22.9): the real loop on the virtual clock equals the independent model."""
    seen: Counter[tuple[str, ...]] = Counter()

    @settings(max_examples=400, derandomize=True, deadline=None, database=None)
    @given(case=CASES)
    def check(case: dict[str, Any]) -> None:
        expected = model(case)
        trace = run_virtual(
            case["steps"],
            window=case["window"],
            cap=case["cap"],
            minimum=case["minimum"],
            increments=case["increments"],
            cancel_at=case["cancel_at"],
            via_close=case["via_close"],
        )
        assert trace.outcome == expected.outcome
        assert tuple(trace.starts) == expected.starts
        assert tuple(trace.waits) == expected.waits
        assert trace.end == expected.end
        assert trace.notes == [case["cap"], None]
        assert trace.ack_pending is (expected.outcome is not None)
        assert trace.joined == expected.joined
        seen[cell(case, expected)] += 1

    check()
    facts = {"cells": len(seen), "examples": sum(seen.values())}
    prop(request, "m01", facts)
    measure("M01", facts | {"by_cell": {" ".join(k): v for k, v in sorted(seen.items())}})
