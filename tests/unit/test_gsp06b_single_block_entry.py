"""GS-P06b: a single PCMBlock entering capture must be one complete K=1 packet.

Rule R (docs/testing/gs06-capture-packet-split-cases.md, section GS-P06b): a single block
with fragment_index 0, fragment_count 1 and a payload within the PCM block bound is
accepted as before; anything else raises ValidationError before the service gate, the
queue counters and health, with zero accounting. Real Library, RecordingService,
DesktopRecorder and BoundedCaptureQueue; synthetic PCM, no device, no network. Expected
values are hand-written literals (no product constant is imported to build them).
"""

from __future__ import annotations

import threading
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from recoryn.app.desktop import DesktopRecorder, TrackSelection
from recoryn.app.recording import RecordingService
from recoryn.capture.queue import BoundedCaptureQueue, packet_blocks
from recoryn.domain import AudioFormat, PCMBlock, SessionState, ValidationError
from recoryn.storage import Library

FMT = AudioFormat(48000, 1)  # mono s16: 2 bytes per frame
MESSAGE = "Invalid packet fragment identity, order or size"
SMALL = 480
EXACT = 8_388_608  # 16,777,216 bytes
OVER = 8_388_609  # 16,777,218 bytes
VIOLATIONS = {
    "first": {"index": 0, "count": 2},
    "last": {"index": 1, "count": 2},
    "middle": {"index": 1, "count": 3},
    "oversize": {"frames": OVER},
}


def pcm(
    session: str,
    track: str,
    epoch: str,
    sequence: int,
    *,
    frames: int = SMALL,
    index: int = 0,
    count: int = 1,
    position: int | None = None,
    fill: int = 1,
) -> PCMBlock:
    return PCMBlock(
        session,
        track,
        epoch,
        sequence,
        FMT,
        frames,
        bytes([fill, 0]) * frames,
        1_000_000 + sequence * 10_000_000,
        1_000_000 + sequence * 10_000_000,
        device_frame_position=position,
        fragment_index=index,
        fragment_count=count,
    )


def files(root: Path) -> list[str]:
    return sorted(str(path.relative_to(root)) for path in root.rglob("*") if path.is_file())


def service_counters(service: RecordingService) -> dict[str, Any]:
    """Queue and per-track accounting; after stop the queue is gone (recorded as None)."""
    queue = service._queue
    return {
        "queue": None if queue is None else queue.snapshot(),
        "tracks": service.health_snapshot()["tracks"],
    }


def refuses(call: Any) -> None:
    with pytest.raises(ValidationError) as error:
        call()
    assert error.value.args == (MESSAGE,)


# --- E: entrance x violation --------------------------------------------------------------


@pytest.mark.parametrize("violation", list(VIOLATIONS), ids=[f"GS06B-E-0{i}" for i in range(1, 5)])
def test_service_refuses_an_incomplete_or_oversized_single_block(
    tmp_path: Path, violation: str
) -> None:
    with Library(tmp_path) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="s")
        try:
            service.start()
            epoch = service.epochs["mic"]
            before, tree = service_counters(service), files(tmp_path)
            refuses(lambda: service.submit(pcm("s", "mic", epoch, 0, **VIOLATIONS[violation])))
            assert service_counters(service) == before
            assert files(tmp_path) == tree
            assert not service.storage_failed
            assert service.submit(pcm("s", "mic", epoch, 1))  # recording goes on
            assert service.stop()["frame_count"] == SMALL
        finally:
            service.join_writer()


class Source:
    """A device source double: it records the submit callback and sends nothing."""

    submits: dict[str, Any] = {}

    def __init__(self, device: str, loopback: bool) -> None:
        self.device = device
        self.running = False

    def start(self, session, track, epoch, submit, health):  # type: ignore[no-untyped-def]
        self.running = True
        Source.submits[track] = (submit, session, epoch)
        health({"event": "ready"})
        return FMT

    def stop(self, timeout: float = 5) -> None:
        self.running = False


def desktop_counters(desktop: DesktopRecorder) -> dict[str, Any]:
    meters, _ = desktop.observations()
    return {
        "accepted": desktop.capture_progress().current_accepted_frames,
        "meters": {track: value.sequence for track, value in meters.items()},
        "recording": service_counters(desktop.recording),
    }


def started_desktop(library: Library) -> DesktopRecorder:
    Source.submits = {}
    desktop = DesktopRecorder(library, Source)
    desktop.start((TrackSelection("mic", "mic", False, FMT),))
    return desktop


