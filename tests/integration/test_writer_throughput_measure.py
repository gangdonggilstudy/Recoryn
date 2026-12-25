"""DEF-WRITER-THROUGHPUT CI measurement (decisions-r5 Q2): skipped unless RECORYN_MEASURE_WRITER=1.

Synthetic PCM only (48 kHz s16, 10 ms blocks; mic mono 960 B, system stereo 1920 B). Wrappers
replace module and class attributes inside this test process through ``monkeypatch`` and are
restored after each test; no product code changes. Each test prints one line

    WRITER_MEASURE {"schema": 1, "experiment": ..., ...}

on the real stdout (outside pytest's capture), with per-block split in milliseconds:
fsync, flush (sync minus fsync), write, fence enter (of it: the deletion-intent check, which
holds the SQL), fence exit, sha256, canonical JSON, media checks, and the SQL statements run
per block. r2 (RV-WT-02) adds per-block counts of fence entries and of lstat and stat calls
(os.lstat, and os.stat with or without follow_symlinks, which Path.lstat/stat use) with
their time; lstat and stat cut across the other categories, so they are not in residual. No path, device name or user data is printed (only the temp path depth and drive).

Experiments: A one writer, B two writers interleaved, C as B with os.fsync a no-op (the I/O
share), D raw file patterns (fsync per block vs group commit), E RecordingService end to end at
real time (two tracks, no injected delay): offered, accepted, dropped, append and submit times.

Sizes: RECORYN_MEASURE_BLOCKS (default 1000), RECORYN_MEASURE_SECONDS (default 8).
"""

from __future__ import annotations

import json
import os
import statistics
import sys
import threading
import time
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

import recoryn.storage.chunks as chunks
from recoryn.domain import AudioFormat, PCMBlock, SessionState
from recoryn.storage import ChunkWriter, Library

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.environ.get("RECORYN_MEASURE_WRITER") != "1",
        reason="writer throughput measurement only (RECORYN_MEASURE_WRITER=1)",
    ),
]

BLOCKS = int(os.environ.get("RECORYN_MEASURE_BLOCKS", "1000"))
SECONDS = float(os.environ.get("RECORYN_MEASURE_SECONDS", "8"))
MIC, SYSTEM = AudioFormat(48000, 1), AudioFormat(48000, 2)
FRAMES = 480  # 10 ms at 48 kHz
SPLIT = (
    "total",
    "fsync",
    "sync_incl_fsync",
    "write",
    "fence_enter",
    "fence_check",
    "fence_exit",
    "sha256",
    "canonical_json",
    "media_checks",
    "lstat",
    "stat",
)
COUNTED = ("fence", "lstat", "stat")


def stats(values_ns: list[int]) -> dict[str, Any]:
    if not values_ns:
        return {"n": 0}
    ms = sorted(value / 1e6 for value in values_ns)

    def pick(q: float) -> float:
        return round(ms[min(len(ms) - 1, int(q * len(ms)))], 4)

    return {
        "n": len(ms),
        "mean": round(statistics.fmean(ms), 4),
        "p50": pick(0.5),
        "p95": pick(0.95),
        "p99": pick(0.99),
        "max": round(ms[-1], 4),
    }


