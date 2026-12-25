"""DEF-DESKTOP-PAUSE-ACK (docs/testing/desktop-pause-ack-cases.md): the user's pause gets the
stop's progress-based WRITER_ACK_PENDING retry; a suspend pause and the start-failure cleanup
pause stay single-shot.

- V rows run the real DesktopRecorder.pause() on a virtual clock (the module's _stop_clock and
  the recorder's _stop_cancel are the seams); every expectation is a hand literal (§3.1).
- S and B rows pin the single-shot paths and the retry boundary (§3.2, §3.3).
- L1 records through the real Library and RecordingService with one slow seal registration.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest

import recoryn.app.desktop as desktop_module
from recoryn.app.desktop import DesktopRecorder, TrackSelection
from recoryn.app.recording import RecordingError
from recoryn.domain import AudioFormat, PCMBlock, SessionState
from recoryn.storage import Library

pytestmark = pytest.mark.integration

ACK = "WRITER_ACK_PENDING"
OTHER = "STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED"
PRR = "PAUSE_REQUIRES_RECORDING"
Step = tuple[float, str]  # (attempt length, "ack" | "ok" | "err" | "prr" | "os" | "cancel")


class ScriptEnd(Exception):
    """An attempt beyond the row's script: the retry ran longer than the row allows."""


class VirtualClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class FakeEvent:
    """The recorder's _stop_cancel on the virtual clock: wait() records its timeout and moves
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


class ScriptRecording:
    """A RecordingService stand-in whose pause() follows a script of attempts."""

    session_id = "rec"

    def __init__(
        self, steps: tuple[Step, ...], *, increments: tuple[int, ...], clock: VirtualClock
    ) -> None:
        self.steps = steps
        self.increments = increments
        self.clock = clock
        self.epochs: dict[str, str] = {}
        self.recorder: DesktopRecorder | None = None
        self.starts: list[float] = []
        self.ends: list[float] = []
        self.reasons: list[str] = []
        self.notes: list[float | None] = []
        self.released = 0
        self.deferred = 0

    def pause(self, timeout: float | None = 5.0, *, reason: str = "PAUSE") -> None:
        index = len(self.starts)
        if index >= len(self.steps):
            raise ScriptEnd(index)
        length, kind = self.steps[index]
        self.starts.append(self.clock())
        self.reasons.append(reason)
        self.clock.advance(length)
        self.ends.append(self.clock())
        if kind == "ok":
            return
        if kind == "err":
            raise RecordingError(OTHER)
        if kind == "prr":
            raise RecordingError(PRR)
        if kind == "os":
            raise OSError("disk")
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

    def _defer_health(self, error: BaseException | None = None) -> None:
        self.deferred += 1


class SpyLibrary:
    """Records the backend-health persistence with the number of attempts ended by then."""

    def __init__(self, recording: ScriptRecording) -> None:
        self.recording = recording
        self.calls: list[tuple[str, int]] = []

    def get_session(self, session_id: str) -> Any:
        return SimpleNamespace(state=SessionState.RECORDING)

    def capture_health(self, session_id: str) -> dict[str, Any]:
        self.calls.append(("capture_health", len(self.recording.ends)))
        return {}

    def record_capture_health(self, session_id: str, snapshot: dict[str, Any]) -> None:
        self.calls.append(("record_capture_health", len(self.recording.ends)))


def outcome_of(error: BaseException | None) -> str | None:
    if error is None:
        return None
    if isinstance(error, RecordingError):
        return str(error.args[0]) if error.args else repr(error)
    return type(error).__name__


# --- V: virtual time (§3.1) ------------------------------------------------------------------


def ack(length: float) -> Step:
    return (length, "ack")


def acks(count: int) -> tuple[Step, ...]:
    return tuple(ack(0) for _ in range(count))


def halves(count: int) -> tuple[float, ...]:
    return tuple(i * 0.5 for i in range(count))


@dataclass(frozen=True)
class VCase:
    steps: tuple[Step, ...]
    starts: tuple[float, ...]
    waits: tuple[float, ...]
    end: float
    outcome: str | None
    increments: tuple[int, ...] = ()
    cancel_at: tuple[int, float] | None = None
    constants: tuple[tuple[str, float], ...] = ()
    stale_cancel: bool = False  # the cancel Event is already set before the pause starts


V_CASES: dict[str, VCase] = {
    "DPA-V01": VCase(((0, "ok"),), (0,), (), 0.0, None),
    "DPA-V02": VCase((ack(0), ack(0), (0, "ok")), (0, 0.5, 1.0), (0.5, 0.5), 1.0, None),
    "DPA-V03": VCase(acks(133), halves(131), (0.5,) * 130, 65.0, ACK),
    "DPA-V04": VCase(acks(243), halves(241), (0.5,) * 240, 120.0, ACK, increments=(1,) * 243),
    "DPA-V05": VCase(((0, "err"),), (0,), (), 0.0, OTHER),
    "DPA-V06": VCase(((0, "os"),), (0,), (), 0.0, "OSError"),
    "DPA-V07": VCase((ack(0), (0, "err")), (0, 0.5), (0.5,), 0.5, OTHER),
    "DPA-V08": VCase((ack(0), (0, "prr")), (0, 0.5), (0.5,), 0.5, PRR),
    "DPA-V09": VCase((ack(0), (0, "os")), (0, 0.5), (0.5,), 0.5, "OSError"),
    "DPA-V10": VCase(acks(5), (0, 0.5, 1.0), (0.5, 0.5, 0.5), 1.125, ACK, cancel_at=(2, 0.125)),
    "DPA-V11": VCase((ack(0), ack(0), (0, "cancel")), (0, 0.5, 1.0), (0.5, 0.5), 1.0, ACK),
    "DPA-V12": VCase((ack(0.25), ack(0.25), (0.25, "ok")), (0, 0.5, 1.0), (0.25, 0.25), 1.25, None),
    "DPA-V13": VCase((ack(5), ack(5), (5, "ok")), (0, 5, 10), (), 15.0, None),
    "DPA-V14": VCase(
        acks(5), (0, 0.5, 1.0), (0.5, 0.5), 1.0, ACK, constants=(("PAUSE_RETRY_WINDOW", 1.0),)
    ),
    "DPA-V15": VCase(
        acks(3) + ((0, "ok"),),
        (0, 0.5, 1.0, 1.5),
        (0.5, 0.5, 0.5),
        1.5,
        None,
        constants=(("STOP_RETRY_WINDOW", 1.0),),
    ),
    "DPA-V16": VCase(
        acks(7),
        (0, 0.5, 1.0, 1.5, 2.0),
        (0.5, 0.5, 0.5, 0.5),
        2.0,
        ACK,
        increments=(1,) * 7,
        constants=(("PAUSE_RETRY_CAP", 2.0),),
    ),
    # r2 (review RR-M4, N-1): a cancel left set by an earlier retry is cleared at the start.
    "DPA-V17": VCase((ack(0), (0, "ok")), (0, 0.5), (0.5,), 0.5, None, stale_cancel=True),
}


@dataclass
class Trace:
    outcome: str | None
    starts: list[float]
    waits: list[float]
    end: float
    mode: str
    ack_pending: bool
    recording: ScriptRecording
    library: SpyLibrary


def run_virtual(case: VCase, *, reason: str = "PAUSE") -> Trace:
    clock = VirtualClock()
    fake = ScriptRecording(case.steps, increments=case.increments, clock=clock)
    library = SpyLibrary(fake)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(desktop_module, "_stop_clock", clock)
        # raising=False: BASE (the RETRY-SPIN candidate) has no pause constants (§5).
        patch.setattr(desktop_module, "PAUSE_RETRY_WINDOW", 65.0, raising=False)
        patch.setattr(desktop_module, "PAUSE_RETRY_CAP", 120.0, raising=False)
        patch.setattr(desktop_module, "STOP_RETRY_WINDOW", 65.0)
        patch.setattr(desktop_module, "STOP_RETRY_CAP", 120.0)
        patch.setattr(desktop_module, "STOP_RETRY_MIN_INTERVAL", 0.5)
        for name, value in case.constants:
            patch.setattr(desktop_module, name, value, raising=False)
        recorder = DesktopRecorder(cast(Any, library), lambda device_id, loopback: cast(Any, None))
        recorder.recording = cast(Any, fake)
        fake.recorder = recorder
        event = FakeEvent(clock, case.cancel_at)
        event.flag = case.stale_cancel
        recorder._stop_cancel = cast(Any, event)
        error: BaseException | None = None
        try:
            recorder.pause(reason=reason)
        except Exception as caught:
            error = caught
        progress = recorder.capture_progress()
    return Trace(
        outcome_of(error),
        fake.starts,
        event.waits,
        clock.now,
        progress.control_mode,
        progress.ack_pending,
        fake,
        library,
    )


def test_c01_the_retry_defaults_are_pinned() -> None:
    """DPA-C01 (r2, review S3-1 RR-M1): the module defaults, read without any patch. The pause
    window and cap equal the stop's (R3 SD-1: 60 s U2 admission limit plus a slice; 120 s)."""
    defaults = tuple(
        getattr(desktop_module, name, None)
        for name in (
            "PAUSE_RETRY_WINDOW",
            "PAUSE_RETRY_CAP",
            "STOP_RETRY_MIN_INTERVAL",
            "STOP_RETRY_WINDOW",
            "STOP_RETRY_CAP",
        )
    )
    assert defaults == (65.0, 120.0, 0.5, 65.0, 120.0)