@pytest.mark.parametrize("violation", list(VIOLATIONS), ids=[f"GS06B-E-0{i}" for i in range(5, 9)])
def test_desktop_refuses_an_incomplete_or_oversized_single_block(
    tmp_path: Path, violation: str
) -> None:
    with Library(tmp_path) as library:
        desktop = started_desktop(library)
        try:
            submit, session, epoch = Source.submits["mic"]
            before, tree = desktop_counters(desktop), files(tmp_path)
            refuses(lambda: submit(pcm(session, "mic", epoch, 0, **VIOLATIONS[violation])))
            assert desktop_counters(desktop) == before
            assert files(tmp_path) == tree
            assert submit(pcm(session, "mic", epoch, 1))
            assert desktop.stop()["frame_count"] == SMALL
        finally:
            desktop.recording.join_writer()


@pytest.mark.parametrize(
    "violation",
    list(VIOLATIONS),
    ids=["GS06B-E-09", "GS06B-E-10", "GS06B-E-11", "GS06B-E-12"],
)
def test_queue_offer_refuses_an_incomplete_or_oversized_single_block(violation: str) -> None:
    queue = BoundedCaptureQueue(8, 64 * 1024 * 1024)
    before = queue.snapshot()
    refuses(lambda: queue.offer(pcm("s", "mic", "e", 0, **VIOLATIONS[violation])))
    assert queue.snapshot() == before


# --- V: the valid side of the boundary --------------------------------------------------


def test_GS06B_V_01_queue_accepts_an_exact_16_mib_complete_block() -> None:
    queue = BoundedCaptureQueue(4, 16 * 1024 * 1024)
    assert queue.offer(pcm("s", "mic", "e", 0, frames=EXACT))
    counters = queue.snapshot()
    assert (counters["accepted_blocks"], counters["accepted_frames"]) == (1, 8_388_608)
    assert counters["accepted_bytes"] == 16_777_216


def test_GS06B_V_02_service_stores_an_exact_16_mib_complete_block(tmp_path: Path) -> None:
    with Library(tmp_path) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="s")
        try:
            service.start()
            assert service.submit(pcm("s", "mic", service.epochs["mic"], 0, frames=EXACT))
            result = service.stop()
            assert result["frame_count"] == 8_388_608
            assert library.get_session("s").state == SessionState.FINALIZED
            chunks = library.chunks("s")
            assert [(c.frame_count, c.byte_count) for c in chunks] == [(8_388_608, 16_777_216)]
        finally:
            service.join_writer()


def test_GS06B_V_03_service_stores_a_small_complete_block(tmp_path: Path) -> None:
    with Library(tmp_path) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="s")
        try:
            service.start()
            assert service.submit(pcm("s", "mic", service.epochs["mic"], 0))
            assert service.stop()["frame_count"] == 480
            assert library.get_session("s").state == SessionState.FINALIZED
        finally:
            service.join_writer()


def test_GS06B_V_04_desktop_accepts_a_small_complete_block(tmp_path: Path) -> None:
    with Library(tmp_path) as library:
        desktop = started_desktop(library)
        try:
            submit, session, epoch = Source.submits["mic"]
            assert desktop.capture_progress().current_accepted_frames == 0
            assert submit(pcm(session, "mic", epoch, 0))
            assert desktop.capture_progress().current_accepted_frames == 480
            assert desktop.stop()["frame_count"] == 480
        finally:
            desktop.recording.join_writer()


# --- S: the rule runs before every state check -------------------------------------------


def test_GS06B_S_01_before_start(tmp_path: Path) -> None:
    with Library(tmp_path) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="s")
        refuses(lambda: service.submit(pcm("s", "mic", "e", 0, index=0, count=2)))


def test_GS06B_S_02_after_stop(tmp_path: Path) -> None:
    with Library(tmp_path) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="s")
        try:
            service.start()
            epoch = service.epochs["mic"]
            assert service.submit(pcm("s", "mic", epoch, 0))
            service.stop()
            before = service_counters(service)
            refuses(lambda: service.submit(pcm("s", "mic", epoch, 1, index=0, count=2)))
            assert service_counters(service) == before
        finally:
            service.join_writer()


def test_GS06B_S_03_device_lost_track(tmp_path: Path) -> None:
    with Library(tmp_path) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="s")
        try:
            service.start()
            epoch = service.epochs["mic"]
            assert service.observe_health("mic", epoch, {"event": "error"})
            assert service.health_snapshot()["track_health"]["mic"]["reason"] == "DEVICE_LOST"
            before = service_counters(service)
            refuses(lambda: service.submit(pcm("s", "mic", epoch, 0, index=0, count=2)))
            assert service_counters(service) == before
        finally:
            service.stop()
            service.join_writer()


