"""DEF-WRITER-THROUGHPUT: W1 batches, failures, durability, the N1 notice and the seam audit.

Case-space 2.2 with addenda 1-4. Oracles are hand-written: batch lists, chunk boundaries and
hand-off orders are literals derived in the comments from the queue order and the per-writer
cap k_max = WRITE_BATCH_MS * rate / 1000 frames; format identity uses golden digests written
by the base (64af9192) per-block writer (build/def-writer-throughput/impl/golden-base.txt).
Real-time bounds follow FU-F4: asserted only when RECORYN_WT_STRICT_TIMING=1, recorded as
junit properties in every run, with a structural assertion of the same property always.
"""

from __future__ import annotations

import ast
import errno
import hashlib
import json
import os
import statistics
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from queue import Empty
from typing import Any

import pytest

from recoryn.app import recording
from recoryn.app.recording import RecordingService
from recoryn.app.status import track_health_lines
from recoryn.capture.queue import BoundedCaptureQueue
from recoryn.domain import AudioFormat, PCMBlock, SessionState, ValidationError
from recoryn.storage import ChunkWriter, Library, chunks
from recoryn.storage.chunks import scan_prefix

pytestmark = pytest.mark.integration
STRICT = os.environ.get("RECORYN_WT_STRICT_TIMING") == "1"
FMT = AudioFormat(48000, 1)
BLOCK = 480  # 10 ms at 48 kHz; k_max 100 ms = 4800 frames = 10 blocks
BIG = BLOCK * 100_000  # no chunk rotation
WRITER = "recoryn-writer-"
NOTICE = "저장 처리 지연 · 계속되면 오디오가 유실될 수 있습니다"
PER_BLOCK_S = 0.0001  # v of the design (0.1 ms per block)


def tag(track: str) -> int:
    return 17 if track == "mic" else 29


def payload(track: str, sequence: int, frames: int = BLOCK, fragment: int = 0) -> bytes:
    return bytes([sequence % 251 + 1, tag(track) + fragment]) * frames  # mono s16: 2 B/frame


def note(request: pytest.FixtureRequest, key: str, value: Any) -> None:
    """A junit property: a measurement, never an oracle (FU-F4)."""
    request.node.user_properties.append((key, value))


def wait_for(predicate: Callable[[], Any], budget: float = 30.0, step: float = 0.01) -> bool:
    deadline = time.monotonic() + budget
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(step)
    return bool(predicate())


def publish_intent(library: Library) -> None:
    """A real deletion intent for session s (the G17 'journal' authority cut)."""
    with library._mutex:
        library._history_version += 1
        library._publish_intent("s", 1)


class Rig:
    """One RecordingService with observed batches, takes and hand-offs, and an optional gate
    that holds the first batch (so the queue fills before any batched take)."""

    def __init__(
        self,
        monkeypatch: pytest.MonkeyPatch,
        root: Path,
        tracks: tuple[str, ...] = ("mic",),
        *,
        chunk_frames: int = BIG,
        fmt: AudioFormat = FMT,
        gate: bool = False,
    ) -> None:
        self.lock = threading.Lock()
        self.batches: list[tuple[str, str, list[tuple[int, int]]]] = []
        self.done: list[int] = []
        self.timing: list[tuple[float, int, float]] = []  # (monotonic end, blocks, seconds)
        self.takes: list[list[PCMBlock]] = []
        self.handoffs: list[tuple[str, int]] = []
        self.entered, self.release = threading.Event(), threading.Event()
        self.gate = gate
        self.on_batch: Callable[[int, ChunkWriter], None] | None = None
        self.local = threading.local()
        self.cursor = dict.fromkeys(tracks, 0)
        real_batch = ChunkWriter.append_batch
        real_take = BoundedCaptureQueue.get_many
        real_hand = RecordingService._hand_off
        rig = self

        def append_batch(writer: ChunkWriter, blocks: Any) -> None:
            if not threading.current_thread().name.startswith(WRITER):
                return real_batch(writer, blocks)
            blocks = list(blocks)
            with rig.lock:
                rig.batches.append(
                    (
                        writer.track_id,
                        writer.epoch_id,
                        [(b.sequence, b.fragment_index) for b in blocks],
                    )
                )
                index = len(rig.batches)
            if rig.gate and index == 1:
                rig.entered.set()
                assert rig.release.wait(60), "the gate was never released"
            if rig.on_batch is not None:
                rig.on_batch(index, writer)
            rig.local.writer, rig.local.index = writer, index
            started = time.perf_counter()
            try:
                real_batch(writer, blocks)
            finally:
                rig.local.writer = None
            elapsed = time.perf_counter() - started
            with rig.lock:
                rig.timing.append((time.monotonic(), len(blocks), elapsed))
                rig.done.append(index)

        def get_many(pending: BoundedCaptureQueue, cap: Any, timeout: Any = None) -> Any:
            taken = real_take(pending, cap, timeout)
            with rig.lock:
                rig.takes.append(list(taken))
            return taken

        def hand_off(service: RecordingService, seals: Any, writer: ChunkWriter) -> None:
            with rig.lock:
                rig.handoffs.append((writer.track_id, writer._first_sequence))
            real_hand(service, seals, writer)

        monkeypatch.setattr(ChunkWriter, "append_batch", append_batch)
        monkeypatch.setattr(BoundedCaptureQueue, "get_many", get_many)
        monkeypatch.setattr(RecordingService, "_hand_off", hand_off)
        self.library = Library(root)
        self.service = RecordingService(
            self.library,
            {track: fmt for track in tracks},
            session_id="s",
            chunk_frames=chunk_frames,
            max_bytes=64 * 1024 * 1024,
        )
        self.service.start()

    def block(self, track: str, sequence: int, frames: int = BLOCK, **packet: int) -> PCMBlock:
        fmt = self.service.formats[track]
        position = self.cursor[track]
        self.cursor[track] += frames
        stamp = 1000 + position * 1_000_000_000 // fmt.sample_rate
        return PCMBlock(
            "s",
            track,
            self.service.epochs[track],
            sequence,
            fmt,
            frames,
            payload(track, sequence, frames, packet.get("fragment_index", 0)),
            stamp,
            stamp,
            position,
            **packet,
        )

    def submit(self, track: str, sequence: int, frames: int = BLOCK) -> bool:
        return self.service.submit(self.block(track, sequence, frames))

    def packet(self, track: str, sequence: int, parts: int, frames: int = BLOCK) -> bool:
        values = tuple(
            self.block(track, sequence, frames, fragment_index=k, fragment_count=parts)
            for k in range(parts)
        )
        return self.service.submit(values)

    def seqs(self) -> list[tuple[str, list[int]]]:
        with self.lock:
            return [(track, [s for s, _ in blocks]) for track, _, blocks in self.batches]

    def sizes(self) -> list[int]:
        with self.lock:
            return [len(blocks) for _, _, blocks in self.batches]

    def close(self) -> None:
        self.release.set()
        try:
            self.service.join_writer()
        finally:
            self.library.close()


@pytest.fixture
def rig_factory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> Any:  # one rig per test: a second would wrap the first rig's seams
    made: list[Rig] = []

    def make(**kwargs: Any) -> Rig:
        assert not made, "one rig per test"
        made.append(Rig(monkeypatch, tmp_path / "library", **kwargs))
        return made[-1]

    yield make
    for rig in made:
        rig.close()