@pytest.mark.parametrize("row", list(V_CASES), ids=list(V_CASES))
def test_virtual_time_row(row: str) -> None:
    case = V_CASES[row]
    trace = run_virtual(case)
    assert trace.outcome == case.outcome
    assert tuple(trace.starts) == case.starts
    assert tuple(trace.waits) == case.waits
    assert trace.end == case.end
    assert trace.recording.reasons == ["PAUSE"] * len(case.starts)
    assert trace.recording.notes == []  # the pause never announces a stop retry
    assert trace.recording.released == 1  # the sources close once, outside the retry
    attempts = len(case.starts)
    if case.outcome is None:
        assert (trace.mode, trace.ack_pending) == ("PAUSED", False)
        assert trace.library.calls == [
            ("capture_health", attempts),
            ("record_capture_health", attempts),
        ]
    else:
        assert (trace.mode, trace.ack_pending) == ("STOPPING", True)
        assert trace.library.calls == []


# --- S: single-shot paths (§3.2) -------------------------------------------------------------


def test_s01_a_suspend_pause_is_single_shot() -> None:
    """DPA-S01"""
    trace = run_virtual(VCase((ack(0), (0, "ok")), (0,), (), 0.0, ACK), reason="SUSPEND")
    assert trace.outcome == ACK
    assert trace.starts == [0]
    assert trace.waits == []
    assert trace.recording.reasons == ["SUSPEND"]
    assert (trace.mode, trace.ack_pending) == ("STOPPING", True)


class StartRecording:
    """Enough of RecordingService for DesktopRecorder.start/resume, with a scripted pause."""

    script: list[str] = []
    instances: list[StartRecording] = []

    def __init__(self, library: Any, formats: dict[str, AudioFormat], **_: Any) -> None:
        self.library, self.formats = library, formats
        self.session_id = "s"
        self.epochs = {track: "epoch-1" for track in formats}
        self.accepting = False
        self.pauses: list[tuple[str, str]] = []
        type(self).instances.append(self)

    def start(self) -> None:
        self.accepting, self.library.state = True, SessionState.RECORDING

    def submit(self, block: PCMBlock) -> bool:
        return self.accepting

    def health_snapshot(self) -> dict[str, Any]:
        return {"accepting": self.accepting, "storage_failed": False}

    def observe_health(self, track: str, epoch: str, event: dict[str, Any]) -> bool:
        return True

    def sources_released(self) -> None:
        pass

    def pause(self, timeout: float | None = 5.0, *, reason: str = "PAUSE") -> None:
        kind = type(self).script[len(self.pauses)]
        self.pauses.append((reason, kind))
        if kind == "ack":
            raise RecordingError(ACK)
        self.accepting, self.library.state = False, SessionState.PAUSED

    def resume(self) -> None:
        self.epochs = {track: "epoch-2" for track in self.formats}
        self.accepting, self.library.state = True, SessionState.RECORDING

    def stop(self, **_: Any) -> dict[str, Any]:
        self.accepting, self.library.state = False, SessionState.FINALIZED
        return {"frames": 0}

    def join_writer(self, timeout: float | None = None) -> None:
        pass

    def note_stop_retry(self, deadline: float | None) -> None:
        pass

    def _defer_health(self, error: BaseException | None = None) -> None:
        pass