def test_GS06B_S_04_closed_queue() -> None:
    queue = BoundedCaptureQueue(8, 64 * 1024 * 1024)
    queue.close()
    before = queue.snapshot()
    refuses(lambda: queue.offer(pcm("s", "mic", "e", 0, index=0, count=2)))
    assert queue.snapshot() == before


def test_GS06B_S_05_desktop_without_recorder_or_with_a_stale_generation(tmp_path: Path) -> None:
    with Library(tmp_path) as library:
        idle = DesktopRecorder(library, Source)
        refuses(lambda: idle._submit(pcm("s", "mic", "e", 0, index=0, count=2)))
        desktop = started_desktop(library)
        try:
            _, session, epoch = Source.submits["mic"]
            before = desktop_counters(desktop)
            stale = desktop._run_generation - 1
            refuses(
                lambda: desktop._submit(
                    pcm(session, "mic", epoch, 0, index=0, count=2), generation=stale
                )
            )
            assert desktop_counters(desktop) == before
        finally:
            desktop.stop()
            desktop.recording.join_writer()


# --- X: one track's bad single block never stops the other track ------------------------


@pytest.mark.parametrize(
    "bad,good", [("mic", "system"), ("system", "mic")], ids=["GS06B-X-01", "GS06B-X-02"]
)
def test_a_bad_single_block_does_not_stop_the_other_track(
    tmp_path: Path, bad: str, good: str
) -> None:
    with Library(tmp_path) as library:
        service = RecordingService(library, {"mic": FMT, "system": FMT}, session_id="s")
        try:
            service.start()
            barrier = threading.Barrier(2, timeout=10)
            outcome: dict[str, Any] = {}

            def submit(track: str, block: PCMBlock) -> None:
                barrier.wait()
                try:
                    outcome[track] = service.submit(block)
                except ValidationError as error:
                    outcome[track] = error.args

            threads = [
                threading.Thread(
                    target=submit,
                    args=(bad, pcm("s", bad, service.epochs[bad], 0, index=0, count=2, fill=7)),
                ),
                threading.Thread(
                    target=submit, args=(good, pcm("s", good, service.epochs[good], 0, fill=3))
                ),
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(10)
            assert outcome == {bad: (MESSAGE,), good: True}
            assert not service.storage_failed
            assert service.submit(pcm("s", bad, service.epochs[bad], 1, fill=5))
            assert service.submit(pcm("s", good, service.epochs[good], 1, fill=4))
            assert service.stop()["frame_count"] == 3 * 480
            assert library.get_session("s").state == SessionState.FINALIZED
            stored = {
                track: b"".join(
                    (tmp_path / c.relative_path / "audio.pcm").read_bytes()
                    for c in library.chunks("s")
                    if c.track_id == track
                )
                for track in (bad, good)
            }
            assert stored == {
                bad: bytes([5, 0]) * 480,
                good: bytes([3, 0]) * 480 + bytes([4, 0]) * 480,
            }
        finally:
            service.join_writer()


# --- P: a refused block's frames show up as the next packet's position jump --------------


def test_GS06B_P_01_refused_frames_show_as_a_device_discontinuity(tmp_path: Path) -> None:
    with Library(tmp_path) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="s")
        try:
            service.start()
            epoch = service.epochs["mic"]
            assert service.submit(pcm("s", "mic", epoch, 0, position=0))
            refuses(lambda: service.submit(pcm("s", "mic", epoch, 1, position=480, count=2)))
            assert service.submit(pcm("s", "mic", epoch, 2, position=960))
            health = service.health_snapshot()["track_health"]["mic"]
            assert health["device_lost_frames"] == 480
            assert health["loss_ranges"] == [[480, 960]]
            assert (health["accepted_frames"], health["dropped_frames"]) == (960, 0)
            assert service.stop()["frame_count"] == 960
        finally:
            service.join_writer()


# --- U: the helper's place --------------------------------------------------------------


def test_GS06B_U_01_packet_blocks_checks_single_blocks_and_keeps_whole_tuples() -> None:
    refuses(lambda: packet_blocks(pcm("s", "mic", "e", 0, index=0, count=2)))
    single = pcm("s", "mic", "e", 0)
    assert packet_blocks(single) == (single,)
    first = pcm("s", "mic", "e", 1, count=2)
    pair = (first, replace(first, fragment_index=1))
    assert packet_blocks(pair) == pair