class IOHooks:
    """chunks.write_all / chunks.sync / os.fsync / chunks.write_fence seen inside a
    writer-thread batch. Fence entries are kept apart from the write/sync events (r3)."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, rig: Rig, *, keep: bool = False) -> None:
        self.events: list[tuple[str, str, int, bytes | int]] = []
        self.fsyncs: list[int] = []
        self.fences: list[int] = []  # the batch index of each fence entry (r3, design X2)
        self.delay_s = 0.0
        self.fence_delay_s = 0.0  # slept inside each fence, root held (design X2 B-04)
        self.before: Callable[[str, str, int], None] | None = None
        self.after: Callable[[str, str, int], None] | None = None
        real_write, real_sync, real_fsync = chunks.write_all, chunks.sync, os.fsync
        real_fence = chunks.write_fence

        def name_of(stream: Any) -> tuple[str | None, int]:
            writer = getattr(rig.local, "writer", None)
            if writer is None:
                return None, 0
            if stream is writer._pcm:
                return "audio.pcm", rig.local.index
            return ("blocks.jsonl" if stream is writer._journal else "other"), rig.local.index

        def write_all(stream: Any, data: bytes) -> None:
            name, index = name_of(stream)
            if name is not None:
                if self.before is not None:
                    self.before("write", name, index)
                self.events.append(("write", name, index, bytes(data) if keep else len(data)))
            real_write(stream, data)

        def sync(stream: Any) -> None:
            name, index = name_of(stream)
            if name is not None:
                if self.delay_s:
                    time.sleep(self.delay_s)
                if self.before is not None:
                    self.before("sync", name, index)
            real_sync(stream)
            if name is not None:
                self.events.append(("sync", name, index, 0))
                if self.after is not None:
                    self.after("sync", name, index)

        def fsync(fd: int) -> None:
            if getattr(rig.local, "writer", None) is not None:
                self.fsyncs.append(rig.local.index)
            real_fsync(fd)

        @contextmanager
        def write_fence(root: Any, session_id: str, **options: Any) -> Iterator[None]:
            with real_fence(root, session_id, **options):
                if getattr(rig.local, "writer", None) is not None:
                    self.fences.append(rig.local.index)
                    if self.fence_delay_s:
                        time.sleep(self.fence_delay_s)
                yield

        monkeypatch.setattr(chunks, "write_all", write_all)
        monkeypatch.setattr(chunks, "sync", sync)
        monkeypatch.setattr(os, "fsync", fsync)
        monkeypatch.setattr(chunks, "write_fence", write_fence)


def gated(rig: Rig, plan: list[tuple[str, int]]) -> int:
    """Submit block 0 of the first plan track, wait at the gate, submit the rest; returns
    the accepted count."""
    track, sequence = plan[0]
    assert rig.submit(track, sequence)
    assert rig.entered.wait(30)
    return 1 + sum(rig.submit(t, s) for t, s in plan[1:])


def alternating(count: int) -> list[tuple[str, int]]:
    """mic 0, then system i, mic i + 1, ... (count blocks after mic 0)."""
    plan = [("mic", 0)]
    index = 0
    while len(plan) < count + 1:
        plan.append(("system", index))
        if len(plan) < count + 1:
            plan.append(("mic", index + 1))
        index += 1
    return plan


def golden_blocks() -> list[PCMBlock]:
    """22 single 10 ms blocks and one 3-fragment packet (sequence 10): 25 records.
    Copied verbatim from tools/golden.py, which wrote them with the base code."""
    blocks, position = [], 0
    for sequence in range(23):
        parts = 3 if sequence == 10 else 1
        frames = BLOCK // parts
        for index in range(parts):
            stamp = 1000 + position * 20833
            blocks.append(
                PCMBlock(
                    "s",
                    "mic",
                    "e1",
                    sequence,
                    FMT,
                    frames,
                    bytes([sequence + 1, 40 + index if parts > 1 else 17]) * frames,
                    stamp,
                    stamp,
                    position,
                    fragment_index=index,
                    fragment_count=parts,
                )
            )
            position += frames
    return blocks


GOLDEN_PCM = "7db085b5fd514fd0a2c8e5d7865b4b241f2aaf617d7a1111f6272779d8867ee3"
GOLDEN_JOURNAL = "c3290286f8355e0d70c49c4d0be0e10ddd9e415da355bfe05c2db87e744ac05c"


# --- A: the writer API --------------------------------------------------------------------


@pytest.mark.parametrize("k", [1, 2, 5, 10, 25], ids=lambda k: f"A-01-k{k}")
def test_a01_a_batch_writes_the_bytes_of_single_appends(tmp_path: Path, k: int) -> None:
    blocks = golden_blocks()
    with Library(tmp_path / "library") as library:
        library.create_session("s")
        writer = ChunkWriter(library.root, blocks[0], f"batch{k}")
        for start in range(0, len(blocks), k):
            writer.append_batch(blocks[start : start + k])
        pcm = (writer.staging_path / "audio.pcm").read_bytes()
        journal = (writer.staging_path / "blocks.jsonl").read_bytes()
        prefix = scan_prefix(writer.staging_path, strict=True)
        writer.abort()
    assert hashlib.sha256(pcm).hexdigest() == GOLDEN_PCM
    assert hashlib.sha256(journal).hexdigest() == GOLDEN_JOURNAL
    assert len(prefix.blocks) == 25 and prefix.frame_count == 23 * BLOCK


def test_a02_a_validation_failure_writes_the_blocks_before_it(tmp_path: Path) -> None:
    blocks = golden_blocks()[:4]
    stranger = PCMBlock("s", "system", "e1", 2, FMT, BLOCK, bytes([3, 29]) * BLOCK, 1, 1, 960)
    with Library(tmp_path / "library") as library:
        library.create_session("s")
        writer = ChunkWriter(library.root, blocks[0], "partial")
        with pytest.raises(ValidationError, match="identity"):
            writer.append_batch([blocks[0], blocks[1], stranger, blocks[3]])
        assert len(scan_prefix(writer.staging_path, strict=True).blocks) == 2
        assert not writer._failed
        writer.append(blocks[2])
        assert [r["metadata"]["sequence"] for r in scan_prefix(writer.staging_path).blocks] == [
            0,
            1,
            2,
        ]
        writer.abort()


def test_a03_an_empty_batch_does_nothing(tmp_path: Path) -> None:
    with Library(tmp_path / "library") as library:
        library.create_session("s")
        writer = ChunkWriter(library.root, golden_blocks()[0], "empty")
        writer.append_batch([])
        assert not writer.staging_path.exists() and writer._count == 0
        writer.abort()


# --- Q: get_many --------------------------------------------------------------------------


def single(sequence: int, track: str = "mic") -> PCMBlock:
    return PCMBlock("s", track, "e", sequence, FMT, BLOCK, payload(track, sequence), 1, 1)


def fragments(sequence: int, parts: int, track: str = "mic") -> tuple[PCMBlock, ...]:
    return tuple(
        PCMBlock(
            "s",
            track,
            "e",
            sequence,
            FMT,
            BLOCK,
            payload(track, sequence, BLOCK, k),
            1,
            1,
            fragment_index=k,
            fragment_count=parts,
        )
        for k in range(parts)
    )


def blocks_of(cap_blocks: int) -> Callable[[PCMBlock], int]:
    return lambda block: cap_blocks * BLOCK


def drain(pending: BoundedCaptureQueue, cap: Callable[[PCMBlock], int]) -> list[list[Any]]:
    takes = []
    while True:
        try:
            taken = pending.get_many(cap, timeout=0)
        except Empty:
            return takes
        takes.append([(b.track_id[0], b.sequence, b.fragment_index) for b in taken])


def fresh(*items: Any) -> BoundedCaptureQueue:
    pending = BoundedCaptureQueue(256, 64 * 1024 * 1024)
    for item in items:
        assert pending.offer_packet(item) if isinstance(item, tuple) else pending.offer(item)
    return pending


def test_q01_takes_follow_the_per_writer_cap() -> None:
    pending = fresh(*(single(s) for s in range(25)))
    takes = drain(pending, blocks_of(10))
    assert [len(t) for t in takes] == [10, 10, 5]
    assert [s for t in takes for _, s, _ in t] == list(range(25))
    facts = pending.snapshot()
    assert (facts["queued_blocks"], facts["queued_bytes"]) == (0, 0)


def test_q02_a_zero_cap_takes_one_packet() -> None:
    assert [len(t) for t in drain(fresh(*(single(s) for s in range(5))), blocks_of(0))] == [1] * 5


def test_q03_a_packet_is_never_split() -> None:
    first = drain(fresh(fragments(0, 3), single(1)), blocks_of(2))
    assert first == [[("m", 0, 0), ("m", 0, 1), ("m", 0, 2)], [("m", 1, 0)]]
    assert drain(fresh(fragments(0, 3)), blocks_of(0)) == [[("m", 0, 0), ("m", 0, 1), ("m", 0, 2)]]
    middle = drain(fresh(single(0), fragments(1, 3), single(2)), blocks_of(2))
    assert middle == [[("m", 0, 0)], [("m", 1, 0), ("m", 1, 1), ("m", 1, 2)], [("m", 2, 0)]]


def test_q04_two_writers_each_have_their_cap() -> None:
    items = [b for s in range(5) for b in (single(s), single(s, "system"))]
    takes = drain(fresh(*items), blocks_of(2))
    assert takes == [
        [("m", 0, 0), ("s", 0, 0), ("m", 1, 0), ("s", 1, 0)],
        [("m", 2, 0), ("s", 2, 0), ("m", 3, 0), ("s", 3, 0)],
        [("m", 4, 0), ("s", 4, 0)],
    ]


def test_q05_a_full_writer_stops_the_take_in_queue_order() -> None:
    pending = fresh(single(0), single(1), single(0, "system"), single(2), single(1, "system"))
    assert drain(pending, blocks_of(2)) == [
        [("m", 0, 0), ("m", 1, 0), ("s", 0, 0)],
        [("m", 2, 0), ("s", 1, 0)],
    ]


def test_q06_empty_timeout_and_closed() -> None:
    pending = fresh()
    with pytest.raises(Empty):
        pending.get_many(blocks_of(10), timeout=0)
    with pytest.raises(Empty):
        pending.get_many(blocks_of(10), timeout=0.05)
    with pytest.raises(ValidationError):
        pending.get_many(blocks_of(10), timeout=-1)
    failures: list[BaseException] = []

    def reader() -> None:
        try:
            pending.get_many(blocks_of(10), None)
        except BaseException as error:
            failures.append(error)

    thread = threading.Thread(target=reader)
    thread.start()
    time.sleep(0.05)
    pending.close()
    thread.join(10)
    assert not thread.is_alive() and [type(e) for e in failures] == [EOFError]


def test_c04_a_closed_queue_hands_out_the_rest_then_eof() -> None:
    pending = fresh(*(single(s) for s in range(25)))
    pending.close()
    sizes = []
    while True:
        try:
            sizes.append(len(pending.get_many(blocks_of(10), timeout=None)))
        except EOFError:
            break
    assert sizes == [10, 10, 5]


# --- T: throughput ------------------------------------------------------------------------


def test_t01_a_backlog_is_written_in_k_max_batches(rig_factory: Any) -> None:
    rig = rig_factory(gate=True)
    accepted = gated(rig, [("mic", s) for s in range(301)])
    # Block 0 holds the gate; 1..256 fill the 256-block queue; 257..300 drop (44 blocks).
    assert accepted == 257
    rig.release.set()
    result = rig.service.stop(timeout=60)
    assert rig.sizes() == [1] + [10] * 25 + [6]
    assert rig.seqs()[1] == ("mic", list(range(1, 11)))
    assert result["frame_count"] == 257 * BLOCK


def t02_expected() -> list[tuple[str, list[int]]]:
    # Queue after mic 0: system 0, mic 1, system 1, mic 2, ... (255 blocks). Each take stops
    # when system reaches 10 blocks: system 10j..10j+9 then mic 10j+1..10j+10 (first seen
    # first); the last take holds system 120..127 and mic 121..127.
    expected = [("mic", [0])]
    for j in range(12):
        expected.append(("system", list(range(10 * j, 10 * j + 10))))
        expected.append(("mic", list(range(10 * j + 1, 10 * j + 11))))
    return expected + [("system", list(range(120, 128))), ("mic", list(range(121, 128)))]


def test_t02_two_writers_keep_queue_order_and_the_bytes(rig_factory: Any) -> None:
    rig = rig_factory(tracks=("mic", "system"), gate=True)
    assert gated(rig, alternating(255)) == 256
    rig.release.set()
    result = rig.service.stop(timeout=60)
    assert rig.seqs() == t02_expected()
    assert result["frame_count"] == 256 * BLOCK
    for track, sequences in (("mic", range(128)), ("system", range(128))):
        (chunk,) = [c for c in rig.library.chunks("s") if c.track_id == track]
        path = rig.library.root / chunk.relative_path
        records = scan_prefix(path, strict=True).blocks
        assert [r["metadata"]["sequence"] for r in records] == list(sequences)
        assert [r["offset"] for r in records] == [i * 2 * BLOCK for i in range(128)]
        audio = (path / "audio.pcm").read_bytes()
        assert audio == b"".join(payload(track, s) for s in sequences)


def realtime(
    rig: Rig,
    tracks: tuple[str, ...],
    seconds: float,
    first: int,
    *,
    tick: Callable[[], bool] | None = None,
) -> tuple[int, int, int]:
    """Submit 10 ms blocks per track at 100 blocks/s each; tick() runs every 50 ms and may
    end the run early. Returns (accepted, dropped, next sequence)."""
    started = time.perf_counter()
    accepted = dropped = 0
    index = 0
    while index < int(seconds * 100):
        for track in tracks:
            if rig.submit(track, first + index):
                accepted += 1
            else:
                dropped += 1
        index += 1
        if tick is not None and index % 5 == 0 and tick():
            break
        delay = started + index * 0.01 - time.perf_counter()
        if delay > 0:
            time.sleep(delay)
    return accepted, dropped, first + index


def fixed_cost(rig: Rig, since: float) -> tuple[float | None, int]:
    """F-hat = median(t - n * v) over the batches that ended since `since` (r5 N-02)."""
    with rig.lock:
        values = sorted(s - n * PER_BLOCK_S for end, n, s in rig.timing if end >= since)
    return (statistics.median(values) if values else None), len(values)


def test_t03_measured_loss_with_four_ms_per_batch(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    rig = rig_factory(tracks=("mic", "system"), chunk_frames=96_000)
    hooks = IOHooks(monkeypatch, rig)
    hooks.delay_s = 0.002  # per fsync: +4 ms per batch
    accepted, dropped, _ = realtime(rig, ("mic", "system"), 8.0, 0)
    result = rig.service.stop(timeout=120)
    sizes = rig.sizes()
    for key, value in {
        "accepted": accepted,
        "dropped": dropped,
        "batches": len(sizes),
        "batch_mean": round(statistics.mean(sizes), 2),
        "batch_max": max(sizes),
    }.items():
        note(request, key, value)  # a measurement, not an oracle (T-03)
    assert result["frame_count"] == accepted * BLOCK  # no accepted block is lost


def test_t04_the_loss_free_condition(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    rig = rig_factory(tracks=("mic", "system"), chunk_frames=96_000)
    hooks = IOHooks(monkeypatch, rig)
    since = time.monotonic()
    accepted, dropped, after = realtime(rig, ("mic", "system"), 1.0, 0)
    measured, samples = fixed_cost(rig, since)
    assert measured is not None
    hooks.delay_s = max(0.0, (0.030 - measured) / 2)  # F = 30 ms < F_max 49 ms
    phase = time.monotonic()
    more, lost, _ = realtime(rig, ("mic", "system"), 8.0, after)
    result = rig.service.stop(timeout=120)
    with rig.lock:
        injected = [n for end, n, _ in rig.timing if end >= phase]
    for key, value in {
        "f_hat_ms": round(measured * 1000, 3),
        "f_hat_batches": samples,
        "delay_ms": round(hooks.delay_s * 1000, 3),
        "dropped": dropped + lost,
        "batch_mean": round(statistics.mean(injected), 2),
    }.items():
        note(request, key, value)
    assert result["frame_count"] == (accepted + more) * BLOCK
    assert max(injected) > 1  # structural: F = 30 ms always forces batches
    if STRICT and measured <= 0.045:
        assert dropped + lost == 0


# --- B: boundaries ------------------------------------------------------------------------


def test_b01_a_chunk_boundary_inside_a_batch(rig_factory: Any) -> None:
    rig = rig_factory(chunk_frames=4 * BLOCK, gate=True)
    assert gated(rig, [("mic", s) for s in range(25)]) == 25
    rig.release.set()
    rig.service.stop(timeout=60)
    # Takes 1..10, 11..20, 21..24; a chunk ends at every 4th block (3, 7, 11, ...).
    assert [s for _, s in rig.seqs()] == [
        [0],
        [1, 2, 3],
        [4, 5, 6, 7],
        [8, 9, 10],
        [11],
        [12, 13, 14, 15],
        [16, 17, 18, 19],
        [20],
        [21, 22, 23],
        [24],
    ]
    catalog = sorted(rig.library.chunks("s"), key=lambda c: c.first_sequence)
    assert [(c.first_sequence, c.frame_count) for c in catalog] == [
        (0, 1920),
        (4, 1920),
        (8, 1920),
        (12, 1920),
        (16, 1920),
        (20, 1920),
        (24, 480),
    ]


def test_b02a_a_packet_is_not_split_by_the_cap(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(chunks, "WRITE_BATCH_MS", 40)  # cap 1920 frames = 4 blocks
    rig = rig_factory(gate=True)
    assert rig.submit("mic", 0) and rig.entered.wait(30)
    assert all(rig.submit("mic", s) for s in (1, 2, 3))
    assert rig.packet("mic", 4, 3)
    assert rig.submit("mic", 5) and rig.submit("mic", 6)
    rig.release.set()
    rig.service.stop(timeout=60)
    with rig.lock:
        batches = [blocks for _, _, blocks in rig.batches]
    # 1..3 (1440) cannot take the 1440-frame packet; the packet and 5 make 1920; then 6.
    assert batches == [
        [(0, 0)],
        [(1, 0), (2, 0), (3, 0)],
        [(4, 0), (4, 1), (4, 2), (5, 0)],
        [(6, 0)],
    ]


def test_b02b_a_first_packet_may_exceed_the_cap_by_itself(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(chunks, "WRITE_BATCH_MS", 20)  # cap 960 frames < the 1440 packet
    rig = rig_factory(gate=True)
    assert rig.submit("mic", 0) and rig.entered.wait(30)
    assert rig.packet("mic", 1, 3) and rig.submit("mic", 2)
    rig.release.set()
    rig.service.stop(timeout=60)
    with rig.lock:
        batches = [blocks for _, _, blocks in rig.batches]
    assert batches == [[(0, 0)], [(1, 0), (1, 1), (1, 2)], [(2, 0)]]


def test_b03_a_skewed_track_keeps_each_writer_cap(rig_factory: Any) -> None:
    rig = rig_factory(tracks=("mic", "system"), gate=True)
    plan = [("mic", s) for s in range(16)] + [("system", 0)] + [("mic", s) for s in range(16, 31)]
    assert gated(rig, plan) == 32
    rig.release.set()
    rig.service.stop(timeout=60)
    # Take 1: mic 1..10. Take 2: mic 11..15, system 0, mic 16..20. Take 3: mic 21..30.
    assert rig.seqs() == [
        ("mic", [0]),
        ("mic", list(range(1, 11))),
        ("mic", list(range(11, 21))),
        ("system", [0]),
        ("mic", list(range(21, 31))),
    ]


def test_b04_k_max_is_milliseconds_not_blocks(rig_factory: Any) -> None:
    rig = rig_factory(fmt=AudioFormat(16000, 1), gate=True)  # 20 ms blocks: cap 1600 = 5
    plan = [("mic", s) for s in range(13)]
    assert rig.submit("mic", 0, 320) and rig.entered.wait(30)
    assert all(rig.submit(t, s, 320) for t, s in plan[1:])
    rig.release.set()
    rig.service.stop(timeout=60)
    assert [s for _, s in rig.seqs()] == [[0], [1, 2, 3, 4, 5], [6, 7, 8, 9, 10], [11, 12]]


def test_b05_an_epoch_change_is_another_writer(rig_factory: Any) -> None:
    rig = rig_factory()
    assert all(rig.submit("mic", s) for s in range(5))
    rig.service.pause(timeout=30)
    rig.service.resume()
    assert all(rig.submit("mic", s) for s in range(5))
    result = rig.service.stop(timeout=60)
    catalog = rig.library.chunks("s")
    assert result["frame_count"] == 10 * BLOCK
    assert len({c.epoch_id for c in catalog}) == 2
    with rig.lock:
        epochs = [epoch for _, epoch, _ in rig.batches]
    assert len(set(epochs)) == 2 and epochs == sorted(epochs, key=epochs.index)


def test_b06_hand_offs_keep_the_queue_order_of_completing_blocks(rig_factory: Any) -> None:
    rig = rig_factory(tracks=("mic", "system"), chunk_frames=3 * BLOCK, gate=True)
    assert gated(rig, alternating(11)) == 12
    rig.release.set()
    rig.service.stop(timeout=60)
    # One take: system 0, mic 1, system 1, mic 2 (mic 0..2 complete), system 2 (system 0..2),
    # mic 3, ..., mic 5 (mic 3..5), system 5 (system 3..5).
    assert rig.handoffs == [("mic", 0), ("system", 0), ("mic", 3), ("system", 3)]


def test_b07_a_fence_delay_is_paid_once_per_batch(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    """r3, design X2 'fence delay' (design B-04): 3 ms inside each fence entry. A batch enters
    three fences whatever its size, so the delay costs 9 ms per batch (F ~ 9 ms + F-hat, below
    F_max 49 ms); per-block fences would cost 200 x 9 ms = 1.8 s per second."""
    rig = rig_factory(tracks=("mic", "system"), chunk_frames=96_000)
    hooks = IOHooks(monkeypatch, rig)
    hooks.fence_delay_s = 0.003
    accepted, dropped, _ = realtime(rig, ("mic", "system"), 4.0, 0)
    result = rig.service.stop(timeout=120)
    sizes = rig.sizes()
    with rig.lock:
        done = list(rig.done)
    note(request, "dropped", dropped)
    note(request, "batch_mean", round(statistics.mean(sizes), 2))
    note(request, "batch_max", max(sizes))
    assert result["frame_count"] == accepted * BLOCK  # no accepted block is lost
    assert done and all(hooks.fences.count(index) == 3 for index in done)
    assert max(sizes) > 1  # structural: >= 9 ms per batch and two tracks force batches
    if STRICT:
        assert dropped == 0


# --- F: failures --------------------------------------------------------------------------

FAULTS = {
    "F-01": ("write", "audio.pcm"),
    "F-02": ("sync", "audio.pcm"),
    "F-03": ("write", "blocks.jsonl"),
    "F-04": ("sync", "blocks.jsonl"),
    "F-05": ("fence2", ""),
    "F-06": ("admission", ""),
}


@pytest.mark.parametrize("row", sorted(FAULTS))
def test_f_a_failure_inside_a_batch(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    rig = rig_factory(tracks=("mic", "system"), gate=True)
    hooks = IOHooks(monkeypatch, rig)
    operation, name = FAULTS[row]
    target = 2  # system 0..9, the first batched write
    published: list[int] = []

    def before(kind: str, file: str, index: int) -> None:
        if index == target and (kind, file) == (operation, name):
            raise OSError(errno.EIO, f"injected {row}")

    def after(kind: str, file: str, index: int) -> None:
        if operation == "fence2" and index == target and (kind, file) == ("sync", "audio.pcm"):
            publish_intent(rig.library)
            published.append(len(hooks.events))

    def on_batch(index: int, writer: ChunkWriter) -> None:
        if operation == "admission" and index == target:
            publish_intent(rig.library)
            published.append(len(hooks.events))

    hooks.before, hooks.after, rig.on_batch = before, after, on_batch
    plan = alternating(25)  # after mic 0: system 0, mic 1, ..., system 12
    assert gated(rig, plan) == 26
    rig.release.set()
    assert wait_for(lambda: rig.service.health_snapshot()["storage_failed"])
    rig.service.join_writer()
    snapshot = rig.service.health_snapshot()
    assert snapshot["storage_failed"] is True
    assert {t: (v["state"], v["reason"]) for t, v in snapshot["track_health"].items()} == {
        "mic": ("UNAVAILABLE", "STORAGE_FAILED"),
        "system": ("UNAVAILABLE", "STORAGE_FAILED"),
    }  # post-1 P-1: the STORAGE_FAILED event of each track
    # Acknowledged: batch 1 only. Batch 2 failed; mic 1..10 of the same take never started.
    assert rig.seqs() == [("mic", [0]), ("system", list(range(10)))] and rig.done == [1]
    taken = [(b.track_id, b.sequence) for take in rig.takes for b in take]
    assert taken == plan[:21] and [len(t) for t in rig.takes] == [1, 20]
    assert snapshot["queue"]["queued_blocks"] == 5  # system 10, mic 11, ..., system 12
    if published:  # F-05 / F-06: no payload or journal write after the deletion intent (r6)
        assert [e for e in hooks.events[published[0] :] if e[0] == "write"] == []
        return
    assert rig.library.get_session("s").state is SessionState.INTERRUPTED
    rig.library.recover_session("s")
    frames = {
        track: sum(c.frame_count for c in rig.library.chunks("s") if c.track_id == track)
        for track in ("mic", "system")
    }
    # Recovered covers the acknowledged batch and at most the failed batch (F-04 wrote its
    # journal before the failed fsync; the process is alive, so the OS keeps those bytes).
    assert frames == {"mic": BLOCK, "system": 10 * BLOCK if row == "F-04" else 0}


def test_f07_an_abort_request_inside_a_batch_writes_no_journal(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """F-07 (r6 post-1, MB8): ChunkWriter.abort() from another thread sets _closing before it
    waits for the batch in progress; fence (2) then refuses that batch's journal write."""
    rig = rig_factory(tracks=("mic", "system"), gate=True)
    hooks = IOHooks(monkeypatch, rig)
    target = 2  # system 0..9, the first batched write
    requested: list[int] = []
    aborters: list[threading.Thread] = []

    def after(kind: str, file: str, index: int) -> None:
        if index == target and (kind, file) == ("sync", "audio.pcm") and not requested:
            writer = rig.local.writer
            aborter = threading.Thread(target=writer.abort)
            aborter.start()
            aborters.append(aborter)
            assert wait_for(lambda: writer._closing, budget=10)  # set before abort waits
            requested.append(len(hooks.events))

    hooks.after = after
    plan = alternating(25)
    assert gated(rig, plan) == 26
    rig.release.set()
    assert wait_for(lambda: rig.service.health_snapshot()["storage_failed"])
    rig.service.join_writer()
    for aborter in aborters:
        aborter.join(10)
        assert not aborter.is_alive()
    assert requested and rig.done == [1]
    assert [e for e in hooks.events[requested[0] :] if e[0] == "write"] == []