class StartLibrary:
    state = SessionState.CREATED

    def get_session(self, session_id: str) -> Any:
        return SimpleNamespace(state=self.state)

    def capture_health(self, session_id: str) -> dict[str, Any]:
        return {}

    def record_capture_health(self, session_id: str, snapshot: dict[str, Any]) -> None:
        pass


class StartSource:
    def __init__(self, fail: bool) -> None:
        self.fail = fail

    def start(self, session: str, track: str, epoch: str, submit: Any, on_health: Any) -> Any:
        if self.fail:
            raise RecordingError("DEVICE_UNAVAILABLE")
        return AudioFormat(48000, 1)

    def stop(self, timeout: float = 5.0) -> None:
        pass


def start_recorder(
    patch: pytest.MonkeyPatch, script: list[str], failing: Callable[[int], bool]
) -> tuple[DesktopRecorder, tuple[TrackSelection, ...]]:
    patch.setattr(desktop_module, "RecordingService", StartRecording)
    patch.setattr(StartRecording, "script", script)
    patch.setattr(StartRecording, "instances", [])
    created = [0]

    def factory(device_id: str, loopback: bool) -> Any:
        created[0] += 1
        return StartSource(failing(created[0]))

    recorder = DesktopRecorder(cast(Any, StartLibrary()), factory)
    choices = tuple(
        TrackSelection(track, track, track == "system", AudioFormat(48000, 1))
        for track in ("mic", "system")
    )
    return recorder, choices


def test_s02_the_start_failure_cleanup_pause_is_single_shot() -> None:
    """DPA-S02: the second source fails to start; its cleanup pause is not retried."""
    with pytest.MonkeyPatch.context() as patch:
        recorder, choices = start_recorder(patch, ["ack", "ok"], lambda n: n == 2)
        with pytest.raises(RecordingError) as caught:
            recorder.start(choices)
        assert caught.value.args == ("CAPTURE_START_FAILED_ACK_PENDING",)
        recording = StartRecording.instances[0]
        assert recording.pauses == [("PAUSE", "ack")]
        assert recorder.capture_progress().ack_pending is True


def test_s03_the_resume_failure_cleanup_pause_is_single_shot() -> None:
    """DPA-S03: start, a user pause, then a resume whose source fails: one cleanup pause."""
    with pytest.MonkeyPatch.context() as patch:
        recorder, choices = start_recorder(patch, ["ok", "ack", "ok"], lambda n: n == 4)
        recorder.start(choices)
        recorder.pause()
        with pytest.raises(RecordingError) as caught:
            recorder.resume()
        assert caught.value.args == ("CAPTURE_START_FAILED_ACK_PENDING",)
        recording = StartRecording.instances[0]
        assert recording.pauses == [("PAUSE", "ok"), ("PAUSE", "ack")]
        assert recorder.capture_progress().ack_pending is True


# --- B: the retry boundary (§3.3) ------------------------------------------------------------


class RefusingSource:
    def stop(self, timeout: float = 5.0) -> None:
        raise RecordingError("CAPTURE_ACK_PENDING")


def test_b01_a_source_ack_failure_is_not_retried() -> None:
    """DPA-B01"""
    clock = VirtualClock()
    fake = ScriptRecording(((0, "ok"),), increments=(), clock=clock)
    recorder = DesktopRecorder(
        cast(Any, SpyLibrary(fake)), lambda device_id, loopback: cast(Any, None)
    )
    recorder.recording = cast(Any, fake)
    recorder._sources = {"mic": cast(Any, RefusingSource())}
    with pytest.raises(RecordingError) as caught:
        recorder.pause()
    assert caught.value.args == ("CAPTURE_ACK_PENDING",)
    assert fake.starts == []
    assert recorder.capture_progress().ack_pending is True