def counts(values: list[int]) -> dict[str, Any]:
    if not values:
        return {"n": 0}
    ordered = sorted(values)
    return {
        "n": len(ordered),
        "mean": round(statistics.fmean(ordered), 3),
        "p50": ordered[len(ordered) // 2],
        "max": ordered[-1],
    }


def environment(path: Path) -> dict[str, Any]:
    coverage = sys.modules.get("coverage")
    current = getattr(getattr(coverage, "Coverage", None), "current", None)
    return {
        "python": sys.version.split()[0],
        "coverage": bool(current and current() is not None),
        "cpu_count": os.cpu_count(),
        "path_depth": len(path.resolve().parts),
        "drive": path.resolve().drive[:1].upper(),
        "runner_os": os.environ.get("RUNNER_OS", ""),
        "runner_arch": os.environ.get("RUNNER_ARCH", ""),
    }


def emit(capsys: pytest.CaptureFixture[str], record: dict[str, Any]) -> None:
    line = "WRITER_MEASURE " + json.dumps({"schema": 1, **record}, sort_keys=True)
    with capsys.disabled():
        print("\n" + line, flush=True)  # a line of its own after the progress dots


def block(session: str, track: str, epoch: str, sequence: int, fmt: AudioFormat) -> PCMBlock:
    payload = bytes([sequence % 251]) * (FRAMES * fmt.frame_bytes)
    now = time.monotonic_ns()
    return PCMBlock(
        session,
        track,
        epoch,
        sequence,
        fmt,
        FRAMES,
        payload,
        now,
        now,
        device_frame_position=sequence * FRAMES,
    )


class Split:
    """Inclusive nanoseconds per category for the append in progress (one writer thread)."""

    def __init__(self) -> None:
        self.current: dict[str, int] = {}
        self.calls: dict[str, int] = {}
        self.sql = 0
        self.owner = threading.get_ident()

    def add(self, key: str, ns: int) -> None:
        if threading.get_ident() == self.owner:
            self.current[key] = self.current.get(key, 0) + ns

    def count(self, key: str) -> None:
        if threading.get_ident() == self.owner:
            self.calls[key] = self.calls.get(key, 0) + 1


def timed(split: Split, key: str, func: Callable[..., Any]) -> Callable[..., Any]:
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        started = time.perf_counter_ns()
        try:
            return func(*args, **kwargs)
        finally:
            split.add(key, time.perf_counter_ns() - started)

    return wrapper


def instrument(monkeypatch: pytest.MonkeyPatch, split: Split, *, fsync_noop: bool) -> None:
    real_fsync = os.fsync

    def fsync(fd: int) -> None:
        started = time.perf_counter_ns()
        try:
            if not fsync_noop:
                real_fsync(fd)
        finally:
            split.add("fsync", time.perf_counter_ns() - started)

    monkeypatch.setattr(os, "fsync", fsync)
    monkeypatch.setattr(chunks, "sync", timed(split, "sync_incl_fsync", chunks.sync))
    monkeypatch.setattr(chunks, "write_all", timed(split, "write", chunks.write_all))
    monkeypatch.setattr(chunks, "sha256", timed(split, "sha256", chunks.sha256))
    monkeypatch.setattr(chunks, "canonical", timed(split, "canonical_json", chunks.canonical))
    real_fence = chunks.write_fence

    class Fence:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            self.inner = real_fence(*args, **kwargs)

        def __enter__(self) -> Any:
            split.count("fence")
            started = time.perf_counter_ns()
            try:
                return self.inner.__enter__()
            finally:
                split.add("fence_enter", time.perf_counter_ns() - started)

        def __exit__(self, *exc: Any) -> Any:
            started = time.perf_counter_ns()
            try:
                return self.inner.__exit__(*exc)
            finally:
                split.add("fence_exit", time.perf_counter_ns() - started)

    monkeypatch.setattr(chunks, "write_fence", Fence)
    real_stat, real_lstat = os.stat, os.lstat

    def stat(path: Any, *args: Any, **kwargs: Any) -> Any:
        key = "stat" if kwargs.get("follow_symlinks", True) else "lstat"
        split.count(key)
        started = time.perf_counter_ns()
        try:
            return real_stat(path, *args, **kwargs)
        finally:
            split.add(key, time.perf_counter_ns() - started)

    def lstat(path: Any, *args: Any, **kwargs: Any) -> Any:
        split.count("lstat")
        started = time.perf_counter_ns()
        try:
            return real_lstat(path, *args, **kwargs)
        finally:
            split.add("lstat", time.perf_counter_ns() - started)

    monkeypatch.setattr(os, "stat", stat)
    monkeypatch.setattr(os, "lstat", lstat)
    # The check is registered as a WeakMethod when a Library opens: patch the class first.
    monkeypatch.setattr(
        Library, "_append_check", timed(split, "fence_check", Library._append_check)
    )
    for name in ("_check_media_write", "_check_media_continuation"):
        monkeypatch.setattr(
            ChunkWriter, name, timed(split, "media_checks", getattr(ChunkWriter, name))
        )


@contextmanager
def sql_counter(library: Library, split: Split) -> Iterator[None]:
    def trace(_statement: str) -> None:
        if threading.get_ident() == split.owner:
            split.sql += 1

    with library._mutex:
        library._db.set_trace_callback(trace)
    try:
        yield
    finally:
        with library._mutex:
            library._db.set_trace_callback(None)


def writer_run(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    tracks: list[tuple[str, AudioFormat]],
    *,
    fsync_noop: bool = False,
) -> dict[str, Any]:
    split = Split()
    instrument(monkeypatch, split, fsync_noop=fsync_noop)
    rows: dict[str, list[dict[str, int]]] = {track: [] for track, _ in tracks}
    with Library(root) as library:
        session = uuid.uuid4().hex
        created = library.create_session(session)
        library.transition(session, SessionState.RECORDING, created.state_version)
        epochs = {track: uuid.uuid4().hex for track, _ in tracks}
        writers = {
            track: ChunkWriter(library.root, block(session, track, epochs[track], 0, fmt))
            for track, fmt in tracks
        }
        with sql_counter(library, split):
            wall = time.perf_counter()
            for sequence in range(BLOCKS):
                for track, fmt in tracks:
                    item = block(session, track, epochs[track], sequence, fmt)
                    split.current, split.calls, split.sql = {}, {}, 0
                    started = time.perf_counter_ns()
                    writers[track].append(item)
                    total = time.perf_counter_ns() - started
                    rows[track].append(
                        {
                            **split.current,
                            "total": total,
                            "sql": split.sql,
                            **{f"calls_{key}": split.calls.get(key, 0) for key in COUNTED},
                        }
                    )
            wall = time.perf_counter() - wall
            # The counter itself counts: a catalog read on this thread runs SQL (0 = not seen).
            split.sql = 0
            library.get_session(session)
            sql_probe = split.sql
        for writer in writers.values():
            writer.abort()
    result: dict[str, Any] = {
        "blocks_per_track": BLOCKS,
        "fsync_noop": fsync_noop,
        "appends_per_s": round(BLOCKS * len(tracks) / wall, 1),
        "sql_counter_probe": sql_probe,
        "tracks": {},
    }
    for track, values in rows.items():
        body = values[1:]  # the first append opens the files
        assert len(body) == BLOCKS - 1
        per = {key: stats([value.get(key, 0) for value in body]) for key in SPLIT}
        means = {key: per[key].get("mean", 0.0) for key in SPLIT}
        flush = round(means["sync_incl_fsync"] - means["fsync"], 4)
        accounted = (
            means["sync_incl_fsync"]
            + means["write"]
            + means["fence_enter"]
            + means["fence_exit"]
            + means["sha256"]
            + means["canonical_json"]
            + means["media_checks"]
        )
        result["tracks"][track] = {
            "per_block_ms": per,
            "flush_mean_ms": flush,
            "residual_mean_ms": round(means["total"] - accounted, 4),
            "sql_statements_per_block": counts([value["sql"] for value in body]),
            "fence_calls_per_block": counts([value["calls_fence"] for value in body]),
            "lstat_calls_per_block": counts([value["calls_lstat"] for value in body]),
            "lstat_ms": per["lstat"],
            "stat_calls_per_block": counts([value["calls_stat"] for value in body]),
            "stat_ms": per["stat"],
            "first_append_ms": round(values[0]["total"] / 1e6, 3),
        }
    return result


@pytest.mark.parametrize(
    ("experiment", "tracks", "fsync_noop"),
    [
        pytest.param("A", [("mic", MIC)], False, id="WT-A-one-writer"),
        pytest.param("B", [("mic", MIC), ("system", SYSTEM)], False, id="WT-B-two-writers"),
        pytest.param("C", [("mic", MIC), ("system", SYSTEM)], True, id="WT-C-no-fsync"),
    ],
)
def test_writer_append_split(
    experiment: str,
    tracks: list[tuple[str, AudioFormat]],
    fsync_noop: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = tmp_path / "library"
    result = writer_run(root, monkeypatch, tracks, fsync_noop=fsync_noop)
    emit(capsys, {"experiment": experiment, **environment(tmp_path), **result})


def test_raw_file_patterns(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """D: payload + journal-sized line per block without ChunkWriter, amortized per block."""
    payload, line = bytes(960), b"x" * 420 + b"\n"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    results: dict[str, Any] = {}
    for label, every, fsync in (
        ("fsync2_every_block", 1, True),
        ("group_commit_k5", 5, True),
        ("group_commit_k10", 10, True),
        ("group_commit_k25", 25, True),
        ("no_fsync", 1, False),
    ):
        folder = tmp_path / label
        folder.mkdir()
        payload_fd = os.open(folder / "audio.pcm", flags)
        journal_fd = os.open(folder / "blocks.jsonl", flags)
        try:
            per: list[int] = []
            wall = time.perf_counter()
            for index in range(BLOCKS):
                started = time.perf_counter_ns()
                os.write(payload_fd, payload)
                os.write(journal_fd, line)
                if fsync and (index + 1) % every == 0:
                    os.fsync(payload_fd)
                    os.fsync(journal_fd)
                per.append(time.perf_counter_ns() - started)
            wall = time.perf_counter() - wall
        finally:
            os.close(payload_fd)
            os.close(journal_fd)
        results[label] = {
            "every": every,
            "fsync": fsync,
            "per_block_ms": stats(per),
            "amortized_ms": round(wall * 1000 / BLOCKS, 4),
        }
    emit(
        capsys, {"experiment": "D", **environment(tmp_path), "blocks": BLOCKS, "patterns": results}
    )


def test_recording_end_to_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """E: two tracks fed at real time for SECONDS through RecordingService, no injection."""
    from recoryn.app.recording import RecordingService

    appends: list[int] = []
    real_append = ChunkWriter.append

    def append(self: ChunkWriter, item: PCMBlock) -> None:
        started = time.perf_counter_ns()
        try:
            real_append(self, item)
        finally:
            appends.append(time.perf_counter_ns() - started)

    monkeypatch.setattr(ChunkWriter, "append", append)
    submits: list[int] = []
    offered = accepted = 0
    with Library(tmp_path / "library") as library:
        service = RecordingService(library, {"mic": MIC, "system": SYSTEM})
        service.start()
        sequence, started = 0, time.perf_counter()
        try:
            while time.perf_counter() - started < SECONDS:
                delay = started + sequence * 0.01 - time.perf_counter()
                if delay > 0:
                    time.sleep(delay)
                for track, fmt in (("mic", MIC), ("system", SYSTEM)):
                    item = block(service.session_id, track, service.epochs[track], sequence, fmt)
                    submitted = time.perf_counter_ns()
                    ok = service.submit(item)
                    submits.append(time.perf_counter_ns() - submitted)
                    offered += 1
                    accepted += bool(ok)
                sequence += 1
        finally:
            result = service.stop(timeout=120)
    assert offered > 0 and result.get("state") == "FINALIZED", result.get("state")
    emit(
        capsys,
        {
            "experiment": "E",
            **environment(tmp_path),
            "seconds": SECONDS,
            "offered": offered,
            "accepted": accepted,
            "dropped_fraction": round(1 - accepted / offered, 4),
            "append_ms": stats(appends),
            "submit_ms": stats(submits),
            "frames": result.get("frame_count"),
        },
    )