# --- C: control with a backlog ------------------------------------------------------------


def control(rig: Rig, action: Callable[[], Any]) -> list[Any]:
    outcome: list[Any] = []

    def run() -> None:
        try:
            outcome.append(action())
        except BaseException as error:
            outcome.append(error)

    thread = threading.Thread(target=run)
    thread.start()
    time.sleep(0.05)
    rig.release.set()
    thread.join(60)
    assert not thread.is_alive()
    return outcome


def test_c01_pause_drains_a_backlog_in_batches(rig_factory: Any) -> None:
    rig = rig_factory(gate=True)
    assert gated(rig, [("mic", s) for s in range(51)]) == 51
    assert control(rig, lambda: rig.service.pause(timeout=None)) == [None]
    assert rig.library.get_session("s").state is SessionState.PAUSED
    assert rig.sizes() == [1] + [10] * 5
    assert rig.service.stop(timeout=60)["frame_count"] == 51 * BLOCK


def test_c02_stop_drains_a_backlog_in_batches(rig_factory: Any) -> None:
    rig = rig_factory(gate=True)
    assert gated(rig, [("mic", s) for s in range(51)]) == 51
    (result,) = control(rig, lambda: rig.service.stop(timeout=60))
    assert result["state"] == "FINALIZED" and result["frame_count"] == 51 * BLOCK
    assert rig.sizes() == [1] + [10] * 5