def test_b02_backend_health_is_persisted_once_after_the_last_attempt() -> None:
    """DPA-B02"""
    trace = run_virtual(V_CASES["DPA-V02"])
    assert trace.outcome is None
    assert trace.library.calls == [("capture_health", 3), ("record_capture_health", 3)]


# --- L: the real Library and RecordingService (§3.5) -----------------------------------------

FMT = AudioFormat(48000, 1)
FRAMES = 480  # 10 ms
BLOCKS = 20
TRACKS = ("mic", "system")
MARK = {"mic": 1, "system": 2}
_NEVER = threading.Event()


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

    def block(self, index: int) -> PCMBlock:
        assert self.identity is not None
        session, track, epoch = self.identity
        payload = bytes([index % 251, MARK[track]]) * FRAMES
        stamp = 1_000_000 + index * 10_000_000
        return PCMBlock(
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


def stored(library: Library, session_id: str, track: str) -> bytes:
    chunks = sorted(
        (c for c in library.chunks(session_id) if c.track_id == track),
        key=lambda c: c.first_sequence,
    )
    return b"".join((library.root / c.relative_path / "audio.pcm").read_bytes() for c in chunks)


def test_l1_a_user_pause_after_a_slow_seal_registration_ends_paused(tmp_path: Path) -> None:
    """DPA-L1: the first seal registration of the pause's drain takes 7 s, longer than the
    recording's 5 s join: the first attempt reports WRITER_ACK_PENDING, the second ends PAUSED,
    and every accepted frame is stored per track."""
    sources = {track: FeedSource() for track in TRACKS}
    library = Library(tmp_path / "library")
    recorder = DesktopRecorder(library, lambda device_id, loopback: cast(Any, sources[device_id]))
    try:
        recorder.start(tuple(TrackSelection(t, t, t == "system", FMT) for t in TRACKS))
        service = recorder.recording
        assert service is not None
        accepted: dict[str, list[bytes]] = {track: [] for track in TRACKS}
        for index in range(BLOCKS):
            for track in TRACKS:
                block = sources[track].block(index)
                submit = sources[track].submit
                assert submit is not None
                if submit(block):
                    accepted[track].append(block.payload)
        assert all(len(accepted[t]) == BLOCKS for t in TRACKS)
        epochs = dict(service.epochs)
        real_register = library.register_chunk
        delayed = [0]

        def register_chunk(*args: Any, **kwargs: Any) -> Any:
            if delayed[0] == 0:
                delayed[0] = 1
                _NEVER.wait(7.0)
            return real_register(*args, **kwargs)

        real_pause = service.pause
        attempts: list[float] = []

        def pause(*args: Any, **kwargs: Any) -> None:
            attempts.append(time.monotonic())
            real_pause(*args, **kwargs)

        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(library, "register_chunk", register_chunk)
            patch.setattr(service, "pause", pause)
            recorder.pause()
        assert len(attempts) == 2
        assert delayed[0] == 1
        progress = recorder.capture_progress()
        assert (progress.control_mode, progress.ack_pending) == ("PAUSED", False)
        assert library.get_session(service.session_id).state is SessionState.PAUSED
        for track in TRACKS:
            # In sequence order and per track: the mic and system originals stay separate.
            assert stored(library, service.session_id, track) == b"".join(accepted[track])
        late = PCMBlock(
            service.session_id,
            "mic",
            epochs["mic"],
            BLOCKS,
            FMT,
            FRAMES,
            bytes(2 * FRAMES),
            1,
            1,
            device_frame_position=BLOCKS * FRAMES,
        )
        assert service.submit(late) is False  # nothing is accepted after the cutoff
        recorder.resume()
        assert all(service.epochs[t] != epochs[t] for t in TRACKS)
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