def test_c03_a_delete_request_fences_the_backlog(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    rig = rig_factory(gate=True)
    hooks = IOHooks(monkeypatch, rig)
    assert gated(rig, [("mic", s) for s in range(51)]) == 51
    first = rig.library.delete_session("s")
    assert (first["state"], first["deleted"], first["reason"]) == (
        "DELETE_PENDING",
        False,
        "SESSION_LIVE",
    )
    requested = len(hooks.events)
    rig.release.set()
    assert wait_for(lambda: rig.service.health_snapshot()["storage_failed"])
    rig.service.join_writer()
    assert [e for e in hooks.events[requested:] if e[:2] == ("write", "audio.pcm")] == []
    assert rig.library.delete_session("s")["state"] == "DELETED_LOCAL"
    assert not (rig.library.root / "sessions" / "s").exists()


def test_c04_a_closed_service_queue_is_written_out(rig_factory: Any) -> None:
    rig = rig_factory(gate=True)
    assert gated(rig, [("mic", s) for s in range(31)]) == 31
    assert rig.service._queue is not None
    rig.service._queue.close()
    rig.release.set()
    assert rig.service._thread is not None
    rig.service._thread.join(30)
    assert not rig.service._thread.is_alive()
    assert rig.sizes() == [1, 10, 10, 10] and rig.done == [1, 2, 3, 4]


# --- D: durability ------------------------------------------------------------------------


def test_d01_each_batch_is_payload_write_fsync_then_journal_write_fsync(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    rig = rig_factory(gate=True)
    hooks = IOHooks(monkeypatch, rig, keep=True)
    assert gated(rig, [("mic", s) for s in range(31)]) == 31
    rig.release.set()
    rig.service.stop(timeout=60)
    assert rig.sizes() == [1, 10, 10, 10]
    for index, size in enumerate(rig.sizes(), start=1):
        steps = [e for e in hooks.events if e[2] == index]
        assert [e[:2] for e in steps] == [
            ("write", "audio.pcm"),
            ("sync", "audio.pcm"),
            ("write", "blocks.jsonl"),
            ("sync", "blocks.jsonl"),
        ]
        data = steps[0][3]
        journal = steps[2][3]
        assert isinstance(data, bytes) and isinstance(journal, bytes)
        assert len(data) == size * 2 * BLOCK and journal.count(b"\n") == size
        assert hooks.fsyncs.count(index) == 2
        assert hooks.fences.count(index) == 3  # r3 (design X2): fences 1-3, whatever the size


def test_d02_every_crash_point_keeps_a_verified_prefix(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    rig = rig_factory(gate=True)
    hooks = IOHooks(monkeypatch, rig, keep=True)
    assert gated(rig, [("mic", s) for s in range(31)]) == 31
    rig.release.set()
    rig.service.stop(timeout=60)
    events = list(hooks.events)
    written = [s for _, blocks in rig.seqs() for s in blocks]
    model = tmp_path / "model"
    keeps = {"none": lambda n: 0, "half": lambda n: n // 2, "all": lambda n: n}
    checked = 0
    for cut in range(len(events) + 1):
        files = {"audio.pcm": [b"", b""], "blocks.jsonl": [b"", b""]}  # [durable, pending]
        for kind, name, _, data in events[:cut]:
            if kind == "write":
                assert isinstance(data, bytes)
                files[name][1] += data
            else:
                files[name][0] += files[name][1]
                files[name][1] = b""
        synced = files["blocks.jsonl"][0].count(b"\n")
        for pcm_keep in keeps:
            for journal_keep in keeps:
                model.mkdir(exist_ok=True)
                for name, keep in (("audio.pcm", pcm_keep), ("blocks.jsonl", journal_keep)):
                    durable, pending = files[name]
                    (model / name).write_bytes(durable + pending[: keeps[keep](len(pending))])
                try:
                    prefix = scan_prefix(model, strict=False)
                except ValidationError as error:  # post-1 P-2: nothing adoptable
                    assert str(error) == "No verified prefix" and synced == 0, (cut, error)
                    checked += 1
                    continue
                adopted = [r["metadata"]["sequence"] for r in prefix.blocks]
                assert len(adopted) >= synced, (cut, pcm_keep, journal_keep)
                assert adopted == written[: len(adopted)]
                assert prefix.byte_count == len(adopted) * 2 * BLOCK
                audio = (model / "audio.pcm").read_bytes()[: prefix.byte_count]
                assert audio == b"".join(payload("mic", s) for s in adopted)
                checked += 1
    assert checked == (len(events) + 1) * 9 and len(events) == 16


D03_CHILD = r"""
import json, os, sys, threading
from pathlib import Path
root, marker, package = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
import recoryn
assert Path(recoryn.__file__).resolve().parent == package, recoryn.__file__
from recoryn.app.recording import RecordingService
from recoryn.domain import AudioFormat, PCMBlock
from recoryn.storage import ChunkWriter, Library, chunks
FMT = AudioFormat(48000, 1)
library = Library(root)
service = RecordingService(library, {"mic": FMT}, session_id="s", chunk_frames=480 * 100000)
entered, release, calls, journals = threading.Event(), threading.Event(), [], []
real_batch, real_write = ChunkWriter.append_batch, chunks.write_all
def append_batch(self, blocks):
    calls.append(len(blocks))
    if len(calls) == 1:
        entered.set()
        release.wait()
    return real_batch(self, blocks)
def write_all(stream, data):
    if b'"payload_sha256"' in data:
        journals.append(len(data))
        if len(journals) == 2:
            half = len(data) // 2
            real_write(stream, data[:half])
            (marker.parent / "intended.bin").write_bytes(data)
            temporary = marker.with_suffix(".tmp")
            temporary.write_text(json.dumps({"calls": calls, "half": half}), encoding="ascii")
            os.replace(temporary, marker)
            threading.Event().wait()
    return real_write(stream, data)
ChunkWriter.append_batch = append_batch
chunks.write_all = write_all
service.start()
epoch = service.epochs["mic"]
def block(i):
    return PCMBlock("s", "mic", epoch, i, FMT, 480, bytes([i + 1, 17]) * 480,
                    1000 + i * 10000000, 1000 + i * 10000000, i * 480)
assert service.submit(block(0)) and entered.wait(30)
for i in range(1, 21):
    assert service.submit(block(i))
release.set()
threading.Event().wait()
"""


def test_d03_a_process_crash_inside_a_batch_recovers_every_journaled_block(
    tmp_path: Path,
) -> None:
    root, marker = tmp_path / "library", tmp_path / "ready.json"
    package = Path(recording.__file__).resolve().parents[1]
    environment = dict(os.environ)
    environment["PYTHONPATH"] = str(package.parent)  # post-2 P-4: the tree the parent imported
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONNOUSERSITE"] = "1"
    process = subprocess.Popen(
        [sys.executable, "-c", D03_CHILD, str(root), str(marker), str(package)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=environment,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    try:
        reached = wait_for(lambda: marker.exists() or process.poll() is not None, 60)
    finally:
        process.kill()
        _, stderr = process.communicate(timeout=30)
    assert reached and marker.exists(), stderr.decode("utf-8", "replace")[-2000:]
    facts = json.loads(marker.read_text(encoding="ascii"))
    assert facts["calls"][:2] == [1, 10]
    intended = (tmp_path / "intended.bin").read_bytes()
    complete = intended[: facts["half"]].count(b"\n")  # whole records of the torn batch
    assert 0 < complete < 10
    expected = 1 + complete
    with Library(root) as library:
        library.recover_session("s")
        catalog = sorted(library.chunks("s"), key=lambda c: c.first_sequence)
        assert sum(c.frame_count for c in catalog) == expected * BLOCK
        audio = b"".join((root / c.relative_path / "audio.pcm").read_bytes() for c in catalog)
    assert audio == b"".join(bytes([i + 1, 17]) * BLOCK for i in range(expected))


# --- N: the writer-load notice (real time) ------------------------------------------------


class Sampler:
    """health_snapshot()['writer_load'] every 20 ms on its own thread."""

    def __init__(self, service: RecordingService) -> None:
        self.service = service
        self.samples: list[tuple[float, dict[str, Any]]] = []  # (time after the read, load)
        self.reads: list[tuple[float, float]] = []  # (time before, time after) of each read
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.run, name="wt-sampler", daemon=True)

    def run(self) -> None:
        while not self.stop.is_set():
            before = time.monotonic()
            load = self.service.health_snapshot()["writer_load"]
            after = time.monotonic()
            self.samples.append((after, dict(load)))
            self.reads.append((before, after))
            self.stop.wait(0.02)

    def __enter__(self) -> Sampler:
        self.thread.start()
        return self

    def __exit__(self, *_: Any) -> None:
        self.stop.set()
        self.thread.join(10)

    def since(self, start: float) -> list[dict[str, Any]]:
        return [load for at, load in list(self.samples) if at >= start]

    def first(self, start: float, level: int | None) -> float | None:
        for at, load in list(self.samples):
            if at >= start and load["level"] == level:
                return at - start
        return None

    def calm_gap(self, start: float) -> float | None:
        """The first level-0 read after `start`, minus the last earlier read that showed S1 or
        S4 on (read start times): the release rule makes this at least 2 s."""
        rows = list(zip(self.reads, (load for _, load in self.samples), strict=False))
        last_on = None
        for (before, after), load in rows:
            if load["level"] == 0 and after >= start:
                return None if last_on is None else after - last_on
            if visible(load):
                last_on = before
        return None


def visible(load: dict[str, Any]) -> bool:
    """S1 or S4 on in one snapshot, with a margin for the rounded fields."""
    s1 = load["batch_ms"] is not None and load["batch_ms"] >= 50.1
    return s1 or load["in_batch_s"] >= 1.001


def consistent(load: dict[str, Any]) -> bool:
    """Rule consistency of one snapshot (r5 R-1): a visible primary signal means level 1."""
    return load["level"] == 1 if visible(load) else load["level"] in (0, 1)


def test_n01_no_delay_stays_calm(rig_factory: Any, request: pytest.FixtureRequest) -> None:
    rig = rig_factory(tracks=("mic", "system"), chunk_frames=96_000)
    with Sampler(rig.service) as sampler:
        start = time.monotonic()
        realtime(rig, ("mic", "system"), 3.0, 0)
    measured, _ = fixed_cost(rig, start)
    loads = sampler.since(start)
    note(request, "f_hat_ms", None if measured is None else round(measured * 1000, 3))
    note(request, "level_one_samples", sum(load["level"] == 1 for load in loads))
    assert loads and all(consistent(load) for load in loads)
    if STRICT and measured is not None and measured <= 0.01225:
        assert all(load["level"] == 0 for load in loads)
    rig.service.stop(timeout=60)


def test_n02_a_nine_ms_batch_cost_does_not_alert(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    rig = rig_factory(tracks=("mic", "system"), chunk_frames=96_000)
    hooks = IOHooks(monkeypatch, rig)
    start = time.monotonic()
    _, _, after = realtime(rig, ("mic", "system"), 1.0, 0)
    measured, count = fixed_cost(rig, start)
    assert measured is not None
    branch = "calm" if measured <= 0.01225 else "rule"
    hooks.delay_s = max(0.0, (0.009 - measured) / 2) if branch == "calm" else 0.0
    with Sampler(rig.service) as sampler:
        phase = time.monotonic()
        realtime(rig, ("mic", "system"), 6.0, after)
        ended = time.monotonic()
    loads = sampler.since(phase)
    with rig.lock:
        rows = [(n, s) for end, n, s in rig.timing if end >= phase]
    busy = sum(s for _, s in rows) / (ended - phase)  # r1: lambda * mean cost per block
    batch_ms = [load["batch_ms"] for load in loads if load["batch_ms"] is not None]
    for key, value in {
        "branch": branch,
        "f_hat_ms": round(measured * 1000, 3),
        "f_hat_batches": count,
        "delay_ms": round(hooks.delay_s * 1000, 3),
        "r1_rate": round(busy, 3),
        "batch_ms_max": max(batch_ms) if batch_ms else None,
        "level_one_samples": sum(load["level"] == 1 for load in loads),
    }.items():
        note(request, key, value)
    assert loads and all(consistent(load) for load in loads)
    if STRICT and branch == "calm":
        assert all(load["level"] == 0 for load in loads)
        assert max(batch_ms) <= 30.0
        assert busy >= 0.8  # the r1 rule would have alerted on the same batches
    rig.service.stop(timeout=60)


def test_n03_n04_a_seventy_five_ms_batch_cost_alerts_then_releases(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    rig = rig_factory(tracks=("mic", "system"), chunk_frames=96_000)
    hooks = IOHooks(monkeypatch, rig)
    start = time.monotonic()
    _, _, sequence = realtime(rig, ("mic", "system"), 1.0, 0)
    measured, _ = fixed_cost(rig, start)
    assert measured is not None
    branch = "calm" if measured <= 0.01225 else "rule"  # r5 F_cap, as N-02 (addendum 5)
    with Sampler(rig.service) as sampler:
        hooks.delay_s = max(0.0, (0.075 - measured) / 2)
        injected = time.monotonic()
        _, _, sequence = realtime(
            rig,
            ("mic", "system"),
            30.0,
            sequence,
            tick=lambda: sampler.first(injected, 1) is not None,
        )
        rise = sampler.first(injected, 1)
        removed = time.monotonic()
        hooks.delay_s = 0.0
        realtime(
            rig,
            ("mic", "system"),
            30.0,
            sequence,
            tick=lambda: sampler.first(removed, 0) is not None,
        )
        fall = sampler.first(removed, 0)
        gap = sampler.calm_gap(removed)
    loads = sampler.since(injected)
    note(request, "branch", branch)
    note(request, "f_hat_ms", round(measured * 1000, 3))
    note(request, "rise_s", rise)
    note(request, "fall_s", fall)
    note(request, "calm_gap_s", gap)
    assert loads and all(consistent(load) for load in loads)  # the snapshot rule, every host
    assert rise is not None  # N-03: F ~ 75 ms saturates on every host with F-hat < 75 ms
    if gap is not None:
        assert gap >= 2.0  # level 0 only 2 s after the last visible signal (a logical bound)
    if STRICT:
        assert rise <= 2.2
        if branch == "calm":  # N-04 release: a timing claim, STRICT only (decisions-r11)
            assert fall is not None and fall <= 4.0
    rig.service.stop(timeout=60)


def test_n05_a_failed_fit_or_monitor_never_touches_the_recording(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    rig = rig_factory(tracks=("mic", "system"), chunk_frames=96_000)

    def broken(samples: Any) -> Any:
        raise ArithmeticError("injected fit failure")

    monkeypatch.setattr(recording, "_fit_batches", broken)
    with Sampler(rig.service) as sampler:
        start = time.monotonic()
        accepted, _, sequence = realtime(rig, ("mic", "system"), 1.0, 0)
    loads = sampler.since(start)
    assert loads and all(load["level"] in (0, 1) for load in loads)
    assert any(load["utilization_state"] == "unknown" for load in loads)

    def monitor(self: Any, now: float) -> bool:
        raise RuntimeError("injected monitor failure")

    monkeypatch.setattr(recording._WriterLoad, "_raw", monitor)
    more, _, _ = realtime(rig, ("mic", "system"), 1.0, sequence)
    snapshot = rig.service.health_snapshot()
    assert snapshot["writer_load"]["level"] is None
    assert NOTICE not in track_health_lines(snapshot)
    result = rig.service.stop(timeout=60)
    assert result["state"] == "FINALIZED"
    assert result["frame_count"] == (accepted + more) * BLOCK


def test_n06_single_blocks_are_not_applicable(rig_factory: Any) -> None:
    rig = rig_factory(chunk_frames=96_000)
    with Sampler(rig.service) as sampler:
        start = time.monotonic()
        realtime(rig, ("mic",), 2.0, 0)
    loads = sampler.since(start)
    states = [load["utilization_state"] for load in loads]
    assert loads and "unknown" not in states and states[0] == "not_applicable"
    assert all(consistent(load) for load in loads)
    if STRICT:
        assert all(load["level"] == 0 for load in loads)
    rig.service.stop(timeout=60)


def test_n07_a_stalled_payload_fsync_alerts_and_releases(
    rig_factory: Any, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    rig = rig_factory()
    hooks = IOHooks(monkeypatch, rig)
    stalled, resume = threading.Event(), threading.Event()
    marks: dict[str, float] = {}

    def before(kind: str, name: str, index: int) -> None:
        if index == 2 and (kind, name) == ("sync", "audio.pcm"):
            marks["stall"] = time.monotonic()
            stalled.set()
            assert resume.wait(60)

    hooks.before = before
    assert rig.submit("mic", 0) and wait_for(lambda: rig.done == [1])
    assert rig.submit("mic", 1) and stalled.wait(30)
    assert all(rig.submit("mic", s) for s in (2, 3, 4))
    with Sampler(rig.service) as sampler:
        assert wait_for(lambda: sampler.first(marks["stall"], 1) is not None, 30)
        rise = sampler.first(marks["stall"], 1)
        (cause,) = [load for at, load in sampler.samples if load["level"] == 1][:1]
        released = time.monotonic()  # before the release: the batch ends after this
        resume.set()
        assert wait_for(lambda: sampler.first(released, 0) is not None, 30)
        fall = sampler.first(released, 0)
    note(request, "rise_s", rise)
    note(request, "fall_s", fall)
    assert cause["in_batch_s"] >= 1.0 and cause["queue_fraction"] < 0.5  # S4 is the cause
    assert fall is not None and fall >= 2.0
    if STRICT:
        assert rise is not None and rise <= 1.2
    assert rig.service.stop(timeout=60)["frame_count"] == 5 * BLOCK


# --- AU: the seam audit -------------------------------------------------------------------

TESTS = Path(__file__).resolve().parents[1]
ALLOWED = {"unit/test_append_durability.py", "property/test_append_durability_model.py"}
FORBIDDEN = {"append", "_append"}


def _writer_expr(node: ast.AST, bound: set[str]) -> bool:
    if isinstance(node, ast.Name):
        return node.id == "ChunkWriter" or node.id in bound
    return isinstance(node, ast.Attribute) and node.attr == "ChunkWriter"


def audit(source: str) -> list[tuple[str, int]]:
    """(가) a class-attribute replacement of ChunkWriter.append/_append, (나) a ChunkWriter
    subclass that defines append/_append without append_batch; child scripts held in string
    constants are audited the same way. Returns (form, line) pairs."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    bound = {
        target.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign) and _writer_expr(node.value, set())
        for target in node.targets
        if isinstance(target, ast.Name)
    }
    found: list[tuple[str, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and len(node.args) >= 2:
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            first, second = node.args[0], node.args[1]
            if name == "setattr":
                if (
                    isinstance(second, ast.Constant)
                    and second.value in FORBIDDEN
                    and _writer_expr(first, bound)
                ):
                    found.append(("가", node.lineno))
                if (
                    isinstance(first, ast.Constant)
                    and isinstance(first.value, str)
                    and first.value.split(".")[-2:]
                    in (["ChunkWriter", "append"], ["ChunkWriter", "_append"])
                ):
                    found.append(("가", node.lineno))
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (
                    isinstance(target, ast.Attribute)
                    and target.attr in FORBIDDEN
                    and _writer_expr(target.value, bound)
                ):
                    found.append(("가", node.lineno))
        if isinstance(node, ast.ClassDef) and any(_writer_expr(b, bound) for b in node.bases):
            methods = {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
            if methods & FORBIDDEN and "append_batch" not in methods:
                found.append(("나", node.lineno))
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and "ChunkWriter" in node.value
            and "\n" in node.value
        ):
            found.extend((form, node.lineno) for form, _ in audit(node.value))
    return found


def audited() -> dict[str, list[tuple[str, int]]]:
    """Every test file except the direct writer tests and this module (its AU-03 samples)."""
    result = {}
    for path in sorted(TESTS.rglob("*.py")):
        relative = path.relative_to(TESTS).as_posix()
        if relative in ALLOWED or path.resolve() == Path(__file__).resolve():
            continue
        found = audit(path.read_text(encoding="utf-8"))
        if found:
            result[relative] = found
    return result


def test_au01_no_test_replaces_chunk_writer_append() -> None:
    files = sorted(TESTS.rglob("*.py"))
    assert len(files) > 150  # the whole tests tree was scanned
    assert {f: v for f, v in audited().items() if any(form == "가" for form, _ in v)} == {}


def test_au02_no_chunk_writer_subclass_overrides_append_alone() -> None:
    assert {f: v for f, v in audited().items() if any(form == "나" for form, _ in v)} == {}


AU_DEFECTS = {
    "setattr": ('monkeypatch.setattr(ChunkWriter, "append", f)\n', "가"),
    "module": ('patch.setattr(chunks_module.ChunkWriter, "_append", f)\n', "가"),
    "dotted": ('monkeypatch.setattr("recoryn.storage.chunks.ChunkWriter.append", f)\n', "가"),
    "assign": ("ChunkWriter.append = f\n", "가"),
    "script": ('CHILD = """\nfrom x import ChunkWriter\nChunkWriter._append=f\n"""\n', "가"),
    "direct": ("class Seam(ChunkWriter):\n    def append(self, block):\n        pass\n", "나"),
    "bound": (
        "def make():\n    base = recording_module.ChunkWriter\n\n"
        "    class Seam(base):\n        def _append(self, block):\n            pass\n",
        "나",
    ),
}
AU_CLEAN = (
    'monkeypatch.setattr(ChunkWriter, "append_batch", f)\n',
    'monkeypatch.setattr(ChunkWriter, "seal", f)\n',
    "class Seam(ChunkWriter):\n    def append_batch(self, blocks):\n        pass\n\n"
    "    def append(self, block):\n        pass\n",
    "class Other(Base):\n    def append(self, block):\n        pass\n",
)


@pytest.mark.parametrize("name", sorted(AU_DEFECTS))
def test_au03_the_audit_finds_each_defect_form(name: str) -> None:
    source, form = AU_DEFECTS[name]
    assert [found for found, _ in audit(source)] == [form]


def test_au03_the_audit_passes_the_adapted_forms() -> None:
    assert [audit(source) for source in AU_CLEAN] == [[], [], [], []]
